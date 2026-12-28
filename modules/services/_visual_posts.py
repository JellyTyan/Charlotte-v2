"""Shared queued download and delivery flow for visual posts.

Service handlers own URL preparation and metadata mapping. Pinterest retains
streamed delivery inside the recording action; other posts map before sending.
"""
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import dataclass

import httpx
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from models.errors import BotError, ErrorCode
from models.media import MediaContent
from models.service_list import Services
from modules.services._shared import cache_check, ensure_nsfw_allowed
from senders.media_sender import MediaSender
from storage.db.repositories.settings import get_chat_settings
from tasks.task_manager import task_manager


@dataclass(frozen=True)
class PostTarget:
    url: str
    cache_key: str | None
    fallback_cache_key: str | None = None


@dataclass(frozen=True)
class PostDelivery:
    content: list[MediaContent]
    cache_key: str | None
    secondary: bool = False


async def react_to_post(message: Message, *, notify_busy: bool = False) -> None:
    if notify_busy and task_manager.is_user_busy(message.from_user.id):
        from utils.ephemeral import notify_already_downloading_if_ephemeral
        await notify_already_downloading_if_ephemeral(message, message.from_user.id)
    from utils.effects import react_safe
    await react_safe(message, "👀")


async def run_visual_post(
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
    *,
    sponsor: bool,
    service: Services,
    action_sender,
    prepare_target: Callable[[], Awaitable[PostTarget]],
    build_deliveries: Callable[[dict, PostTarget], Iterable[PostDelivery]],
    protected: bool = False,
    deliver_inside_action: bool = False,
) -> None:
    user_id = message.from_user.id
    chat_id = message.chat.id
    service_name = service.value.lower()
    allow_nsfw = protected

    async with action_sender.choose_sticker(bot=message.bot, chat_id=chat_id):
        sender = MediaSender()
        target = await prepare_target()
        if protected and chat_id < 0:
            settings = await get_chat_settings(db_session, chat_id)
            allow_nsfw = settings.profile.allow_nsfw

        cached_key = target.cache_key
        cached = await cache_check(db_session, cached_key) if cached_key else None
        if not cached and target.fallback_cache_key is not None:
            cached_key = target.fallback_cache_key
            cached = await cache_check(db_session, cached_key)
        if cached:
            if protected:
                ensure_nsfw_allowed(
                    any(item.is_nsfw for item in cached), sponsor, allow_nsfw,
                    target.url, service,
                )
            if await sender.send_cached(message, cached, service_name, db_session, cached_key):
                return

    async def deliver(batches: Iterable[PostDelivery]) -> None:
        for batch in batches:
            if not batch.content:
                continue
            await sender.send(
                message, batch.content, service=service_name, db_session=db_session,
                cache_key=batch.cache_key, skip_reaction=batch.secondary,
                skip_notification=batch.secondary,
            )

    async with action_sender.record_video_note(bot=message.bot, chat_id=chat_id):
        payload = {
            "user_id": user_id, "url": target.url,
            "sponsor": sponsor, "nsfw": allow_nsfw,
        }
        await db_session.commit()  # Release the DB connection before core I/O.
        try:
            metadata = await task_manager.run_media_download(
                user_id=user_id, url=target.url, service=service,
                payload=payload, http_client=http_client,
            )
        except BotError as e:
            if protected and e.code == ErrorCode.AGE_RESTRICTED:  # the engine does not say whose refusal it is
                ensure_nsfw_allowed(True, sponsor, allow_nsfw, target.url, service)
            raise
        if protected:
            is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
            ensure_nsfw_allowed(is_nsfw, sponsor, allow_nsfw, target.url, service)
        batches = build_deliveries(metadata, target)
        if deliver_inside_action:
            await deliver(batches)
            return
        batches = list(batches)

    await deliver(batches)
