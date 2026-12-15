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
from utils import extract_url
from modules.services._music_collections import dispatch_music, fetch_metadata
from modules.services._music_tracks import (
    cache_check as cache_check,
    fetch_core_download as _fetch_core_download,
    process_music_track,
)

soundcloud_router = Router(name="soundcloud")
logger = logging.getLogger(__name__)

SOUNDCLOUD_REGEX = r"https?:\/\/(?:on\.soundcloud\.com\/[a-zA-Z0-9]+|soundcloud\.app\.goo\.gl\/[a-zA-Z0-9]+|(?:m\.|www\.)?soundcloud\.com\/[^\/\s]+\/(?:sets\/[^\/\s]+|[^\/\?\s]+))(?:\?\S+)?"


async def fetch_core_download(
    http_client: httpx.AsyncClient, payload: dict, url: str
) -> dict:
    return await _fetch_core_download(http_client, payload, url, Services.SOUNDCLOUD)


async def process_track(
    track_meta: dict,
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
    original_url: str,
    user_id: int,
):
    return await process_music_track(
        track_meta, message, db_session, http_client, original_url, user_id,
        service=Services.SOUNDCLOUD, logger=logger, action_sender=ChatActionSender,
        commit_before_download=False,
    )


@soundcloud_router.message(F.text.regexp(SOUNDCLOUD_REGEX))
async def soundcloud_handler(
    message: Message,
    config: Config,
    i18n: TranslatorRunner,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
):
    if not message.text or not message.from_user:
        return

    url = extract_url(SOUNDCLOUD_REGEX, message.text)
    if not url:
        return
    chat_id = message.chat.id
    user_id = message.from_user.id

    settings = (
        await get_chat_settings(db_session, chat_id)
        if chat_id < 0
        else await get_user_settings(db_session, chat_id)
    )

    metadata = await fetch_metadata(
        message, db_session, http_client, url, Services.SOUNDCLOUD, ChatActionSender,
    )

    async def download_track(track_meta: dict, track_url: str) -> bool:
        return await process_track(
            track_meta, message, db_session, http_client, track_url, user_id,
        )

    await dispatch_music(
        metadata, message, db_session, i18n, url, user_id, settings, download_track,
        service=Services.SOUNDCLOUD, logger=logger,
        stop_on_queue_full=False,
        skip_unexpected_errors=False,
    )
