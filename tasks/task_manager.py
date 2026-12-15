"""Application-facing download API and backwards-compatible imports."""
from typing import Any, Optional

import httpx

from core.config import settings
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
from .download_cancellation import (
    DownloadQueueFull as DownloadQueueFull,
    DownloadScope as DownloadScope,
)
from .download_metrics import download_outcome as download_outcome, observe_core
from .download_scheduler import DownloadScheduler


class TaskManager:
    """Stable application-facing facade over the scheduler and Core transport."""

    def __init__(self, *, max_active: int = 10, max_pending: int = 50, max_per_user: int = 3):
        self._scheduler = DownloadScheduler(
            max_active=max_active, max_pending=max_pending, max_per_user=max_per_user,
        )

    def download_scope(self, user_id: int):
        return self._scheduler.scopes.download_scope(user_id)

    def metrics_snapshot(self):
        return self._scheduler.metrics_snapshot()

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
    ) -> dict[str, Any]:
        """
        Enqueues task to media-core or lossless-core via POST /enqueue and waits for result.
        Returns the data dictionary on success, or raises BotError on failure/cancellation.
        """
        target_url = (base_url or settings.MEDIA_CORE_URL).rstrip("/")
        if result_prefix is None:
            result_prefix = "lossless:result:" if target_url == settings.LOSSLESS_CORE_URL.rstrip("/") else "media:result:"

        async with self.download_scope(user_id) as scope:
            async with self._scheduler.download_slot(user_id, scope):
                return await run_core_download(
                    user_id, url, service, payload, http_client,
                    target_url, result_prefix, scope.cancelled,
                )

    async def run_download(self, user_id: int, url: str, coro):
        """Legacy coroutine runner; the URL argument is retained for compatibility."""
        return await self._scheduler.run_download(user_id, coro)

    async def cancel_user(self, user_id: int, http_client: Optional[httpx.AsyncClient] = None) -> bool:
        """Cancel the active and queued operations that exist at command time."""
        return self._scheduler.scopes.cancel_user(user_id)

    def is_cancelled(self, user_id: int) -> bool:
        return self._scheduler.scopes.is_cancelled(user_id)

    def is_user_cancelled(self, user_id: int) -> bool:
        return self.is_cancelled(user_id)

    def is_user_busy(self, user_id: int) -> bool:
        return self._scheduler.scopes.is_user_busy(user_id)


task_manager = TaskManager(
    max_active=settings.DOWNLOAD_MAX_ACTIVE,
    max_pending=settings.DOWNLOAD_MAX_PENDING,
    max_per_user=settings.DOWNLOAD_MAX_PER_USER,
)
