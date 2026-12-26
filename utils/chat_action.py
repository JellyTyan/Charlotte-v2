"""ChatActionSender for many downloads at once: one status per chat, never an error."""
import time

from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter
from aiogram.utils.chat_action import ChatActionSender as AiogramChatActionSender

_next_send: dict[int | str, float] = {}


class ChatActionSender(AiogramChatActionSender):
    async def _worker(self) -> None:
        try:
            await self._wait(self.initial_sleep)
            while not self._close_event.is_set():
                now = time.monotonic()
                if now >= _next_send.get(self.chat_id, 0):
                    _next_send[self.chat_id] = now + self.interval - 0.5
                    try:
                        await self.bot.send_chat_action(
                            chat_id=self.chat_id, action=self.action, message_thread_id=self.message_thread_id,
                            business_connection_id=self.business_connection_id,
                        )
                    except TelegramRetryAfter as e:
                        _next_send[self.chat_id] = now + e.retry_after
                    except TelegramAPIError:
                        pass  # decoration only
                await self._wait(self.interval)
        finally:
            if _next_send.get(self.chat_id, 0) <= time.monotonic():
                _next_send.pop(self.chat_id, None)
            self._closed_event.set()
