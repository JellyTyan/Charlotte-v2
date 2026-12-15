import asyncio
from contextlib import asynccontextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from functools import wraps
from typing import Any, Optional

import httpx

from core.config import settings
from core.metrics import metrics, timed
from models.errors import BotError, ErrorCode
from models.service_list import Services
from .core_client import (
    RESOLVE_TTL as RESOLVE_TTL,
    cancel_core_task as cancel_core_task,
    resolve_url as resolve_url,
    run_core_download,
    wait_for_media_task as wait_for_media_task,
)
from .core_results import (
    MEDIA_CORE_ERROR_MAP as MEDIA_CORE_ERROR_MAP,
    handle_task_result as handle_task_result,
    raise_media_core_error as raise_media_core_error,
)
from .download_cancellation import check_cancelled

def download_outcome(exc):
    if isinstance(exc, asyncio.CancelledError):
        return "cancelled"
    if isinstance(exc, BotError):
        return "cancelled" if exc.code == ErrorCode.DOWNLOAD_CANCELLED else exc.code.value
    return "error"


def observe_core(fn):
    @wraps(fn)
    async def wrapped(self, user_id, url, service, payload, http_client, base_url=None, result_prefix=None):
        target = (base_url or settings.MEDIA_CORE_URL).rstrip("/")
        backend = "lossless" if target == settings.LOSSLESS_CORE_URL.rstrip("/") else "media"
        label = service.value if isinstance(service, Services) else "other"
        with timed("charlotte_core_operation_duration_seconds", classify=download_outcome, backend=backend, service=label):
            return await fn(self, user_id, url, service, payload, http_client, base_url, result_prefix)
    return wrapped


class DownloadQueueFull(BotError):
    """Local admission refusal; retrying another backend cannot resolve it."""


@dataclass(eq=False)
class DownloadScope:
    user_id: int
    cancelled: asyncio.Event = field(default_factory=asyncio.Event)


class TaskManager:
    def __init__(self, *, max_active: int = 10, max_pending: int = 50, max_per_user: int = 3):
        if max_active < 1 or max_pending < 0 or max_per_user < 1:
            raise ValueError("Invalid download admission limits")
        self._max_scopes = max_active + max_pending
        self._max_per_user = max_per_user
        self._scope_count = 0
        self._active_count = 0
        self._waiting_count = 0
        self._max_active = max_active
        self._user_locks: dict[int, tuple[asyncio.Semaphore, int]] = {}
        self._global_semaphore = asyncio.Semaphore(max_active)
        self._scopes: dict[int, set[DownloadScope]] = {}
        self._scope: ContextVar[DownloadScope | None] = ContextVar("download_scope", default=None)

    @asynccontextmanager
    async def download_scope(self, user_id: int):
        """One cancellation token per request or playlist, never per user lifetime."""
        current = self._scope.get()
        if current is not None and current.user_id == user_id:
            yield current
            return
        # No await between checking capacity and registering the new scope.
        if self._scope_count >= self._max_scopes or len(self._scopes.get(user_id, ())) >= self._max_per_user:
            metrics.inc("charlotte_download_rejected_total", reason="capacity" if self._scope_count >= self._max_scopes else "per_user")
            raise DownloadQueueFull(code=ErrorCode.RATE_LIMITED, message="Download queue is full. Try again later.", is_logged=False)
        metrics.inc("charlotte_download_admitted_total")
        scope = DownloadScope(user_id)
        self._scope_count += 1
        scopes = self._scopes.setdefault(user_id, set())
        scopes.add(scope)
        token = self._scope.set(scope)
        try:
            yield scope
        finally:
            self._scope.reset(token)
            scopes.discard(scope)
            self._scope_count -= 1
            if not scopes:
                self._scopes.pop(user_id, None)

    @staticmethod
    def _check_cancelled(scope: DownloadScope):
        check_cancelled(scope.cancelled)

    @asynccontextmanager
    async def _slot(self, sem: asyncio.Semaphore, scope: DownloadScope | None):
        if scope is None:
            async with sem:
                yield
            return
        self._check_cancelled(scope)
        acquire = asyncio.create_task(sem.acquire())
        cancelled = asyncio.create_task(scope.cancelled.wait())
        try:
            await asyncio.wait((acquire, cancelled), return_when=asyncio.FIRST_COMPLETED)
            self._check_cancelled(scope)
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
        return {"admitted": self._scope_count, "active": self._active_count,
                "waiting": self._waiting_count, "capacity": self._max_scopes,
                "active_limit": self._max_active}

    @asynccontextmanager
    async def _download_slot(self, user_id, scope):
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

    @observe_core
    async def run_media_download(
        self,
        user_id: int,
        url: str,
        service: Services,
        payload: dict[str, Any],
        http_client: httpx.AsyncClient,
        base_url: Optional[str] = None,
        result_prefix: Optional[str] = None,
    ) -> dict:
        """
        Enqueues task to media-core or lossless-core via POST /enqueue and waits for result.
        Returns the data dictionary on success, or raises BotError on failure/cancellation.
        """
        target_url = (base_url or settings.MEDIA_CORE_URL).rstrip("/")
        if result_prefix is None:
            result_prefix = "lossless:result:" if target_url == settings.LOSSLESS_CORE_URL.rstrip("/") else "media:result:"

        async with self.download_scope(user_id) as scope:
            async with self._download_slot(user_id, scope):
                return await run_core_download(
                    user_id, url, service, payload, http_client,
                    target_url, result_prefix, scope.cancelled,
                )

    async def run_download(self, user_id: int, url: str, coro):
        """Legacy coroutine runner; close unstarted coroutines on queue cancellation."""
        started = False
        try:
            async with self.download_scope(user_id) as scope:
                async with self._download_slot(user_id, scope):
                    task = asyncio.create_task(coro)
                    started = True
                    cancelled = asyncio.create_task(scope.cancelled.wait())
                    try:
                        await asyncio.wait((task, cancelled), return_when=asyncio.FIRST_COMPLETED)
                        self._check_cancelled(scope)
                        return await task
                    finally:
                        for pending in (task, cancelled):
                            if not pending.done():
                                pending.cancel()
                        await asyncio.gather(task, cancelled, return_exceptions=True)
        finally:
            if not started:
                coro.close()

    async def cancel_user(self, user_id: int, http_client: Optional[httpx.AsyncClient] = None) -> bool:
        """Cancel the active and queued operations that exist at command time."""
        scopes = tuple(self._scopes.get(user_id, ()))
        for scope in scopes:
            if not scope.cancelled.is_set():
                metrics.inc("charlotte_download_cancel_requested_total")
            scope.cancelled.set()
        return bool(scopes)

    def is_cancelled(self, user_id: int) -> bool:
        scope = self._scope.get()
        return scope is not None and scope.user_id == user_id and scope.cancelled.is_set()

    def is_user_cancelled(self, user_id: int) -> bool:
        return self.is_cancelled(user_id)

    def is_user_busy(self, user_id: int) -> bool:
        return bool(self._scopes.get(user_id))


task_manager = TaskManager(
    max_active=settings.DOWNLOAD_MAX_ACTIVE,
    max_pending=settings.DOWNLOAD_MAX_PENDING,
    max_per_user=settings.DOWNLOAD_MAX_PER_USER,
)
