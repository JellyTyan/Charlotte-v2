"""The "Follow this playlist" button under a finished playlist download (private chats only)."""
import hashlib
import logging
from collections.abc import Awaitable, Callable
from contextvars import ContextVar

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from models.service_list import Services
from storage.cache.redis_client import cache_set
from storage.db.repositories.playlists import add_keys, get_watch

logger = logging.getLogger(__name__)

# Set while a link is only to be followed (handlers/playlists.py): the service handlers turn it into metadata as usual,
# then this is called with the metadata, the url and the service, and nothing is downloaded.
instead_of_download: ContextVar[Callable[[dict, str, Services], Awaitable[None]] | None] = ContextVar("instead_of_download", default=None)

OFFER_TTL = 2 * 86400  # how long the button works


def track_keys(track: dict) -> list[str]:
    """Spotify may return the same recording under another id, Deezer has no ISRC in its lists: either one is enough."""
    return [key for key in dict.fromkeys((track.get("id"), track.get("isrc"))) if key]


def offer(metadata: dict, url: str, service: Services) -> dict:
    """What add_watch() has to know: the playlist and every track in it now."""
    return {"service": service.value, "playlist_id": metadata["id"], "url": url, "title": metadata["title"],
            "seen": [key for track in metadata["tracks"] for key in track_keys(track)]}


def one_button(text: str, data: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=text, callback_data=data)]])


async def follow_button(
    metadata: dict, url: str, service: Services, chat_id: int, user_id: int, db_session: AsyncSession, i18n: TranslatorRunner,
) -> InlineKeyboardMarkup | None:
    """Never raises: the playlist is already delivered."""
    playlist_id = metadata.get("id")
    if chat_id < 0 or metadata["type"] != "playlist" or not playlist_id:
        return None
    try:
        data = offer(metadata, url, service)
        if watch := await get_watch(db_session, user_id, service.value, playlist_id):
            await add_keys(db_session, watch.id, seen=[key for key in data["seen"] if key not in set(watch.seen)])
            await db_session.commit()
            return None
        await db_session.commit()
        token = hashlib.sha256(f"{user_id}:{service.value}:{playlist_id}".encode()).hexdigest()[:24]
        await cache_set(f"follow:{token}", data, ttl=OFFER_TTL)
        return one_button(i18n.get("watch-btn-on"), f"watch_on:{token}")
    except Exception:
        logger.warning("Follow button not shown", exc_info=True)
        return None
