from collections.abc import Iterator

import httpx
from aiogram import F, Router
from aiogram.types import Message
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from models.service_list import Services
from modules.services._visual_posts import PostDelivery, PostTarget, react_to_post, run_visual_post
from modules.services._shared import build_post_media, make_cache_key
from storage.db.repositories.premium import check_if_user_premium
from tasks.task_manager import resolve_url
from utils import format_author_link, extract_url

tiktok_router = Router(name="tiktok")

TIKTOK_REGEX = r"https?://(?:(?:www\.|m\.)?tiktok\.com/\S+|(?:vm|vt)\.tiktok\.com/\S+|(?:www\.)?tt\.site/\S+)"


@tiktok_router.message(F.text.regexp(TIKTOK_REGEX, mode="search"))
async def tiktok_handler(message: Message, db_session: AsyncSession, http_client: httpx.AsyncClient):
    raw_text = message.text or message.caption
    if not raw_text or not message.from_user:
        return

    url = extract_url(TIKTOK_REGEX, raw_text)
    if not url:
        return
    url = url.split("#")[0]
    user_id = message.from_user.id

    await react_to_post(message, notify_busy=True)

    sponsor = await check_if_user_premium(db_session, user_id)

    async def prepare_target() -> PostTarget:
        resolved_url = url if "/video/" in url or "/photo/" in url else (await resolve_url(http_client, url)).split("#")[0]
        return PostTarget(
            resolved_url, get_cache_key(resolved_url, sponsor),
            get_cache_key(url, sponsor) if resolved_url != url else None,
        )

    await run_visual_post(
        message, db_session, http_client, sponsor=sponsor,
        service=Services.TIKTOK, action_sender=ChatActionSender,
        prepare_target=prepare_target, build_deliveries=_build_deliveries,
    )


def _build_deliveries(metadata: dict, target: PostTarget) -> Iterator[PostDelivery]:
    author_data = metadata.get('author') if isinstance(metadata.get('author'), dict) else {}
    author_username = author_data.get('username') or metadata.get('author_username')
    author_name = author_data.get('name')
    author_url = author_data.get('url') or (f"https://www.tiktok.com/@{author_username}/" if author_username else "")
    author_display = author_username or author_name
    author_link = format_author_link(author_display, author_url, icon="👤")
    media_content = build_post_media(metadata, author_link)

    if media_content:
        yield PostDelivery(media_content, target.cache_key)


def get_cache_key(url: str, sponsor: bool) -> str:
    return make_cache_key("tt", url, r"/(?:video|photo)/(\d+)", ":sponsor" if sponsor else "")
