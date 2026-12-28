import hashlib
import logging
from aiogram import F, Router
from aiogram.types import (
    CallbackQuery,
    InlineQuery,
    InlineQueryResultCachedVideo,
    InlineQueryResultCachedPhoto,
    InlineQueryResultCachedAudio,
    InlineQueryResultCachedGif,
    InlineQueryResultsButton,
    ChosenInlineResult,
)
from aiogram.exceptions import TelegramBadRequest
from storage.db.crud import (
    search_user_saves,
    search_public_saves,
    increment_save_uses,
    search_cached_music,
)
from modules.inline.links import BUTTON_PREFIX, CACHED_PREFIX, RESULT_PREFIX, download_chosen, link_results, press_wait_button
from senders.media_content import get_service_enum
from storage.cache.redis_client import cache_get, cache_delete
from utils.recent_downloads import get_recent_downloads
from utils.statistics_helper import log_download_event
from sqlalchemy.ext.asyncio import AsyncSession
from fluentogram import TranslatorRunner

inline_router = Router(name="inline_handler")
logger = logging.getLogger(__name__)

INLINE_PAGE = 50  # Bot API max results per answerInlineQuery
INLINE_MAX_RESULTS = 1000  # each page re-runs the search with LIMIT offset+page and slices; 1001 rows ≈ 25 ms on the prod dump
INLINE_MUSIC = 10  # tracks in the common search; #music shows all of them
VISUAL_MEDIA_TYPES = ("photo", "video", "gif")

RECENT_TAGS = ("#recent", "#recents", "#недавнее", "#история", "#last")
MUSIC_TAGS = ("#music", "#музыка", "🎵", "#audio")
SAVED_TAGS = ("#saved", "#saves", "#сейв", "#сейвы")
PASTE_TRIGGERS = ("paste", "#paste", "вставить", "буфер")


def _match_hashtag(query: str, tags: tuple[str, ...]) -> tuple[bool, str]:
    """Проверяет, начинается ли запрос с одного из хэштегов."""
    q_lower = query.lower()
    for tag in tags:
        if q_lower == tag:
            return True, ""
        if q_lower.startswith(tag + " "):
            sub = query[len(tag):].strip()
            return True, sub
    return False, ""


def _media_result(result_id: str, media_type: str | None, file_id: str | None, title: str):
    if not file_id:
        return None
    if media_type == "video":
        return InlineQueryResultCachedVideo(id=result_id, title=title, video_file_id=file_id)
    if media_type == "photo":
        return InlineQueryResultCachedPhoto(id=result_id, title=title, photo_file_id=file_id)
    if media_type == "gif":
        return InlineQueryResultCachedGif(id=result_id, title=title, gif_file_id=file_id)
    if media_type == "audio":
        return InlineQueryResultCachedAudio(id=result_id, audio_file_id=file_id)
    return None


def _save_result(save, is_own: bool = True):
    return _media_result(f"save_{save.id}", save.media_type, save.telegram_file_id, f"{'💾' if is_own else '🌐'} {save.label}")


def _recent_result(item: dict):
    file_id = item.get("file_id") or ""
    key = hashlib.md5(file_id.encode(), usedforsecurity=False).hexdigest()[:8]
    return _media_result(f"recent_{key}", item.get("media_type"), file_id, f"🕒 {item.get('title') or ''}".strip())


async def _copied_result(user_id: int):
    """What /copy has put into the clipboard."""
    copied = await cache_get(f"clipboard:{user_id}") or {}
    return _media_result(
        f"paste_{user_id}", copied.get("media_type"), copied.get("file_id"), f"📋 {copied.get('title') or ''}".strip(),
    )


def _music_result(track):
    if not track.telegram_file_id or ":lossless" in track.cache_key:
        return None
    key = hashlib.md5(track.cache_key.encode(), usedforsecurity=False).hexdigest()[:8]
    return _media_result(f"{CACHED_PREFIX}{track.platform}:{key}", "audio", track.telegram_file_id, "")


def _unique(results: list) -> list:
    """One file can be recent, copied and saved at once."""
    seen: dict = {}
    for r in results:
        if r:
            file_id = next(v for k, v in r if k.endswith("_file_id") and v)
            seen.setdefault(file_id, r)
    return list(seen.values())


def _offset(inline_query: InlineQuery) -> int:
    try:
        return max(int(inline_query.offset or 0), 0)
    except ValueError:
        return 0


async def _safe_answer_inline(
    inline_query: InlineQuery,
    results: list,
    cache_time: int = 3,
    is_personal: bool = True,
    offset: int = 0,
    i18n: TranslatorRunner | None = None,
    button_key: str | None = None,
):
    """Отдаёт страницу results[offset:offset+50] с next_offset.

    results — полный список до offset + INLINE_PAGE + 1 элементов (лишний = есть следующая страница)."""
    end = offset + INLINE_PAGE
    next_offset = str(end) if len(results) > end and end < INLINE_MAX_RESULTS else ""
    results = results[offset:end]
    if not results:
        button_key = "inline-btn-nothing"
    button = None
    if button_key and not offset and i18n:  # opens the short guide, handlers/start.py
        button = InlineQueryResultsButton(text=i18n.get(button_key), start_parameter="inline")
    # Telegram rejects the whole page because of one bad file and does not name it:
    # halve the page until a part of it is accepted.
    # ponytail: the other half is lost, store the real media type of every file if that ever matters
    queue = [results]
    for _ in range(8):
        if not queue:
            return
        part = queue.pop(0)
        try:
            return await inline_query.answer(
                part, cache_time=cache_time, is_personal=is_personal, next_offset=next_offset, button=button,
            )
        except TelegramBadRequest as e:
            logger.warning(f"Failed to answer inline query with {len(part)} items: {e}")
            if "query is too old" in str(e).lower():
                return
            if len(part) > 1:
                half = len(part) // 2
                queue += [part[:half], part[half:]]


