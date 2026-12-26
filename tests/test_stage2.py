"""Isolated Stage 2 regressions. Real DB concurrency is covered separately."""
import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock
from sqlalchemy.dialects import postgresql
from models.errors import BotError, ErrorCode
from test_stage1 import crud, db_models, load, module, manager_module, patched_modules, cache

paths = load('stage2_media_paths', 'utils/media_paths.py', {})


class QueueTests(unittest.IsolatedAsyncioTestCase):
    async def test_per_user_and_total_admission_and_release(self):
        tm = manager_module.TaskManager(max_active=1, max_pending=1, max_per_user=1)
        ready = asyncio.Event()
        stop = asyncio.Event()
        async def hold(user_id):
            async with tm.download_scope(user_id):
                ready.set()
                await stop.wait()
        first = asyncio.create_task(hold(1))
        await ready.wait()
        second = None
        try:
            with self.assertRaises(manager_module.DownloadQueueFull):
                async with tm.download_scope(1):
                    self.fail('per-user limit not enforced')
            ready.clear()
            second = asyncio.create_task(hold(2))
            await ready.wait()
            with self.assertRaises(manager_module.DownloadQueueFull):
                async with tm.download_scope(3):
                    self.fail('total limit not enforced')
        finally:
            stop.set()
            await asyncio.gather(first, *([second] if second else []))
        self.assertEqual(tm.metrics_snapshot()["admitted"], 0)
        async with tm.download_scope(3) as scope:
            async with tm.download_scope(3) as nested:
                self.assertIs(scope, nested)
                self.assertEqual(tm.metrics_snapshot()["admitted"], 1)
        self.assertEqual(tm.metrics_snapshot()["admitted"], 0)

    async def test_links_sent_together_wait_and_download_one_by_one(self):
        tm = manager_module.TaskManager()
        active, peak, done = 0, 0, []
        async def download(i):
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0)
            active -= 1
            done.append(i)
        results = await asyncio.gather(*(tm.run_download(1, 'url', download(i)) for i in range(11)), return_exceptions=True)
        self.assertEqual((done, peak), (list(range(10)), 1))
        self.assertIsInstance(results[10], manager_module.DownloadQueueFull)

    async def test_rejected_legacy_coroutine_is_closed(self):
        tm = manager_module.TaskManager(max_active=1, max_pending=0, max_per_user=1)
        ready = asyncio.Event()
        async def active():
            ready.set()
            await asyncio.Event().wait()
        async def rejected():
            self.fail('rejected coroutine executed')
        task = asyncio.create_task(tm.run_download(1, 'url', active()))
        await ready.wait()
        coro = rejected()
        try:
            with self.assertRaises(BotError) as ctx:
                await tm.run_download(2, 'url', coro)
            self.assertEqual(ctx.exception.code, ErrorCode.QUEUE_FULL)
            self.assertIsNone(coro.cr_frame)
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        self.assertEqual(tm.metrics_snapshot()["admitted"], 0)


class DatabaseTests(unittest.IsolatedAsyncioTestCase):
    async def test_user_insert_does_not_publish_uncommitted_state(self):
        session = AsyncMock()
        row = object()
        result = Mock()
        result.scalar_one_or_none.side_effect = [None, row]
        session.execute.return_value = result
        cache.cache_set.reset_mock()
        with patched_modules({'stage1_db.models': db_models}):
            self.assertEqual(await crud.create_user(session, 42), (row, True))
            sql = str(session.execute.await_args.args[0].compile(dialect=postgresql.dialect()))
        self.assertIn('ON CONFLICT (user_id) DO NOTHING', sql)
        self.assertIn('RETURNING', sql)
        cache.cache_set.assert_not_awaited()
        session.commit.assert_not_awaited()

    async def test_user_reads_do_not_use_stale_redis(self):
        session = AsyncMock()
        row = object()
        result = Mock()
        result.scalar_one_or_none.return_value = row
        session.execute.return_value = result
        cache.cache_get.reset_mock()
        with patched_modules({'stage1_db.models': db_models}):
            self.assertIs(await crud.get_user(session, 42, for_update=True), row)
            sql = str(session.execute.await_args.args[0].compile(dialect=postgresql.dialect()))
        self.assertIn('FOR UPDATE', sql)
        cache.cache_get.assert_not_awaited()

    def test_merge_preserves_unknown_settings(self):
        old = {'premium_expired_notified': False, 'profile': {'language': 'en', 'future': 9}, 'list': [1, 2]}
        self.assertEqual(crud.merge_settings(old, {'profile': {'language': 'ru'}, 'list': [3]}),
                         {'premium_expired_notified': False, 'profile': {'language': 'ru', 'future': 9}, 'list': [3]})
        self.assertEqual(old['profile']['language'], 'en')


