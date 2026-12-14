"""Premium database operations."""
import datetime
from sqlalchemy import select, update, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Users
from storage.cache.redis_client import cache_delete
from .users import get_user, create_user


async def update_user_premium(session: AsyncSession, user_id: int, premium_ends: datetime.datetime):
    if premium_ends and getattr(premium_ends, 'tzinfo', None) is not None:
        premium_ends = premium_ends.replace(tzinfo=None)
    await session.execute(
        update(Users)
        .where(Users.user_id == user_id)
        .values(premium_ends=premium_ends)
    )
    await cache_delete(f"user:{user_id}")


async def grant_sponsorship(session: AsyncSession, user_id: int, days: int, stars_donated: int = 0):
    user = await get_user(session, user_id, for_update=True)
    if not user:
        await create_user(session, user_id)
        user = await get_user(session, user_id, for_update=True)

    now_naive = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    current_end = user.premium_ends if user.premium_ends else now_naive

    if isinstance(current_end, datetime.date) and not isinstance(current_end, datetime.datetime):
        current_end = datetime.datetime.combine(current_end, datetime.time.min)

    if getattr(current_end, 'tzinfo', None) is not None:
        current_end = current_end.replace(tzinfo=None)

    # If it's already expired, start from now
    if current_end < now_naive:
        current_end = now_naive

    new_end = current_end + datetime.timedelta(days=days)

    # Reset notification flag
    settings = user.settings_json or {}
    settings["premium_expired_notified"] = False

    await session.execute(
        update(Users)
        .where(Users.user_id == user_id)
        .values(
            premium_ends=new_end,
            stars_donated=Users.stars_donated + stars_donated,
            settings_json=settings
        )
    )
    await cache_delete(f"user:{user_id}")


async def add_donation_stars(
    session: AsyncSession,
    user_id: int,
    stars: int,
) -> tuple[int, int, datetime.datetime | None]:
    """
    Adds donated stars to the user and calculates earned sponsorship months.
    Uses row-level locking (with_for_update) to prevent race conditions on concurrent payments.
    Returns: (earned_months, progress_to_next_100, new_premium_ends)
    """
    stmt = select(Users).where(Users.user_id == user_id).with_for_update().execution_options(populate_existing=True)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        user, _ = await create_user(session, user_id)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

    old_stars = user.stars_donated or 0
    new_stars = old_stars + stars

    old_milestones = old_stars // 100
    new_milestones = new_stars // 100
    earned_months = new_milestones - old_milestones
    progress = new_stars % 100

    now_naive = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    current_end = user.premium_ends

    new_end = current_end
    if earned_months > 0 and not user.is_lifetime_premium:
        days_to_add = earned_months * 30
        if current_end:
            if isinstance(current_end, datetime.date) and not isinstance(current_end, datetime.datetime):
                current_end = datetime.datetime.combine(current_end, datetime.time.min)
            if getattr(current_end, "tzinfo", None) is not None:
                current_end = current_end.replace(tzinfo=None)
            if current_end < now_naive:
                current_end = now_naive
        else:
            current_end = now_naive

        new_end = current_end + datetime.timedelta(days=days_to_add)

    settings = dict(user.settings_json or {})
    settings["premium_expired_notified"] = False

    update_vals = {
        "stars_donated": new_stars,
        "settings_json": settings,
    }
    if earned_months > 0 and not user.is_lifetime_premium:
        update_vals["premium_ends"] = new_end

    await session.execute(
        update(Users)
        .where(Users.user_id == user_id)
        .values(**update_vals)
    )
    await cache_delete(f"user:{user_id}")
    return earned_months, progress, new_end


async def refund_donation_stars(
    session: AsyncSession,
    user_id: int,
    stars: int,
) -> tuple[int, datetime.datetime | None]:
    """
    Deducts refunded stars from user and adjusts sponsorship if milestones were lost.
    Returns: (new_stars, new_premium_ends)
    """
    stmt = select(Users).where(Users.user_id == user_id).with_for_update().execution_options(populate_existing=True)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        return 0, None

    old_stars = user.stars_donated or 0
    new_stars = max(0, old_stars - stars)

    old_milestones = old_stars // 100
    new_milestones = new_stars // 100
    lost_months = max(0, old_milestones - new_milestones)

    now_naive = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    current_end = user.premium_ends
    new_end = current_end

    if lost_months > 0 and current_end and not user.is_lifetime_premium:
        if isinstance(current_end, datetime.date) and not isinstance(current_end, datetime.datetime):
            current_end = datetime.datetime.combine(current_end, datetime.time.min)
        if getattr(current_end, "tzinfo", None) is not None:
            current_end = current_end.replace(tzinfo=None)

        days_to_sub = lost_months * 30
        new_end = current_end - datetime.timedelta(days=days_to_sub)
        if new_end < now_naive:
            new_end = None

    update_vals = {
        "stars_donated": new_stars,
    }
    if lost_months > 0 and not user.is_lifetime_premium:
        update_vals["premium_ends"] = new_end

    await session.execute(
        update(Users)
        .where(Users.user_id == user_id)
        .values(**update_vals)
    )
    await cache_delete(f"user:{user_id}")
    return new_stars, new_end


