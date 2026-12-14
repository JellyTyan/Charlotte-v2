import asyncio
import logging
import random
import time
from typing import Awaitable, Callable, List, Optional

from aiogram import types
from aiogram.exceptions import TelegramBadRequest
from aiogram.utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from models.media import MediaContent, MediaType
from utils.media_paths import validate_media_items
from models.errors import BotError, ErrorCode
from storage.db.repositories.settings import get_user_settings, get_chat_settings
from models.settings import UserSettingsJson
from models.service_list import Services
from utils.statistics_helper import log_download_event
from core.metrics import metrics
from senders.captions import AD_TEXT as AD_TEXT
from senders.media_content import get_service_enum, parse_media
from senders.media_files import FileLifecycle
from senders.retry import with_retry as with_retry
from senders.dm_fallback import DM_FIELDS as DM_FIELDS, offer_dm
from senders.media_cache import MediaCache
from senders.telegram_sender import TelegramSender

logger = logging.getLogger(__name__)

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


class MediaSender:
    def __init__(self):
        self._telegram = TelegramSender(ChatActionSender)
        self._cache = MediaCache(self._telegram)
        self._files = FileLifecycle()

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
            self._files.collect(content)

            validate_media_items(content)

            # 2. Парсим медиа
            media_items, audio_items, gif_items, caption = parse_media(content)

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
                dump_success = await self._cache.dump(message.bot, content)

            # 4. Сохранение в БД (до отправки, если дамп успешен)
            if dump_success and cache_key and db_session and service:
                await self._cache.save(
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
            service_enum = get_service_enum(service) if service else None
            metric_service = service_enum.value if isinstance(service_enum, Services) else "other"
            try:
                if media_items:
                    has_video = any(getattr(m, "type", None) == MediaType.VIDEO for m in media_items)
                    media_action = ChatActionSender.upload_video if has_video else ChatActionSender.upload_photo
                    async with media_action(bot=message.bot, chat_id=message.chat.id):
                        msgs = await self._telegram.send_media_group(
                            message, media_items, caption, settings, service, show_ad, skip_notification
                        )
                        if msgs:
                            sent_all.extend(msgs)

                for audio in audio_items:
                    async with ChatActionSender.upload_voice(bot=message.bot, chat_id=message.chat.id):
                        msg = await self._telegram.send_audio(message, audio, settings, service, caption, show_ad, skip_notification)
                        if msg:
                            sent_all.append(msg)

                for gif in gif_items:
                    async with ChatActionSender.upload_video(bot=message.bot, chat_id=message.chat.id):
                        msg = await self._telegram.send_gif(message, gif, settings, service, caption, show_ad, skip_notification)
                        if msg:
                            sent_all.append(msg)
            except (BotError, TelegramBadRequest) as e:
                # chat forbids this media type for the bot (_send_gif lets the raw TelegramBadRequest through):
                # offer a deep link that delivers it in DM instead. Either way it's the chat's setting, not our bug.
                if "not enough rights" not in str(e.message):
                    raise
                # Paid downloads must deliver here or be refunded; a DM link is not delivery.
                if on_delivered is not None or not await offer_dm(message, content, service):
                    raise BotError(
                        code=ErrorCode.NOT_ALLOWED,
                        message=f"No media rights in chat: {e.message}",
                        service=get_service_enum(service) if service else None,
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
                await self._cache.save(
                    content, cache_key, service, caption, db_session
                )

            # 9. Логируем успешную отправку в статистику
            if db_session and service:
                service_enum = get_service_enum(service)
                if service_enum:
                    user_id = message.from_user.id if message.from_user else message.chat.id
                    await log_download_event(db_session, user_id, service_enum, "success")

            logger.info(f"Successfully sent all media to chat {message.chat.id}")

        finally:
            # Срабатывает ВСЕГДА, даже если бот упал с ошибкой на этапе отправки
            await self._files.cleanup()
