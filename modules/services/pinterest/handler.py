from collections.abc import Iterator
import re

import httpx
from aiogram import F, Router
from aiogram.types import Message
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from models.service_list import Services
from modules.services._visual_posts import PostDelivery, PostTarget, react_to_post, run_visual_post
from modules.services._shared import build_media_items
from tasks.task_manager import resolve_url
from utils import escape_html, build_caption, format_author_link, extract_url

pinterest_router = Router(name="pinterest")

PINTEREST_REGEX = r"https?://(?:(?:[\w-]+\.)?pinterest\.(?:com|[a-z]{2})(?:\.[a-z]{2})?/[\w/-]+|pin\.it/[A-Za-z0-9]+)"


@pinterest_router.message(F.text.regexp(PINTEREST_REGEX, mode="search"))
async def pinterest_handler(message: Message, db_session: AsyncSession, http_client: httpx.AsyncClient):
    if not message.text or not message.from_user:
        return

    url = extract_url(PINTEREST_REGEX, message.text)
    if not url:
        return

    await react_to_post(message)

    async def prepare_target() -> PostTarget:
        resolved_url = await resolve_url(http_client, url) if "pin.it/" in url else url
        match = re.search(r"/pin/(\d+)", resolved_url)
        if match:
            pin_id = match.group(1)
            return PostTarget(f"https://www.pinterest.com/pin/{pin_id}/", f"pin:{pin_id}")
        return PostTarget(resolved_url, None)

    await run_visual_post(
        message, db_session, http_client, sponsor=False,
        service=Services.PINTEREST, action_sender=ChatActionSender,
        prepare_target=prepare_target, build_deliveries=_build_deliveries,
        deliver_inside_action=True,
    )


def _build_deliveries(metadata: dict, target: PostTarget) -> Iterator[PostDelivery]:
    is_multi = (
        metadata.get("type") == "multi"
        or bool(metadata.get("children"))
        or (isinstance(metadata.get("extra"), dict) and metadata.get("extra", {}).get("type") == "multi")
    )

    sub_pins = metadata.get("children")
    if not sub_pins and is_multi:
        raw_items = metadata.get("items", [])
        if raw_items and isinstance(raw_items[0], dict) and ("items" in raw_items[0] or "author" in raw_items[0]):
            sub_pins = raw_items

    if is_multi and sub_pins:
        for i, sub_pin in enumerate(sub_pins):
            sub_author_data = sub_pin.get('author') if isinstance(sub_pin.get('author'), dict) else {}
            sub_author = sub_author_data.get('username') or sub_author_data.get('name') or sub_pin.get('author_username')
            sub_author_url = sub_author_data.get('url') or (f"https://www.pinterest.com/{sub_author}/" if sub_author else "")
            sub_author_link = format_author_link(sub_author, sub_author_url, icon="📌")
            sub_caption = escape_html((sub_pin.get('caption') or sub_pin.get('title') or "").strip())
            caption = build_caption(header=sub_author_link, description=sub_caption)

            sub_is_nsfw = bool(sub_pin.get('is_nsfw') or sub_pin.get('is_sensitive'))
            sub_is_blurred = bool(sub_pin.get('is_blurred') or sub_is_nsfw)

            raw_media_items = sub_pin.get('items', [])
            if not raw_media_items and sub_pin.get('path'):
                raw_media_items = [sub_pin]

            sub_media_content = build_media_items(raw_media_items, caption, sub_is_blurred, sub_is_nsfw)

            sub_pin_id = sub_pin.get("id")
            sub_cache_key = f"pin:{sub_pin_id}" if sub_pin_id else None

            if sub_media_content:
                yield PostDelivery(sub_media_content, sub_cache_key, secondary=(i > 0))
    else:
        author_data = metadata.get('author') if isinstance(metadata.get('author'), dict) else {}
        author = author_data.get('username') or author_data.get('name') or metadata.get('author_username')
        author_url = author_data.get('url') or (f"https://www.pinterest.com/{author}/" if author else "")
        author_link = format_author_link(author, author_url, icon="📌")
        caption_text = escape_html((metadata.get('caption') or metadata.get('title') or "").strip())
        caption = build_caption(header=author_link, description=caption_text)

        is_nsfw = bool(metadata.get('is_nsfw') or metadata.get('is_sensitive'))
        is_blurred = bool(metadata.get('is_blurred') or is_nsfw)

        media_content = build_media_items(metadata.get('items', []), caption, is_blurred, is_nsfw)

        final_pin_id = metadata.get("id")
        if not final_pin_id and target.cache_key:
            final_pin_id = target.cache_key.removeprefix("pin:")
        final_cache_key = f"pin:{final_pin_id}" if final_pin_id else None

        if media_content:
            yield PostDelivery(media_content, final_cache_key)
