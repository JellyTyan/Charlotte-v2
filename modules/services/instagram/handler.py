import re
from collections.abc import Iterator

import httpx
from aiogram import F, Router
from aiogram.types import Message
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from models.errors import BotError, ErrorCode
from models.service_list import Services
from modules.services._visual_posts import PostDelivery, PostTarget, react_to_post, run_visual_post
from modules.services._shared import build_media_items, make_cache_key
from storage.db.repositories.premium import check_if_user_premium
from tasks.task_manager import resolve_url
from utils import escape_html, build_caption, format_author_link, extract_url

insta_router = Router(name="instagram")

INSTAGRAM_REGEX = r"https?://(?:www\.)?instagram\.com/(?:share/(?:(?:p|reels?)/)?|(?:[\w.]+/)?(?:p|reels?|tv)/)[\w-]+/?"

@insta_router.message(F.text.regexp(INSTAGRAM_REGEX, mode="search"))
async def instagram_handler(message: Message, db_session: AsyncSession, http_client: httpx.AsyncClient):
    if not message.text or not message.from_user:
        return

    url = extract_url(INSTAGRAM_REGEX, message.text)
    if not url:
        return
    user_id = message.from_user.id

    if "/share/" in url:
        url = (await resolve_url(http_client, url)).split("?")[0]

    url = re.sub(r"(instagram\.com)/(?!share/)[\w.]+/((?:p|reels?|tv)/)", r"\1/\2", url)  # /<user>/p/… is the same post

    # real shortcodes are 10-11 chars; longer ones are mangled pastes core can never resolve
    if len(url.rstrip("/").rsplit("/", 1)[-1]) > 15:
        raise BotError(code=ErrorCode.INVALID_URL, url=url, service=Services.INSTAGRAM, message="Invalid shortcode length")

    await react_to_post(message, notify_busy=True)

    sponsor = await check_if_user_premium(db_session, user_id)

    async def prepare_target() -> PostTarget:
        return PostTarget(url, get_cache_key(url, sponsor))

    await run_visual_post(
        message, db_session, http_client, sponsor=sponsor,
        service=Services.INSTAGRAM, action_sender=ChatActionSender,
        prepare_target=prepare_target, build_deliveries=_build_deliveries,
    )


def _build_deliveries(metadata: dict, target: PostTarget) -> Iterator[PostDelivery]:
    author_data = metadata.get('author') if isinstance(metadata.get('author'), dict) else {}
    author_username = author_data.get('username') or metadata.get('author_username')
    author_name = author_data.get('name')
    author_url = author_data.get('url') or (f"https://www.instagram.com/{author_username}/" if author_username else "")
    author_display = author_username or author_name
    author_link = format_author_link(author_display, author_url, icon="👤")

    description = escape_html((metadata.get('caption') or metadata.get('title') or "").strip())
    caption = build_caption(header=author_link, description=description)

    is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
    is_blurred = bool(metadata.get('is_blurred') or is_nsfw)

    media_content = build_media_items(metadata.get('items', []), caption, is_blurred, is_nsfw)

    if media_content:
        yield PostDelivery(media_content, target.cache_key)


def get_cache_key(url: str, sponsor: bool) -> str:
    return make_cache_key("ig", url, r"/(?:p|reels?|tv)/([A-Za-z0-9_-]+)", ":sponsor" if sponsor else "")
