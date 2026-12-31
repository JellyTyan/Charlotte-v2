"""Following playlists: /playlists, the buttons under a playlist and under its new tracks (tasks/playlist_watch.py)."""
import httpx
from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import CallbackQuery, ForceReply, InlineKeyboardButton, InlineKeyboardMarkup, Message
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from handlers.settings import safe_edit_text
from models.service_list import Services
from modules.services._music_collections import dispatch_music, read_metadata
from modules.services.apple_music.handler import APPLE_REGEX
from modules.services.deezer.handler import DEEZER_REGEX
from modules.services.router import service_router
from modules.services.soundcloud.handler import SOUNDCLOUD_REGEX
from modules.services.spotify.handler import SPOTIFY_REGEX
from modules.services.ytmusic.handler import YTMUSIC_REGEX
from storage.cache.redis_client import cache_get
from storage.db.crud import check_if_user_premium
from storage.db.repositories.playlists import add_watch, get_user_watch, list_watches, remove_watch, take_offered
from tasks import playlist_watch
from utils import extract_url
from utils.playlist_follow import instead_of_download, offer, one_button, track_keys
from utils.text_utils import escape_html

router = Router(name="playlists")
logger = playlist_watch.logger

LIMIT_FREE = 3
LIMIT_SPONSOR = 20
MUSIC_LINKS = (SPOTIFY_REGEX, APPLE_REGEX, DEEZER_REGEX, YTMUSIC_REGEX, SOUNDCLOUD_REGEX)
ADD_MARK = "➕"  # every translation of watch-add starts with it: a reply to that message is a link to follow


async def _limit(session: AsyncSession, user_id: int) -> int:
    return LIMIT_SPONSOR if await check_if_user_premium(session, user_id) else LIMIT_FREE


async def _set_button(callback: CallbackQuery, markup: InlineKeyboardMarkup | None) -> None:
    try:
        await callback.message.edit_reply_markup(reply_markup=markup)
    except Exception:  # too old or already changed: the answer to the press says everything
        logger.debug("best-effort call failed", exc_info=True)


async def _add(session: AsyncSession, user_id: int, data: dict, i18n: TranslatorRunner) -> tuple[int | None, str]:
    """The watch and, without one, why not."""
    limit = await _limit(session, user_id)
    watch_id = await add_watch(session, user_id, **data, limit=limit, check_at=playlist_watch.utcnow() + playlist_watch.INTERVAL)
    await session.commit()
    if watch_id:
        return watch_id, i18n.get("watch-on")
    return None, i18n.get("watch-limit" if limit == LIMIT_SPONSOR else "watch-limit-free", limit=limit, sponsor=LIMIT_SPONSOR)


@router.message(F.chat.type == "private", Command("playlists"))
@router.message(F.chat.type == "private", F.text, F.reply_to_message.from_user.is_bot, F.reply_to_message.text.startswith(ADD_MARK))
async def playlists_command(message: Message, **data) -> None:
    """The list, or with a link: follow the playlist from now on without downloading it."""
    i18n, db_session, user_id = data["i18n"], data["db_session"], message.from_user.id
    if message.text.startswith("/") and len(message.text.split()) == 1:
        text, markup = await _list(db_session, user_id, i18n)
        await message.answer(text, reply_markup=markup)
        return
    link = next(filter(None, (extract_url(regex, message.text) for regex in MUSIC_LINKS)), None)
    if not link:
        await message.answer(i18n.get("watch-not-playlist"))
        return

    async def only_follow(metadata: dict, url: str, service: Services) -> None:
        if metadata["type"] != "playlist" or not metadata.get("id"):
            await message.answer(i18n.get("watch-not-playlist"))
            return
        watch_id, text = await _add(db_session, user_id, offer(metadata, url, service), i18n)
        if watch_id:
            text = i18n.get("watch-added", title=escape_html(metadata["title"]), count=len(metadata["tracks"]))
        await message.answer(text, reply_markup=one_button(i18n.get("watch-btn-off"), f"watch_off:{watch_id}") if watch_id else None)

    token = instead_of_download.set(only_follow)
    try:  # short links, blocked services and errors are handled as for any other link
        await service_router.propagate_event("message", message.model_copy(update={"text": link}), **data)
    finally:
        instead_of_download.reset(token)


