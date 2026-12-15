import re
import logging

import httpx
from aiogram import F, Router
from aiogram.types import Message
from aiogram.utils.chat_action import ChatActionSender
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import Config
from models.service_list import Services
from storage.db.repositories.settings import get_chat_settings, get_user_settings
from tasks.task_manager import resolve_url
from utils import extract_url
from modules.services._music_collections import dispatch_music, fetch_metadata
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

    metadata = await fetch_metadata(
        message, db_session, http_client, url, Services.SPOTIFY, ChatActionSender,
    )

    async def download_track(track_meta: dict, track_url: str) -> bool:
        return await process_track(
            track_meta, message, db_session, http_client, lossless_mode, track_url, user_id,
        )

    await dispatch_music(
        metadata, message, db_session, i18n, url, user_id, settings, download_track,
        service=Services.SPOTIFY, logger=logger,
    )
