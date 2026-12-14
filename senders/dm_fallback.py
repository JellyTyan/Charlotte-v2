"""Offer cached media in a private chat when group permissions prohibit delivery."""
import logging
import secrets
from typing import List, Optional

from aiogram import types
from aiogram.exceptions import TelegramAPIError

from models.media import MediaContent
from storage.cache.redis_client import cache_set

logger = logging.getLogger("senders.media_sender")

# MediaContent fields that survive a Redis round-trip (no local paths/bytes) for the DM fallback
DM_FIELDS = (
    "telegram_file_id", "telegram_document_file_id", "cover_file_id", "full_cover_file_id", "filename",
    "width", "height", "duration", "title", "description", "performer", "is_blurred", "is_lossless", "is_nsfw", "as_document",
)


async def offer_dm(message: types.Message, content: List[MediaContent], service: Optional[str]) -> bool:
    """Stash file_ids in Redis and post a t.me/<bot>?start=dm_<token> button. False if nothing to stash or posting failed."""
    # items that never reached the dump channel have no file_id: deliver the rest rather than nothing
    cached = [c for c in content if c.telegram_file_id or c.telegram_document_file_id]
    if not cached:
        logger.warning(f"No media rights in chat {message.chat.id}, but nothing cached to offer in DM")
        return False
    token = secrets.token_urlsafe(9)
    items = [{"type": c.type.value, **{f: getattr(c, f) for f in DM_FIELDS}} for c in cached]
    await cache_set(f"dm:{token}", {"items": items, "service": service}, ttl=48 * 3600)

    from utils.progress import current_context
    ctx = current_context.get()
    i18n = ctx[1] if ctx else None
    text = i18n.get("error-no-media-rights") if i18n else "Oops, I'm not allowed to send media here. Ask the admins to give me permission, and for now I can send it to you in DM."
    button = i18n.get("btn-get-in-dm") if i18n else "📩 Get in DM"
    bot = await message.bot.me()
    kb = types.InlineKeyboardMarkup(inline_keyboard=[[
        types.InlineKeyboardButton(text=button, url=f"https://t.me/{bot.username}?start=dm_{token}")
    ]])
    try:
        await message.reply(text, reply_markup=kb)
    except TelegramAPIError as e:
        logger.warning(f"Can't post DM offer in {message.chat.id}: {e}")
        return False
    logger.warning(f"No media rights in chat {message.chat.id}, offered DM link")
    return True
