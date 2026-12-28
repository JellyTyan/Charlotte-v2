"""Copies delivered files to the cache channel in the background.

People get their file first, so the cache row starts with the file_id of their own message. Telegram does not promise
to keep a file once every message with it is deleted, so the channel gets a copy and the row gets the file_id of that copy.
"""
import asyncio
import json
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from core.config import Config
from models.media import MediaContent
from senders.retry import with_retry
from storage.cache import redis_client as redis_module

logger = logging.getLogger(__name__)

KEY = "dump:queue"
PAUSE = 4  # s between copies: Telegram allows 20 messages a minute in one group
MAX_TRIES = 5
METHODS = {"photo": "send_photo", "video": "send_video", "audio": "send_audio", "gif": "send_animation", "document": "send_document"}


def file_lost(error: Exception) -> bool:
    """Telegram does not accept this file_id any more."""
    text = str(error).lower()
    return any(reason in text for reason in ("wrong file identifier", "wrong remote file", "file_reference_", "file_id_invalid"))


def new_files(content: list[MediaContent]) -> list[tuple[str, str]]:
    """(kind, file_id) of everything Telegram has just received."""
    files = []
    for item in content:
        files += [(item.type.value, item.telegram_file_id), ("document", item.telegram_document_file_id),
                  ("document", item.full_cover_file_id)]
    return [(kind, file_id) for kind, file_id in files if file_id]


async def push(cache_key: str, files: list[tuple[str, str]]) -> None:
    """Never raises: the file is delivered and cached already."""
    client = redis_module.redis_client
    if not client or not files or not Config.instance().DUMP_CHANNEL_ID:
        return
    try:
        await client.rpush(KEY, *(json.dumps([cache_key, kind, file_id]) for kind, file_id in files))
    except Exception as e:
        logger.warning(f"{cache_key} will not be copied to the cache channel: {e}")


@with_retry()
async def _send(bot: Bot, kind: str, file_id: str):
    field = "animation" if kind == "gif" else kind
    message = await getattr(bot, METHODS[kind])(
        chat_id=Config.instance().DUMP_CHANNEL_ID, disable_notification=True, **{field: file_id},
    )
    media = getattr(message, field)
    return media[-1] if kind == "photo" and media else media


async def copy(bot: Bot, cache_key: str, kind: str, file_id: str) -> None:
    from storage.db import database_manager
    from storage.db.repositories.media import delete_media_cache, replace_file_id
    try:
        media = await _send(bot, kind, file_id)
    except (TelegramBadRequest, TelegramForbiddenError) as e:
        if not file_lost(e):
            logger.error(f"Failed to copy {cache_key} to the cache channel: {e}")
            return
        logger.warning(f"{cache_key} is gone from Telegram, forgetting it: {e}")
        async with database_manager.async_session() as session:
            await delete_media_cache(session, cache_key)
        return
    if media and media.file_id != file_id:
        async with database_manager.async_session() as session:
            await replace_file_id(session, cache_key, file_id, media.file_id)


async def dump_queue_loop(bot: Bot) -> None:
    tries = 0
    while True:
        await asyncio.sleep(PAUSE)
        client = redis_module.redis_client
        if not client:
            continue
        try:
            # removed only when done: a restart must not lose it
            job = await client.lindex(KEY, 0)
            if not job:
                continue
            await copy(bot, *json.loads(job))
            await client.lpop(KEY)
            tries = 0
        except Exception as e:
            tries += 1
            logger.warning(f"Cache channel copy failed ({tries}/{MAX_TRIES}): {e}")
            if tries >= MAX_TRIES:
                logger.error(f"Skipping a cache channel copy: {e}")
                tries = 0
                try:
                    await client.lpop(KEY)
                except Exception:
                    logger.debug("best-effort call failed", exc_info=True)
            await asyncio.sleep(60)
