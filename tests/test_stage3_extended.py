import asyncio
import unittest

from models.errors import BotError, ErrorCode
from test_stage1 import manager_module


class BurstAdmissionTest(unittest.IsolatedAsyncioTestCase):
    async def test_thousand_requests_bounded_cancel_and_drain(self):
        manager = manager_module.TaskManager(max_active=10, max_pending=50, max_per_user=3)
        gate = asyncio.Event()
        ready = asyncio.Event()
        running = peak = 0

        async def hold():
            nonlocal running, peak
            running += 1
            peak = max(peak, running)
            if running == 10:
                ready.set()
            try:
                await gate.wait()
                return 'done'
            finally:
                running -= 1

        tasks = [asyncio.create_task(manager.run_download(i, 'fixture', hold())) for i in range(1000)]
        try:
            await asyncio.wait_for(ready.wait(), 10)
            self.assertEqual(manager.metrics_snapshot(), {'admitted': 60, 'active': 10, 'waiting': 50, 'capacity': 60, 'active_limit': 10})
            for i in range(30):
                self.assertTrue(await manager.cancel_user(i))
            await asyncio.wait_for(asyncio.gather(*tasks[:30], return_exceptions=True), 10)
            gate.set()
            results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), 15)
            self.assertEqual(sum(isinstance(x, manager_module.DownloadQueueFull) for x in results), 940)
            self.assertEqual(sum(isinstance(x, BotError) and x.code == ErrorCode.DOWNLOAD_CANCELLED for x in results), 30)
            self.assertEqual(results.count('done'), 30)
            self.assertLessEqual(peak, 10)
            self.assertEqual(running, 0)
            self.assertEqual(manager.metrics_snapshot()['admitted'], 0)
            self.assertEqual(manager.metrics_snapshot()['waiting'], 0)
            self.assertEqual(manager.metrics_snapshot()['active'], 0)
            self.assertFalse(manager._scheduler._user_locks)
            self.assertFalse(manager._scheduler.scopes._scopes)
        finally:
            gate.set()
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
