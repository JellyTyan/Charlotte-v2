"""Short tips after a download in the private chat: once a day at most, each one once, gone in a minute."""
import logging
from collections.abc import Callable
from dataclasses import dataclass

from aiogram import BaseMiddleware
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from models.settings import UserSettingsJson
from storage.cache import redis_client as redis_module
from utils.ephemeral import delete_later
from utils.playlist_follow import instead_of_download

logger = logging.getLogger(__name__)

MUSIC = {"spotify", "deezer", "applemusic", "ytmusic", "soundcloud"}
LOSSLESS = {"spotify", "deezer", "applemusic"}
RAW = {"twitter", "pinterest", "pixiv"}
YOUTUBE = {"youtube"}
VISUAL = {"tiktok", "douyin", "instagram", "reddit", "youtube", *RAW}


@dataclass(frozen=True)
class User:
    settings: UserSettingsJson
    service: str
    is_sponsor: bool
    has_saves: bool

    def on(self, setting: str) -> bool:
        return bool(getattr(getattr(self.settings.services, self.service), setting, False))


@dataclass(frozen=True)
class Tip:
    name: str  # the text is tip-<name>
    services: set[str] | None = None  # None = after any service, when nothing about this one is left
    useful: Callable[[User], bool] = lambda user: True  # False: already uses it, or cannot


TIPS = (
    Tip("share", VISUAL),
    Tip("playlist", MUSIC),
    Tip("yt-audio", YOUTUBE),
    Tip("lossless", LOSSLESS, lambda u: not u.on("lossless")),
    Tip("raw", RAW, lambda u: not u.on("raw")),
    Tip("yt-trim", YOUTUBE, lambda u: u.is_sponsor and u.settings.services.youtube.ui_mode != "advanced"),
    Tip("yt-quality", YOUTUBE, lambda u: u.settings.services.youtube.ui_mode == "simple"),
    Tip("cancel", MUSIC),
    Tip("caption", VISUAL, lambda u: not u.on("caption")),
    Tip("covers", MUSIC, lambda u: not u.on("send_covers")),
    Tip("save", None, lambda u: not u.has_saves),
    Tip("groups"),
    Tip("report"),
    Tip("silent", None, lambda u: u.settings.profile.notifications),
)
INTERVAL = 24 * 3600
LIFETIME = 60


async def maybe_tip(message: Message, user_id: int, i18n, service: str) -> None:
    """Never raises: the file is already delivered."""
    try:
        client = redis_module.redis_client
        if message.chat.id < 0 or not client or not i18n:
            return
        if not await client.set(f"tips:wait:{user_id}", "1", ex=INTERVAL, nx=True):
            return
        user = await _user(user_id, service)
        if not user.settings.profile.tips:
            return
        tip = choose(user, await client.smembers(f"tips:seen:{user_id}"))
        if not tip:
            return
        keyboard = [[InlineKeyboardButton(text=i18n.get("tips-btn-off"), callback_data="tips_off")]]
        if tip.name == "share":  # opens the chat list, then inline mode with the recent files
            keyboard.insert(0, [InlineKeyboardButton(text=i18n.get("tips-btn-share"), switch_inline_query="")])
        sent = await message.answer(
            "💡 " + i18n.get(f"tip-{tip.name}", bot_username=(await message.bot.me()).username),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard), disable_notification=True,
        )
        delete_later(sent, LIFETIME)
        await client.sadd(f"tips:seen:{user_id}", tip.name)
        logger.info(f"Tip shown: {tip.name} user={user_id}")
    except Exception as e:
        logger.warning(f"Tip not shown: {e}")


def choose(user: User, seen: set[str]) -> Tip | None:
    """About this service first, then about the bot."""
    fits = [t for t in TIPS if t.name not in seen and (t.services is None or user.service in t.services) and t.useful(user)]
    return min(fits, key=lambda t: t.services is None, default=None)


async def _user(user_id: int, service: str) -> User:
    from storage.db import database_manager
    from storage.db.repositories.premium import check_if_user_premium
    from storage.db.repositories.saves import get_user_saves_count
    from storage.db.repositories.settings import get_user_settings
    async with database_manager.async_session() as session:
        return User(
            await get_user_settings(session, user_id), service,
            await check_if_user_premium(session, user_id), bool(await get_user_saves_count(session, user_id)),
        )


class TipsMiddleware(BaseMiddleware):
    """After a service handler has finished without an error, playlists included."""

    def __init__(self, service: str):
        self.service = service

    async def __call__(self, handler, event, data):
        result = await handler(event, data)
        if event.from_user and not instead_of_download.get():  # following a playlist downloads nothing
            await maybe_tip(event, event.from_user.id, data.get("i18n"), self.service)
        return result
