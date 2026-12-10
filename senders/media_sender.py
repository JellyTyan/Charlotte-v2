import asyncio
import logging
import os
import random
import secrets
import time
from functools import wraps
from pathlib import Path
from typing import Awaitable, Callable, List, Optional, Tuple, Union

from aiogram import types, Bot
from aiogram.exceptions import (
    TelegramEntityTooLarge,
    TelegramRetryAfter,
    TelegramBadRequest,
    TelegramNetworkError,
    TelegramAPIError,
)
from aiogram.utils.chat_action import ChatActionSender
from aiogram.utils.media_group import MediaGroupBuilder
from sqlalchemy.ext.asyncio import AsyncSession

from utils import delete_files, translate_text, safe_truncate_html
from models.media import MediaContent, MediaType
from utils.media_paths import checked_media_path, validate_media_items
from models.errors import BotError, ErrorCode
from storage.db.crud import (
    get_user_settings,
    get_chat_settings,
    upsert_media_cache,
    get_media_cache,
)
from storage.cache import redis_client as _redis_module
from storage.cache.redis_client import cache_set
from models.settings import UserSettingsJson, ChatSettingsJson
from models.media_cache import MediaCacheDTO, CacheMetadata, CacheItemMetadata
from models.service_list import Services
from utils.statistics_helper import log_download_event
from core.config import Config
from core.metrics import metrics

logger = logging.getLogger(__name__)

_IS_LOCAL_API = Config.instance().TELEGRAM_LOCAL
AD_TEXT = "<a href='https://t.me/CharlotteFox_Bot'>Charlotte 🧡</a>"
# MediaContent fields that survive a Redis round-trip (no local paths/bytes) for the DM fallback
DM_FIELDS = (
    "telegram_file_id", "telegram_document_file_id", "cover_file_id", "full_cover_file_id", "filename",
    "width", "height", "duration", "title", "description", "performer", "is_blurred", "is_lossless", "is_nsfw", "as_document",
)

REACTION_EMOJIS = [
    "👍",
    "❤",
    "🔥",
    "🥰",
    "👏",
    "😁",
    "🤔",
    "🤯",
    "😱",
    "🎉",
    "🤩",
    "🙏",
    "👌",
    "🕊",
    "😍",
    "🐳",
    "❤‍🔥",
    "🌭",
    "💯",
    "🤣",
    "⚡",
    "🍌",
    "🏆",
    "🍾",
    "💋",
    "👻",
    "👨‍💻",
    "👀",
    "🎃",
    "😇",
    "😨",
    "🤝",
    "✍",
    "🤗",
    "🫡",
    "🎅",
    "🎄",
    "☃",
    "💅",
    "🤪",
    "🆒",
    "💘",
    "🦄",
    "😘",
    "😎",
    "👾",
]
NEGATIVITY_EMOJIS = [
    "🤬",
    "😢",
    "🤮",
    "💩",
    "🤡",
    "🥱",
    "🥴",
    "🌚",
    "💔",
    "🤨",
    "😐",
    "🍓",
    "🖕",
    "😈",
    "😴",
    "😭",
    "🤓",
    "🙈",
    "🗿",
    "🙉",
    "💊",
    "🙊",
    "🤷‍♂",
    "🤷",
    "🤷‍♀",
    "😡",
]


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


