"""Delivered files reach the cache channel later, one by one, and survive a restart."""
import asyncio
import json
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

from aiogram.exceptions import TelegramBadRequest

from models.media import MediaContent, MediaType
from senders import dump_queue


class Redis:
    def __init__(self):
        self.jobs = []

    async def rpush(self, key, *values):
        self.jobs += values

    async def lindex(self, key, index):
        return self.jobs[0] if self.jobs else None

    async def lpop(self, key):
        self.jobs.pop(0)


class DumpQueueTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.redis = Redis()
        self.enterContext(patch.object(dump_queue.redis_module, 'redis_client', self.redis))
        self.enterContext(patch.object(dump_queue.Config, 'instance', lambda: NS(DUMP_CHANNEL_ID=-100)))

    async def run_loop(self, copy, rounds):
        with patch.object(dump_queue.asyncio, 'sleep', AsyncMock(side_effect=[None] * rounds + [asyncio.CancelledError()])), \
             patch.object(dump_queue, 'copy', copy), self.assertRaises(asyncio.CancelledError):
            await dump_queue.dump_queue_loop('bot')

    async def test_everything_new_is_queued_and_copied_in_order(self):
        files = dump_queue.new_files([
            MediaContent(MediaType.PHOTO, telegram_file_id='p'),
            MediaContent(MediaType.GIF, telegram_document_file_id='raw'),
            MediaContent(MediaType.AUDIO, telegram_file_id='a', full_cover_file_id='cover')])
        await dump_queue.push('key', files)
        copy = AsyncMock()
        await self.run_loop(copy, 5)
        self.assertEqual([c.args[1:] for c in copy.await_args_list],
                         [('key', 'photo', 'p'), ('key', 'document', 'raw'), ('key', 'audio', 'a'), ('key', 'document', 'cover')])
        self.assertEqual(self.redis.jobs, [])

    async def test_failed_copy_stays_until_the_tries_are_over(self):
        self.redis.jobs = [json.dumps(['key', 'photo', 'p'])]
        copy = AsyncMock(side_effect=OSError('no network'))
        await self.run_loop(copy, 7)
        self.assertEqual(len(self.redis.jobs), 1)
        with self.assertLogs(dump_queue.logger, 'ERROR'):
            await self.run_loop(copy, 10)
        self.assertEqual(self.redis.jobs, [])

    async def test_row_gets_the_file_of_the_channel(self):
        db = NS(async_session=lambda: AsyncMock())
        bot = NS(send_photo=AsyncMock(return_value=NS(photo=[NS(file_id='small'), NS(file_id='new')])))
        with patch('storage.db.database_manager', db), \
             patch('storage.db.repositories.media.replace_file_id', AsyncMock()) as replace, \
             patch('storage.db.repositories.media.delete_media_cache', AsyncMock()) as delete, \
             patch('senders.retry._redis_module', NS(redis_client=None)):
            await dump_queue.copy(bot, 'key', 'photo', 'old')
            self.assertEqual(replace.await_args.args[1:], ('key', 'old', 'new'))
            self.assertEqual(bot.send_photo.await_args.kwargs['chat_id'], -100)
            bot.send_photo.side_effect = TelegramBadRequest(None, 'chat not found')
            await dump_queue.copy(bot, 'key', 'photo', 'old')
            delete.assert_not_awaited()
            bot.send_photo.side_effect = TelegramBadRequest(None, 'wrong file identifier/HTTP URL specified')
            await dump_queue.copy(bot, 'key', 'photo', 'old')
            delete.assert_awaited_once()
