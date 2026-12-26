"""Local download admission, per-user serialization and global concurrency."""
import asyncio
from contextlib import asynccontextmanager

from core.metrics import metrics

from .download_cancellation import DownloadScope, DownloadScopes, check_cancelled
from .download_metrics import download_outcome


class DownloadScheduler:
    def __init__(self, *, max_active: int = 10, max_pending: int = 200, max_per_user: int = 10):
        if max_active < 1 or max_pending < 0 or max_per_user < 1:
            raise ValueError("Invalid download admission limits")
        self.scopes = DownloadScopes(max_active + max_pending, max_per_user)
        self._active_count = 0
        self._waiting_count = 0
        self._max_active = max_active
        self._user_locks: dict[int, tuple[asyncio.Semaphore, int]] = {}
        self._global_semaphore = asyncio.Semaphore(max_active)

    @asynccontextmanager
    async def _slot(self, sem: asyncio.Semaphore, scope: DownloadScope | None):
        if scope is None:
            async with sem:
                yield
            return
        check_cancelled(scope.cancelled)
        acquire = asyncio.create_task(sem.acquire())
        cancelled = asyncio.create_task(scope.cancelled.wait())
        try:
            await asyncio.wait((acquire, cancelled), return_when=asyncio.FIRST_COMPLETED)
            check_cancelled(scope.cancelled)
            await acquire
            yield
        finally:
            # If acquisition and cancellation race, release any acquired permit.
            for task in (acquire, cancelled):
                if not task.done():
                    task.cancel()
            await asyncio.gather(acquire, cancelled, return_exceptions=True)
            if not acquire.cancelled() and acquire.exception() is None and acquire.result():
                sem.release()

    @asynccontextmanager
    async def _user_lock(self, user_id: int, scope: DownloadScope | None = None):
        sem, count = self._user_locks.get(user_id, (asyncio.Semaphore(1), 0))
        self._user_locks[user_id] = (sem, count + 1)
        try:
            async with self._slot(sem, scope):
                yield
        finally:
            _, count = self._user_locks[user_id]
            if count == 1:
                del self._user_locks[user_id]
            else:
                self._user_locks[user_id] = (sem, count - 1)

    def metrics_snapshot(self):
        return {"admitted": self.scopes.count, "active": self._active_count,
                "waiting": self._waiting_count, "capacity": self.scopes.capacity,
                "active_limit": self._max_active}

    @asynccontextmanager
    async def download_slot(self, user_id: int, scope: DownloadScope):
        self._waiting_count += 1
        waiting = True
        try:
            start = asyncio.get_running_loop().time()
            async with self._user_lock(user_id, scope), self._slot(self._global_semaphore, scope):
                metrics.observe("charlotte_download_queue_duration_seconds", asyncio.get_running_loop().time() - start, outcome="acquired")
                self._waiting_count -= 1
                waiting = False
                self._active_count += 1
                try:
                    yield
                finally:
                    self._active_count -= 1
        except BaseException as exc:
            if waiting:
                metrics.observe("charlotte_download_queue_duration_seconds", asyncio.get_running_loop().time() - start, outcome=download_outcome(exc))
            raise
        finally:
            if waiting:
                self._waiting_count -= 1

    async def run_download(self, user_id: int, coro):
        """Legacy coroutine runner; close unstarted coroutines on queue cancellation."""
        started = False
        try:
            async with self.scopes.download_scope(user_id) as scope:
                async with self.download_slot(user_id, scope):
                    task = asyncio.create_task(coro)
                    started = True
                    cancelled = asyncio.create_task(scope.cancelled.wait())
                    try:
                        await asyncio.wait((task, cancelled), return_when=asyncio.FIRST_COMPLETED)
                        check_cancelled(scope.cancelled)
                        return await task
                    finally:
                        for pending in (task, cancelled):
                            if not pending.done():
                                pending.cancel()
                        await asyncio.gather(task, cancelled, return_exceptions=True)
        finally:
            if not started:
                coro.close()
