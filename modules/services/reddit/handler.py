from collections.abc import Iterator

import httpx
from aiogram import F, Router
from aiogram.types import Message
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from models.service_list import Services
from modules.services._visual_posts import PostDelivery, PostTarget, react_to_post, run_visual_post
from modules.services._shared import build_media_items, make_cache_key
from storage.db.repositories.premium import check_if_user_premium
from tasks.task_manager import resolve_url
from utils import escape_html, build_caption, format_author_link, extract_url

reddit_router = Router(name="reddit")

REDDIT_REGEX = r"https?:\/\/(?:(?:www\.|old\.|new\.|m\.)?reddit\.com\/(?:r\/[A-Za-z0-9_]+\/)?(?:comments\/[A-Za-z0-9]+(?:\/[^\/\s?]+)?|s\/[A-Za-z0-9]+|gallery\/[A-Za-z0-9]+)(?:\/)?|(?:v\.)?redd\.it\/[A-Za-z0-9]+)"


@reddit_router.message(F.text.regexp(REDDIT_REGEX, mode="search"))
async def reddit_handler(
    message: Message,
    db_session: AsyncSession,
    http_client: httpx.AsyncClient,
):
    if not message.text or not message.from_user:
        return

    url = extract_url(REDDIT_REGEX, message.text)
    if not url:
        return
    user_id = message.from_user.id

    await react_to_post(message)

    if "/s/" in url or "redd.it/" in url:
        url = (await resolve_url(http_client, url)).split("?")[0]  # drop ?share_id=… that core rejects

    sponsor = await check_if_user_premium(db_session, user_id)

    async def prepare_target() -> PostTarget:
        return PostTarget(url, get_cache_key(url))

    await run_visual_post(
        message, db_session, http_client, sponsor=sponsor,
        service=Services.REDDIT, action_sender=ChatActionSender,
        prepare_target=prepare_target, build_deliveries=_build_deliveries,
        protected=True,
    )


def _build_deliveries(metadata: dict, target: PostTarget) -> Iterator[PostDelivery]:
    is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
    is_blurred = bool(metadata.get('is_blurred') or is_nsfw)

    author_data = metadata.get('author') if isinstance(metadata.get('author'), dict) else {}
    author_username = author_data.get('username') or metadata.get('author_username')
    author_name = author_data.get('name')
    author_url = author_data.get('url') or (f"https://www.reddit.com/user/{author_username}" if author_username else "")
    author_display = author_username or author_name
    author_link = format_author_link(author_display, author_url, icon="")

    extra_data = metadata.get('extra') if isinstance(metadata.get('extra'), dict) else {}
    subreddit = extra_data.get('subreddit') or metadata.get('subreddit')
    if subreddit:
        sub_str = str(subreddit).strip('/')
        sub_url = subreddit if sub_str.startswith("http") else f"https://www.reddit.com/r/{sub_str.removeprefix('r/')}"
        sub_name = sub_str if sub_str.startswith("r/") else f"r/{sub_str}"
        subreddit_link = f"<a href='{escape_html(sub_url)}'>{escape_html(sub_name)}</a>"
    else:
        subreddit_link = ""

    description = escape_html((metadata.get('caption') or metadata.get('title') or "").strip())

    header = ""
    if author_link and subreddit_link:
        header = f"👤 {author_link} on {subreddit_link}"
    elif author_link:
        header = f"👤 {author_link}"
    elif subreddit_link:
        header = f"📌 {subreddit_link}"

    caption = build_caption(header=header, description=description)

    media_content = build_media_items(metadata.get('items', []), caption, is_blurred, is_nsfw)

    if media_content:
        yield PostDelivery(media_content, target.cache_key)


def get_cache_key(url: str) -> str:
    return make_cache_key("rd", url, r"(?:comments|gallery)/([A-Za-z0-9_]+)")
