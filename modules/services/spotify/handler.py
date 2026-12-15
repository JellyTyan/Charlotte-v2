import re
import logging

import httpx
from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.types import Message
from aiogram.utils.chat_action import ChatActionSender
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import Config
from models.errors import BotError, ErrorCode
from models.service_list import Services
from storage.db.repositories.settings import get_chat_settings, get_user_settings
from tasks.task_manager import DownloadQueueFull, resolve_url, task_manager
from utils import handle_lossless_response, extract_url
from utils.statistics_helper import log_download_event
from modules.services._music_tracks import (
    cache_check as cache_check,
    fetch_core_download as _fetch_core_download,
    process_music_track,
)

spotify_router = Router(name="spotify")
logger = logging.getLogger(__name__)

SPOTIFY_REGEX = r"https?://(?:open\.spotify\.com/(?:intl-[\w-]+/)?(track|playlist|album)/([\w-]+)|spotify\.link/\w+)"


async def fetch_core_download(
    http_client: httpx.AsyncClient, payload: dict, url: str
) -> dict:
    return await _fetch_core_download(http_client, payload, url, Services.SPOTIFY)


async def process_track(
    track_meta: dict,
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
    lossless_mode: bool,
    original_url: str,
    user_id: int,
):
    return await process_music_track(
        track_meta, message, db_session, http_client, original_url, user_id,
        service=Services.SPOTIFY, logger=logger, action_sender=ChatActionSender,
        lossless_mode=lossless_mode,
    )


@spotify_router.message(F.text.regexp(SPOTIFY_REGEX))
async def spotify_handler(
    message: Message,
    config: Config,
    i18n: TranslatorRunner,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
):
    if not message.text or not message.from_user:
        return

    url = extract_url(SPOTIFY_REGEX, message.text)
    if not url:
        return
    if "spotify.link/" in url:
        url = (await resolve_url(http_client, url)).split("?")[0]
    url = re.sub(r"/intl-[\w-]+/", "/", url)  # localized share links (/intl-ru/track/…)
    chat_id = message.chat.id
    user_id = message.from_user.id

    settings = (
        await get_chat_settings(db_session, chat_id)
        if chat_id < 0
        else await get_user_settings(db_session, chat_id)
    )
    lossless_mode = settings.services.spotify.lossless if settings else False
    await db_session.commit()

    async with ChatActionSender.choose_sticker(bot=message.bot, chat_id=chat_id):
        await db_session.commit()  # Release the DB connection before core I/O.
        response = await http_client.post(
            "http://lossless-core:7856/metadata", json={"url": url}
        )
        metadata = handle_lossless_response(response, url, Services.SPOTIFY)

    if metadata["type"] == "song":
        await process_track(
            metadata, message, db_session, http_client, lossless_mode, url, user_id
        )

    elif metadata["type"] in ["album", "playlist"]:
        if chat_id < 0 and settings and not settings.profile.allow_playlists:
            raise BotError(
                code=ErrorCode.NOT_ALLOWED,
                message="Playlists are not allowed in this chat",
                service=Services.SPOTIFY,
            )

        text = f"{metadata['title']} by {metadata['author']}\n"
        if metadata.get("description"):
            text += f"<i>{metadata['description']}</i>\n"
        text += i18n.get("total-tracks", count=metadata["track_count"]) + "\n"
        if metadata.get("release_date"):
            text += i18n.get("release-date", date=metadata["release_date"]) + "\n"

        try:  # Telegram fetches the cover by URL itself; no cover / bad URL → overview as text
            await message.answer_photo(photo=metadata["cover"], caption=text, parse_mode=ParseMode.HTML)
        except Exception:
            await message.answer(text, parse_mode=ParseMode.HTML)

        await message.reply(i18n.get("downloading-tracks"))

        success_count, failed_count = 0, 0
        skipped_cancelled = False

        async with task_manager.download_scope(user_id):
            for track_meta in metadata["tracks"]:
                if task_manager.is_cancelled(user_id):
                    await message.answer(i18n.get("playlist-stopped"))
                    skipped_cancelled = True
                    break

                if not track_meta.get("artist") or not track_meta.get("title"):
                    failed_count += 1
                    continue

                try:
                    await process_track(
                        track_meta,
                        message,
                        db_session,
                        http_client,
                        lossless_mode,
                        track_meta.get("url", url),
                        user_id,
                    )
                    success_count += 1
                except BotError as e:
                    if e.code == ErrorCode.DOWNLOAD_CANCELLED or isinstance(e, DownloadQueueFull):
                        await message.answer(i18n.get("playlist-stopped"))
                        skipped_cancelled = True
                        break
                    logger.warning(f"Skipping track '{track_meta.get('title')}': {e}")
                    await log_download_event(
                        db_session, user_id, Services.SPOTIFY, "failed_download", error_code=e.code
                    )
                    await message.answer(
                        i18n.get("skipped-track", title=track_meta.get("title"))
                    )
                    failed_count += 1
                except Exception as e:
                    logger.exception(f"Unexpected error processing track '{track_meta.get('title')}': {e}")
                    await message.answer(
                        i18n.get("skipped-track", title=track_meta.get("title"))
                    )
                    failed_count += 1

        if not skipped_cancelled:
            if failed_count == 0:
                await message.answer(i18n.get("all-tracks-success"))
            else:
                await message.answer(
                    i18n.get(
                        "download-stats", success=success_count, failed=failed_count
                    )
                )
    else:
        raise BotError(
            code=ErrorCode.NOT_FOUND,
            message="Unknown media type",
            service=Services.SPOTIFY,
        )
