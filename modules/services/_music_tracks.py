"""Shared music track pipeline; preserve each service's download transport and quality policy."""
from pathlib import Path
from collections.abc import Awaitable, Callable
import logging

import httpx
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.service_list import Services
from senders.media_sender import MediaSender
from storage.db.repositories.media import get_media_cache
from tasks.task_manager import DownloadQueueFull, task_manager
from utils import handle_lossless_response


async def cache_check(session: AsyncSession, cache_key: str) -> MediaContent | None:
    cached = await get_media_cache(session, cache_key)
    if cached:
        return MediaContent(
            type=MediaType.AUDIO,
            telegram_file_id=cached.telegram_file_id,
            telegram_document_file_id=cached.telegram_document_file_id,
            cover_file_id=cached.data.cover,
            full_cover_file_id=cached.data.full_cover,
            title=cached.data.title,
            performer=cached.data.author,
            duration=cached.data.duration,
        )
    return None


async def fetch_core_download(http_client: httpx.AsyncClient, payload: dict, url: str, service: Services) -> dict:
    """Legacy synchronous Core endpoint (still used by Deezer)."""
    res = await http_client.post(
        "http://lossless-core:7856/download", json=payload, timeout=600
    )
    return handle_lossless_response(res, url, service)


async def process_music_track(
    track_meta: dict,
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
    original_url: str,
    user_id: int,
    *,
    service: Services,
    logger: logging.Logger,
    action_sender,
    lossless_mode: bool | None = None,
    commit_before_download: bool = True,
    legacy_fetch: Callable[[httpx.AsyncClient, dict, str], Awaitable[dict]] | None = None,
) -> bool:
    """None means standard-only; False/True means selectable quality.

    Keep the historical second default-cache lookup for selectable-quality
    services, and keep SoundCloud's single pre-I/O commit.
    """
    isrc = track_meta["isrc"]
    cache_key_lossless = f"{isrc}:lossless"
    cache_key_default = f"{isrc}:default"
    service_name = service.value.lower()
    send_manager = MediaSender()
    target_cache_key = cache_key_lossless if lossless_mode else cache_key_default
    cached = await cache_check(db_session, target_cache_key)
    if cached:
        logger.info(f"Serving cached quality for {isrc}")
        await send_manager.send(
            message, content=[cached], skip_reaction=True,
            service=service_name, db_session=db_session,
        )
        return True

    if commit_before_download:
        await db_session.commit()

    search_query = f"{track_meta['artist']} - {track_meta['title']}"

    async def download(lossless: bool) -> dict:
        payload = {"isrc": isrc, "search_query": search_query, "lossless": lossless}
        if legacy_fetch is None:
            payload.update(user_id=user_id, url=original_url)
        async with action_sender.record_voice(bot=message.bot, chat_id=message.chat.id):
            await db_session.commit()  # Release the DB connection before core I/O.
            if legacy_fetch is not None:
                return await task_manager.run_download(
                    user_id=user_id, url=original_url,
                    coro=legacy_fetch(http_client, payload, original_url),
                )
            return await task_manager.run_media_download(
                user_id=user_id, url=original_url, service=service,
                payload=payload, http_client=http_client,
                base_url=settings.LOSSLESS_CORE_URL,
            )

    track_data = None
    current_lossless = bool(lossless_mode)
    if current_lossless:
        try:
            track_data = await download(True)
        except BotError as e:
            if e.code == ErrorCode.DOWNLOAD_CANCELLED or isinstance(e, DownloadQueueFull):
                raise
            logger.info(f"Lossless unavailable for {isrc}, falling back to standard quality")
            current_lossless = False

    if not current_lossless:
        if lossless_mode is not None:
            cached_default = await cache_check(db_session, cache_key_default)
            if cached_default:
                await send_manager.send(
                    message, content=[cached_default], skip_reaction=True,
                    service=service_name, db_session=db_session,
                )
                return True
        track_data = await download(False)

    media_content = MediaContent(
        type=MediaType.AUDIO,
        path=Path(track_data["audio_path"]),
        duration=int(track_meta["duration"]),
        title=track_meta["title"],
        performer=track_meta["artist"],
        cover=track_data["small_cover_path"],
        full_cover=track_data["large_cover_path"],
    )
    final_cache_key = cache_key_default
    if lossless_mode is not None and track_data.get("download_type", "standard") == "lossless":
        final_cache_key = cache_key_lossless
    await send_manager.send(
        message, content=[media_content], skip_reaction=True,
        service=service_name, cache_key=final_cache_key, db_session=db_session,
    )
    return True
