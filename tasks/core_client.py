"""Shared HTTP/Redis transport for media-core and lossless-core."""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from typing import Any, Optional, cast

import httpx

from core.config import settings
from models.errors import BotError, ErrorCode
from models.service_list import Services
from utils.progress import StatusMessage

from .core_contracts import EnqueueResponse, ResolveResponse, TaskResponse
from .core_results import handle_task_result, has_result_data
from .download_cancellation import check_cancelled

# Preserve the existing production logger category.
logger = logging.getLogger("tasks.task_manager")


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
    progress: StatusMessage | None = None,
    cancel_event: asyncio.Event | None = None,
) -> dict[str, Any]:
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
                # A dead Redis connection must not block HTTP fallback indefinitely.
                async with asyncio.timeout(min(2.0, max(0.001, deadline - loop.time()))):
                    raw_res = await c.get(f"{result_prefix}{task_id}")
                if raw_res:
                    data = json.loads(raw_res) if isinstance(raw_res, (str, bytes, bytearray)) else raw_res
                    if not isinstance(data, dict):
                        continue
                    status = data.get("status")
                    if status in ("failed", "cancelled", "archived") or (
                        status in (None, "completed", "success", "done") and has_result_data(data)
                    ):
                        return handle_task_result(cast(TaskResponse, data), url, service)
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
                    status_data = cast(TaskResponse, res.json())
                    task_status = status_data.get("status")
                    if progress:
                        await progress.update(status_data.get("stage"), status_data.get("attempt"), status_data.get("reason"))

                    # If still in queue or active or retry -> keep waiting
                    if task_status in ("pending", "active", "retry", "scheduled", "aggregating"):
                        status_failures = 0
                        continue
                    elif task_status in ("completed", "success", "done", "failed", "cancelled", "archived") or (
                        task_status is None and "items" in status_data
                    ):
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
        resolved = cast(ResolveResponse, res.json()).get("url")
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


async def run_core_download(
    user_id: int,
    url: str,
    service: Services,
    payload: dict[str, Any],
    http_client: httpx.AsyncClient,
    target_url: str,
    result_prefix: str,
    cancel_event: asyncio.Event,
) -> dict[str, Any]:
    """Enqueue and wait while the caller owns the download slot."""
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

    try:
        raw = res.json()
    except ValueError:
        raw = None
    enqueue_data = cast(EnqueueResponse, raw) if isinstance(raw, dict) else {}
    task_id = enqueue_data.get("task_id")
    if not isinstance(task_id, str) or not task_id.strip():
        raise BotError(
            code=ErrorCode.INTERNAL_ERROR,
            url=url,
            service=service,
            message="No valid task_id returned from backend",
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
            cancel_event=cancel_event,
        )
        check_cancelled(cancel_event)
        return data
    except asyncio.CancelledError:
        await cancel_core_task(http_client, target_url, task_id)
        raise
    finally:
        if progress:
            await progress.close()
