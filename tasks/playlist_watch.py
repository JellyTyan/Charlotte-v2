"""New tracks of followed playlists, sent to the private chat.

One playlist at a time, each a few times a day and once for all its followers. A track counts as seen when it was
delivered or can't be had; after any other failure it is tried again at the next check, so a restart loses nothing.
"""
import asyncio
import datetime
import logging

import httpx
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError
from aiogram.types import Chat, InlineKeyboardButton, InlineKeyboardMarkup, Message, User
from fluentogram import TranslatorHub, TranslatorRunner

from models.errors import BotError, ErrorCode
from models.service_list import Services
from modules.services._music_collections import read_metadata
from modules.services._music_tracks import process_music_track
from storage.db import database_manager
from storage.db.crud import get_user_settings, mark_user_blocked
from storage.db.models import PlaylistWatch
from storage.db.repositories.playlists import add_keys, due_watches, remove_watch, reschedule
from tasks.music_refresh import GONE as TRACK_GONE
from utils.chat_action import ChatActionSender
from utils.playlist_follow import track_keys
from utils.text_utils import escape_html

logger = logging.getLogger(__name__)

INTERVAL = datetime.timedelta(hours=6)
RETRY = datetime.timedelta(hours=1)  # the service or the engine is down, not the playlist
PAUSE = 20  # s between playlists: ~1,000 of them fit into one interval
IDLE = 60
MAX_AT_ONCE = 10  # more new tracks than this are offered with a button
MAX_FAILS = 4  # in a row, a day: the playlist was deleted or closed
GONE = {ErrorCode.NOT_FOUND, ErrorCode.PRIVATE_CONTENT, ErrorCode.LOGIN_REQUIRED, ErrorCode.REGION_RESTRICTED,
        ErrorCode.INVALID_URL, ErrorCode.NOT_SUPPORTED, ErrorCode.AGE_RESTRICTED}
# Its own queue in task_manager: a user's long playlist does not hold up everyone else's new tracks.
WATCH_USER = -1


def utcnow() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def user_message(bot: Bot, user_id: int, message_id: int = 0) -> Message:
    """What the music pipeline needs of a user's message: where to answer and whose download it is."""
    return Message(
        message_id=message_id, date=utcnow(), chat=Chat(id=user_id, type="private"),
        from_user=User(id=user_id, is_bot=False, first_name=""),
    ).as_(bot)


async def send_track(track: dict, url: str, message: Message, http_client: httpx.AsyncClient, service: Services, user_id: int) -> bool:
    async with database_manager.async_session() as session:
        settings = await get_user_settings(session, message.chat.id)
        return await process_music_track(
            track, message, session, http_client, track.get("url") or url, user_id,
            service=service, logger=logger, action_sender=ChatActionSender,
            lossless_mode=getattr(getattr(settings.services, service.value.lower()), "lossless", None),
        )


def playlist_link(watch: PlaylistWatch) -> str:
    return f'<a href="{escape_html(watch.url)}">{escape_html(watch.title)}</a>'


def new_tracks(tracks: list[dict], watch: PlaylistWatch) -> list[dict]:
    known, new = {*watch.seen, *watch.offered}, []
    for track in tracks:
        keys = track_keys(track)
        if keys and track.get("artist") and track.get("title") and known.isdisjoint(keys):
            new.append(track)
            known.update(keys)
    return new


async def _add_keys(watch: PlaylistWatch, **keys: list[str]) -> bool:
    async with database_manager.async_session() as session:
        following = await add_keys(session, watch.id, **keys)
        await session.commit()
    return following


