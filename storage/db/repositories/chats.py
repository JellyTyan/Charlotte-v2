"""Chats database operations."""
import logging
import datetime
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert
from ..models import Chats
from .settings import merge_settings
from storage.cache.redis_client import cache_get, cache_set, cache_delete

logger = logging.getLogger(__package__.rsplit(".", 1)[0] + ".crud")


async def get_chat(session: AsyncSession, chat_id: int) -> Chats | None:
    stmt = select(Chats).where(Chats.chat_id == chat_id).execution_options(populate_existing=True)
    return (await session.execute(stmt)).scalar_one_or_none()


async def create_chat(session: AsyncSession, chat_id: int, owner_id: int) -> Chats | None:
    stmt = select(Chats).where(Chats.chat_id == chat_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing is not None:
        return existing
    created = (await session.execute(
        insert(Chats).values(chat_id=chat_id, owner_id=owner_id)
        .on_conflict_do_nothing(index_elements=[Chats.chat_id]).returning(Chats)
    )).scalar_one_or_none()
    if created is not None:
        return created
    return (await session.execute(stmt)).scalar_one()


BOT_STATUS_TTL = 6 * 3600  # freshness comes from my_chat_member events; the TTL only covers missed ones


def bot_member_can_post(member) -> bool:
    """Can the bot post (at least text) given its ChatMember: not gone and not muted."""
    return member.status not in ("left", "kicked") and getattr(member, "can_send_messages", True) is not False


async def ensure_chat(session: AsyncSession, chat_id: int, owner_id: int) -> bool:
    """Make sure the group has a row (settings and /cban are UPDATEs and silently no-op without one).
    A Redis marker keeps this off the DB for every group message. True if the bot's status there is unknown."""
    marker = f"chat_known:{chat_id}"
    if await cache_get(marker):
        return False
    await session.execute(
        insert(Chats).values(chat_id=chat_id, owner_id=owner_id, settings_json={},
                             created_at=func.now()).on_conflict_do_nothing(index_elements=[Chats.chat_id])
    )
    unknown = (await session.execute(select(Chats.bot_status).where(Chats.chat_id == chat_id))).scalar() is None
    await session.commit()  # before the marker: a rolled-back insert must not be remembered as done
    await cache_set(marker, {"ok": True}, ttl=86400)
    return unknown


async def remember_bot_status(session: AsyncSession, chat_id: int, member, owner_id: int = 0) -> bool:
    """Store the bot's ChatMember in `chats` (creating the row if needed) and in the bot_can_post cache.
    Returns can_post."""
    can_post = bot_member_can_post(member)
    gone = member.status in ("left", "kicked")
    now = datetime.datetime.now(datetime.timezone.utc)
    stmt = insert(Chats).values(
        chat_id=chat_id, owner_id=owner_id, settings_json={}, created_at=now,
        bot_status=member.status, can_post=can_post, left_at=now if gone else None,
    )
    await session.execute(stmt.on_conflict_do_update(
        index_elements=[Chats.chat_id],
        set_={
            "bot_status": member.status,
            "can_post": can_post,
            "left_at": func.coalesce(Chats.left_at, now) if gone else None,
        },
    ))
    await cache_set(f"bot_can_post:{chat_id}", {"ok": can_post}, ttl=BOT_STATUS_TTL)
    return can_post


async def mark_chat_gone(session: AsyncSession, chat_id: int, reason: str) -> None:
    """Chat deleted / bot removed and we only know it from an API error (no ChatMember to store)."""
    await session.execute(
        update(Chats).where(Chats.chat_id == chat_id)
        .values(left_at=func.coalesce(Chats.left_at, func.now()), bot_status="left", can_post=False)
    )
    await cache_set(f"bot_can_post:{chat_id}", {"ok": False}, ttl=BOT_STATUS_TTL)
    logger.info(f"Chat {chat_id} marked gone: {reason}")


async def migrate_chat(session: AsyncSession, old_id: int, new_id: int) -> None:
    """Group upgraded to a supergroup: move settings and bans to the new id.
    The new chat often has a row already: my_chat_member for it comes before this message."""
    old = (await session.execute(select(Chats).where(Chats.chat_id == old_id).with_for_update())).scalar_one_or_none()
    if old is not None:
        await session.execute(insert(Chats).values(
            chat_id=new_id, owner_id=old.owner_id, settings_json={}, bot_status=old.bot_status, can_post=old.can_post,
        ).on_conflict_do_nothing(index_elements=[Chats.chat_id]))
        new = (await session.execute(select(Chats).where(Chats.chat_id == new_id).with_for_update())).scalar_one()
        # whatever was already changed in the new chat wins
        new.settings_json = merge_settings(old.settings_json or {}, new.settings_json or {})
        new.owner_id, new.created_at = old.owner_id, old.created_at
        await session.delete(old)
        await session.flush()
    for key in ("chat_settings", "chat", "bot_can_post", "chat_known"):
        await cache_delete(f"{key}:{old_id}")
        await cache_delete(f"{key}:{new_id}")
