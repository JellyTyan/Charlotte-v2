"""Users database operations."""
import datetime
from sqlalchemy import select, update, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert
from ..models import Users
from storage.cache.redis_client import cache_delete


async def get_user(session: AsyncSession, user_id: int, *, for_update: bool = False) -> Users | None:
    # Authorization and sponsorship must observe committed database state, not an
    # independently expiring Redis copy. Also refresh an existing ORM identity.
    stmt = select(Users).where(Users.user_id == user_id).execution_options(populate_existing=True)
    if for_update:
        stmt = stmt.with_for_update()
    return (await session.execute(stmt)).scalar_one_or_none()


async def create_user(session: AsyncSession, user_id: int) -> tuple[Users, bool]:
    stmt = select(Users).where(Users.user_id == user_id)
    existing_user = (await session.execute(stmt)).scalar_one_or_none()
    if existing_user is not None:
        return existing_user, False

    # Concurrent creators wait for the unique-key conflict to resolve. No cache
    # publication here: the caller still owns the transaction and may roll back.
    created = (await session.execute(
        insert(Users).values(user_id=user_id)
        .on_conflict_do_nothing(index_elements=[Users.user_id]).returning(Users)
    )).scalar_one_or_none()
    if created is not None:
        return created, True
    return (await session.execute(stmt)).scalar_one(), False


async def mark_user_blocked(session: AsyncSession, user_id: int, blocked: bool) -> None:
    """blocked: keep the first blocked_at (the 30-day clock); unblocked: clear it."""
    value = func.coalesce(Users.blocked_at, func.now()) if blocked else None
    await session.execute(update(Users).where(Users.user_id == user_id).values(blocked_at=value))
    await cache_delete(f"user:{user_id}")


async def touch_user(session: AsyncSession, user_id: int, language_code: str | None = None) -> None:
    """Any interaction: seen today, and evidently not blocking the bot anymore; also the client language.
    No-op write if already so."""
    today = datetime.date.today()
    changed = [Users.last_used.is_distinct_from(today), Users.blocked_at.isnot(None)]
    values = {"last_used": today, "blocked_at": None}
    if language_code:
        changed.append(Users.language_code.is_distinct_from(language_code))
        values["language_code"] = language_code
    res = await session.execute(update(Users).where(Users.user_id == user_id, or_(*changed)).values(**values))
    if res.rowcount:
        await cache_delete(f"user:{user_id}")
