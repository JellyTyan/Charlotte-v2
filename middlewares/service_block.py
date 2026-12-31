import logging
import re
from aiogram import BaseMiddleware
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import TelegramObject, Message
from typing import Callable, Dict, Any, Awaitable
from storage.db.crud import get_chat_settings, get_global_settings, get_user_settings, remember_bot_status
from models.settings import ChatSettingsJson
from sqlalchemy.ext.asyncio import AsyncSession

from storage.cache.redis_client import cache_get
from utils.progress import current_context

logger = logging.getLogger(__name__)

# Names of the service routers (modules/services/*/handler.py), in the order of the admin menu.
SERVICES = (
    "applemusic", "douyin", "deezer", "instagram", "pinterest", "pixiv", "reddit",
    "soundcloud", "spotify", "tiktok", "twitter", "youtube", "ytmusic",
)

# Hundreds of songs: private chats only, a group is not flooded because someone shared an artist.
ARTIST_LINK = re.compile(r"(?:open\.spotify|music\.apple|deezer)\.com/(?:[\w-]+/)?artist/")


async def bot_can_post(event: Message, session: AsyncSession) -> bool:
    """False if the bot is muted in this group: downloading would only end in a pile of failed sends.
    Usually answered from the cache that my_chat_member events keep fresh (handlers/membership.py);
    on a miss asks Telegram and stores the answer in `chats` too. On any API error assume it can."""
    cached = await cache_get(f"bot_can_post:{event.chat.id}")
    if cached is not None:
        return cached["ok"]
    await session.commit()  # Do not keep the settings read transaction during Telegram I/O.
    try:
        me = await event.bot.me()
        member = await event.bot.get_chat_member(event.chat.id, me.id)
    except Exception:
        return True
    ok = await remember_bot_status(session, event.chat.id, member, owner_id=event.from_user.id if event.from_user else 0)
    await session.commit()  # the muted path returns before any handler would commit
    return ok


class ServiceBlockMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        if not isinstance(event, Message) or not event.text:
            return await handler(event, data)

        # The router that matched the link knows the service: no second list of domains to keep in step.
        router = data.get("event_router")
        service = router.name if router and router.name in SERVICES and "://" in event.text else None
        if service and event.chat.id < 0 and ARTIST_LINK.search(event.text):
            return
        settings = None
        session = data.get("db_session")
        if service and session:
            # Check group posting permissions before sending any service notice.
            if event.chat.id < 0 and not await bot_can_post(event, session):
                return

            # Blocked globally by the admin: tell the user, otherwise the bot looks broken
            global_settings = await get_global_settings(session)
            if service in global_settings.get("blocked_services", []):
                await session.commit()
                i18n = data.get("i18n")
                if i18n:
                    try:
                        await event.reply(i18n.get("service-disabled"))
                    except TelegramBadRequest as exc:
                        # Permissions may have changed since the cached membership check.
                        if event.chat.id >= 0 or "not enough rights to send text messages to the chat" not in str(exc).lower():
                            raise
                        logger.debug("Cannot send disabled-service notice in chat %s: %s", event.chat.id, exc)
                return

            if event.chat.id < 0:
                settings = await get_chat_settings(session, event.chat.id)
                if isinstance(settings, ChatSettingsJson) and service in settings.profile.blocked_services:
                    return
            elif event.from_user:
                settings = await get_user_settings(session, event.from_user.id)

            await session.commit()

            # "links in text" off: react only to messages that are just a link
            if settings and not settings.profile.detect_links_anywhere and len(event.text.split()) > 1:
                return
        
        if data.get("i18n"):
            current_context.set((event, data["i18n"]))
        return await handler(event, data)
