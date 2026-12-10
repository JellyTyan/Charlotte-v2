import re
import logging

import httpx
from aiogram import F, Router
from aiogram.types import Message
from aiogram.utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import Config
from models.service_list import Services
from modules.services._shared import build_media_items, cache_check, ensure_nsfw_allowed, make_cache_key
from senders.media_sender import MediaSender
from storage.db.crud import check_if_user_premium, get_chat_settings
from tasks.task_manager import task_manager
from utils import escape_html, build_caption, format_author_link, extract_url

pixiv_router = Router(name="pixiv")

logger = logging.getLogger(__name__)

PIXIV_REGEX = r"https?://(?:www\.)?pixiv\.net/(?:(?:[a-z]{2}/)?artworks/|i/|member_illust\.php\?(?:[\w=]+&)*illust_id=)\d+"


@pixiv_router.message(F.text.regexp(PIXIV_REGEX))
async def pixiv_handler(
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
    config: Config,
):
    if not message.text or not message.from_user:
        return

    url = extract_url(PIXIV_REGEX, message.text)
    if not url:
        return
    url = "https://www.pixiv.net/artworks/" + re.search(r"(\d+)$", url).group(1)
    chat_id = message.chat.id
    user_id = message.from_user.id

    from utils.effects import react_safe
    await react_safe(message, "👀")

    sponsor = await check_if_user_premium(db_session, user_id)

    async with ChatActionSender.choose_sticker(bot=message.bot, chat_id=chat_id):
        send_manager = MediaSender()
        cache_key = get_cache_key(url)

        allow_nsfw = True
        if chat_id < 0:
            settings = await get_chat_settings(db_session, chat_id)
            allow_nsfw = settings.profile.allow_nsfw

        cached = await cache_check(db_session, cache_key)
        if cached:
            is_nsfw = any(item.is_nsfw for item in cached)
            ensure_nsfw_allowed(is_nsfw, sponsor, allow_nsfw, url, Services.PIXIV)
            await send_manager.send(message, cached, service="pixiv", db_session=db_session)
            return

    async with ChatActionSender.record_video_note(bot=message.bot, chat_id=chat_id):
        payload = {
            "user_id": user_id,
            "url": url,
            "sponsor": sponsor,
            "nsfw": allow_nsfw,
        }
        await db_session.commit()  # Release the DB connection before core I/O.
        metadata = await task_manager.run_media_download(
            user_id=user_id,
            url=url,
            service=Services.PIXIV,
            payload=payload,
            http_client=http_client,
        )

        # Check NSFW status from response
        is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
        is_blurred = bool(metadata.get('is_blurred') or is_nsfw)

        ensure_nsfw_allowed(is_nsfw, sponsor, allow_nsfw, url, Services.PIXIV)

        author_data = metadata.get('author') if isinstance(metadata.get('author'), dict) else {}
        author_username = author_data.get('username') or author_data.get('name') or metadata.get('author_username')
        author_id = author_data.get('id') or metadata.get('author_id') or ''
        author_url = author_data.get('url') or (f"https://www.pixiv.net/en/users/{author_id}" if author_id else "")
        author_link = format_author_link(author_username, author_url, icon="🎨")
        description = escape_html((metadata.get('caption') or metadata.get('title') or "").strip())
        caption = build_caption(header=author_link, description=description)

        media_content = build_media_items(metadata.get('items', []), caption, is_blurred, is_nsfw)

    if media_content:
        await send_manager.send(message, media_content, service="pixiv", cache_key=cache_key, db_session=db_session)


def get_cache_key(url: str) -> str:
    return make_cache_key("px", url, r"artworks/(\d+)")
