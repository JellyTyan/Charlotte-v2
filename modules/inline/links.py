"""Download by link in inline mode.

The query itself only looks into the cache, Telegram does not wait for downloads. The download
starts when the user sends the prepared message, and then replaces it with the file. The button
under the message says that it is still loading; it starts the download itself if Telegram did not
report the sent message (inline feedback off, bot restarted) or if the first attempt failed.
"""
import logging
import re
from contextlib import suppress
from types import SimpleNamespace

from aiogram import Bot
from aiogram.dispatcher.event.handler import HandlerObject
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery,
    ChosenInlineResult,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InlineQueryResultCachedAudio,
    InlineQueryResultCachedGif,
    InlineQueryResultCachedPhoto,
    InlineQueryResultCachedVideo,
    InputTextMessageContent,
    User,
)
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from core.error_handler import report_error
from models.errors import BotError
from models.media import MediaContent, MediaType
from modules.services._shared import cache_check
from modules.services.douyin.handler import get_cache_key as douyin_key
from modules.services.instagram.handler import get_cache_key as instagram_key
from modules.services.pixiv.handler import get_cache_key as pixiv_key
from modules.services.reddit.handler import get_cache_key as reddit_key
from modules.services.router import service_router
from modules.services.tiktok.handler import get_cache_key as tiktok_key
from modules.services.twitter.handler import get_cache_key as twitter_key
from modules.services.youtube.handler import youtube_inline
from modules.services.youtube.utils import cached_videos
from senders.captions import inline_caption
from senders.inline_message import InlineMessage, NeedsPrivateChat
from senders.media_content import get_service_enum, parse_media
from storage.cache.redis_client import cache_get, cache_set
from storage.db.crud import get_global_settings
from storage.db.repositories.premium import check_if_user_premium
from storage.db.repositories.settings import get_user_settings
from utils.error_messages import get_i18n_error_message
from utils.hash_utils import url_hash

logger = logging.getLogger(__name__)

RESULT_PREFIX = "dl_"
CACHED_PREFIX = "cached_"  # cached_<service>:…, Telegram sends the file itself, we only count it
BUTTON_PREFIX = "inline_dl:"
_active: set[str] = set()  # inline_message_ids being downloaded; one bot process, one event loop
LINK_TTL = 24 * 3600  # the button under a sent message works as long

# Services whose cache key follows from the link alone; the rest is looked up after sending.
_CACHE_KEYS = {
    "douyin": douyin_key,
    "instagram": instagram_key,
    "tiktok": tiktok_key,
    "pixiv": lambda url, sponsor: pixiv_key(url),
    "reddit": lambda url, sponsor: reddit_key(url),
    "twitter": lambda url, sponsor: twitter_key(url),
}


async def find_service(text: str) -> tuple[str, HandlerObject] | None:
    """The router whose filter accepts this text, the same one a normal message would reach."""
    if "://" not in text:
        return None
    for router in service_router.sub_routers:
        handler = router.message.handlers[0]
        if (await handler.check(SimpleNamespace(text=text)))[0]:
            return router.name, handler
    return None


def _button(bot_username: str, link_id: str, i18n: TranslatorRunner) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
        text=i18n.get("inline-download-btn"), url=f"https://t.me/{bot_username}?start={link_id}",
    )]])


def _wait_button(link_id: str, text: str = "⏳") -> InlineKeyboardMarkup:
    # Telegram gives an inline_message_id only to messages with a button.
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=text, callback_data=BUTTON_PREFIX + link_id)]])


def _cached_result(item: MediaContent, index: int, service: str, caption: str | None):
    if not item.telegram_file_id or item.is_nsfw:
        return None
    result_id = f"{CACHED_PREFIX}{service}:{index}"
    title = re.sub(r"<[^>]+>", "", item.title or "").strip()[:100] or get_service_enum(service).value
    if item.type == MediaType.VIDEO:
        return InlineQueryResultCachedVideo(id=result_id, title=title, video_file_id=item.telegram_file_id, caption=caption)
    if item.type == MediaType.PHOTO:
        return InlineQueryResultCachedPhoto(id=result_id, title=title, photo_file_id=item.telegram_file_id, caption=caption)
    if item.type == MediaType.GIF:
        return InlineQueryResultCachedGif(id=result_id, title=title, gif_file_id=item.telegram_file_id, caption=caption)
    return InlineQueryResultCachedAudio(id=result_id, audio_file_id=item.telegram_file_id)


