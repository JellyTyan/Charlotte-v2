"""A video is uploaded once, in the requested format, and converted from Telegram later."""
import io
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

from models.errors import BotError
from models.media import MediaContent, MediaType
from tests.test_media_sender import Action, BadRequest, m, sent


def video(**kwargs):
    return MediaContent(MediaType.VIDEO, filename='a.mp4', **kwargs)


class VideoFormatTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.cache = m.media_cache.MediaCache(m.telegram_sender.TelegramSender(Action))
        self.bot = NS(send_video=AsyncMock(return_value=sent('video', 'v')),
                      send_document=AsyncMock(return_value=sent('document', 'd')),
                      download=AsyncMock(return_value=io.BytesIO(b'same bytes')),
                      get_file=AsyncMock(return_value=NS(file_path='/var/lib/telegram-bot-api/x/videos/file_1.mp4')))
        sleep = patch.object(m.media_cache.asyncio, 'sleep', AsyncMock())
        sleep.start()
        self.addCleanup(sleep.stop)

    async def test_uploaded_once_in_requested_format(self):
        for as_document, ids in ((False, ('v', None)), (True, (None, 'd'))):
            self.bot.send_video.reset_mock()
            self.bot.send_document.reset_mock()
            item = video(content=b'video')
            self.assertTrue(await self.cache.dump(self.bot, [item], as_document))
            self.assertEqual((item.telegram_file_id, item.telegram_document_file_id), ids)
            self.assertEqual(self.bot.send_video.await_count + self.bot.send_document.await_count, 1)

    async def test_other_format_is_made_from_telegram(self):
        item = video(telegram_file_id='v')
        self.assertTrue(await self.cache.restore(self.bot, [item], True))
        self.assertEqual((item.telegram_file_id, item.telegram_document_file_id), ('v', 'd'))
        self.assertEqual(self.bot.send_document.await_args.kwargs['document'].data, b'same bytes')
        # Both formats are known now: nothing is uploaded again.
        self.assertTrue(await self.cache.restore(self.bot, [item], False))
        self.bot.send_video.assert_not_awaited()

        item = video(telegram_document_file_id='d')
        self.assertTrue(await self.cache.restore(self.bot, [item], False))
        self.assertEqual(item.telegram_file_id, 'v')

    async def test_local_api_reads_its_own_disk(self):
        with patch.object(m.media_files, '_IS_LOCAL_API', True):
            self.assertTrue(await self.cache.restore(self.bot, [video(telegram_file_id='v')], True))
        self.bot.download.assert_not_awaited()
        self.assertEqual(self.bot.send_document.await_args.kwargs['document'],
                         'file:///var/lib/telegram-bot-api/x/videos/file_1.mp4')

    async def test_failed_conversion_asks_for_a_new_download(self):
        self.bot.download.side_effect = BadRequest('file is too big')
        item = video(telegram_file_id='v')
        self.assertFalse(await self.cache.restore(self.bot, [item], True))
        self.assertIsNone(item.telegram_document_file_id)

    async def test_photos_are_left_alone(self):
        photo = MediaContent(MediaType.PHOTO, telegram_file_id='p')
        self.assertTrue(await self.cache.restore(self.bot, [photo], True))
        self.bot.download.assert_not_awaited()

    async def test_input_falls_back_to_the_known_format(self):
        self.assertEqual(m.media_files.get_input_media(video(telegram_file_id='v'), True), 'v')
        with self.assertRaises(BotError):
            m.media_files.get_input_media(video(), True)
