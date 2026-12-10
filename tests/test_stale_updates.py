"""Isolated regression tests for the stale-update policy."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

from test_stage1 import load, module


class Update(SimpleNamespace):
    pass


middleware = load("stale_updates_isolated", "middlewares/stale_updates.py", {
    "aiogram": module("aiogram", BaseMiddleware=object),
    "aiogram.types": module("aiogram.types", TelegramObject=object, Update=Update),
})


def message(age, **fields):
    return SimpleNamespace(date=datetime.now(UTC) - timedelta(seconds=age), **fields)


class StaleUpdateTests(unittest.IsolatedAsyncioTestCase):
    async def check_update(self, expected, max_age=60, **fields):
        event = Update(update_id=123, **fields)
        handler = AsyncMock(return_value="handled")
        data = {}
        result = await middleware.StaleUpdatesMiddleware(max_age)(handler, event, data)
        if expected:
            handler.assert_awaited_once_with(event, data)
            self.assertEqual(result, "handled")
        else:
            handler.assert_not_awaited()
            self.assertIsNone(result)

    async def test_old_links_and_commands_are_dropped(self):
        for text in ("https://example.org/video", "/cancel", "/start"):
            with self.subTest(text=text):
                await self.check_update(False, message=message(3600, text=text))

    async def test_fresh_and_future_messages_pass(self):
        for age in (5, -5):
            await self.check_update(True, message=message(age))

    async def test_threshold_is_configurable(self):
        await self.check_update(True, max_age=120, message=message(90))
        await self.check_update(False, max_age=10, message=message(30))

    async def test_old_payments_pass(self):
        for name in ("successful_payment", "refunded_payment"):
            await self.check_update(True, message=message(80000, **{name: object()}))

    async def test_group_migrations_pass(self):
        for name in ("migrate_to_chat_id", "migrate_from_chat_id"):
            await self.check_update(True, message=message(80000, **{name: -123}))

    async def test_non_message_updates_pass(self):
        for name in ("my_chat_member", "chat_member", "pre_checkout_query", "inline_query", "chosen_inline_result"):
            await self.check_update(True, **{name: SimpleNamespace(date=datetime.now(UTC) - timedelta(days=1))})

    async def test_callback_message_age_is_not_click_age(self):
        await self.check_update(True, callback_query=SimpleNamespace(message=message(80000)))

    async def test_edit_date_is_used_for_edited_messages(self):
        for name in ("edited_message", "edited_channel_post", "edited_business_message"):
            await self.check_update(True, **{name: message(3600, edit_date=datetime.now(UTC))})
            await self.check_update(False, **{name: message(3600, edit_date=datetime.now(UTC) - timedelta(seconds=120))})
            await self.check_update(False, **{name: message(3600, edit_date=None)})

    async def test_other_message_updates_are_filtered(self):
        for name in ("channel_post", "business_message"):
            await self.check_update(False, **{name: message(3600)})
            await self.check_update(True, **{name: message(5)})

    async def test_naive_timestamp_is_treated_as_utc(self):
        await self.check_update(False, message=SimpleNamespace(date=(datetime.now(UTC) - timedelta(hours=1)).replace(tzinfo=None)))

    def test_invalid_threshold(self):
        for age in (0, -1):
            with self.assertRaises(ValueError):
                middleware.StaleUpdatesMiddleware(age)
