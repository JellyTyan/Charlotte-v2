import logging

from aiogram import BaseMiddleware
from aiogram.types import Message
from redis.exceptions import RedisError

from core.config import settings
from core.metrics import metrics
from storage.cache import redis_client as redis_module


logger = logging.getLogger(__name__)

# One operation, including repair of keys left without a TTL by older versions.
RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])
local ttl = redis.call('TTL', KEYS[1])
if ttl < 0 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
    ttl = tonumber(ARGV[1])
end
return {count, ttl}
"""


class RateLimiter(BaseMiddleware):
    """
    Middleware to control users rate limits.
    """
    def __init__(self, rate: int = 10, per: int = 60):
        if rate <= 0 or per <= 0:
            raise ValueError("rate and period must be positive")
        self.rate = rate
        self.per = per

    async def __call__(self, handler, event, data):
        if not isinstance(event, Message) or not event.from_user:
            return await handler(event, data)

        # Never discard a charged payment or prevent a user from cancelling a download.
        if event.successful_payment or (event.text and event.text.strip() and event.text.split(maxsplit=1)[0].split("@", 1)[0] == "/cancel"):
            return await handler(event, data)

        user_id = event.from_user.id
        if settings.ADMIN_ID and user_id == settings.ADMIN_ID:
            return await handler(event, data)

        client = redis_module.redis_client
        if client is None:
            metrics.inc("charlotte_rate_limit_total", outcome="redis_unavailable")
            logger.warning("Redis unavailable, skipping rate limit check")
            return await handler(event, data)

        requests_key = f"rate_limit:requests:{user_id}"
        notified_key = f"rate_limit:notified:{user_id}"

        try:
            current_count, ttl = await client.eval(RATE_LIMIT_SCRIPT, 1, requests_key, self.per)
            if current_count > self.rate:
                # Only one competing update gets permission to send a warning.
                notify = await client.set(notified_key, "1", ex=max(1, ttl), nx=True)
            else:
                notify = False
        except RedisError:
            metrics.inc("charlotte_rate_limit_total", outcome="redis_error")
            logger.warning("Redis rate limiter unavailable; using local download admission limits", exc_info=True)
            return await handler(event, data)

        if current_count > self.rate:
            metrics.inc("charlotte_rate_limit_total", outcome="limited")
            if notify:
                i18n = data.get("i18n")
                msg = i18n.get("too-many-requests") if i18n else "Too many requests. Please wait."
                from utils.ephemeral import send_smart_message
                await send_smart_message(event, msg, for_user_id=user_id)
            return

        return await handler(event, data)
