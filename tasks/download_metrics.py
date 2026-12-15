"""Outcome classification and existing Core operation timing boundaries."""
import asyncio
from functools import wraps

from core.config import settings
from core.metrics import timed
from models.errors import BotError, ErrorCode
from models.service_list import Services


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
