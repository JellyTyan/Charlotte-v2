"""Statistics database operations."""
import datetime
from sqlalchemy import select, func, desc, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Users, Chats, Statistics, MediaCache
from .membership import _protected_user

# Older events are deleted by tasks/scheduled.py, but only once a day: queries must filter too.
STATS_DAYS = 90


async def create_usage_log(session: AsyncSession, user_id: int, service_name: str, event_type: str, status: str) -> Statistics | None:
    statistics = Statistics(service_name=service_name, user_id=user_id, event_type=event_type, status=status)
    session.add(statistics)
    return statistics


async def get_user_counts(session: AsyncSession) -> dict[str, int]:
    """People who downloaded something, by UTC calendar days (today included)."""
    today = datetime.datetime.now(datetime.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

    def people(first_day: int, *extra):
        since = today - datetime.timedelta(days=first_day)
        return func.count(func.distinct(Statistics.user_id)).filter(Statistics.event_time >= since, *extra)

    row = (await session.execute(select(
        people(0), people(1, Statistics.event_time < today), people(6), people(29),
    ))).one()
    return dict(zip(("today", "yesterday", "week", "month"), row, strict=True))


async def get_top_services(session: AsyncSession, limit: int = 10):
    query = (
        select(
            Statistics.service_name,
            func.count().label("usage_count")
        )
        .where(Statistics.event_time >= func.now() - datetime.timedelta(days=STATS_DAYS))
        .group_by(Statistics.service_name)
        .order_by(desc("usage_count"))
        .limit(limit)
    )
    result = await session.execute(query)
    return result.all()


async def get_request_stats(session: AsyncSession) -> dict:
    """Request counts by UTC calendar days (today included). `previous` is None without data for a fair comparison."""
    now = datetime.datetime.now(datetime.timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month, shift = today - datetime.timedelta(days=29), datetime.timedelta(days=30)
    in_month = Statistics.event_time >= month
    row = (await session.execute(select(
        func.count().filter(Statistics.event_time >= today).label("today"),
        func.count().filter(Statistics.event_time >= today - datetime.timedelta(days=6)).label("week"),
        func.count().filter(in_month).label("month"),
        # the same 30 days earlier, up to the same time of day: today is not over yet
        func.count().filter(Statistics.event_time >= month - shift, Statistics.event_time < now - shift).label("previous"),
        func.count().filter(in_month, Statistics.status == "failed_download").label("failed"),
        func.min(Statistics.event_time).label("oldest"),
        # ids are never reused, so the last one counts deleted events too (rolled back ones leave small gaps)
        func.coalesce(func.max(Statistics.event_id), 0).label("all_time"),
    ))).one()._asdict()
    oldest = row.pop("oldest")
    if oldest is None or oldest >= month - shift + datetime.timedelta(days=1):  # the admin cleaned that period
        row["previous"] = None
    return row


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
        # active (30 days) + silent + blocked = total: everyone is in exactly one group
        count(alive & or_(Users.last_used.is_(None), Users.last_used < today - datetime.timedelta(days=29))),
        count(~alive), count(~alive & _protected_user()),
        count(alive & (Users.last_used >= today)), count(alive & (Users.last_used >= today - datetime.timedelta(days=6))),
        count(alive & (Users.last_used >= today - datetime.timedelta(days=29))),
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

    languages = (await session.execute(  # active people only; NULL = uses the bot only in groups or Telegram did not say
        select(Users.language_code, func.count()).where(alive, Users.last_used >= today - datetime.timedelta(days=29))
        .group_by(Users.language_code).order_by(func.count().desc())
    )).all()
    cache_by_type = dict((await session.execute(
        select(MediaCache.media_type, func.count()).group_by(MediaCache.media_type).order_by(func.count().desc())
    )).all())

    return {
        "users": dict(zip(
            ("total", "new_today", "new_week", "new_month", "inactive", "blocked", "blocked_kept",
             "active_today", "active_week", "active_month"), u, strict=True)),
        "chats": dict(zip(
            ("total", "present", "admin", "member", "muted", "unknown", "new_month", "left"), c, strict=True)),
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
