import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from aiogram.types import Message, User, Chat, Audio

from utils.message_context import store_purge_key, resolve_purge_key
from handlers.report import report_command_handler
from core.config import Config


class TestReportHandler(unittest.IsolatedAsyncioTestCase):
    async def test_purge_key_direct(self):
        # Short key (< 48 bytes) should use direct encoding "d:..."
        key = "SC_2047956008:default"
        token = await store_purge_key(key)
        self.assertTrue(token.startswith("d:"))
        resolved = await resolve_purge_key(token)
        self.assertEqual(resolved, key)

    async def test_report_without_reply(self):
        msg = AsyncMock(spec=Message)
        msg.reply_to_message = None
        msg.reply = AsyncMock()

        bot = AsyncMock()
        cfg = MagicMock(spec=Config)
        db_session = AsyncMock()

        await report_command_handler(msg, bot, cfg, db_session, i18n=None)
        msg.reply.assert_called_once()
        self.assertIn("ответ", msg.reply.call_args[0][0])

    async def test_report_with_non_bot_reply(self):
        bot_info = MagicMock(id=999)
        bot = AsyncMock()
        bot.get_me = AsyncMock(return_value=bot_info)

        msg = AsyncMock(spec=Message)
        reply = AsyncMock(spec=Message)
        reply.from_user = MagicMock(id=123)  # Not the bot
        msg.reply_to_message = reply
        msg.reply = AsyncMock()

        cfg = MagicMock(spec=Config)
        db_session = AsyncMock()

        await report_command_handler(msg, bot, cfg, db_session, i18n=None)
        msg.reply.assert_called_once()
        self.assertIn("только в ответ на сообщение от меня", msg.reply.call_args[0][0])

    async def test_report_valid_audio_reply(self):
        bot_info = MagicMock(id=999)
        bot = AsyncMock()
        bot.get_me = AsyncMock(return_value=bot_info)
        bot.send_message = AsyncMock()

        cfg = MagicMock(spec=Config)
        cfg.ADMIN_ID = 7777777

        reporter = MagicMock(spec=User)
        reporter.id = 1111111
        reporter.username = "testuser"
        reporter.full_name = "Test User"

        msg = AsyncMock(spec=Message)
        msg.from_user = reporter
        msg.chat = MagicMock(spec=Chat, type="private", id=1111111)
        msg.text = "/report preview only plays 30 seconds"
        msg.reply = AsyncMock()

        reply = AsyncMock(spec=Message)
        reply.from_user = MagicMock(id=999)
        reply.chat = MagicMock(id=1111111)
        reply.message_id = 555
        reply.audio = MagicMock(
            spec=Audio,
            file_id="audio_file_id_123",
            title="Burning Effigies",
            performer="Tigercub",
            duration=30
        )
        reply.video = None
        reply.document = None
        reply.photo = None
        reply.animation = None
        reply.text = None
        reply.caption = None
        reply.reply_to_message = None

        msg.reply_to_message = reply

        db_session = AsyncMock()

        with patch("handlers.report.get_message_context", new_callable=AsyncMock) as mock_ctx, \
             patch("handlers.report.get_media_cache_entry_by_file_id", new_callable=AsyncMock) as mock_db:

            mock_ctx.return_value = {
                "original_url": "https://on.soundcloud.com/4hAnhLmj3YzWKRXIfA",
                "service": "soundcloud",
                "cache_key": "SC_2047956008:default"
            }
            from models.media_cache import MediaCacheDTO, CacheMetadata
            dto = MediaCacheDTO(
                cache_key="SC_2047956008:default",
                platform="soundcloud",
                media_type="audio",
                telegram_file_id="audio_file_id_123",
                data=CacheMetadata(title="Burning Effigies", author="Tigercub")
            )
            mock_db.return_value = (42, dto)

            await report_command_handler(msg, bot, cfg, db_session, i18n=None)

            # Check admin received report
            bot.send_message.assert_called_once()
            call_args = bot.send_message.call_args
            admin_id = call_args[0][0]
            admin_text = call_args[0][1]

            self.assertEqual(admin_id, 7777777)
            self.assertIn("Репорт по контенту", admin_text)
            self.assertIn("preview only plays 30 seconds", admin_text)
            self.assertIn("@testuser", admin_text)
            self.assertIn("soundcloud", admin_text)
            self.assertIn("SC_2047956008:default", admin_text)
            self.assertIn("#42", admin_text)
            self.assertIn("Tigercub — Burning Effigies", admin_text)

            # Check user received confirmation
            msg.reply.assert_called_once()
            self.assertIn("Спасибо за репорт", msg.reply.call_args[0][0])

    async def test_admin_purge_cache(self):
        from handlers.admin import admin_purge_cache_handler
        from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

        cb = AsyncMock(spec=CallbackQuery)
        cb.data = "purge_cache:d:test_cache_key_123"
        cb.answer = AsyncMock()

        orig_kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🗑 Очистить кэш", callback_data="purge_cache:d:test_cache_key_123")
        ]])
        msg = AsyncMock(spec=Message)
        msg.reply_markup = orig_kb
        msg.edit_reply_markup = AsyncMock()
        cb.message = msg

        db_session = AsyncMock()

        with patch("handlers.admin_panel.maintenance.delete_media_cache", new_callable=AsyncMock) as mock_del:
            mock_del.return_value = True
            await admin_purge_cache_handler(cb, db_session)

            mock_del.assert_called_once_with(db_session, "test_cache_key_123")
            cb.answer.assert_called_once()
            self.assertIn("удалён", cb.answer.call_args[0][0])
            msg.edit_reply_markup.assert_called_once()
            new_kb = msg.edit_reply_markup.call_args[1]["reply_markup"]
            self.assertEqual(new_kb.inline_keyboard[0][0].text, "✅ Кэш очищен")


if __name__ == "__main__":
    unittest.main()

