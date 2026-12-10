import asyncio
import unittest
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, Mock

from core.metrics import Metrics, metrics
from core.observability import MetricsServer, telegram_metrics
from test_stage1 import manager_module


class RegistryTests(unittest.TestCase):
    def test_histogram_buckets_are_cumulative_and_labels_escaped(self):
        registry = Metrics()
        registry.inc('test_total', kind='a"b\\c\n')
        registry.observe('test_seconds', 0.1, outcome='ok')
        registry.observe('test_seconds', 3, outcome='ok')
        result = registry.render([('test_gauge', (), 7)])
        self.assertIn('test_total{kind="a\\"b\\\\c\\n"} 1', result)
        self.assertIn('test_seconds_bucket{outcome="ok",le="0.01"} 0', result)
        self.assertIn('test_seconds_bucket{outcome="ok",le="0.1"} 1', result)
        self.assertIn('test_seconds_bucket{outcome="ok",le="+Inf"} 2', result)
        self.assertIn('test_seconds_count{outcome="ok"} 2', result)
        self.assertIn('test_seconds_sum{outcome="ok"} 3.1', result)
        self.assertIn('# TYPE test_gauge gauge\ntest_gauge 7\n', result)


class RuntimeMetricsTests(unittest.IsolatedAsyncioTestCase):
    async def test_queue_gauges_return_to_zero_on_cancellation(self):
        tm = manager_module.TaskManager(max_active=1, max_pending=2)
        entered = asyncio.Event()
        async def hold():
            entered.set()
            await asyncio.Event().wait()
        first = asyncio.create_task(tm.run_download(1, 'secret-url', hold()))
        second = None
        try:
            await asyncio.wait_for(entered.wait(), 1)
            second = asyncio.create_task(tm.run_download(2, 'secret-url', hold()))
            async with asyncio.timeout(1):
                while tm.metrics_snapshot()['waiting'] != 1:
                    await asyncio.sleep(0)
            self.assertEqual(tm.metrics_snapshot()['active'], 1)
            self.assertEqual(tm.metrics_snapshot()['admitted'], 2)
        finally:
            tasks = [first] + ([second] if second else [])
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
        self.assertEqual(tm.metrics_snapshot()['active'], 0)
        self.assertEqual(tm.metrics_snapshot()['waiting'], 0)
        self.assertEqual(tm.metrics_snapshot()['admitted'], 0)
        self.assertNotIn('secret-url', metrics.render())

    async def test_telegram_failure_preserves_exception_and_no_sensitive_data(self):
        error_class = type('TelegramRetryAfter', (Exception,), {})
        method = type('SendMessage', (), {})()
        make_request = AsyncMock(side_effect=error_class('secret-token'))
        with self.assertRaises(error_class):
            await telegram_metrics(make_request, object(), method)
        self.assertIn('method="SendMessage",outcome="flood_wait"', metrics.render())
        self.assertNotIn('secret-token', metrics.render())

    async def test_redis_probe_recovers(self):
        server = MetricsServer(Mock(), Mock())
        client = Mock(ping=AsyncMock(side_effect=[OSError('unavailable'), True]))
        await server._probe_redis('bot', client)
        key = ('charlotte_redis_up', (('database', 'bot'),))
        self.assertEqual(server.probes[key], 0)
        await server._probe_redis('bot', client)
        self.assertEqual(server.probes[key], 1)

    async def test_database_probe_drops_stale_data(self):
        conn = Mock()
        conn.execute = AsyncMock(side_effect=[Mock(), Mock(all=Mock(return_value=[('pending', 3)])),
                                               Mock(all=Mock(return_value=[('completed', 7)])),
                                               Mock(all=Mock(return_value=[('sending', 2)]))])
        @asynccontextmanager
        async def connect():
            yield conn
        server = MetricsServer(Mock(), Mock(connect=connect))
        await server._probe_db()
        key = ('charlotte_payments_outstanding', (('status', 'pending'),))
        self.assertEqual(server.probes[key], 3)
        self.assertEqual(server.probes['charlotte_db_probe_up', ()], 1)
        conn.execute = AsyncMock(side_effect=OSError('db unavailable'))
        await server._probe_db()
        self.assertNotIn(key, server.probes)
        self.assertEqual(server.probes['charlotte_db_probe_up', ()], 0)

    async def test_metrics_http_endpoint_and_shutdown(self):
        from aiohttp import ClientSession
        pool = Mock(checkedout=Mock(return_value=2), size=Mock(return_value=20),
                    overflow=Mock(return_value=-18), checkedin=Mock(return_value=0))
        manager = manager_module.TaskManager()
        server = MetricsServer(manager, Mock(pool=pool))
        server._probe_loop = asyncio.Event().wait
        try:
            await server.start('127.0.0.1', 0)
            port = server.runner.addresses[0][1]
            async with ClientSession() as client:
                async with client.get(f'http://127.0.0.1:{port}/metrics') as res:
                    self.assertEqual(res.status, 200)
                    self.assertIn('version=0.0.4', res.headers['Content-Type'])
                    self.assertIn('charlotte_db_pool_connections{state="checked_out"} 2', await res.text())
                async with client.get(f'http://127.0.0.1:{port}/') as res:
                    self.assertEqual(res.status, 404)
        finally:
            await server.close()
        self.assertIsNone(server.task)
        self.assertIsNone(server.runner)
