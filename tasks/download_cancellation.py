"""Cancellation shared by the Core transport and local scheduler."""
import asyncio
from contextlib import asynccontextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

from core.metrics import metrics
from models.errors import BotError, ErrorCode


def check_cancelled(event: asyncio.Event) -> None:
    if event.is_set():
        raise BotError(code=ErrorCode.DOWNLOAD_CANCELLED, message="Загрузка отменена пользователем.")


class DownloadQueueFull(BotError):
    """Local admission refusal; retrying another backend cannot resolve it."""


@dataclass(eq=False)
class DownloadScope:
    user_id: int
    cancelled: asyncio.Event = field(default_factory=asyncio.Event)


class DownloadScopes:
    def __init__(self, capacity: int, max_per_user: int):
        self._max_scopes = capacity
        self._max_per_user = max_per_user
        self._scope_count = 0
        self._scopes: dict[int, set[DownloadScope]] = {}
        self._scope: ContextVar[DownloadScope | None] = ContextVar("download_scope", default=None)

    @property
    def count(self) -> int:
        return self._scope_count

    @property
    def capacity(self) -> int:
        return self._max_scopes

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

    def cancel_user(self, user_id: int) -> bool:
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

    def is_user_busy(self, user_id: int) -> bool:
        return bool(self._scopes.get(user_id))
