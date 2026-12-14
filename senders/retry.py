"""Telegram FloodWait and the existing Redis-backed send limiter."""
import asyncio
import logging
import time
from functools import wraps

from aiogram.exceptions import TelegramRetryAfter

from models.errors import BotError, ErrorCode
from storage.cache import redis_client as _redis_module

logger = logging.getLogger("senders.media_sender")


def with_retry(max_retries: int = 5):
    """Декоратор: Глобальный Rate Limit (Redis) + Перехват FloodWait от Telegram"""

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Локальный импорт Redis, чтобы избежать циклических зависимостей при старте

            for _ in range(max_retries):
                try:
                    client = _redis_module.redis_client
                    if client:
                        current_time = int(time.time())
                        key = f"global_send_count:{current_time}"
                        count = await client.incr(key)
                        if count == 1:
                            await client.expire(key, 5)

                        if count >= 25:
                            await asyncio.sleep(1)
                            continue

                    return await func(*args, **kwargs)

                except TelegramRetryAfter as e:
                    logger.warning(
                        f"Rate limited by Telegram. Sleeping for {e.retry_after}s..."
                    )
                    await asyncio.sleep(e.retry_after)

            raise BotError(
                code=ErrorCode.SEND_ERROR,
                message="Max retries exceeded for API call",
                is_logged=True,
            )

        return wrapper

    return decorator
