from collections.abc import Iterator

import httpx
from aiogram import F, Router
from aiogram.types import Message
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import Config
from models.errors import ErrorCode
from models.service_list import Services
from modules.services._visual_posts import PostDelivery, PostTarget, react_to_post, run_visual_post
from modules.services._shared import build_media_items, make_cache_key
from storage.db.repositories.premium import check_if_user_premium
from utils import escape_html, build_caption, format_author_link, extract_url

twitter_router = Router(name="twitter")

TWITTER_REGEX = r"https?://(?:[\w-]+\.)?(?:twitter|x|fxtwitter|fixupx|vxtwitter|fixvx|twittpr)\.com/(?:[\w-]+/){1,2}status/\d+"


@twitter_router.message(F.text.regexp(TWITTER_REGEX, mode="search"))
async def twitter_handler(
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
    config: Config,
):
    if not message.text or not message.from_user:
        return

    url = extract_url(TWITTER_REGEX, message.text)
    if not url:
        return
    url = "https://x.com/" + url.split("/", 3)[3]  # embed-fix mirrors (fxtwitter, vxtwitter, …) → x.com
    user_id = message.from_user.id

    await react_to_post(message, notify_busy=True)

    sponsor = await check_if_user_premium(db_session, user_id)

    async def prepare_target() -> PostTarget:
        return PostTarget(url, get_cache_key(url))

    await run_visual_post(
        message, db_session, http_client, sponsor=sponsor,
        service=Services.TWITTER, action_sender=ChatActionSender,
        prepare_target=prepare_target, build_deliveries=_build_deliveries,
        protected=True,
        cached_chat_code=ErrorCode.AGE_RESTRICTED,
    )


def _build_deliveries(metadata: dict, target: PostTarget) -> Iterator[PostDelivery]:
    is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
    is_blurred = bool(metadata.get('is_blurred') or is_nsfw)

    parent = (metadata.get('children') or [None])[0]
    description = _tweet_text(metadata)
    media_content = build_media_items(
        metadata.get('items', []),
        build_caption(header=_author_link(metadata, "👤"), description=description),
        is_blurred,
        is_nsfw,
    )

    parent_content = []
    if parent:
        if media_content:
            parent_caption = build_caption(header=_author_link(parent, "↩️"), description=_tweet_text(parent))
        else:
            reply = f"{description}\n\n" if description else ""
            parent_caption = build_caption(
                header=_author_link(metadata, "👤"),
                description=f"{reply}{_author_link(parent, '↩️')}\n{_tweet_text(parent)}",
            )
        parent_nsfw = bool(parent.get('is_nsfw') or parent.get('is_sensitive'))
        parent_content = build_media_items(
            parent.get('items', []),
            parent_caption,
            bool(parent.get('is_blurred') or parent_nsfw),
            parent_nsfw,
        )

    if media_content:
        yield PostDelivery(media_content, target.cache_key)
        if parent_content:
            yield PostDelivery(parent_content, None, secondary=True)
    elif parent_content:
        yield PostDelivery(parent_content, target.cache_key)


def _author_link(data: dict, icon: str) -> str:
    author = data.get('author') if isinstance(data.get('author'), dict) else {}
    username = author.get('username') or data.get('author_username')
    url = author.get('url') or (f"https://x.com/{username}" if username else "")
    return format_author_link(author.get('name') or username, url, icon=icon)


def _tweet_text(data: dict) -> str:
    return escape_html((data.get('caption') or data.get('title') or "").strip())


def get_cache_key(url: str) -> str:
    return make_cache_key("tw", url, r"status/(\d+)")
