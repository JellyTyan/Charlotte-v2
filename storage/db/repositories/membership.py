"""Membership database operations."""
import datetime
from sqlalchemy import select, func, or_, delete
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Users, Chats, PlaylistWatch
from storage.cache.redis_client import cache_delete


BLOCKED_PURGE_DAYS = 30


def _protected_user():
    """Users kept even after blocking: the ban must survive their return, donors and premium are paid for.
    COALESCE: with a NULL premium_ends the OR is NULL, and NOT NULL would silently protect everyone."""
    return func.coalesce(or_(
        Users.is_banned.is_(True),
        Users.is_lifetime_premium.is_(True),
        Users.stars_donated > 0,
        Users.premium_ends > func.now(),
    ), False)


async def purge_departed(session: AsyncSession) -> tuple[int, int]:
    """Delete users blocked and chats left more than BLOCKED_PURGE_DAYS ago (protected users stay)."""
    cutoff = func.now() - datetime.timedelta(days=BLOCKED_PURGE_DAYS)
    gone_users = (await session.execute(
        delete(Users).where(Users.blocked_at < cutoff, ~_protected_user(), Users.is_banned.is_not(True)).returning(Users.user_id)
    )).scalars().all()
    if gone_users:
        await session.execute(delete(PlaylistWatch).where(PlaylistWatch.user_id.in_(gone_users)))
    gone_chats = (await session.execute(
        delete(Chats).where(Chats.left_at < cutoff).returning(Chats.chat_id)
    )).scalars().all()
    await session.commit()
    for uid in gone_users:
        await cache_delete(f"user:{uid}")
        await cache_delete(f"user_settings:{uid}")
    for cid in gone_chats:
        await cache_delete(f"chat_settings:{cid}")
        await cache_delete(f"chat_known:{cid}")
    return len(gone_users), len(gone_chats)


async def get_list_user_ids(session: AsyncSession) -> list[int]:
    stmt = select(Users.user_id).where(Users.is_banned == False, Users.blocked_at.is_(None))
    result = await session.execute(stmt)
    return [row[0] for row in result.fetchall()]


async def get_news_subscribers_ids(session: AsyncSession) -> list[int]:
    stmt_users = (
        select(Users.user_id)
        .where(
            Users.is_banned == False,
            Users.blocked_at.is_(None),
            or_(
                Users.settings_json["profile"]["news_spam"].as_boolean() == True,
                Users.settings_json["profile"]["news_spam"].as_string() == "true",
            ),
        )
    )
    result_users = await session.execute(stmt_users)
    user_ids = [row[0] for row in result_users.fetchall()]

    stmt_chats = (
        select(Chats.chat_id)
        .where(
            Chats.left_at.is_(None),
            Chats.can_post.isnot(False),
            or_(
                Chats.settings_json["profile"]["news_spam"].as_boolean() == True,
                Chats.settings_json["profile"]["news_spam"].as_string() == "true",
            ),
        )
    )
    result_chats = await session.execute(stmt_chats)
    chat_ids = [row[0] for row in result_chats.fetchall()]

    return user_ids + chat_ids


async def get_all_chat_ids(session: AsyncSession) -> list[int]:
    stmt = select(Chats.chat_id).where(Chats.left_at.is_(None), Chats.can_post.isnot(False))
    result = await session.execute(stmt)
    return [row[0] for row in result.fetchall()]