async def sync_historical_donations(session: AsyncSession) -> int:
    """
    Synchronizes historical completed support donations from the 'payments' table into 'users.stars_donated'.
    Variant B: For users who donated >= 100 stars and don't have active premium, grants earned sponsorship.
    Returns: count of updated users.
    """
    from ..models import Payment

    stmt = (
        select(Payment.user_id, func.sum(Payment.amount).label("total_stars"))
        .where(
            Payment.status == "completed",
            Payment.currency == "XTR",
            or_(
                Payment.payload.like("support_%"),
                Payment.payload.like("sponsor_%"),
            ),
        )
        .group_by(Payment.user_id)
    )
    result = await session.execute(stmt)
    records = result.all()

    updated_count = 0
    now_naive = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)

    for user_id, total_stars in records:
        if not total_stars or total_stars <= 0:
            continue

        user_stmt = select(Users).where(Users.user_id == user_id).with_for_update().execution_options(populate_existing=True)
        user_res = await session.execute(user_stmt)
        user = user_res.scalar_one_or_none()

        if not user:
            user, _ = await create_user(session, user_id)
            user_res = await session.execute(user_stmt)
            user = user_res.scalar_one_or_none()

        current_stars = user.stars_donated or 0
        if current_stars >= total_stars:
            continue

        new_stars = total_stars
        old_milestones = current_stars // 100
        new_milestones = new_stars // 100
        earned_months = max(0, new_milestones - old_milestones)

        update_vals = {
            "stars_donated": new_stars,
        }

        if earned_months > 0 and not user.is_lifetime_premium:
            current_end = user.premium_ends
            if current_end:
                if isinstance(current_end, datetime.date) and not isinstance(current_end, datetime.datetime):
                    current_end = datetime.datetime.combine(current_end, datetime.time.min)
                if getattr(current_end, "tzinfo", None) is not None:
                    current_end = current_end.replace(tzinfo=None)
                if current_end < now_naive:
                    current_end = now_naive
            else:
                current_end = now_naive

            days_to_add = earned_months * 30
            new_end = current_end + datetime.timedelta(days=days_to_add)
            update_vals["premium_ends"] = new_end

            settings = dict(user.settings_json or {})
            settings["premium_expired_notified"] = False
            update_vals["settings_json"] = settings

        await session.execute(
            update(Users)
            .where(Users.user_id == user_id)
            .values(**update_vals)
        )
        await cache_delete(f"user:{user_id}")
        updated_count += 1

    return updated_count


async def get_active_timed_sponsors(session: AsyncSession) -> list[Users]:
    """Users with a non-lifetime premium that hasn't expired yet, soonest expiry first."""
    now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    stmt = (
        select(Users)
        .where(Users.premium_ends > now, Users.is_lifetime_premium == False)
        .order_by(Users.premium_ends)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def check_if_user_premium(session: AsyncSession, user_id: int) -> bool:
    user = await get_user(session=session, user_id=user_id)
    if user is None:
        await create_user(session=session, user_id=user_id)  # noqa: F841
        user = await get_user(session=session, user_id=user_id)

    if not user:
        return False

    return user.is_premium


async def toggle_lifetime_premium(session: AsyncSession, user_id: int) -> bool | None:
    """
    Toggles lifetime premium for the user.

    :param user_id: User id
    :param session: AsyncSession
    :return: bool: True when toggled on premium, False when toggled off premium. None when some error occurs.
    """
    user = await get_user(session=session, user_id=user_id, for_update=True)
    if user is None:
        await create_user(session=session, user_id=user_id)
        user = await get_user(session=session, user_id=user_id, for_update=True)

    if not user:
        return None

    if user.is_premium and user.is_lifetime_premium:
        await session.execute(
            update(Users)
            .where(Users.user_id == user_id)
            .values(is_lifetime_premium=False)
        )
        await cache_delete(f"user:{user_id}")
        return False
    elif not user.is_lifetime_premium:
        await session.execute(
            update(Users)
            .where(Users.user_id == user_id)
            .values(is_lifetime_premium=True)
        )
        await cache_delete(f"user:{user_id}")
        return True
    return None