async def deliver(bot: Bot, http_client: httpx.AsyncClient, watch: PlaylistWatch, tracks: list[dict], i18n: TranslatorRunner) -> None:
    new = new_tracks(tracks, watch)
    if not new:
        return
    message = user_message(bot, watch.user_id)
    stop = InlineKeyboardButton(text=i18n.get("watch-btn-off"), callback_data=f"watch_off:{watch.id}")
    if len(new) > MAX_AT_ONCE:
        await message.answer(
            i18n.get("watch-many", title=playlist_link(watch), count=len(new)), disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=i18n.get("watch-btn-all"), callback_data=f"watch_all:{watch.id}")], [stop],
            ]),
        )
        await _add_keys(watch, offered=[key for track in new for key in track_keys(track)])
        logger.info(f"Playlist watch {watch.id}: offered {len(new)} tracks")
        return

    sent, missed = 0, []
    for track in new:
        name = f"{track['artist']} — {track['title']}"
        try:
            await send_track(track, watch.url, message, http_client, Services(watch.service), WATCH_USER)
            sent += 1
        except BotError as e:
            if e.code not in TRACK_GONE and e.code != ErrorCode.TRACK_NOT_FOUND:
                logger.warning(f"Playlist watch {watch.id}: {name} failed, next time: {e}")
                continue
            missed.append(i18n.get("skipped-track", title=escape_html(name)))
        if not await _add_keys(watch, seen=track_keys(track)):
            return  # stopped following meanwhile
    if sent or missed:
        await message.answer(
            "\n".join([i18n.get("watch-new", title=playlist_link(watch)), *missed]),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[stop]]), disable_web_page_preview=True,
            disable_notification=bool(sent),  # the tracks have already made a sound
        )
    logger.info(f"Playlist watch {watch.id}: sent {sent}, not found {len(missed)}, new {len(new)}")


async def _i18n(hub: TranslatorHub, user_id: int) -> TranslatorRunner:
    async with database_manager.async_session() as session:
        return hub.get_translator_by_locale((await get_user_settings(session, user_id)).profile.language)


async def _for_follower(watch: PlaylistWatch, action) -> None:
    """One follower's trouble must not touch the others."""
    try:
        await action
    except TelegramForbiddenError:
        async with database_manager.async_session() as session:
            await mark_user_blocked(session, watch.user_id, blocked=True)
            await session.commit()
    except Exception:
        logger.exception(f"Playlist watch {watch.id}: delivery interrupted")


async def _give_up(bot: Bot, watch: PlaylistWatch, i18n: TranslatorRunner) -> None:
    async with database_manager.async_session() as session:
        await remove_watch(session, watch.id, watch.user_id)
        await session.commit()
    logger.info(f"Playlist watch {watch.id}: {watch.url} does not open any more, removed")
    await user_message(bot, watch.user_id).answer(
        i18n.get("watch-gone", title=playlist_link(watch)), disable_web_page_preview=True)


async def check_next(bot: Bot, http_client: httpx.AsyncClient, hub: TranslatorHub) -> bool:
    """Read the playlist that has waited longest and serve its followers. False: nothing is due."""
    async with database_manager.async_session() as session:
        watches = await due_watches(session, utcnow())
    if not watches:
        return False
    ids, code, metadata = [w.id for w in watches], None, {}
    values = {"check_at": utcnow() + INTERVAL, "fails": 0}
    try:
        metadata = await read_metadata(http_client, watches[0].url, Services(watches[0].service))
        values["title"] = metadata["title"] or watches[0].title
    except Exception as e:
        code = e.code if isinstance(e, BotError) else None
        logger.warning(f"Playlist watch: {watches[0].url} was not read: {e}")
        values = {"check_at": utcnow() + INTERVAL, "fails": PlaylistWatch.fails + 1} if code in GONE else {"check_at": utcnow() + RETRY}
    async with database_manager.async_session() as session:  # first of all: a crash below must not repeat at once
        await reschedule(session, ids, **values)
        await session.commit()
    for watch in watches:
        if code in GONE and watch.fails + 1 >= MAX_FAILS:
            await _for_follower(watch, _give_up(bot, watch, await _i18n(hub, watch.user_id)))
        elif metadata:
            watch.title = values["title"]
            await _for_follower(watch, deliver(bot, http_client, watch, metadata["tracks"], await _i18n(hub, watch.user_id)))
    return True


async def playlist_watch_loop(bot: Bot, hub: TranslatorHub) -> None:
    async with httpx.AsyncClient() as http_client:
        while True:
            try:
                found = await check_next(bot, http_client, hub)
            except Exception:
                logger.exception("Playlist watch: check failed")
                found = False
            await asyncio.sleep(PAUSE if found else IDLE)