async def link_results(text: str, user_id: int, bot: Bot, db_session: AsyncSession, i18n: TranslatorRunner) -> list | None:
    """Inline results for a link, or None if the text is not one of ours."""
    found = await find_service(text)
    if not found:
        return None
    service, _ = found
    if service in (await get_global_settings(db_session)).get("blocked_services", []):
        return []

    cached = None
    if service == "youtube":
        cached = await cached_videos(db_session, text)
    elif service in _CACHE_KEYS:
        sponsor = await check_if_user_premium(db_session, user_id)
        cached = await cache_check(db_session, _CACHE_KEYS[service](text, sponsor))
    if cached:
        caption = await inline_caption(parse_media(cached)[3], await get_user_settings(db_session, user_id), service)
        results = [r for i, item in enumerate(cached) if (r := _cached_result(item, i, service, caption))]
        if results:
            return results

    link_id = url_hash(text)
    await cache_set(f"inline_url:{link_id}", {"url": text}, ttl=LINK_TTL)
    return [InlineQueryResultArticle(
        id=f"{RESULT_PREFIX}{link_id}",
        title=i18n.get("inline-download-title"),
        description=get_service_enum(service).value,
        input_message_content=InputTextMessageContent(
            message_text=i18n.get("inline-download-msg", service=get_service_enum(service).value), parse_mode=None,
        ),
        reply_markup=_wait_button(link_id),
    )]


async def download_chosen(chosen: ChosenInlineResult, **data) -> None:
    if chosen.inline_message_id:
        await _download(chosen.result_id.removeprefix(RESULT_PREFIX), chosen.inline_message_id, chosen.from_user, **data)


async def press_wait_button(callback: CallbackQuery, i18n: TranslatorRunner, **data) -> None:
    link_id = (callback.data or "").removeprefix(BUTTON_PREFIX)
    link = await cache_get(f"inline_url:{link_id}")
    found = await find_service(link["url"]) if link else None
    if not found or not callback.inline_message_id:
        await callback.answer(i18n.get("inline-url-expired"), show_alert=True)
        return
    text = i18n.get("inline-download-msg", service=get_service_enum(found[0]).value)
    await callback.answer(text)
    await _download(link_id, callback.inline_message_id, callback.from_user, i18n=i18n, wait_text=text, **data)


async def _download(
    link_id: str, inline_message_id: str, user: User, *, bot: Bot, db_session: AsyncSession, i18n: TranslatorRunner,
    wait_text: str | None = None, **data,
) -> None:
    if inline_message_id in _active:
        return
    _active.add(inline_message_id)
    try:
        link = await cache_get(f"inline_url:{link_id}")
        found = await find_service(link["url"]) if link else None
        if not found:
            return
        service, handler = found
        message = InlineMessage(
            bot, user, link["url"], inline_message_id, _button((await bot.me()).username, link_id, i18n),
        )
        try:
            if service in (await get_global_settings(db_session)).get("blocked_services", []):
                await message.show(i18n.get("service-disabled"))
                return
            if wait_text:  # after an error the message shows that error
                with suppress(TelegramBadRequest):  # "message is not modified"
                    await message.show(wait_text, _wait_button(link_id))
            callback = HandlerObject(youtube_inline) if service == "youtube" else handler
            await callback.call(message, bot=bot, db_session=db_session, i18n=i18n, **data)
        except NeedsPrivateChat:
            logger.info(f"Inline download needs a private chat: {service} user={user.id}")
            await message.show(i18n.get("inline-dm-msg"))
        except Exception as e:
            try:
                await message.show(
                    (get_i18n_error_message(e.code, i18n) if isinstance(e, BotError) else None) or i18n.error.generic(),
                    _wait_button(link_id, "🔄"),
                )
            except Exception as edit_error:
                logger.warning(f"Can't show an error in an inline message: {edit_error}")
            await report_error(
                e, bot=bot, message=message, user_id=user.id, i18n=i18n,
                service=get_service_enum(service), notify=False,
            )
    finally:
        _active.discard(inline_message_id)
