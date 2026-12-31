"""Watched playlists (tasks/playlist_watch.py)."""
import datetime

from sqlalchemy import cast, delete, func, select, update
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import PlaylistWatch, Users
from .users import create_user, get_user


async def get_watch(session: AsyncSession, user_id: int, service: str, playlist_id: str) -> PlaylistWatch | None:
    return (await session.execute(select(PlaylistWatch).where(
        PlaylistWatch.user_id == user_id, PlaylistWatch.service == service, PlaylistWatch.playlist_id == playlist_id,
    ))).scalar_one_or_none()


async def get_user_watch(session: AsyncSession, watch_id: int, user_id: int) -> PlaylistWatch | None:
    return (await session.execute(select(PlaylistWatch).where(
        PlaylistWatch.id == watch_id, PlaylistWatch.user_id == user_id,
    ))).scalar_one_or_none()


async def list_watches(session: AsyncSession, user_id: int) -> list[PlaylistWatch]:
    return list((await session.execute(
        select(PlaylistWatch).where(PlaylistWatch.user_id == user_id).order_by(PlaylistWatch.id)
    )).scalars())


async def add_watch(
    session: AsyncSession, user_id: int, service: str, playlist_id: str, url: str, title: str,
    seen: list[str], limit: int, check_at: datetime.datetime,
) -> int | None:
    """The id of the watch, an existing one included. None: the limit is reached. The caller commits."""
    await create_user(session, user_id)
    await get_user(session, user_id, for_update=True)  # two buttons at once must not pass the limit
    if watch := await get_watch(session, user_id, service, playlist_id):
        return watch.id
    if await session.scalar(select(func.count()).where(PlaylistWatch.user_id == user_id)) >= limit:
        return None
    watch = PlaylistWatch(user_id=user_id, service=service, playlist_id=playlist_id, url=url, title=title,
                          seen=seen, check_at=check_at)
    session.add(watch)
    await session.flush()
    return watch.id


async def remove_watch(session: AsyncSession, watch_id: int, user_id: int) -> bool:
    return bool((await session.execute(
        delete(PlaylistWatch).where(PlaylistWatch.id == watch_id, PlaylistWatch.user_id == user_id)
    )).rowcount)


async def due_watches(session: AsyncSession, now: datetime.datetime) -> list[PlaylistWatch]:
    """Everyone who follows the playlist that has waited longest: it is read once for all of them."""
    active = select(PlaylistWatch).join(Users, Users.user_id == PlaylistWatch.user_id).where(
        Users.blocked_at.is_(None), Users.is_banned.is_not(True),
    )
    first = (await session.execute(
        active.where(PlaylistWatch.check_at <= now).order_by(PlaylistWatch.check_at).limit(1)
    )).scalar_one_or_none()
    if not first:
        return []
    return list((await session.execute(active.where(
        PlaylistWatch.service == first.service, PlaylistWatch.playlist_id == first.playlist_id,
    ).order_by(PlaylistWatch.id))).scalars())


async def add_keys(session: AsyncSession, watch_id: int, *, seen: list[str] = (), offered: list[str] = ()) -> bool:
    """False: the user has stopped following meanwhile."""
    return bool((await session.execute(update(PlaylistWatch).where(PlaylistWatch.id == watch_id).values(
        seen=PlaylistWatch.seen.op("||")(cast(list(seen), JSONB)),
        offered=PlaylistWatch.offered.op("||")(cast(list(offered), JSONB)),
    ).execution_options(synchronize_session=False))).rowcount)


async def take_offered(session: AsyncSession, watch_id: int, user_id: int) -> set[str]:
    """What the "Download all" button stands for; empty for the second press."""
    watch = (await session.execute(select(PlaylistWatch).where(
        PlaylistWatch.id == watch_id, PlaylistWatch.user_id == user_id,
    ).with_for_update().execution_options(populate_existing=True))).scalar_one_or_none()
    if not watch or not watch.offered:
        return set()
    offered = watch.offered
    watch.seen, watch.offered = watch.seen + offered, []
    return set(offered)


async def reschedule(session: AsyncSession, watch_ids: list[int], check_at: datetime.datetime, **values) -> None:
    await session.execute(update(PlaylistWatch).where(PlaylistWatch.id.in_(watch_ids)).values(check_at=check_at, **values)
                          .execution_options(synchronize_session=False))
