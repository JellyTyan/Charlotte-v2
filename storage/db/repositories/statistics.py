"""Statistics database operations."""
import datetime
from sqlalchemy import select, func, desc, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Users, Chats, Statistics, MediaCache
from .membership import _protected_user


async def create_usage_log(session: AsyncSession, user_id: int, service_name: str, event_type: str, status: str) -> Statistics | None:
    statistics = Statistics(service_name=service_name, user_id=user_id, event_type=event_type, status=status)
    session.add(statistics)
    return statistics


async def get_user_counts(session: AsyncSession):
    now = datetime.datetime.now(datetime.timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = today - datetime.timedelta(days=1)
    week_ago = now - datetime.timedelta(days=7)
    month_ago = now - datetime.timedelta(days=30)

    results = {}

    # Сегодня
    res = await session.execute(
        select(func.count(func.distinct(Statistics.user_id)))
        .where(Statistics.event_time >= today)
    )
    results["today"] = res.scalar()

    # Вчера
    res = await session.execute(
        select(func.count(func.distinct(Statistics.user_id)))
        .where(Statistics.event_time.between(yesterday, today - datetime.timedelta(microseconds=1)))
    )
    results["yesterday"] = res.scalar()

    # За неделю
    res = await session.execute(
        select(func.count(func.distinct(Statistics.user_id)))
        .where(Statistics.event_time >= week_ago)
    )
    results["week"] = res.scalar()

    # За месяц
    res = await session.execute(
        select(func.count(func.distinct(Statistics.user_id)))
        .where(Statistics.event_time >= month_ago)
    )
    results["month"] = res.scalar()

    return results


async def get_top_services(session: AsyncSession, limit: int = 10):
    query = (
        select(
            Statistics.service_name,
            func.count().label("usage_count")
        )
        .group_by(Statistics.service_name)
        .order_by(desc("usage_count"))
        .limit(limit)
    )
    result = await session.execute(query)
    return result.all()


async def get_status_stats(session: AsyncSession):
    query = select(
        func.count().filter(Statistics.status == "success").label("complete_count"),
        func.count().filter(Statistics.status == "failed_download").label("error_count")
    )
    result = await session.execute(query)
    complete_count, error_count = result.one()
    return {
        "complete": complete_count,
        "error": error_count
    }


async def get_premium_events_by_user(session: AsyncSession, user_id: int):
    query = (
        select(Statistics)
        .where(
            Statistics.user_id == user_id,
            Statistics.event_type.in_(["buy_premium", "refund_premium"])
        )
        .order_by(Statistics.event_time.desc())
    )
    result = await session.execute(query)
    return result.scalars().all()


async def get_premium_and_donation_stats(session: AsyncSession) -> dict:
    now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) # fallback
    stmt = select(
        func.count().filter(or_(Users.premium_ends > now, Users.is_lifetime_premium == True)).label("premium_count"),
        func.count().filter(Users.is_lifetime_premium == True).label("lifetime_count"),
        func.count().filter(Users.stars_donated > 0).label("donors_count"),
        func.sum(Users.stars_donated).label("total_stars")
    )

    result = await session.execute(stmt)
    row = result.one()

    premium_count = row.premium_count or 0
    lifetime_count = row.lifetime_count or 0
    return {
        "total_premium_users": premium_count,
        "lifetime_premium_users": lifetime_count,
        "timed_premium_users": premium_count - lifetime_count,
        "donors_count": row.donors_count or 0,
        "total_stars_donated": row.total_stars or 0
    }


async def get_db_overview_stats(session: AsyncSession) -> dict:
    """Everything for the admin «Global Statistics» page, a handful of COUNT(*) FILTER queries."""
    today = datetime.date.today()
    day_start = datetime.datetime.combine(today, datetime.time.min, tzinfo=datetime.timezone.utc)
    week_start = day_start - datetime.timedelta(days=6)
    month_start = day_start - datetime.timedelta(days=29)

    def count(cond=None):
        return func.count() if cond is None else func.count().filter(cond)

    alive = Users.blocked_at.is_(None)
    u = (await session.execute(select(
        count(),
        count(Users.created_at >= day_start), count(Users.created_at >= week_start), count(Users.created_at >= month_start),
        count(alive & or_(Users.last_used.is_(None), Users.last_used < today - datetime.timedelta(days=29))),
        count(~alive), count(~alive & _protected_user()),
        count(Users.last_used >= today), count(Users.last_used >= today - datetime.timedelta(days=6)),
        count(Users.last_used >= today - datetime.timedelta(days=29)),
    ))).one()

    present = Chats.left_at.is_(None)
    c = (await session.execute(select(
        count(), count(present),
        count(present & (Chats.bot_status == "administrator")),
        count(present & (Chats.bot_status.in_(("member", "restricted"))) & Chats.can_post.isnot(False)),
        count(present & Chats.can_post.is_(False)),
        count(present & Chats.bot_status.is_(None)),
        count(Chats.created_at >= month_start), count(~present),
    ))).one()

    requests_today = (await session.execute(
        select(func.count()).where(Statistics.event_time >= day_start)
    )).scalar() or 0
    languages = (await session.execute(  # people seen in the last 30 days; NULL = not seen since tracking began
        select(Users.language_code, func.count()).where(Users.last_used >= today - datetime.timedelta(days=29))
        .group_by(Users.language_code).order_by(func.count().desc())
    )).all()
    cache_by_type = dict((await session.execute(
        select(MediaCache.media_type, func.count()).group_by(MediaCache.media_type).order_by(func.count().desc())
    )).all())

    return {
        "users": dict(zip(
            ("total", "new_today", "new_week", "new_month", "inactive", "blocked", "blocked_kept",
             "seen_today", "seen_week", "seen_month"), u, strict=True)),
        "chats": dict(zip(
            ("total", "present", "admin", "member", "muted", "unknown", "new_month", "left"), c, strict=True)),
        "requests_today": requests_today,
        "languages": languages,
        "cache_by_type": cache_by_type,
        "total_cached": sum(cache_by_type.values()),
    }


async def get_cache_counts_by_service(session: AsyncSession) -> dict[str, int]:
    """Returns a mapping of service_name to count of cached files."""
    stmt = select(MediaCache.platform, func.count()).group_by(MediaCache.platform)
    result = await session.execute(stmt)
    return {row[0]: row[1] for row in result.all()}


async def log_event(
    session: AsyncSession,
    service_name: str,
    user_id: int,
    event_type: str,
    status: str = "success"
) -> Statistics:
    """Log a statistics event"""
    event = Statistics(
        service_name=service_name,
        user_id=user_id,
        event_type=event_type,
        event_time=datetime.datetime.now(datetime.timezone.utc),
        status=status
    )
    session.add(event)
    return event


async def get_user_stats(session: AsyncSession, user_id: int, days: int = 30):
    """Get user statistics for last N days"""
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    result = await session.execute(
        select(Statistics)
        .where(Statistics.user_id == user_id)
        .where(Statistics.event_time >= since)
        .order_by(Statistics.event_time.desc())
    )
    return result.scalars().all()


async def get_service_stats(session: AsyncSession, service_name: str, days: int = 30):
    """Get service statistics for last N days"""
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    result = await session.execute(
        select(Statistics)
        .where(Statistics.service_name == service_name)
        .where(Statistics.event_time >= since)
        .order_by(Statistics.event_time.desc())
    )
    return result.scalars().all()
