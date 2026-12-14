"""Settings database operations."""
import json
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert
from ..models import Users, Chats, BotSetting
from storage.cache.redis_client import cache_delete
from models.settings import UserSettingsJson, ChatSettingsJson


async def get_user_settings(session: AsyncSession, user_id: int, *, for_update: bool = False) -> UserSettingsJson:
    stmt = select(Users.settings_json).where(Users.user_id == user_id)
    if for_update:
        stmt = stmt.with_for_update()
    value = (await session.execute(stmt)).scalar_one_or_none()
    return UserSettingsJson.model_validate(value or {})


def merge_settings(existing: dict, changes: dict) -> dict:
    """Merge validated settings into the stored document without dropping unknown fields."""
    merged = dict(existing)
    for key, value in changes.items():
        previous = merged.get(key)
        merged[key] = merge_settings(previous, value) if isinstance(previous, dict) and isinstance(value, dict) else value
    return merged


async def update_user_settings(session: AsyncSession, user_id: int, settings: UserSettingsJson):
    existing = (await session.execute(select(Users.settings_json).where(Users.user_id == user_id).with_for_update())).scalar_one()
    await session.execute(
        update(Users).where(Users.user_id == user_id)
        .values(settings_json=merge_settings(existing or {}, settings.model_dump(mode="json")))
    )
    await cache_delete(f"user_settings:{user_id}")


async def get_chat_settings(session: AsyncSession, chat_id: int, *, for_update: bool = False) -> ChatSettingsJson:
    stmt = select(Chats.settings_json).where(Chats.chat_id == chat_id)
    if for_update:
        stmt = stmt.with_for_update()
    value = (await session.execute(stmt)).scalar_one_or_none()
    return ChatSettingsJson.model_validate(value or {})


async def update_chat_settings(session: AsyncSession, chat_id: int, settings: ChatSettingsJson):
    existing = (await session.execute(select(Chats.settings_json).where(Chats.chat_id == chat_id).with_for_update())).scalar_one()
    await session.execute(
        update(Chats).where(Chats.chat_id == chat_id)
        .values(settings_json=merge_settings(existing or {}, settings.model_dump(mode="json")))
    )
    await cache_delete(f"chat_settings:{chat_id}")


async def get_global_settings(session: AsyncSession) -> dict:
    stmt = select(BotSetting)
    result = await session.execute(stmt)
    settings = result.scalars().all()

    data = {}
    for s in settings:
        try:
            # Попробуем парсить JSON-строки обратно в Python-объекты
            data[s.key] = json.loads(s.value)
        except (json.JSONDecodeError, TypeError):
            data[s.key] = s.value

    return data


async def update_global_settings(session: AsyncSession, key: str, value) -> None:
    """value может быть str, list, dict — автоматически сериализуем"""
    if not isinstance(value, str):
        value = json.dumps(value)

    await session.execute(
        insert(BotSetting).values(key=key, value=value)
        .on_conflict_do_update(index_elements=[BotSetting.key], set_={"value": value})
    )

    await cache_delete("global_settings")


async def toggle_global_blocked_service(session: AsyncSession, service: str) -> None:
    key = "blocked_services"
    await session.execute(insert(BotSetting).values(key=key, value="[]")
                          .on_conflict_do_nothing(index_elements=[BotSetting.key]))
    value = (await session.execute(select(BotSetting.value).where(BotSetting.key == key).with_for_update())).scalar_one()
    blocked = json.loads(value)
    if service in blocked:
        blocked.remove(service)
    else:
        blocked.append(service)
    await update_global_settings(session, key, blocked)
