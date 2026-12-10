import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from core.alert_manager import _format_alert_text, send_admin_alert


class TestAlertManager(unittest.IsolatedAsyncioTestCase):
    def test_format_alert_text(self):
        text = _format_alert_text(
            title="<Critical> Error",
            message="Something & something broke",
            context={"Service": "YouTube", "User ID": "12345"},
            traceback_str="Traceback line 1\nTraceback line 2",
        )
        self.assertIn("&lt;Critical&gt; Error", text)
        self.assertIn("Something &amp; something broke", text)
        self.assertIn("<b>Service:</b> <code>YouTube</code>", text)
        self.assertIn("Traceback line 2", text)

    def test_format_alert_text_truncation(self):
        long_tb = "A" * 3000
        text = _format_alert_text(title="Error", message="Test", traceback_str=long_tb)
        self.assertIn("...", text)
        # Message should not exceed Telegram limit
        self.assertLess(len(text), 4000)

    @patch("core.alert_manager.settings")
    @patch("core.alert_manager.r_module")
    async def test_send_admin_alert_cooldown(self, mock_r_module, mock_settings):
        mock_settings.ADMIN_ID = 123456789
        mock_redis = AsyncMock()
        mock_r_module.redis_client = mock_redis
        bot = AsyncMock(spec=Bot)

        # First alert: was_set = True -> Alert is sent
        mock_redis.set.return_value = True
        result1 = await send_admin_alert(
            bot=bot,
            title="Service Alert: YouTube",
            message="Download failed",
            alert_key="alert_yt_1",
            cooldown_seconds=300,
        )
        self.assertTrue(result1)
        bot.send_message.assert_awaited_once()

        # Second alert within cooldown: was_set = False -> Alert throttled
        bot.send_message.reset_mock()
        mock_redis.set.return_value = False
        result2 = await send_admin_alert(
            bot=bot,
            title="Service Alert: YouTube",
            message="Download failed",
            alert_key="alert_yt_1",
            cooldown_seconds=300,
        )
        self.assertFalse(result2)
        bot.send_message.assert_not_called()
        mock_redis.incr.assert_awaited_once_with("alert_suppressed:alert_yt_1")

    @patch("core.alert_manager.settings")
    async def test_send_admin_alert_no_admin_id(self, mock_settings):
        mock_settings.ADMIN_ID = None
        bot = AsyncMock(spec=Bot)
        res = await send_admin_alert(bot, "Title", "Msg")
        self.assertFalse(res)
        bot.send_message.assert_not_called()

    @patch("core.alert_manager.settings")
    @patch("core.alert_manager.r_module")
    async def test_send_admin_alert_telegram_error_handled(self, mock_r_module, mock_settings):
        mock_settings.ADMIN_ID = 123456789
        mock_r_module.redis_client = None
        bot = AsyncMock(spec=Bot)
        bot.send_message.side_effect = TelegramAPIError(method=MagicMock(), message="Chat not found")

        res = await send_admin_alert(bot, "Title", "Msg")
        self.assertFalse(res)


if __name__ == "__main__":
    unittest.main()