class MediaSender:
    def __init__(self):
        self._dump_lock = asyncio.Lock()
        self._files_to_cleanup: List[Path] = []

    # ==========================================
    # ХЕЛПЕРЫ (DRY)
    # ==========================================

    def _get_input_media(
        self, item: MediaContent, as_document: bool = False
    ) -> Union[str, types.InputFile]:
        """Умный селектор источника файла: Кэш -> Диск -> Память"""
        cache_id = (
            item.telegram_document_file_id if as_document else item.telegram_file_id
        )
        if cache_id:
            return cache_id

        if not as_document:
            if item.optimized_path and os.path.isfile(checked_media_path(item.optimized_path)):
                return types.FSInputFile(checked_media_path(item.optimized_path))
            if getattr(item, "optimized_content", None) and item.filename:
                return types.BufferedInputFile(item.optimized_content, item.filename)

        if item.path:
            abs_path = checked_media_path(item.path)
            if not os.path.isfile(abs_path):
                raise BotError(
                    code=ErrorCode.INTERNAL_ERROR,
                    message=f"File not found on disk: {abs_path}",
                    is_logged=True,
                )
            return types.FSInputFile(abs_path)

        if item.content and item.filename:
            return types.BufferedInputFile(item.content, item.filename)

        raise BotError(
            code=ErrorCode.SEND_ERROR, message="Missing file source", is_logged=True
        )

    def _get_thumb(self, cover_path: Optional[Union[Path, str]]) -> Optional[types.FSInputFile]:
        """Возвращает обложку, если файл действительно существует на диске"""
        if not cover_path:
            return None
        abs_path = checked_media_path(cover_path)
        if not os.path.isfile(abs_path):
            return None
        return types.FSInputFile(abs_path)

    def _check_file_size(self, item: MediaContent, is_audio: bool = False, as_document: bool = False) -> None:
        """Проверка размера файла на соответствие лимитам Telegram API"""
        
        path_to_check = item.path
        content_to_check = item.content
        
        if not as_document and item.type == MediaType.PHOTO:
            if item.optimized_path:
                path_to_check = item.optimized_path
            elif getattr(item, "optimized_content", None):
                content_to_check = item.optimized_content

        if not path_to_check and not content_to_check:
            return

        size_mb = (path_to_check.stat().st_size if path_to_check else len(content_to_check)) / (
            1024 * 1024
        )

        max_size_mb = 2000 if _IS_LOCAL_API else 50

        if size_mb > max_size_mb:
            filename = path_to_check.name if path_to_check else (item.filename or "unknown")
            raise BotError(
                code=ErrorCode.LARGE_FILE,
                message=f"File {filename} is {size_mb:.1f}MB (limit: {max_size_mb}MB)",
                is_logged=True,
            )

    @with_retry()
    async def _safe_send(self, target_obj, method_name: str, **kwargs):
        """Универсальный и безопасный вызов любого метода aiogram"""
        if "request_timeout" not in kwargs:
            kwargs["request_timeout"] = 600
        method = getattr(target_obj, method_name)
        return await method(**kwargs)

    # ==========================================
    # ДАМП В КАНАЛ (КЭШИРОВАНИЕ)
    # ==========================================

    async def _dump_media_to_cache_channel(
        self, bot: Bot, content: List[MediaContent]
    ) -> bool:
        validate_media_items(content)
        dump_channel_id = Config.instance().DUMP_CHANNEL_ID
        if not dump_channel_id:
            return False

        async with self._dump_lock:
            for item in content:
                if not item.path and not item.content:
                    continue

                try:
                    media_standard = self._get_input_media(item, as_document=False)
                    media_document = self._get_input_media(item, as_document=True)
                    thumb = self._get_thumb(item.cover)

                    # 1. Дамп стандартного формата (Photo/Video/Audio/Animation)
                    if not item.telegram_file_id:
                        if item.type == MediaType.PHOTO:
                            msg = await self._safe_send(
                                bot,
                                "send_photo",
                                chat_id=dump_channel_id,
                                photo=media_standard,
                                disable_notification=True,
                            )
                            if msg.photo:
                                item.telegram_file_id = msg.photo[-1].file_id
                            elif msg.document:
                                item.telegram_document_file_id = msg.document.file_id

                        elif item.type == MediaType.VIDEO:
                            msg = await self._safe_send(
                                bot,
                                "send_video",
                                chat_id=dump_channel_id,
                                video=media_standard,
                                thumbnail=thumb,
                                width=item.width,
                                height=item.height,
                                duration=item.duration,
                                disable_notification=True,
                                supports_streaming=True,
                            )
                            if msg.video:
                                item.telegram_file_id = msg.video.file_id
                                if msg.video.thumbnail:
                                    item.cover_file_id = msg.video.thumbnail.file_id
                            elif msg.document:
                                item.telegram_document_file_id = msg.document.file_id

                        elif item.type == MediaType.AUDIO:
                            msg = await self._safe_send(
                                bot,
                                "send_audio",
                                chat_id=dump_channel_id,
                                audio=media_standard,
                                thumbnail=thumb,
                                title=item.title,
                                performer=item.performer,
                                duration=item.duration,
                                disable_notification=True,
                            )
                            if msg.audio:
                                item.telegram_file_id = msg.audio.file_id
                                if msg.audio.thumbnail:
                                    item.cover_file_id = msg.audio.thumbnail.file_id
                            elif msg.document:
                                item.telegram_document_file_id = msg.document.file_id

                        elif item.type == MediaType.GIF:
                            msg = await self._safe_send(
                                bot,
                                "send_animation",
                                chat_id=dump_channel_id,
                                animation=media_standard,
                                thumbnail=thumb,
                                width=item.width,
                                height=item.height,
                                duration=item.duration,
                                disable_notification=True,
                            )
                            if msg.animation:
                                item.telegram_file_id = msg.animation.file_id
                                if msg.animation.thumbnail:
                                    item.cover_file_id = msg.animation.thumbnail.file_id
                            elif msg.document:
                                item.telegram_document_file_id = msg.document.file_id

                        await asyncio.sleep(0.5)  # Пауза для стабильности дампа

                    # 2. Дамп в виде документа (Raw файл)
                    if (
                        not item.telegram_document_file_id
                        and item.type != MediaType.AUDIO
                    ):
                        msg = await self._safe_send(
                            bot,
                            "send_document",
                            chat_id=dump_channel_id,
                            document=media_document,
                            thumbnail=thumb,
                            disable_notification=True,
                            disable_content_type_detection=True,
                        )
                        if msg.document:
                            item.telegram_document_file_id = msg.document.file_id
                            if msg.document.thumbnail and not getattr(
                                item, "cover_file_id", None
                            ):
                                item.cover_file_id = msg.document.thumbnail.file_id
                        elif msg.photo:
                            item.telegram_document_file_id = msg.photo[-1].file_id
                        await asyncio.sleep(0.5)

                    # 3. Дамп Full Cover для Аудио
                    if item.type == MediaType.AUDIO and not item.full_cover_file_id:
                        cover_to_dump = item.full_cover or item.cover
                        if cover_to_dump:
                            msg = await self._safe_send(
                                bot,
                                "send_document",
                                chat_id=dump_channel_id,
                                document=types.FSInputFile(checked_media_path(cover_to_dump)),
                                disable_notification=True,
                            )
                            item.full_cover_file_id = msg.document.file_id
                            await asyncio.sleep(0.5)

                except Exception as e:
                    logger.error(f"Failed to dump media to cache channel: {e}")
                    return False

        return True

    # ==========================================
    # ГЛАВНЫЙ МЕТОД ОТПРАВКИ
    # ==========================================

    async def send(
        self,
        message: types.Message,
        content: List[MediaContent],
        skip_reaction: bool = False,
        service: Optional[str] = None,
        db_session: Optional[AsyncSession] = None,
        cache_key: Optional[str] = None,
        skip_notification: bool = False,
        on_delivered: Callable[[], Awaitable[None]] | None = None,
    ) -> None:

        if not message.bot:
            raise BotError(
                code=ErrorCode.INTERNAL_ERROR,
                message="Bot instance not available",
                is_logged=True,
            )

        try:
            # 1. Сразу собираем пути для гарантированной очистки (Броня от утечек памяти)
            for item in content:
                if item.path:
                    self._files_to_cleanup.append(item.path)
                if item.optimized_path:
                    self._files_to_cleanup.append(item.optimized_path)
                if item.cover:
                    self._files_to_cleanup.append(item.cover)
                if item.full_cover:
                    self._files_to_cleanup.append(item.full_cover)

            validate_media_items(content)

            # 2. Парсим медиа
            media_items, audio_items, gif_items, caption = self._parse_media(content)

            # The caller may have read cache/settings; never hold that transaction during upload.
            if db_session is not None:
                await db_session.commit()

            # 3. Дамп в кэш-канал
            # the dump can take tens of seconds, keep the "uploading" indicator alive meanwhile
            if audio_items and not media_items:
                dump_action = "upload_voice"
            elif any(getattr(m, "type", None) == MediaType.VIDEO for m in media_items + gif_items):
                dump_action = "upload_video"
            else:
                dump_action = "upload_photo"
            async with ChatActionSender(bot=message.bot, chat_id=message.chat.id, action=dump_action):
                dump_success = await self._dump_media_to_cache_channel(message.bot, content)

            # 4. Сохранение в БД (до отправки, если дамп успешен)
            if dump_success and cache_key and db_session and service:
                await self._save_to_cache(
                    content, cache_key, service, caption, db_session
                )

            # 5. Получаем настройки пользователя/чата
            settings = UserSettingsJson()  # Fallback
            if db_session:
                settings = (
                    await get_chat_settings(db_session, message.chat.id)
                    if message.chat.id < 0
                    else await get_user_settings(db_session, message.chat.id)
                )

            show_ad = True
            if settings and hasattr(settings.profile, "bot_sign"):
                show_ad = settings.profile.bot_sign
            elif db_session and message.from_user:
                user_settings = await get_user_settings(db_session, message.from_user.id)
                if user_settings:
                    show_ad = user_settings.profile.bot_sign

            # Cache writes and settings reads must finish before the Telegram upload.
            if db_session is not None:
                await db_session.commit()

            logger.info(
                f"Sending to {message.chat.id}: {len(media_items)} media, {len(audio_items)} audio, {len(gif_items)} gif"
            )

            # 6. Отправка пользователю
            sent_all = []
            delivery_started = time.monotonic()
            delivery_outcome = "error"
            service_enum = self._get_service_enum(service) if service else None
            metric_service = service_enum.value if isinstance(service_enum, Services) else "other"
            try:
                if media_items:
                    has_video = any(getattr(m, "type", None) == MediaType.VIDEO for m in media_items)
                    media_action = ChatActionSender.upload_video if has_video else ChatActionSender.upload_photo
                    async with media_action(bot=message.bot, chat_id=message.chat.id):
                        msgs = await self._send_media_group(
                            message, media_items, caption, settings, service, show_ad, skip_notification
                        )
                        if msgs:
                            sent_all.extend(msgs)

                for audio in audio_items:
                    async with ChatActionSender.upload_voice(bot=message.bot, chat_id=message.chat.id):
                        msg = await self._send_audio(message, audio, settings, service, caption, show_ad, skip_notification)
                        if msg:
                            sent_all.append(msg)

                for gif in gif_items:
                    async with ChatActionSender.upload_video(bot=message.bot, chat_id=message.chat.id):
                        msg = await self._send_gif(message, gif, settings, service, caption, show_ad, skip_notification)
                        if msg:
                            sent_all.append(msg)
            except (BotError, TelegramBadRequest) as e:
                # chat forbids this media type for the bot (_send_gif lets the raw TelegramBadRequest through):
                # offer a deep link that delivers it in DM instead. Either way it's the chat's setting, not our bug.
                if "not enough rights" not in str(e.message):
                    raise
                # Paid downloads must deliver here or be refunded; a DM link is not delivery.
                if on_delivered is not None or not await self._offer_dm(message, content, service):
                    raise BotError(
                        code=ErrorCode.NOT_ALLOWED,
                        message=f"No media rights in chat: {e.message}",
                        service=self._get_service_enum(service) if service else None,
                    ) from e
                delivery_outcome = "deferred_dm"
                return
            except asyncio.CancelledError:
                delivery_outcome = "cancelled"
                raise
            else:
                expected = len(media_items) + len(audio_items) + len(gif_items)
                delivery_outcome = "delivered" if expected and len(sent_all) == expected else (
                    "partial" if sent_all else "empty"
                )
            finally:
                metrics.observe("charlotte_delivery_duration_seconds", time.monotonic() - delivery_started,
                                service=metric_service, outcome=delivery_outcome)

            if on_delivered is not None:
                expected = len(media_items) + len(audio_items) + len(gif_items)
                if not expected or len(sent_all) != expected:
                    raise BotError(code=ErrorCode.SEND_ERROR, message="Incomplete paid media delivery")
                await on_delivered()

            if sent_all:
                from utils.message_context import save_message_context
                from utils.recent_downloads import extract_media_from_message, push_recent_download

                user_id = message.from_user.id if message.from_user else None
                ctx_payload = {
                    "cache_key": cache_key,
                    "service": service,
                    "original_url": getattr(message, "text", None),
                    "user_id": user_id,
                }
                for sm in sent_all:
                    if sm and hasattr(sm, "message_id"):
                        await save_message_context(sm.chat.id, sm.message_id, ctx_payload)

                if user_id:
                    saved_count = 0
                    for sm in sent_all:
                        if sm and hasattr(sm, "message_id"):
                            fid, mtype, ftitle = extract_media_from_message(sm)
                            if fid and mtype in ("video", "photo", "gif"):
                                await push_recent_download(
                                    user_id=user_id,
                                    file_id=fid,
                                    media_type=mtype,
                                    title=ftitle or caption,
                                )
                                saved_count += 1
                                if saved_count >= 2:
                                    break

            # 7. Реакции (оригинальная реакция Шарлотки на скачанный контент)
            if not skip_reaction:
                if settings.profile.reactions:
                    emoji_pool = (
                        REACTION_EMOJIS + NEGATIVITY_EMOJIS
                        if settings.profile.negativity
                        else REACTION_EMOJIS
                    )
                    from utils.effects import react_safe
                    await react_safe(message, random.choice(emoji_pool))
                else:
                    try:
                        await message.react([])
                    except Exception:
                        logger.debug("best-effort call failed", exc_info=True)

            # 8. Если дамп упал, но юзеру доставили (сгенерировался file_id), сохраняем кэш постфактум
            if not dump_success and cache_key and db_session and service:
                await self._save_to_cache(
                    content, cache_key, service, caption, db_session
                )

            # 9. Логируем успешную отправку в статистику
            if db_session and service:
                service_enum = self._get_service_enum(service)
                if service_enum:
                    user_id = message.from_user.id if message.from_user else message.chat.id
                    await log_download_event(db_session, user_id, service_enum, "success")

            logger.info(f"Successfully sent all media to chat {message.chat.id}")

        finally:
            # Срабатывает ВСЕГДА, даже если бот упал с ошибкой на этапе отправки
            if self._files_to_cleanup:
                logger.debug(f"Cleaning up {len(self._files_to_cleanup)} files")
                await delete_files(self._files_to_cleanup)
                self._files_to_cleanup.clear()

    # ==========================================
    # ЛОГИКА ОТПРАВКИ КОНКРЕТНЫХ ФОРМАТОВ
    # ==========================================

    async def _send_media_group(
        self,
        message: types.Message,
        content: List[MediaContent],
        caption: Optional[str],
        settings: Union[UserSettingsJson, ChatSettingsJson],
        service: Optional[str] = None,
        show_ad: bool = True,
        skip_notification: bool = False,
    ) -> List[types.Message]:
        if not content:
            return []

        all_sent: List[types.Message] = []
        service_settings = (
            getattr(settings.services, service, None) if service else None
        )
        send_as_raw = getattr(service_settings, "raw", False) or any(item.as_document for item in content)

        for i in range(0, len(content), 10):
            group_items = content[i : i + 10]
            media_group = MediaGroupBuilder()

            # Обработка подписи и перевода (только для первого элемента)
            final_caption = ""
            if i == 0:
                if caption and getattr(service_settings, "caption", False):
                    if getattr(service_settings, "translate_caption", False):
                        caption = await translate_text(
                            caption, str(settings.profile.title_language)
                        )
                    final_caption = caption
                
                if show_ad:
                    final_caption = (final_caption + "\n\n" if final_caption else "") + AD_TEXT

                if final_caption:
                    media_group.caption = safe_truncate_html(final_caption, 1024)

            # Сборка альбома
            for item in group_items:
                self._check_file_size(item, is_audio=False, as_document=send_as_raw)
                media_input = self._get_input_media(item, as_document=send_as_raw)

                if send_as_raw:
                    media_group.add_document(media=media_input)
                elif item.type == MediaType.PHOTO:
                    media_group.add_photo(
                        media=media_input, has_spoiler=item.is_blurred
                    )
                elif item.type == MediaType.VIDEO:
                    media_group.add_video(
                        media=media_input,
                        supports_streaming=True,
                        width=item.width,
                        height=item.height,
                        duration=item.duration,
                        has_spoiler=item.is_blurred,
                        thumbnail=self._get_thumb(item.cover),
                    )

            # Отправка альбома
            action = "upload_document" if send_as_raw else "upload_video"

            try:
                async with ChatActionSender(bot=message.bot, chat_id=message.chat.id, action=action):
                    sent_messages = await self._safe_send(
                        message,
                        "answer_media_group",
                        media=media_group.build(),
                        disable_notification=skip_notification or not settings.profile.notifications,
                    )
                # Кэшируем новые file_id, если их не было
                if isinstance(sent_messages, list):
                    all_sent.extend(sent_messages)
                    for item, sent_msg in zip(group_items, sent_messages, strict=False):
                        if sent_msg.photo:
                            item.telegram_file_id = sent_msg.photo[-1].file_id
                        elif sent_msg.video:
                            item.telegram_file_id = sent_msg.video.file_id
                            if sent_msg.video.thumbnail:
                                item.cover_file_id = sent_msg.video.thumbnail.file_id
                        elif sent_msg.document:
                            item.telegram_document_file_id = sent_msg.document.file_id
                            if sent_msg.document.thumbnail:
                                item.cover_file_id = sent_msg.document.thumbnail.file_id
            except TelegramEntityTooLarge:
                raise BotError(
                    code=ErrorCode.LARGE_FILE,
                    message="File is too large for Telegram",
                    service=self._get_service_enum(service) if service else None,
                    is_logged=True,
                ) from None
            except Exception as e:
                # Telegram rejects the image as a photo (broken, or too long/large) -> fallback to documents
                if any(err in str(e) for err in ("IMAGE_PROCESS_FAILED", "PHOTO_INVALID_DIMENSIONS")) and not send_as_raw:
                    logger.warning(f"{e} in media group, retrying as documents")
                    raw_group = MediaGroupBuilder()
                    if i == 0 and final_caption:
                        raw_group.caption = safe_truncate_html(final_caption, 1024)
                    for item in group_items:
                        media_input = self._get_input_media(item, as_document=True)
                        raw_group.add_document(media=media_input)
                    try:
                        async with ChatActionSender(bot=message.bot, chat_id=message.chat.id, action="upload_document"):
                            sent_messages = await self._safe_send(
                                message,
                                "answer_media_group",
                                media=raw_group.build(),
                                disable_notification=skip_notification or not settings.profile.notifications,
                            )
                        if isinstance(sent_messages, list):
                            all_sent.extend(sent_messages)
                            continue
                    except Exception as raw_e:
                        e = raw_e

                from core.error_handler import _is_ignorable_tg_error
                if isinstance(e, TelegramBadRequest) and _is_ignorable_tg_error(e):
                    raise
                raise BotError(
                    code=ErrorCode.SEND_ERROR,
                    message=f"Failed to send media group: {e}",
                    service=self._get_service_enum(service) if service else None,
                    is_logged=True,
                    critical=True,
                ) from e

        return all_sent

    async def _send_audio(
        self,
        message: types.Message,
        audio: MediaContent,
        settings: Union[UserSettingsJson, ChatSettingsJson],
        service: Optional[str] = None,
        caption: Optional[str] = None,
        show_ad: bool = True,
        skip_notification: bool = False,
    ) -> None:
        self._check_file_size(audio, is_audio=True)
        media_input = self._get_input_media(audio, as_document=False)

        final_caption: Optional[str] = AD_TEXT if show_ad else None

        try:
            sent_msg = await self._safe_send(
                message,
                "answer_audio",
                audio=media_input,
                disable_notification=skip_notification or not settings.profile.notifications,
                thumbnail=self._get_thumb(audio.cover)
                if not audio.telegram_file_id
                else None,
                title=audio.title,
                duration=audio.duration,
                performer=audio.performer,
                caption=final_caption
            )
            if sent_msg.audio:
                audio.telegram_file_id = sent_msg.audio.file_id
                if sent_msg.audio.thumbnail:
                    audio.cover_file_id = sent_msg.audio.thumbnail.file_id
        except TelegramEntityTooLarge:
            raise BotError(
                code=ErrorCode.LARGE_FILE,
                message="Audio file is too large for Telegram",
                is_logged=True,
            ) from None
        except (TelegramNetworkError, TelegramAPIError) as e:
            raise BotError(
                code=ErrorCode.SEND_ERROR,
                message=f"Failed to send audio via Telegram: {e}",
                is_logged=True,
                critical=True,
            ) from e

        # Отправка обложки отдельным документом, если включено в настройках
        service_settings = (
            getattr(settings.services, service, None) if service else None
        )
        if getattr(service_settings, "send_covers", False):
            cover_input = audio.full_cover_file_id or self._get_thumb(
                audio.full_cover or audio.cover
            )
            if cover_input:
                sent_cover = await self._safe_send(
                    message,
                    "answer_document",
                    document=cover_input,
                    disable_notification=skip_notification or not settings.profile.notifications,
                )
                if sent_cover.document:
                    audio.full_cover_file_id = sent_cover.document.file_id

        return sent_msg

    async def _send_gif(
        self,
        message: types.Message,
        gif: MediaContent,
        settings: Union[UserSettingsJson, ChatSettingsJson],
        service: Optional[str] = None,
        caption: Optional[str] = None,
        show_ad: bool = True,
        skip_notification: bool = False,
    ) -> None:
        service_settings = (
            getattr(settings.services, service, None) if service else None
        )
        send_as_raw = getattr(service_settings, "raw", False) or gif.as_document

        self._check_file_size(gif, is_audio=False, as_document=send_as_raw)
        media_input = self._get_input_media(gif, as_document=send_as_raw)

        action = "upload_document" if send_as_raw else "upload_video"
        method = "answer_document" if send_as_raw else "answer_animation"

        final_caption = ""
        if caption and getattr(service_settings, "caption", False):
            if getattr(service_settings, "translate_caption", False):
                caption = await translate_text(
                    caption, str(settings.profile.title_language)
                )
            final_caption = caption

        if show_ad:
            final_caption = (final_caption + "\n\n" if final_caption else "") + AD_TEXT

        if not final_caption:
            final_caption = None
        else:
            final_caption = safe_truncate_html(final_caption, 1024)

        kwargs = {
            "disable_notification": skip_notification or not settings.profile.notifications,
            "caption": final_caption
        }
        if send_as_raw:
            kwargs["document"] = media_input
            kwargs["thumbnail"] = self._get_thumb(gif.cover) if not gif.telegram_document_file_id else None
        else:
            kwargs["animation"] = media_input
            kwargs["thumbnail"] = self._get_thumb(gif.cover) if not gif.telegram_file_id else None
            kwargs["width"] = gif.width
            kwargs["height"] = gif.height
            kwargs["duration"] = gif.duration

        async with ChatActionSender(bot=message.bot, chat_id=message.chat.id, action=action):
            sent_msg = await self._safe_send(
                message,
                method,
                **kwargs
            )

        # Обновляем кэш
        if send_as_raw and sent_msg.document:
            gif.telegram_document_file_id = sent_msg.document.file_id
            if sent_msg.document.thumbnail:
                gif.cover_file_id = sent_msg.document.thumbnail.file_id
        elif not send_as_raw and sent_msg.animation:
            gif.telegram_file_id = sent_msg.animation.file_id
            if sent_msg.animation.thumbnail:
                gif.cover_file_id = sent_msg.animation.thumbnail.file_id

        return sent_msg

    # ==========================================
    # РАБОТА С БД (СОХРАНЕНИЕ КЭША)
    # ==========================================

    async def _save_to_cache(
        self,
        content: List[MediaContent],
        cache_key: str,
        service: str,
        caption: Optional[str],
        db_session: AsyncSession,
    ) -> None:
        if not content:
            return

        try:
            existing = await get_media_cache(db_session, cache_key)
            existing_data: CacheMetadata = (
                existing.data if existing else CacheMetadata()
            )

            if len(content) == 1:
                item = content[0]
                dto = MediaCacheDTO(
                    cache_key=cache_key,
                    platform=service,
                    media_type=item.type.value,
                    telegram_file_id=item.telegram_file_id
                    or (existing.telegram_file_id if existing else None),
                    telegram_document_file_id=item.telegram_document_file_id
                    or (existing.telegram_document_file_id if existing else None),
                    data=CacheMetadata(
                        title=item.title or caption,
                        description=item.description or caption,
                        author=item.performer,
                        duration=item.duration,
                        cover=item.cover_file_id or existing_data.cover,
                        full_cover=item.full_cover_file_id or existing_data.full_cover,
                        width=item.width,
                        height=item.height,
                        is_blurred=item.is_blurred,
                        is_nsfw=item.is_nsfw,
                    ),
                )
            else:
                items = []
                existing_items = (
                    existing_data.items
                    if existing and existing.media_type == "gallery"
                    else []
                )
                for i, item in enumerate(content):
                    e_item = existing_items[i] if i < len(existing_items) else None
                    items.append(
                        CacheItemMetadata(
                            file_id=item.telegram_file_id
                            or (e_item.file_id if e_item else None),
                            raw_file_id=item.telegram_document_file_id
                            or (e_item.raw_file_id if e_item else None),
                            cover=item.cover_file_id
                            or (e_item.cover if e_item else None),
                            media_type=item.type.value,
                            duration=item.duration,
                            width=item.width,
                            height=item.height,
                            is_blurred=item.is_blurred
                            if item.is_blurred is not None
                            else getattr(e_item, "is_blurred", None),
                            is_nsfw=item.is_nsfw if item.is_nsfw is not None else getattr(e_item, "is_nsfw", None),
                        )
                    )
                dto = MediaCacheDTO(
                    cache_key=cache_key,
                    platform=service,
                    media_type="gallery",
                    data=CacheMetadata(title=caption, description=caption, items=items),
                )

            await upsert_media_cache(db_session, dto)
            logger.info(f"💾 Saved media to cache: {cache_key}")
        except Exception as e:
            logger.error(f"Failed to save media to cache: {e}")

    async def _offer_dm(self, message: types.Message, content: List[MediaContent], service: Optional[str]) -> bool:
        """Stash file_ids in Redis and post a t.me/<bot>?start=dm_<token> button. False if nothing to stash or posting failed."""
        # items that never reached the dump channel have no file_id: deliver the rest rather than nothing
        cached = [c for c in content if c.telegram_file_id or c.telegram_document_file_id]
        if not cached:
            logger.warning(f"No media rights in chat {message.chat.id}, but nothing cached to offer in DM")
            return False
        token = secrets.token_urlsafe(9)
        items = [{"type": c.type.value, **{f: getattr(c, f) for f in DM_FIELDS}} for c in cached]
        await cache_set(f"dm:{token}", {"items": items, "service": service}, ttl=48 * 3600)

        from utils.progress import current_context
        ctx = current_context.get()
        i18n = ctx[1] if ctx else None
        text = i18n.get("error-no-media-rights") if i18n else "Oops, I'm not allowed to send media here. Ask the admins to give me permission, and for now I can send it to you in DM."
        button = i18n.get("btn-get-in-dm") if i18n else "📩 Get in DM"
        bot = await message.bot.me()
        kb = types.InlineKeyboardMarkup(inline_keyboard=[[
            types.InlineKeyboardButton(text=button, url=f"https://t.me/{bot.username}?start=dm_{token}")
        ]])
        try:
            await message.reply(text, reply_markup=kb)
        except TelegramAPIError as e:
            logger.warning(f"Can't post DM offer in {message.chat.id}: {e}")
            return False
        logger.warning(f"No media rights in chat {message.chat.id}, offered DM link")
        return True

    def _parse_media(
        self, content: List[MediaContent]
    ) -> Tuple[
        List[MediaContent], List[MediaContent], List[MediaContent], Optional[str]
    ]:
        """Разбивает массив медиа на категории"""
        media, audio, gif, caption = [], [], [], None
        for item in content:
            if not caption:
                # Предпочитаем description (HTML-caption) над title (чистый текст)
                caption = item.description or item.title

            if item.type in (MediaType.PHOTO, MediaType.VIDEO):
                media.append(item)
            elif item.type == MediaType.AUDIO:
                audio.append(item)
            elif item.type == MediaType.GIF:
                gif.append(item)

        return media, audio, gif, caption

    def _get_service_enum(self, service_name: str) -> Optional[Services]:
        """Маппинг строкового названия сервиса в Services Enum"""
        mapping = {
            "youtube": Services.YOUTUBE,
            "ytmusic": Services.YTMUSIC,
            "reddit": Services.REDDIT,
            "tiktok": Services.TIKTOK,
            "douyin": Services.DOUYIN,
            "instagram": Services.INSTAGRAM,
            "pinterest": Services.PINTEREST,
            "twitter": Services.TWITTER,
            "spotify": Services.SPOTIFY,
            "soundcloud": Services.SOUNDCLOUD,
            "pixiv": Services.PIXIV,
            "deezer": Services.DEEZER,
            "apple_music": Services.APPLE_MUSIC,
            "applemusic": Services.APPLE_MUSIC,
        }
        return mapping.get(service_name.lower())

