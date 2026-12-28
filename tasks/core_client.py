"""Shared HTTP transport for Charlotte Engine."""
from __future__ import annotations

import asyncio
import hashlib
import logging
from typing import Any, Optional, cast

import httpx

from core.config import settings
from models.errors import BotError, ErrorCode
from models.service_list import Services
from utils.engine_files import register
from utils.progress import StatusMessage

from .core_contracts import EnqueueResponse, ResolveResponse, TaskResponse
from .core_results import MEDIA_CORE_ERROR_MAP, handle_task_result
from .download_cancellation import check_cancelled

# Preserve the existing production logger category.
logger = logging.getLogger("tasks.task_manager")


async def wait_for_media_task(
    task_id: str,
    url: str,
    service: Services,
    user_id: int,
    http_client: httpx.AsyncClient,
    base_url: Optional[str] = None,
    max_wait: float = 1800.0,
    max_status_failures: int = 20,
    progress: StatusMessage | None = None,
    cancel_event: asyncio.Event | None = None,
    poll_interval: float = 1.0,
) -> dict[str, Any]:
    """
    Poll GET /status/{task_id} until the engine finishes the task.
    Gives up after `max_wait` seconds, or after `max_status_failures` failed checks in a row
    (engine down / 5xx / unknown status). Otherwise a dead backend would hold the user lock
    and a global semaphore slot forever.
    """
    target_url = (base_url or settings.MEDIA_CORE_URL).rstrip("/")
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

    fast_until = loop.time() + 5  # most posts are ready in a few seconds, and a second of waiting is noticeable there
    while True:
        pause = min(poll_interval, 0.3) if loop.time() < fast_until else poll_interval
        if loop.time() > deadline:
            raise await give_up(f"no result after {max_wait:.0f}s")
        if status_failures >= max_status_failures:
            raise await give_up(f"{status_failures} failed /status checks in a row")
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

        try:
            res = await http_client.get(f"{target_url}/status/{task_id}", timeout=10.0)
            if res.status_code == 404:
                raise BotError(
                    code=ErrorCode.INTERNAL_ERROR,  # the engine lost the task, the link itself may be fine
                    url=url,
                    service=service,
                    message="Task not found or expired on backend core",
                    is_logged=True,
                    critical=True,
                )
            if res.status_code == 200:
                status_data = cast(TaskResponse, res.json())
                task_status = status_data.get("status")
                if progress:
                    await progress.update(status_data.get("stage"), status_data.get("attempt"), status_data.get("reason"))
                if task_status in ("pending", "active", "retry", "scheduled", "aggregating"):
                    status_failures = 0
                elif task_status in ("completed", "success", "done", "failed", "cancelled", "archived") or (
                    task_status is None and "items" in status_data
                ):
                    return handle_task_result(status_data, url, service)
                else:
                    status_failures += 1
                    logger.warning(f"Unknown status from /status/{task_id}: {status_data}")
            else:
                status_failures += 1
                logger.warning(f"Unexpected response from /status/{task_id}: {res.status_code} {res.text}")
        except BotError:
            raise
        except httpx.RequestError as e:
            status_failures += 1
            logger.warning(f"Network error checking /status/{task_id}: {e}")
        except Exception as e:
            status_failures += 1
            logger.error(f"Error checking status for {task_id}: {e}")

        if cancel_event is None:
            await asyncio.sleep(pause)
        else:
            try:
                await asyncio.wait_for(cancel_event.wait(), timeout=pause)
            except TimeoutError:
                pass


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
        try:
            error = res.json().get("error")
        except (ValueError, AttributeError):
            error = None
        code = MEDIA_CORE_ERROR_MAP.get(error, ErrorCode.INTERNAL_ERROR) if isinstance(error, str) else ErrorCode.INTERNAL_ERROR
        raise BotError(
            code=code,
            url=url,
            service=service,
            message=f"Enqueue failed ({res.status_code}): {err_text}",
            is_logged=True,
            critical=code == ErrorCode.INTERNAL_ERROR,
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
            progress=progress,
            cancel_event=cancel_event,
        )
        register(data, f"{target_url}/tasks/{task_id}/ack")
        check_cancelled(cancel_event)
        return data
    except asyncio.CancelledError:
        await cancel_core_task(http_client, target_url, task_id)
        raise
    finally:
        if progress:
            await progress.close()
