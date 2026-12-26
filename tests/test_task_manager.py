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


def cache_modules(bot=None):
    return {'storage.cache.redis_client': module('storage.cache.redis_client',
                                                redis_client=bot)}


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
                                       ('future_error', ErrorCode.INTERNAL_ERROR, True)]:
            with self.subTest(error=error), self.assertRaises(BotError) as ctx:
                manager_module.handle_task_result({'status': 'failed', 'error': error}, 'url', Services.SPOTIFY)
            self.assertEqual(ctx.exception.code, code)
            self.assertEqual(ctx.exception.critical, critical)
            self.assertEqual(ctx.exception.url, 'url')
            self.assertEqual(ctx.exception.service, Services.SPOTIFY)

    async def test_lossless_routing_ack_registration_and_metrics(self):
        tm = manager_module.TaskManager()
        data = {'audio_path': '/app/storage/temp/a/out/a.mp3'}
        calls = []
        def respond(request):
            calls.append((request.url.host, request.url.path))
            if request.url.path == '/enqueue':
                self.assertEqual(json.loads(request.content), {'url': 'url'})
                return httpx.Response(202, json={'task_id': 'job'})
            return httpx.Response(200, json={'status': 'completed', 'data': data})
        key = ('charlotte_core_operation_duration_seconds',
               (('backend', 'lossless'), ('outcome', 'success'), ('service', 'Spotify')))
        before = metrics.histograms.get(key, ([0], 0))[0][-1]
        progress = Mock(update=AsyncMock(), close=AsyncMock())
        with patch.object(core.StatusMessage, 'from_context', return_value=progress), patch.object(core, 'register') as register:
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                result = await tm.run_media_download(1, 'url', Services.SPOTIFY, {'url': 'url'}, client,
                                                     base_url='http://lossless/')
        self.assertEqual(result, data)
        self.assertEqual(calls, [('lossless', '/enqueue'), ('lossless', '/status/job')])
        register.assert_called_once_with(data, 'http://lossless/tasks/job/ack')
        progress.close.assert_awaited_once()
        self.assertEqual(metrics.histograms[key][0][-1], before + 1)
        self.assertEqual(tm.metrics_snapshot()['admitted'], 0)

    async def test_status_polling_reports_progress(self):
        progress = Mock(update=AsyncMock())
        replies = iter([{'status': 'active', 'stage': 'downloading', 'attempt': 1, 'reason': None},
                        {'status': 'done', 'data': {'items': []}}])
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda _: httpx.Response(200, json=next(replies)))) as client:
            self.assertEqual(await core.wait_for_media_task('job', 'url', Services.YOUTUBE, 1, client, progress=progress,
                                                            cancel_event=asyncio.Event(), poll_interval=0), {'items': []})
        progress.update.assert_any_await('downloading', 1, None)

    async def test_enqueue_refusal_keeps_the_error_code(self):
        client = Mock(post=AsyncMock(return_value=httpx.Response(400, json={'status': 'error', 'error': 'invalid_url'})))
        with self.assertRaises(BotError) as ctx:
            await manager_module.TaskManager().run_media_download(1, 'url', Services.YOUTUBE, {}, client)
        self.assertEqual(ctx.exception.code, ErrorCode.INVALID_URL)
        self.assertFalse(ctx.exception.critical)

    async def test_status_failure_limit_cancels_remote_task(self):
        calls = []
        def respond(request):
            calls.append(request.url.path)
            return httpx.Response(503 if request.method == 'GET' else 200)
        with patch.object(core.asyncio, 'sleep', new=AsyncMock()):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                with self.assertRaises(BotError) as ctx:
                    await manager_module.wait_for_media_task('job', 'url', Services.YOUTUBE, 1, client,
                                                            max_status_failures=2)
        self.assertEqual(ctx.exception.code, ErrorCode.INTERNAL_ERROR)
        self.assertEqual(calls, ['/status/job', '/status/job', '/cancel/job'])

    async def test_external_cancel_after_enqueue_closes_progress(self):
        tm = manager_module.TaskManager()
        polling = asyncio.Event()
        progress = Mock(close=AsyncMock())
        paths = []
        async def respond(request):
            if request.method == 'GET':
                polling.set()
                await asyncio.Event().wait()
            paths.append(request.url.path)
            return httpx.Response(200, json={'task_id': 'job'})
        with patch.object(core.StatusMessage, 'from_context', return_value=progress):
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
                with patch.object(core.asyncio, 'sleep', new=AsyncMock()):
                    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                        if expected:
                            with self.assertRaises(BotError) as ctx:
                                await core.wait_for_media_task('job', 'url', Services.SPOTIFY, 1, client)
                            self.assertEqual(ctx.exception.code, expected)
                        else:
                            self.assertEqual(await core.wait_for_media_task('job', 'url', Services.SPOTIFY, 1, client), terminal['data'])
                self.assertEqual(calls, ['/status/job'] * 3)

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
