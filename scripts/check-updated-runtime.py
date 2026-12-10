"""Integration smoke, no Telegram requests. Requires a disposable Valkey instance."""
import asyncio
import inspect
import os
import httpx
from aiogram import Dispatcher
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis


async def main():
    assert "tasks_shutdown_timeout" in inspect.signature(Dispatcher.start_polling).parameters
    redis = Redis.from_url(os.environ["REDIS_SMOKE_URL"], decode_responses=True)
    storage = RedisStorage(redis=redis)
    key = StorageKey(bot_id=1, chat_id=1, user_id=1)
    try:
        await redis.ping()
        await storage.set_state(key, "fixture:waiting")
        await storage.set_data(key, {"quality": "720p"})
        assert await storage.get_state(key) == "fixture:waiting"
        assert await storage.get_data(key) == {"quality": "720p"}
        await redis.set("smoke:ttl", "ok", ex=60)
        assert await redis.get("smoke:ttl") == "ok"
        assert 0 < await redis.ttl("smoke:ttl") <= 60
    finally:
        await storage.set_state(key, None)
        await storage.set_data(key, {})
        await redis.delete("smoke:ttl")
        await storage.close()
    async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"status": "completed"}))) as client:
        result = await client.get("http://core/status/fixture")
        result.raise_for_status()
        assert result.json()["status"] == "completed"
    print("Updated Aiogram/Valkey FSM and HTTPX smoke passed")


if __name__ == "__main__":
    asyncio.run(main())
