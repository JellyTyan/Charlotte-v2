import asyncio
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject
from core.config import settings

# Both administrative routers share the lock. Charlotte runs one bot process.
_admin_lock = asyncio.Lock()


class AdminMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        config = data.get("config") or settings
        admin_id = getattr(config, "ADMIN_ID", None)
        user = getattr(event, "from_user", None)
        if not user or not admin_id or user.id != admin_id:
            if isinstance(event, CallbackQuery):
                await event.answer("Access denied.", show_alert=True)
            return None

        message = event.message if isinstance(event, CallbackQuery) else event
        chat = getattr(message, "chat", None)
        if not chat or chat.type != "private" or chat.id != user.id:
            if isinstance(event, CallbackQuery):
                await event.answer("Open the admin panel in your private chat.", show_alert=True)
            elif isinstance(event, Message):
                await event.answer("Administrative commands are private-chat only.")
            return None

        async with _admin_lock:
            # State filters run before inner middleware. Do not execute a stale
            # message handler after another admin update consumed its FSM state.
            state = data.get("state")
            if isinstance(event, Message) and state is not None and "raw_state" in data:
                if await state.get_state() != data["raw_state"]:
                    return None
            session = data.get("db_session")
            try:
                result = await handler(event, data)
                if session is not None:
                    await session.commit()
                return result
            except BaseException:
                if session is not None:
                    await session.rollback()
                raise