@inline_router.inline_query()
async def inline_main_handler(
    inline_query: InlineQuery,
    db_session: AsyncSession,
    i18n: TranslatorRunner,
):
    """
    Three rules for people:
    - a link: the file itself (modules/inline/links.py)
    - nothing: own recent files and saves; newcomers get popular memes
    - any text: own saves, music and memes in one list
    Old hashtags still narrow the search: #recent, #saved, #music, paste.
    """
    query = inline_query.query.strip()
    user_id = inline_query.from_user.id
    offset = _offset(inline_query)
    limit = offset + INLINE_PAGE + 1
    page = {"offset": offset, "i18n": i18n}

    links = await link_results(query, user_id, inline_query.bot, db_session, i18n)
    if links is not None:
        return await _safe_answer_inline(inline_query, links, cache_time=1, i18n=i18n)

    if _match_hashtag(query, RECENT_TAGS)[0]:
        return await _safe_answer_inline(inline_query, await _recents(user_id), cache_time=1, i18n=i18n)

    if query.lower() in PASTE_TRIGGERS:
        return await _safe_answer_inline(inline_query, _unique([await _copied_result(user_id)]), cache_time=1, i18n=i18n)

    is_music, music_query = _match_hashtag(query, MUSIC_TAGS)
    if is_music:
        tracks = await search_cached_music(db_session, music_query, limit=limit)
        # same results for everyone: let Telegram serve repeats from its own cache
        return await _safe_answer_inline(
            inline_query, _unique([_music_result(t) for t in tracks]), cache_time=300, is_personal=False, **page,
        )

    is_saved, saved_query = _match_hashtag(query, SAVED_TAGS)
    if is_saved:
        saves = await search_user_saves(db_session, user_id, query=saved_query, limit=limit)
        return await _safe_answer_inline(inline_query, _unique([_save_result(s) for s in saves]), **page)

    if not query:
        saves = await search_user_saves(db_session, user_id, limit=limit)
        results = _unique([await _copied_result(user_id), *await _recents(user_id), *map(_save_result, saves)])
        if not results:
            memes = await search_public_saves(db_session, limit=limit, media_types=VISUAL_MEDIA_TYPES)
            results = _unique([_save_result(s, is_own=False) for s in memes])
        return await _safe_answer_inline(inline_query, results, cache_time=1, button_key="inline-btn-help", **page)

    saves = await search_user_saves(db_session, user_id, query=query, limit=limit)
    # one or two letters match half of the library
    tracks = await search_cached_music(db_session, query, limit=INLINE_MUSIC, fuzzy=False) if len(query) > 2 else []
    memes = await search_public_saves(
        db_session, query=query, exclude_user_id=user_id, limit=limit, media_types=VISUAL_MEDIA_TYPES,
    )
    results = _unique([
        *map(_save_result, saves), *map(_music_result, tracks), *(_save_result(s, is_own=False) for s in memes),
    ])
    if not results and len(query) > 2:  # a typo in an artist's name
        results = _unique([_music_result(t) for t in await search_cached_music(db_session, query, limit=INLINE_MUSIC)])
    return await _safe_answer_inline(inline_query, results, **page)


async def _recents(user_id: int) -> list:
    return _unique([_recent_result(item) for item in await get_recent_downloads(user_id, limit=15)])


@inline_router.chosen_inline_result()
async def handle_chosen_inline_result(
    chosen: ChosenInlineResult,
    db_session: AsyncSession,
    i18n: TranslatorRunner,
    **data,
):
    """
    Обработка выбора инлайн-результата:
    1. save_*: увеличивает uses_count для сохранёнки/мема
    2. paste_*: очищает буфер обмена пользователя в Redis после вставки
    3. dl_*: скачивает ссылку и заменяет заготовку файлом
    4. cached_*: файл из кэша уже отправил Telegram, остаётся записать это в статистику
    """
    if chosen.result_id.startswith(RESULT_PREFIX):
        return await download_chosen(chosen, db_session=db_session, i18n=i18n, **data)
    if chosen.result_id.startswith(CACHED_PREFIX):
        service = get_service_enum(chosen.result_id.removeprefix(CACHED_PREFIX).split(":")[0])
        if service:
            await log_download_event(db_session, chosen.from_user.id, service)
    elif chosen.result_id.startswith("save_"):
        try:
            save_id = int(chosen.result_id.split("_")[1])
            user_id = chosen.from_user.id
            await increment_save_uses(db_session, save_id, user_id=user_id)
        except Exception as e:
            logger.debug(f"Failed to increment save uses: {e}")
    elif chosen.result_id.startswith("paste_"):
        try:
            user_id = chosen.from_user.id
            await cache_delete(f"clipboard:{user_id}")
            logger.info(f"Clipboard cleared for user {user_id} after inline paste")
        except Exception as e:
            logger.debug(f"Failed to clear clipboard: {e}")


@inline_router.callback_query(F.data.startswith(BUTTON_PREFIX))
async def handle_wait_button(
    callback: CallbackQuery,
    db_session: AsyncSession,
    i18n: TranslatorRunner,
    **data,
):
    await press_wait_button(callback, i18n=i18n, db_session=db_session, **data)
