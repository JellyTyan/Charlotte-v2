import asyncio
import hashlib
import json
import logging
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
from utils.progress import StatusMessage

logger = logging.getLogger(__name__)

MEDIA_CORE_ERROR_MAP: dict[str, ErrorCode] = {
    "not_found": ErrorCode.NOT_FOUND,
    "login_required": ErrorCode.PRIVATE_CONTENT,
    "private_media": ErrorCode.PRIVATE_CONTENT,
    "nsfw_not_allowed": ErrorCode.AGE_RESTRICTED,
    "media_too_large": ErrorCode.LARGE_FILE,
    "country_blocked": ErrorCode.REGION_RESTRICTED,
    "members_only": ErrorCode.PRIVATE_CONTENT,
    "invalid_url": ErrorCode.INVALID_URL,
    "not_supported": ErrorCode.NOT_SUPPORTED,
    "preview_only": ErrorCode.PREVIEW_ONLY,
    "track_not_found": ErrorCode.NOT_FOUND,
    "download_failed": ErrorCode.INTERNAL_ERROR,
    "rate_limited": ErrorCode.RATE_LIMITED,
    "internal_error": ErrorCode.INTERNAL_ERROR,
    "auth_expired": ErrorCode.AUTH_EXPIRED,
}


def raise_media_core_error(err_data: dict, url: str, service: Services) -> None:
    """Map media-core error code string to BotError and raise it."""
    err_code_str = err_data.get("error", "internal_error")
    code = MEDIA_CORE_ERROR_MAP.get(err_code_str, ErrorCode.INTERNAL_ERROR)
    msg = err_data.get("message") or f"Download error: {err_code_str}"
    is_critical = err_code_str in ("internal_error", "download_failed", "rate_limited", "auth_expired")
    is_logged = err_code_str in ("internal_error", "not_found", "media_too_large", "download_failed", "rate_limited", "auth_expired")
    if err_code_str == "auth_expired":
        msg = f"🔑 Сгорели куки/аккаунты сервиса — замените их. {msg}"

    raise BotError(
        code=code,
        url=url,
        service=service,
        message=msg,
        is_logged=is_logged,
        critical=is_critical,
    )


def handle_task_result(result_data: dict, url: str, service: Services) -> dict:
    """Process a finished media-core task result dictionary."""
    status = result_data.get("status")

    if status in ("completed", "success", "done"):
        return result_data.get("data", result_data)
    elif status == "failed":
        raise_media_core_error(result_data, url, service)
    elif status == "cancelled":
        raise BotError(
            code=ErrorCode.DOWNLOAD_CANCELLED,
            url=url,
            service=service,
            message="Загрузка отменена пользователем.",
            is_logged=False,
            critical=False,
        )
    elif "items" in result_data:
        return result_data
    else:
        raise BotError(
            code=ErrorCode.INTERNAL_ERROR,
            url=url,
            service=service,
            message=f"Unknown task status: {status}",
            is_logged=True,
            critical=True,
        )


async def wait_for_media_task(
    task_id: str,
    url: str,
    service: Services,
    user_id: int,
    http_client: httpx.AsyncClient,
    status_timeout: float = 3.0,
    base_url: Optional[str] = None,
    result_prefix: str = "media:result:",
    max_wait: float = 1800.0,
    max_status_failures: int = 20,
    progress=None,
    cancel_event: asyncio.Event | None = None,
) -> dict:
    """
    Wait for media-core or lossless-core task completion.
    Polls Redis keys on both media_redis_client and redis_client for fast response.
    Every `status_timeout` (3s), checks `GET /status/{task_id}` to verify liveness.
    Keeps waiting if status is pending, active, or retry — but no longer than `max_wait`
    seconds overall, and gives up after `max_status_failures` failed /status checks in a row
    (core down / 5xx / unknown status). Otherwise a dead backend would hold the user lock
    and a global semaphore slot forever.
    """
    from storage.cache.redis_client import media_redis_client, redis_client

    clients_to_use = [c for c in (media_redis_client, redis_client) if c is not None]
    target_url = (base_url or settings.MEDIA_CORE_URL).rstrip("/")
    elapsed_since_status = 0.0

    loop = asyncio.get_running_loop()
    deadline = loop.time() + max_wait
    status_failures = 0

    async def give_up(reason: str) -> BotError:
        await cancel_core_task(http_client, target_url, task_id)
        return BotError(
            code=ErrorCode.INTERNAL_ERROR,
            url=url,
            service=service,
            message=f"Task {task_id} abandoned: {reason}",
            is_logged=True,
            critical=True,
        )

    # Polling frequency
    check_interval = 0.5 if clients_to_use else 1.5

    while True:
        if loop.time() > deadline:
            raise await give_up(f"no result after {max_wait:.0f}s")
        if status_failures >= max_status_failures:
            raise await give_up(f"{status_failures} failed /status checks in a row")

        # Check if cancelled by /cancel command
        if cancel_event is not None and cancel_event.is_set():
            await cancel_core_task(http_client, target_url, task_id)
            raise BotError(
                code=ErrorCode.DOWNLOAD_CANCELLED,
                url=url,
                service=service,
                message="Загрузка отменена пользователем.",
                is_logged=False,
                critical=False,
            )

        # 1. Try reading result from Redis (checks both DB 1 and DB 0)
        for c in clients_to_use:
            try:
                raw_res = await c.get(f"{result_prefix}{task_id}")
                if raw_res:
                    data = json.loads(raw_res) if isinstance(raw_res, (str, bytes, bytearray)) else raw_res
                    return handle_task_result(data, url, service)
            except BotError:
                raise
            except Exception as e:
                logger.debug(f"Redis get error for task {task_id}: {e}")

        if cancel_event is None:
            await asyncio.sleep(check_interval)
        else:
            try:
                await asyncio.wait_for(cancel_event.wait(), timeout=check_interval)
            except TimeoutError:
                pass
            else:
                continue
        elapsed_since_status += check_interval

        # 2. Check /status/{id} if status_timeout passed or no redis
        if elapsed_since_status >= status_timeout or not clients_to_use:
            elapsed_since_status = 0.0
            try:
                res = await http_client.get(
                    f"{target_url}/status/{task_id}",
                    timeout=10.0,
                )
                if res.status_code == 404:
                    raise BotError(
                        code=ErrorCode.NOT_FOUND,
                        url=url,
                        service=service,
                        message="Task not found or expired on backend core",
                        is_logged=True,
                        critical=False,
                    )
                if res.status_code == 200:
                    status_data = res.json()
                    task_status = status_data.get("status")
                    if progress:
                        await progress.update(status_data.get("stage"), status_data.get("attempt"), status_data.get("reason"))

                    # If still in queue or active or retry -> keep waiting
                    if task_status in ("pending", "active", "retry"):
                        status_failures = 0
                        continue
                    elif task_status in ("completed", "success", "done", "failed", "cancelled") or "items" in status_data:
                        return handle_task_result(status_data, url, service)
                    elif task_status == "error":
                        raise BotError(
                            code=ErrorCode.INTERNAL_ERROR,
                            url=url,
                            service=service,
                            message=status_data.get("message", "Task error"),
                            is_logged=True,
                            critical=True,
                        )
                    else:
                        status_failures += 1
                        logger.warning(f"Unknown status from /status/{task_id}: {status_data}")
                else:
                    status_failures += 1
                    logger.warning(f"Unexpected response from /status/{task_id}: {res.status_code} {res.text}")
            except httpx.RequestError as e:
                status_failures += 1
                logger.warning(f"Network error checking /status/{task_id}: {e}")
            except BotError:
                raise
            except Exception as e:
                status_failures += 1
                logger.error(f"Error checking status for {task_id}: {e}")


