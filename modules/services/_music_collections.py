"""Shared metadata request and sequential album/playlist orchestration."""
from collections.abc import Awaitable, Callable
import logging

import httpx
from aiogram.enums import ParseMode
from aiogram.types import Message
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from models.errors import BotError, ErrorCode
from models.service_list import Services
from models.settings import ChatSettingsJson, UserSettingsJson
from tasks.task_manager import DownloadQueueFull, task_manager
from utils import handle_lossless_response
from utils.statistics_helper import log_download_event


async def fetch_metadata(
    message: Message, db_session: AsyncSession, http_client: httpx.AsyncClient,
    url: str, service: Services, action_sender,
) -> dict:
    async with action_sender.choose_sticker(bot=message.bot, chat_id=message.chat.id):
        await db_session.commit()  # Release the DB connection before core I/O.
        response = await http_client.post(
            f"{settings.LOSSLESS_CORE_URL.rstrip('/')}/metadata", json={"url": url}
        )
        return handle_lossless_response(response, url, service)


async def dispatch_music(
    metadata: dict,
    message: Message,
    db_session: AsyncSession,
    i18n: TranslatorRunner,
    url: str,
    user_id: int,
    chat_settings: ChatSettingsJson | UserSettingsJson | None,
    download_track: Callable[[dict, str], Awaitable[bool]],
    *,
    service: Services,
    logger: logging.Logger,
    stop_on_queue_full: bool = True,
    skip_unexpected_errors: bool = True,
) -> None:
    if metadata["type"] == "song":
        await download_track(metadata, url)
        return
    if metadata["type"] not in ("album", "playlist"):
        raise BotError(code=ErrorCode.NOT_FOUND, message="Unknown media type", service=service)
    if message.chat.id < 0 and chat_settings and not chat_settings.profile.allow_playlists:
        raise BotError(
            code=ErrorCode.NOT_ALLOWED,
            message="Playlists are not allowed in this chat",
            service=service,
        )

    text = f"{metadata['title']} by {metadata['author']}\n"
    if metadata.get("description"):
        text += f"<i>{metadata['description']}</i>\n"
    text += i18n.get("total-tracks", count=metadata["track_count"]) + "\n"
    if metadata.get("release_date"):
        text += i18n.get("release-date", date=metadata["release_date"]) + "\n"
    try:
        # Telegram fetches the cover by URL; missing/bad cover falls back to text.
        await message.answer_photo(photo=metadata["cover"], caption=text, parse_mode=ParseMode.HTML)
    except Exception:
        await message.answer(text, parse_mode=ParseMode.HTML)
    await message.reply(i18n.get("downloading-tracks"))

    success_count, failed_count = 0, 0
    async with task_manager.download_scope(user_id):
        for track_meta in metadata["tracks"]:
            if task_manager.is_cancelled(user_id):
                await message.answer(i18n.get("playlist-stopped"))
                return
            if not track_meta.get("artist") or not track_meta.get("title"):
                failed_count += 1
                continue
            try:
                await download_track(track_meta, track_meta.get("url", url))
                success_count += 1
            except BotError as e:
                if e.code == ErrorCode.DOWNLOAD_CANCELLED or (
                    stop_on_queue_full and isinstance(e, DownloadQueueFull)
                ):
                    await message.answer(i18n.get("playlist-stopped"))
                    return
                warning = f"Skipping track '{track_meta.get('title')}'"
                if service != Services.SOUNDCLOUD:
                    warning += f": {e}"
                logger.warning(warning)
                await log_download_event(db_session, user_id, service, "failed_download", error_code=e.code)
                await message.answer(i18n.get("skipped-track", title=track_meta.get("title")))
                failed_count += 1
            except Exception as e:
                # SoundCloud historically propagates unexpected exceptions.
                if not skip_unexpected_errors:
                    raise
                logger.exception(f"Unexpected error processing track '{track_meta.get('title')}': {e}")
                await message.answer(i18n.get("skipped-track", title=track_meta.get("title")))
                failed_count += 1

    if failed_count == 0:
        await message.answer(i18n.get("all-tracks-success"))
    else:
        await message.answer(i18n.get("download-stats", success=success_count, failed=failed_count))
