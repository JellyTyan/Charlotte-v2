"""Core transport and scheduler contracts, without a running backend."""
import asyncio
import json
import unittest
from unittest.mock import AsyncMock, Mock, patch

import httpx

from core.metrics import metrics
from models.errors import BotError, ErrorCode
from models.service_list import Services
from test_stage1 import manager_module, module, patched_modules, task_modules


core = task_modules['core_client']


def cache_modules(media=None, bot=None):
    return {'storage.cache.redis_client': module('storage.cache.redis_client',
                                                media_redis_client=media, redis_client=bot)}


class CoreContractTests(unittest.IsolatedAsyncioTestCase):
    def test_compatibility_exports_and_terminal_envelopes(self):
        results = task_modules['core_results']
        self.assertIs(manager_module.handle_task_result, results.handle_task_result)
        self.assertIs(manager_module.resolve_url, core.resolve_url)
        self.assertIs(manager_module.DownloadQueueFull,
                      task_modules['download_cancellation'].DownloadQueueFull)
        for status in ('completed', 'success', 'done'):
            data = {'items': [], 'extra_field': 42}
            self.assertIs(manager_module.handle_task_result({'status': status, 'data': data},
                                                            'url', Services.YOUTUBE), data)
        bare = {'items': [], 'future_field': 'preserved'}
        self.assertIs(manager_module.handle_task_result(bare, 'url', Services.YOUTUBE), bare)

    def test_error_contract(self):
        for error, code, critical in [('auth_expired', ErrorCode.AUTH_EXPIRED, True),
                                       ('not_found', ErrorCode.NOT_FOUND, False),
                                       ('future_error', ErrorCode.INTERNAL_ERROR, False)]:
            with self.subTest(error=error), self.assertRaises(BotError) as ctx:
                manager_module.handle_task_result({'status': 'failed', 'error': error}, 'url', Services.SPOTIFY)
            self.assertEqual(ctx.exception.code, code)
            self.assertEqual(ctx.exception.critical, critical)
            self.assertEqual(ctx.exception.url, 'url')
            self.assertEqual(ctx.exception.service, Services.SPOTIFY)

    async def test_lossless_routing_second_redis_and_metrics(self):
        tm = manager_module.TaskManager()
        first = Mock(get=AsyncMock(return_value=None))
        data = {'items': [{'future': 'value'}]}
        second = Mock(get=AsyncMock(return_value=json.dumps({'status': 'done', 'data': data})))
        calls = []
        def respond(request):
            calls.append((request.url.host, request.url.path, json.loads(request.content)))
            return httpx.Response(202, json={'task_id': 'job'})
        key = ('charlotte_core_operation_duration_seconds',
               (('backend', 'lossless'), ('outcome', 'success'), ('service', 'Spotify')))
        before = metrics.histograms.get(key, ([0], 0))[0][-1]
        progress = Mock(close=AsyncMock())
        with patched_modules(cache_modules(first, second)), patch.object(core.StatusMessage, 'from_context', return_value=progress):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                result = await tm.run_media_download(1, 'url', Services.SPOTIFY, {'url': 'url'}, client,
                                                     base_url='http://lossless/')
        self.assertEqual(result, data)
        self.assertEqual(calls, [('lossless', '/enqueue', {'url': 'url'})])
        first.get.assert_awaited_once_with('lossless:result:job')
        second.get.assert_awaited_once_with('lossless:result:job')
        progress.close.assert_awaited_once()
        self.assertEqual(metrics.histograms[key][0][-1], before + 1)
        self.assertEqual(tm.metrics_snapshot()['admitted'], 0)

    async def test_http_fallback_reports_progress_and_keeps_custom_prefix(self):
        tm = manager_module.TaskManager()
        cache = Mock(get=AsyncMock(side_effect=OSError('Redis unavailable')))
        progress = Mock(update=AsyncMock(), close=AsyncMock())
        replies = iter([{'status': 'active', 'stage': 'downloading', 'attempt': 1, 'reason': None},
                        {'status': 'done', 'data': {'items': []}}])
        paths = []
        def respond(request):
            paths.append(request.url.path)
            if request.url.path == '/enqueue':
                return httpx.Response(200, json={'task_id': 'job'})
            return httpx.Response(200, json=next(replies))
        # Short-circuit only the polling timer, not the scheduler or transport.
        async def fast_wait(awaitable, timeout):
            awaitable.close()
            raise TimeoutError
        real_wait = core.wait_for_media_task
        async def poll(**kwargs):
            return await real_wait(**kwargs, status_timeout=0)
        with patched_modules(cache_modules(cache)), patch.object(core.StatusMessage, 'from_context', return_value=progress), \
             patch.object(core, 'wait_for_media_task', side_effect=poll), patch.object(core.asyncio, 'wait_for', side_effect=fast_wait):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                self.assertEqual(await tm.run_media_download(1, 'url', Services.YOUTUBE, {}, client,
                                                            result_prefix='custom:'), {'items': []})
        self.assertEqual(paths, ['/enqueue', '/status/job', '/status/job'])
        self.assertEqual(cache.get.await_count, 2)
        cache.get.assert_awaited_with('custom:job')
        progress.update.assert_any_await('downloading', 1, None)
        progress.close.assert_awaited_once()

    async def test_status_failure_limit_cancels_remote_task(self):
        calls = []
        def respond(request):
            calls.append(request.url.path)
            return httpx.Response(503 if request.method == 'GET' else 200)
        with patched_modules(cache_modules()), patch.object(core.asyncio, 'sleep', new=AsyncMock()):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                with self.assertRaises(BotError) as ctx:
                    await manager_module.wait_for_media_task('job', 'url', Services.YOUTUBE, 1, client,
                                                            max_status_failures=2)
        self.assertEqual(ctx.exception.code, ErrorCode.INTERNAL_ERROR)
        self.assertEqual(calls, ['/status/job', '/status/job', '/cancel/job'])

    async def test_external_cancel_after_enqueue_closes_progress(self):
        tm = manager_module.TaskManager()
        polling = asyncio.Event()
        async def get_result(key):
            polling.set()
            await asyncio.Event().wait()
        cache = Mock(get=AsyncMock(side_effect=get_result))
        progress = Mock(close=AsyncMock())
        paths = []
        def respond(request):
            paths.append(request.url.path)
            return httpx.Response(200, json={'task_id': 'job'})
        with patched_modules(cache_modules(cache)), patch.object(core.StatusMessage, 'from_context', return_value=progress):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                task = asyncio.create_task(tm.run_media_download(1, 'url', Services.YOUTUBE, {}, client))
                try:
                    await asyncio.wait_for(polling.wait(), 1)
                finally:
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):
                        await task
        self.assertEqual(paths, ['/enqueue', '/cancel/job'])
        progress.close.assert_awaited_once()
        self.assertEqual(tm.metrics_snapshot()['admitted'], 0)
        self.assertEqual(tm.metrics_snapshot()['active'], 0)
        self.assertFalse(tm.is_user_busy(1))

    async def test_invalid_enqueue_does_not_poll_or_cancel_unknown_id(self):
        for response in [httpx.Response(503, text='down'), httpx.Response(202, json={}),
                         httpx.Response(202, text='not json'), httpx.Response(202, json=[]),
                         httpx.Response(202, json={'task_id': 123})]:
            with self.subTest(status=response.status_code):
                tm = manager_module.TaskManager()
                client = Mock(post=AsyncMock(return_value=response))
                with self.assertRaises(BotError) as ctx:
                    await tm.run_media_download(1, 'url', Services.YOUTUBE, {}, client)
                self.assertEqual(ctx.exception.code, ErrorCode.INTERNAL_ERROR)
                client.post.assert_awaited_once_with('http://core/enqueue', json={}, timeout=15.0)
                self.assertEqual(tm.metrics_snapshot()['active'], 0)
                self.assertEqual(tm.metrics_snapshot()['admitted'], 0)

    async def test_scheduled_then_success_and_archived(self):
        for terminal, expected in [({'status': 'completed', 'data': {'audio_path': '/app/storage/temp/a.mp3'}}, None),
                                   ({'status': 'archived'}, ErrorCode.INTERNAL_ERROR),
                                   ({'status': 'completed'}, ErrorCode.INTERNAL_ERROR)]:
            with self.subTest(terminal=terminal):
                responses = iter([{'status': 'scheduled'}, {'status': 'aggregating'}, terminal])
                calls = []
                def respond(request):
                    calls.append(request.url.path)
                    return httpx.Response(200, json=next(responses))
                with patched_modules(cache_modules()), patch.object(core.asyncio, 'sleep', new=AsyncMock()):
                    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                        if expected:
                            with self.assertRaises(BotError) as ctx:
                                await core.wait_for_media_task('job', 'url', Services.SPOTIFY, 1, client)
                            self.assertEqual(ctx.exception.code, expected)
                        else:
                            self.assertEqual(await core.wait_for_media_task('job', 'url', Services.SPOTIFY, 1, client), terminal['data'])
                self.assertEqual(calls, ['/status/job'] * 3)

    async def test_incomplete_redis_result_falls_back_to_http(self):
        for invalid in ('{"status":"completed"}', '{"status":"active","items":[]}', '[]', 'not json'):
            with self.subTest(invalid=invalid):
                cache = Mock(get=AsyncMock(return_value=invalid))
                with patched_modules(cache_modules(cache)), patch.object(core.asyncio, 'sleep', new=AsyncMock()):
                    async with httpx.AsyncClient(transport=httpx.MockTransport(lambda req: httpx.Response(200, json={'status': 'completed', 'data': {'items': []}}))) as client:
                        self.assertEqual(await core.wait_for_media_task('job', 'url', Services.YOUTUBE, 1, client, status_timeout=0), {'items': []})

    async def test_redis_stall_is_bounded(self):
        async def stall(key):
            await asyncio.Event().wait()
        cache = Mock(get=AsyncMock(side_effect=stall))
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda req: httpx.Response(200, json={'status': 'done', 'data': {'items': []}}))) as client:
            with patched_modules(cache_modules(cache)), patch.object(core.asyncio, 'sleep', new=AsyncMock()):
                self.assertEqual(await asyncio.wait_for(core.wait_for_media_task('job', 'url', Services.YOUTUBE, 1, client, status_timeout=0), timeout=3), {'items': []})

    async def test_resolve_cache_hit_success_and_failed_resolution(self):
        cache = Mock(get=AsyncMock(side_effect=['cached', None, None]), set=AsyncMock())
        with patched_modules(cache_modules(bot=cache)):
            client = AsyncMock()
            client.post.side_effect = [httpx.Response(200, json={'url': 'resolved'}, request=httpx.Request('POST', 'http://core/resolve')),
                                       httpx.ConnectError('down')]
            self.assertEqual(await manager_module.resolve_url(client, 'short'), 'cached')
            client.post.assert_not_awaited()
            self.assertEqual(await manager_module.resolve_url(client, 'short'), 'resolved')
            self.assertEqual(await manager_module.resolve_url(client, 'short'), 'short')
        cache.set.assert_awaited_once_with(cache.get.await_args.args[0], 'resolved', ex=3600)
        self.assertEqual(client.post.await_count, 2)


class ScopeTests(unittest.IsolatedAsyncioTestCase):
    async def test_nested_different_user_scope_and_idempotent_cancel_metric(self):
        tm = manager_module.TaskManager()
        metric = ('charlotte_download_cancel_requested_total', ())
        before = metrics.counters[metric]
        async with tm.download_scope(1) as outer:
            async with tm.download_scope(2) as inner:
                self.assertIsNot(outer, inner)
                self.assertTrue(tm.is_user_busy(1))
                self.assertTrue(await tm.cancel_user(1))
                self.assertTrue(await tm.cancel_user(1))
                self.assertFalse(tm.is_cancelled(1))  # current context is user 2
                self.assertFalse(inner.cancelled.is_set())
            self.assertTrue(tm.is_user_cancelled(1))
        self.assertFalse(tm.is_user_busy(1))
        self.assertEqual(metrics.counters[metric], before + 1)
        async with tm.download_scope(1) as new:
            self.assertFalse(new.cancelled.is_set())

    def test_invalid_limits(self):
        for kwargs in ({'max_active': 0}, {'max_pending': -1}, {'max_per_user': 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                manager_module.TaskManager(**kwargs)