RESOLVE_TTL = 3600


async def resolve_url(http_client: httpx.AsyncClient, url: str, timeout: float = 5.0) -> str:
    """Раскрывает короткую ссылку через media-core (POST /resolve), успех кэшируется в Redis на час.
    При любой ошибке возвращает исходный URL (неудачи не кэшируются)."""
    from storage.cache.redis_client import redis_client

    key = f"resolve:{hashlib.sha1(url.encode(), usedforsecurity=False).hexdigest()}"
    try:
        if redis_client and (cached := await redis_client.get(key)):
            return cached
    except Exception as e:
        logger.warning(f"resolve cache read failed: {e}")

    try:
        res = await http_client.post(
            f"{settings.MEDIA_CORE_URL.rstrip('/')}/resolve", json={"url": url}, timeout=timeout
        )
        res.raise_for_status()
        resolved = res.json().get("url")
    except Exception as e:
        logger.warning(f"resolve_url failed for {url}: {e}")
        return url
    if not resolved:
        return url

    try:
        if redis_client:
            await redis_client.set(key, resolved, ex=RESOLVE_TTL)
    except Exception as e:
        logger.warning(f"resolve cache write failed: {e}")
    return resolved


async def cancel_core_task(client: httpx.AsyncClient, base_url: str, task_id: str) -> None:
    try:
        response = await client.post(f"{base_url}/cancel/{task_id}", timeout=5.0)
        response.raise_for_status()
    except Exception:
        logger.warning("Failed to cancel core task %s at %s", task_id, base_url, exc_info=True)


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
        if scope.cancelled.is_set():
            raise BotError(code=ErrorCode.DOWNLOAD_CANCELLED, message="Загрузка отменена пользователем.")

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
                # 1. Enqueue task
                try:
                    res = await http_client.post(
                        f"{target_url}/enqueue",
                        json=payload,
                        timeout=15.0,
                    )
                except Exception as e:
                    logger.error(f"Failed to connect to {target_url}/enqueue: {e}")
                    raise BotError(
                        code=ErrorCode.INTERNAL_ERROR,
                        url=url,
                        service=service,
                        message=f"Failed to connect to backend: {e}",
                        is_logged=True,
                        critical=True,
                    ) from e

                if res.status_code not in (200, 202):
                    err_text = res.text
                    logger.error(f"Enqueue failed on {target_url} ({res.status_code}): {err_text}")
                    raise BotError(
                        code=ErrorCode.INTERNAL_ERROR,
                        url=url,
                        service=service,
                        message=f"Enqueue failed ({res.status_code}): {err_text}",
                        is_logged=True,
                        critical=True,
                    )

                enqueue_data = res.json()
                task_id = enqueue_data.get("task_id")
                if not task_id:
                    raise BotError(
                        code=ErrorCode.INTERNAL_ERROR,
                        url=url,
                        service=service,
                        message=f"No task_id returned from backend: {res.text}",
                        is_logged=True,
                        critical=True,
                    )

                progress = StatusMessage.from_context()

                try:
                    # 2. Wait for result
                    data = await wait_for_media_task(
                        task_id=task_id,
                        url=url,
                        service=service,
                        user_id=user_id,
                        http_client=http_client,
                        base_url=target_url,
                        result_prefix=result_prefix,
                        progress=progress,
                        cancel_event=scope.cancelled,
                    )
                    self._check_cancelled(scope)
                    return data
                except asyncio.CancelledError:
                    await cancel_core_task(http_client, target_url, task_id)
                    raise
                finally:
                    if progress:
                        await progress.close()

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