@router.callback_query(lambda c: c.data == "watch_add")
async def ask_link(callback: CallbackQuery, i18n: TranslatorRunner) -> None:
    await callback.answer()
    try:  # the question takes the place of the list, which is out of date once a playlist is added
        await callback.message.delete()
    except Exception:  # older than 48 hours
        logger.debug("best-effort call failed", exc_info=True)
    await playlist_watch.user_message(callback.bot, callback.from_user.id).answer(
        i18n.get("watch-add"), reply_markup=ForceReply(input_field_placeholder="https://"))


@router.callback_query(lambda c: c.data and c.data.startswith("watch_on:"))
async def follow(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession) -> None:
    user_id = callback.from_user.id
    data = await cache_get(f"follow:{callback.data.split(':', 1)[1]}")
    if not data:
        await callback.answer(i18n.get("watch-expired"), show_alert=True)
        return
    watch_id, text = await _add(db_session, user_id, data, i18n)
    await callback.answer(text, show_alert=True)
    if watch_id:
        await _set_button(callback, one_button(i18n.get("watch-btn-off"), f"watch_off:{watch_id}"))


@router.callback_query(lambda c: c.data and c.data.startswith("watch_off:"))
async def unfollow(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession) -> None:
    await remove_watch(db_session, int(callback.data.split(":")[1]), callback.from_user.id)
    await db_session.commit()
    await callback.answer(i18n.get("watch-off"))
    await _set_button(callback, None)


@router.callback_query(lambda c: c.data and c.data.startswith("watch_all:"))
async def download_offered(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession, http_client: httpx.AsyncClient) -> None:
    user_id = callback.from_user.id
    watch = await get_user_watch(db_session, int(callback.data.split(":")[1]), user_id)
    await db_session.commit()
    if not watch or not watch.offered:
        await callback.answer(i18n.get("watch-nothing"), show_alert=True)
        return
    await callback.answer()
    service = Services(watch.service)
    metadata = await read_metadata(http_client, watch.url, service)
    offered = await take_offered(db_session, watch.id, user_id)  # after the read: if that fails, the button still works
    await db_session.commit()
    if not offered:  # pressed twice
        return
    await _set_button(callback, one_button(i18n.get("watch-btn-off"), f"watch_off:{watch.id}"))
    message = playlist_watch.user_message(callback.bot, user_id, callback.message.message_id)
    tracks = [track for track in metadata["tracks"] if not offered.isdisjoint(track_keys(track))]
    if not tracks:
        await message.answer(i18n.get("watch-nothing"))
        return

    async def download_track(track: dict, url: str) -> bool:
        return await playlist_watch.send_track(track, url, message, http_client, service, user_id)

    await dispatch_music(
        {**metadata, "tracks": tracks, "track_count": len(tracks)}, message, db_session, i18n, watch.url, user_id,
        None, download_track, service=service, logger=logger,
    )


async def _list(session: AsyncSession, user_id: int, i18n: TranslatorRunner) -> tuple[str, InlineKeyboardMarkup]:
    watches, limit = await list_watches(session, user_id), await _limit(session, user_id)
    await session.commit()
    rows = [[InlineKeyboardButton(text=f"🔕 {watch.title[:50]} · {watch.service}", callback_data=f"watch_del:{watch.id}")] for watch in watches]
    rows.append([InlineKeyboardButton(text=i18n.get("watch-btn-add"), callback_data="watch_add")])
    rows.append([InlineKeyboardButton(text=i18n.settings.back(), callback_data="settings_main")])
    text = i18n.get("watch-list", count=len(watches), limit=limit) if watches else i18n.get("watch-list-empty", limit=limit)
    return text, InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(lambda c: c.data == "watch_list" or c.data and c.data.startswith("watch_del:"))
async def watch_list(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession) -> None:
    if callback.data != "watch_list":
        await remove_watch(db_session, int(callback.data.split(":")[1]), callback.from_user.id)
        await db_session.commit()
    await safe_edit_text(callback, *await _list(db_session, callback.from_user.id, i18n), ParseMode.HTML)
    await callback.answer(i18n.get("watch-off") if callback.data != "watch_list" else None)
