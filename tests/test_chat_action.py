import asyncio
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock

from aiogram.exceptions import TelegramRetryAfter

from utils import chat_action
from utils.chat_action import ChatActionSender


class ChatActionTests(unittest.IsolatedAsyncioTestCase):
    async def run_many(self, **kwargs):
        bot = NS(id=1, send_chat_action=AsyncMock(**kwargs))
        async def one():
            async with ChatActionSender(bot=bot, chat_id=5, interval=0.6):
                await asyncio.sleep(0.05)
        await asyncio.gather(*(one() for _ in range(10)))
        return bot.send_chat_action.await_count

    async def test_ten_downloads_send_one_status(self):
        chat_action._next_send.clear()
        self.assertEqual(await self.run_many(), 1)

    async def test_flood_limit_is_respected(self):
        chat_action._next_send.clear()
        self.assertEqual(await self.run_many(side_effect=TelegramRetryAfter(NS(), 'Flood', 30)), 1)
        self.assertEqual(await self.run_many(), 0)
