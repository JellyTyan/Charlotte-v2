import redis.asyncio as redis
import logging
import os
import datetime
import json
from typing import Optional, Any, Dict

from redis.asyncio import Redis

import urllib.parse

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

redis_client: Redis | None = None
media_redis_client: Redis | None = None


def get_media_redis_url(base_url: str) -> str:
    parsed = urllib.parse.urlparse(base_url)
    return urllib.parse.urlunparse(parsed._replace(path="/1"))


async def init_redis():
    global redis_client, media_redis_client
    try:
        client = redis.from_url(REDIS_URL, decode_responses=True)
        await client.ping()
        redis_client = client
        logger.info("Connection to redis successful")
    except Exception as e:
        redis_client = None
        logger.warning(f"Redis unavailable, running without cache: {e}")

    try:
        media_url = get_media_redis_url(REDIS_URL)
        m_client = redis.from_url(media_url, decode_responses=True)
        await m_client.ping()
        media_redis_client = m_client
        logger.info("Connection to media redis (db 1) successful")
    except Exception as e:
        media_redis_client = None
        logger.warning(f"Media Redis (db 1) unavailable: {e}")


async def close_redis():
    global redis_client, media_redis_client
    clients = (redis_client, media_redis_client)
    redis_client = media_redis_client = None
    for client in clients:
        if client is not None:
            try:
                await client.aclose()
            except Exception:
                logger.exception("Failed to close Redis client")

def orm_to_dict(obj):
    result = {}
    for column in obj.__table__.columns:
        value = getattr(obj, column.name)
        if isinstance(value, (datetime.date, datetime.datetime)):
            result[column.name] = value.isoformat()
        else:
            result[column.name] = value
    return result

def dict_to_orm(model_class, data: dict):
    for column in model_class.__table__.columns:
        colname = column.name
        if colname in data:
            try:
                py_type = getattr(column.type, 'python_type', None)
            except AttributeError:
                py_type = None

            if py_type in [datetime.date, datetime.datetime]:
                try:
                    data[colname] = datetime.datetime.fromisoformat(data[colname])
                except (ValueError, TypeError):
                    pass
            else:
                if isinstance(data[colname], str):
                    data[colname] = parse_value_type(data[colname])
    return model_class(**data)

def parse_value_type(value: Optional[str]) -> Any:
    if value is None:
        return None

    val = value.strip()

    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False

    if val.isdigit() or (val.startswith("-") and val[1:].isdigit()):
        return int(val)

    if val.startswith(('{', '[', '"')) and len(val) > 1:
        try:
            return json.loads(val)
        except json.JSONDecodeError:
            pass

    return value

async def cache_get(key: str) -> Optional[Dict]:
    if not redis_client:
        return None
    try:
        data = await redis_client.get(key)
        if data is None:
            return None
        try:
            return json.loads(data)
        except json.JSONDecodeError as e:
            logger.warning(f"cache_get: failed to decode JSON for key '{key}': {e}")
            return None
    except redis.RedisError as e:
        logger.warning(f"cache_get: Redis error for key '{key}': {e}")
        return None

async def cache_set(key: str, data: Dict, ttl: int = 3600):
    if not redis_client:
        return
    try:
        await redis_client.set(key, json.dumps(data, default=str), ex=ttl)
    except redis.RedisError as e:
        logger.warning(f"cache_set: Redis error for key '{key}': {e}")

async def cache_delete(key: str):
    if not redis_client:
        return
    try:
        await redis_client.delete(key)
    except redis.RedisError as e:
        logger.warning(f"cache_delete: Redis error for key '{key}': {e}")

async def get_or_cache(key: str, fetch_func, ttl: int = 3600):
    cached = await cache_get(key)
    if cached:
        return cached

    data = await fetch_func()
    if data:
        await cache_set(key, orm_to_dict(data) if hasattr(data, '__table__') else data, ttl)
    return data
