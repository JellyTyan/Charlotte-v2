from collections.abc import Iterator
import re

import httpx
from aiogram import F, Router
from aiogram.types import Message
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import Config
from models.service_list import Services
from modules.services._visual_posts import PostDelivery, PostTarget, react_to_post, run_visual_post
from modules.services._shared import build_media_items, make_cache_key
from storage.db.repositories.premium import check_if_user_premium
from utils import escape_html, build_caption, format_author_link, extract_url

pixiv_router = Router(name="pixiv")

PIXIV_REGEX = r"https?://(?:www\.)?pixiv\.net/(?:(?:[a-z]{2}/)?artworks/|i/|member_illust\.php\?(?:[\w=]+&)*illust_id=)\d+"


@pixiv_router.message(F.text.regexp(PIXIV_REGEX, mode="search"))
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
    user_id = message.from_user.id

    await react_to_post(message)

    sponsor = await check_if_user_premium(db_session, user_id)

    async def prepare_target() -> PostTarget:
        return PostTarget(url, get_cache_key(url))

    await run_visual_post(
        message, db_session, http_client, sponsor=sponsor,
        service=Services.PIXIV, action_sender=ChatActionSender,
        prepare_target=prepare_target, build_deliveries=_build_deliveries,
        protected=True,
    )


def _build_deliveries(metadata: dict, target: PostTarget) -> Iterator[PostDelivery]:
    is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
    is_blurred = bool(metadata.get('is_blurred') or is_nsfw)

    author_data = metadata.get('author') if isinstance(metadata.get('author'), dict) else {}
    author_username = author_data.get('username') or author_data.get('name') or metadata.get('author_username')
    author_id = author_data.get('id') or metadata.get('author_id') or ''
    author_url = author_data.get('url') or (f"https://www.pixiv.net/en/users/{author_id}" if author_id else "")
    author_link = format_author_link(author_username, author_url, icon="🎨")
    description = escape_html((metadata.get('caption') or metadata.get('title') or "").strip())
    caption = build_caption(header=author_link, description=description)

    media_content = build_media_items(metadata.get('items', []), caption, is_blurred, is_nsfw)

    if media_content:
        yield PostDelivery(media_content, target.cache_key)


def get_cache_key(url: str) -> str:
    return make_cache_key("px", url, r"artworks/(\d+)")
