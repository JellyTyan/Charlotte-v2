"""Shared metadata request and sequential album/playlist orchestration."""
from collections.abc import Awaitable, Callable
import html
import logging
import re

import httpx
from aiogram.enums import ParseMode
from aiogram.types import Message
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.error_handler import report_error
from models.errors import BotError, ErrorCode
from models.service_list import Services
from models.settings import ChatSettingsJson, UserSettingsJson
from tasks.task_manager import DownloadQueueFull, task_manager
from utils import handle_lossless_response
from utils.error_messages import get_i18n_error_message
from utils.playlist_follow import follow_button, instead_of_download
from utils.text_utils import escape_html


METADATA_TIMEOUT = httpx.Timeout(330.0, connect=10.0)  # the engine reads a long playlist for up to 5 minutes
MAX_INTERNAL_ERRORS = 3  # in a row: the service or the engine is down, not one track


async def fetch_metadata(
    message: Message, db_session: AsyncSession, http_client: httpx.AsyncClient,
    url: str, service: Services, action_sender,
) -> dict:
    async with action_sender.choose_sticker(bot=message.bot, chat_id=message.chat.id):
        await db_session.commit()  # Release the DB connection before core I/O.
        return await read_metadata(http_client, url, service)


async def read_metadata(http_client: httpx.AsyncClient, url: str, service: Services) -> dict:
    try:
        response = await http_client.post(
            f"{settings.LOSSLESS_CORE_URL.rstrip('/')}/metadata", json={"url": url},
            timeout=METADATA_TIMEOUT,
        )
    except httpx.HTTPError as e:
        raise BotError(
            code=ErrorCode.INTERNAL_ERROR, url=url, service=service, is_logged=True, critical=True,
            message=f"Music metadata request failed: {type(e).__name__}: {e}",
        ) from e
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
    if only_follow := instead_of_download.get():
        await only_follow(metadata, url, service)
        return
    if metadata["type"] == "song":
        await download_track(metadata, url)
        return
    if metadata["type"] not in ("album", "playlist"):
        raise BotError(code=ErrorCode.NOT_FOUND, message="Unknown media type", service=service)
    if getattr(message, "inline_message_id", None):
        from senders.inline_message import NeedsPrivateChat
        raise NeedsPrivateChat
    if message.chat.id < 0 and chat_settings and not chat_settings.profile.allow_playlists:
        raise BotError(
            code=ErrorCode.NOT_ALLOWED,
            message="Playlists are not allowed in this chat",
            service=service,
        )

    if message.chat.id < 0 and str(metadata.get("id", "")).startswith("artist-"):  # a short link; plain ones stop in ServiceBlockMiddleware
        return

    text = escape_html(" by ".join(filter(None, (metadata["title"], metadata["author"])))) + "\n"  # an artist's songs have no author
    if metadata.get("description"):
        # Spotify sends HTML here, the others plain text.
        description = html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", metadata["description"]))
        text += f"<i>{escape_html(description)}</i>\n"
    text += i18n.get("total-tracks", count=metadata["track_count"]) + "\n"
    if metadata.get("release_date"):
        text += i18n.get("release-date", date=metadata["release_date"]) + "\n"
    try:
        # Telegram fetches the cover by URL; missing/bad cover falls back to text.
        await message.answer_photo(photo=metadata["cover"], caption=text, parse_mode=ParseMode.HTML)
    except Exception:
        await message.answer(text, parse_mode=ParseMode.HTML)
    await message.reply(i18n.get("downloading-tracks"))

    async def tell_skipped(track: dict, number: int, code: ErrorCode) -> None:
        name = " — ".join(filter(None, (track.get("artist"), track.get("title")))) or f"№ {number}"
        skipped = i18n.get("skipped-track", title=escape_html(name))
        await message.answer(f"{skipped}\n{get_i18n_error_message(code, i18n)}")

    success_count, failed_count, internal_errors = 0, 0, 0
    async with task_manager.download_scope(user_id):
        for number, track_meta in enumerate(metadata["tracks"], 1):
            if task_manager.is_cancelled(user_id):  # /cancel has already answered
                return
            if not track_meta.get("artist") or not track_meta.get("title"):
                await tell_skipped(track_meta, number, ErrorCode.TRACK_NOT_FOUND)
                failed_count += 1
                continue
            try:
                await download_track(track_meta, track_meta.get("url", url))
                success_count += 1
                internal_errors = 0
            except BotError as e:
                if e.code == ErrorCode.DOWNLOAD_CANCELLED:
                    return
                if stop_on_queue_full and isinstance(e, DownloadQueueFull):
                    await message.answer(i18n.get("playlist-stopped"))
                    return
                internal_errors = internal_errors + 1 if e.code == ErrorCode.INTERNAL_ERROR else 0
                if e.code == ErrorCode.AUTH_EXPIRED or internal_errors >= MAX_INTERNAL_ERRORS:
                    # Every other track would fail the same way.
                    skipped = len(metadata["tracks"]) - success_count
                    await message.answer(i18n.get("download-stats", success=success_count, failed=skipped))
                    raise
                logger.warning(f"Skipping track '{track_meta.get('title')}'")
                await report_error(e, bot=message.bot, message=message, user_id=user_id, service=service, notify=False)
                await tell_skipped(track_meta, number, e.code)
                failed_count += 1
            except Exception as e:
                # SoundCloud historically propagates unexpected exceptions.
                if not skip_unexpected_errors:
                    raise
                await report_error(e, bot=message.bot, message=message, user_id=user_id, service=service, notify=False)
                await tell_skipped(track_meta, number, ErrorCode.INTERNAL_ERROR)
                failed_count += 1

    follow = await follow_button(metadata, url, service, message.chat.id, user_id, db_session, i18n)
    if failed_count == 0:
        await message.answer(i18n.get("all-tracks-success"), reply_markup=follow)
    else:
        await message.answer(i18n.get("download-stats", success=success_count, failed=failed_count), reply_markup=follow)