class PathTests(unittest.TestCase):
    def test_path_escape_symlink_directory_and_fifo(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / 'temp'
            root.mkdir()
            valid = root / 'media.mp4'
            valid.write_bytes(b'fixture')
            outside = root.parent / 'secret'
            outside.write_text('fixture')
            link = root / 'link'
            link.symlink_to(outside)
            sub = root / 'sub'
            sub.symlink_to(root.parent, target_is_directory=True)
            fifo = root / 'fifo'
            os.mkfifo(fifo)
            self.assertEqual(paths.checked_media_path(valid, root), valid)
            for path in (outside, root, root / '..' / 'secret', link, sub / 'secret', fifo):
                with self.subTest(path=path), self.assertRaises(BotError):
                    paths.checked_media_path(path, root)


class Message:
    def __init__(self, *, payment=None, text='link'):
        self.from_user = Mock(id=42)
        self.successful_payment = payment
        self.text = text


class RedisError(Exception):
    pass


redis_client = Mock()
rate_module = load('stage2_rate_limiter', 'middlewares/rate_limiter.py', {
    'aiogram': module('aiogram', BaseMiddleware=object),
    'aiogram.types': module('aiogram.types', Message=Message),
    'redis.exceptions': module('redis.exceptions', RedisError=RedisError),
    'core.config': module('core.config', settings=Mock(ADMIN_ID=1)),
    'storage.cache': module('storage.cache', redis_client=redis_client),
})


class RateTests(unittest.IsolatedAsyncioTestCase):
    async def test_atomic_limit_and_single_warning(self):
        client = AsyncMock()
        redis_client.redis_client = client
        client.eval.return_value = [11, 23]
        client.set.side_effect = [True, None]
        send = AsyncMock()
        handler = AsyncMock()
        with patched_modules({'utils.ephemeral': module('utils.ephemeral', send_smart_message=send)}):
            limiter = rate_module.RateLimiter()
            await limiter(handler, Message(), {})
            await limiter(handler, Message(), {})
        self.assertEqual(client.eval.await_count, 2)
        client.eval.assert_awaited_with(rate_module.RATE_LIMIT_SCRIPT, 1, 'rate_limit:requests:42', 60)
        client.set.assert_awaited_with('rate_limit:notified:42', '1', ex=23, nx=True)
        send.assert_awaited_once()
        handler.assert_not_awaited()

    async def test_redis_failure_and_payment_bypass(self):
        client = AsyncMock()
        redis_client.redis_client = client
        client.eval.side_effect = RedisError('fixture')
        handler = AsyncMock(return_value='ok')
        limiter = rate_module.RateLimiter()
        self.assertEqual(await limiter(handler, Message(payment=object()), {}), 'ok')
        self.assertEqual(await limiter(handler, Message(text='/cancel'), {}), 'ok')
        client.eval.assert_not_awaited()
        self.assertEqual(await limiter(handler, Message(), {}), 'ok')
        client.eval.assert_awaited_once()
