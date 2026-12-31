"""Slow background check of cached music, one track at a time, newest first.

Files cached before the refresh was switched on are downloaded again in their quality: the engine now compares
recordings by sound, so a wrong track is replaced. Tracks known in one quality get the other as a new row: a `:lossless`
copy for those who want it, a `:default` one because inline search shows only that.
Rows keep their key, title and artist: inline search and repeat requests simply get the new file.

Off unless MUSIC_REFRESH=true. Lossless needs "netease_enabled" in engine.json, without it only `:default` is checked and added.
To check everything once more, delete the Redis key `music:refresh_since`. SoundCloud has its own,
`music:refresh_since:soundcloud`: its subscriber-only tracks were found by name alone until the end of December 2026.
"""
import asyncio
import datetime
import logging
from collections import Counter
from pathlib import Path

import httpx
from aiogram import Bot
from sqlalchemy import and_, case, cast, exists, func, or_, select, update
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import aliased

from core.config import settings
from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.media_cache import MediaCacheDTO
from models.service_list import Services
from senders.media_sender import MediaSender
from storage.cache import redis_client as redis_module
from storage.db import database_manager
from storage.db.models import MediaCache
from tasks.task_manager import task_manager
from utils import delete_files

logger = logging.getLogger(__name__)

PLATFORMS = ("applemusic", "spotify", "deezer", "soundcloud", "ytmusic")
LOSSLESS_PLATFORMS = ("applemusic", "spotify", "deezer")
SINCE_KEY = "music:refresh_since"
SOUNDCLOUD_SINCE_KEY = SINCE_KEY + ":soundcloud"
PAUSE = 30  # s between files: ~6.7k tracks in two qualities ≈ a week, and YouTube doesn't see a burst
REFRESH_USER = 0  # task_manager's per-user lock keeps refreshes strictly one at a time
# The track itself is gone or can't be had (deleted, private, region-locked, only a preview left): retrying is
# pointless, so it is skipped for good and the old cached file stays. Everything else (backend down, YouTube
# bot-check, rate limits) is external and retried on the next pass.
GONE = {ErrorCode.NOT_FOUND, ErrorCode.PRIVATE_CONTENT, ErrorCode.LOGIN_REQUIRED, ErrorCode.REGION_RESTRICTED, ErrorCode.PREVIEW_ONLY,
        ErrorCode.INVALID_URL, ErrorCode.NOT_SUPPORTED, ErrorCode.LARGE_FILE, ErrorCode.AGE_RESTRICTED}
MAX_FAILS_IN_ROW = 5  # the engine / YouTube is down, not the tracks: wait instead of rushing through the queue


async def _since(key: str = SINCE_KEY) -> datetime.datetime:
    """When the refresh was first switched on: whatever is cached later is already checked by sound."""
    now = datetime.datetime.now(datetime.timezone.utc)
    client = redis_module.redis_client
    if not client:
        return now
    await client.set(key, now.isoformat(), nx=True)
    return datetime.datetime.fromisoformat(await client.get(key))


async def _next(
    before: int | None, since: datetime.datetime, lossless: bool = True, soundcloud_since: datetime.datetime | None = None,
) -> tuple[int, MediaCacheDTO, list[str]] | None:
    """Newest track below the cursor that needs work (media_id grows with inserts), and the qualities to download."""
    key, copy = MediaCache.cache_key, aliased(MediaCache)
    old = func.coalesce(MediaCache.refreshed_at, MediaCache.created_at) < case(
        (MediaCache.platform == "soundcloud", soundcloud_since or since), else_=since,
    )
    is_default, is_lossless = key.like("%:default"), key.like("%:lossless")
    no_copy = and_(
        MediaCache.platform.in_(LOSSLESS_PLATFORMS),
        case((is_default, ~MediaCache.data.has_key("no_lossless")), else_=~MediaCache.data.has_key("no_default")),
        ~exists().where(copy.cache_key == case(
            (is_default, func.replace(key, ":default", ":lossless")), else_=func.replace(key, ":lossless", ":default"),
        )),
    )
    q = select(MediaCache, old, no_copy).where(
        MediaCache.media_type == "audio", MediaCache.platform.in_(PLATFORMS),
        key.not_like("%:%:%"),  # `service:id` keys have no ISRC to ask the engine for
    )
    if lossless:
        q = q.where(or_(is_default, is_lossless), or_(old, no_copy))
    else:
        q = q.where(or_(and_(is_default, old), and_(is_lossless, no_copy)))
    if before is not None:
        q = q.where(MediaCache.media_id < before)
    async with database_manager.async_session() as s:
        found = (await s.execute(q.order_by(MediaCache.media_id.desc()).limit(1))).one_or_none()
    if not found:
        return None
    row, is_old, needs_copy = found
    own = row.cache_key.rsplit(":", 1)[1]
    qualities = [own] if is_old else []
    if needs_copy:
        qualities.append("lossless" if own == "default" else "default")
    return row.media_id, MediaCacheDTO.model_validate(row, from_attributes=True), [q for q in qualities if lossless or q == "default"]


async def refresh_one(bot: Bot, http_client: httpx.AsyncClient, row: MediaCacheDTO, quality: str = "default") -> None:
    """Download the track and put the file_ids into the cache row of this quality. Raises on failure."""
    isrc = row.cache_key.rsplit(":", 1)[0]
    meta = row.data
    payload = {"isrc": isrc, "search_query": f"{meta.author} - {meta.title}", "lossless": quality == "lossless", "user_id": REFRESH_USER}
    track = await task_manager.run_media_download(
        user_id=REFRESH_USER, url=row.cache_key, service=Services.SPOTIFY, payload=payload,
        http_client=http_client, base_url=settings.LOSSLESS_CORE_URL,
    )
    item = MediaContent(
        type=MediaType.AUDIO, path=Path(track["audio_path"]), duration=meta.duration, title=meta.title,
        performer=meta.author, description=meta.description,
        cover=track.get("small_cover_path"), full_cover=track.get("large_cover_path"),
    )
    try:
        cache = MediaSender()._cache
        if not await cache.dump(bot, [item]):
            raise RuntimeError("dump to the cache channel failed")
        async with database_manager.async_session() as s:
            await cache.save([item], f"{isrc}:{quality}", row.platform, None, s)
    finally:
        await delete_files([p for p in (item.path, item.cover, item.full_cover) if p])


async def _mark(cache_key: str, note: dict | None = None, refreshed: bool = True) -> None:
    values = {}
    if refreshed:
        values["refreshed_at"] = func.now()
    if note:
        values["data"] = MediaCache.data.op("||")(cast(note, JSONB))
    async with database_manager.async_session() as s:
        await s.execute(update(MediaCache).where(MediaCache.cache_key == cache_key).values(**values))
        await s.commit()


async def _pass(bot: Bot, http_client: httpx.AsyncClient, since: datetime.datetime, soundcloud_since: datetime.datetime | None = None) -> None:
    """Every track once. An externally failed one stays unmarked and the cursor moves past it, so one bad track
    can't stall the queue; the next pass tries it again."""
    cursor, fails, lossless, count = None, 0, True, Counter()
    while nxt := await _next(cursor, since, lossless, soundcloud_since):
        cursor, row, qualities = nxt
        for quality in qualities:
            name = f"{row.cache_key.rsplit(':', 1)[0]}:{quality} ({row.data.author} - {row.data.title})"
            own = row.cache_key.endswith(f":{quality}")  # otherwise a copy that does not exist yet
            if quality == "lossless" and not lossless:
                continue
            try:
                await refresh_one(bot, http_client, row, quality)
                if own:
                    await _mark(row.cache_key)
                fails = 0
                count["checked" if own else f"{quality} added"] += 1
                logger.info(f"Music refresh: {name} {'updated' if own else 'added'}")
            except Exception as e:
                code = e.code if isinstance(e, BotError) else None
                if quality == "lossless" and code == ErrorCode.NOT_SUPPORTED:
                    lossless = False  # says nothing about the track
                    logger.warning("Music refresh: the engine has no lossless source, only standard quality is checked")
                    continue
                if code in GONE:
                    # skipped for good; find them with: select cache_key, data from mediacache where data ?| array['refresh_error', 'no_lossless', 'no_default']
                    fails = 0
                    count["not found"] += 1
                    await _mark(row.cache_key, {"refresh_error" if own else f"no_{quality}": str(e)}, refreshed=own)
                    logger.info(f"Music refresh: {name} not found{', keeping the old file' if own else ''}: {e}")
                else:
                    fails += quality == "default"  # NetEase often lists a song without giving its file: not an outage
                    count["failed"] += 1
                    logger.warning(f"Music refresh: {name} failed: {e}")
            if fails >= MAX_FAILS_IN_ROW:
                logger.error("Music refresh: too many failures in a row, pausing for an hour")
                await asyncio.sleep(3600)
                fails = 0
            await asyncio.sleep(PAUSE)
    logger.info(f"Music refresh: pass done, {dict(count) or 'nothing to do'}")


async def music_refresh_loop(bot: Bot) -> None:
    if not settings.MUSIC_REFRESH:
        return
    await asyncio.sleep(300)  # let the bot settle after a restart
    async with httpx.AsyncClient() as http_client:
        while True:  # new tracks get their other quality the next day
            try:
                await _pass(bot, http_client, await _since(), await _since(SOUNDCLOUD_SINCE_KEY))
            except Exception:
                logger.exception("Music refresh: pass interrupted")
            await asyncio.sleep(86400)
