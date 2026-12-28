import asyncio
import logging
import time
from typing import Awaitable, Callable, List, Optional

from aiogram import types
from aiogram.exceptions import TelegramBadRequest
from utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from models.media import MediaContent, MediaType
from utils.engine_files import is_private
from utils.media_paths import validate_media_items
from models.errors import BotError, ErrorCode
from storage.db.repositories.media import delete_media_cache
from storage.db.repositories.settings import get_user_settings, get_chat_settings
from models.settings import UserSettingsJson
from models.service_list import Services
from core.metrics import metrics
from senders.captions import AD_TEXT as AD_TEXT, inline_caption
from senders.media_content import get_service_enum, parse_media
from senders.media_files import FileLifecycle
from senders.retry import with_retry as with_retry
from senders import dump_queue
from senders.dm_fallback import DM_FIELDS as DM_FIELDS, offer_dm
from senders.media_cache import MediaCache
from senders.telegram_sender import TelegramSender, wants_document
from senders.delivery_events import (
    NEGATIVITY_EMOJIS as NEGATIVITY_EMOJIS,
    REACTION_EMOJIS as REACTION_EMOJIS,
    apply_reaction, record_message_history, record_success,
)

logger = logging.getLogger(__name__)


class MediaSender:
    def __init__(self):
        self._telegram = TelegramSender(ChatActionSender)
        self._cache = MediaCache(self._telegram)
        self._files = FileLifecycle()

    @staticmethod
    async def _settings(message: types.Message, db_session: Optional[AsyncSession]):
        if not db_session:
            return UserSettingsJson()
        get = get_chat_settings if message.chat.id < 0 else get_user_settings
        return await get(db_session, message.chat.id)

    async def restore_format(
        self,
        message: types.Message,
        cached: List[MediaContent],
        service: Optional[str],
        db_session: AsyncSession,
        cache_key: Optional[str] = None,
    ) -> bool:
        """Make cached videos available in the format this chat wants. False: download again."""
        settings = await self._settings(message, db_session)
        await db_session.commit()  # never hold the transaction during upload
        before = [(c.telegram_file_id, c.telegram_document_file_id) for c in cached]
        ok = await self._cache.restore(message.bot, cached, wants_document(settings, service, cached))
        if cache_key and service and before != [(c.telegram_file_id, c.telegram_document_file_id) for c in cached]:
            await self._cache.save(cached, cache_key, service, cached[0].title, db_session)
        return ok

    async def send_cached(
        self,
        message: types.Message,
        cached: List[MediaContent],
        service: str,
        db_session: AsyncSession,
        cache_key: str,
        **kwargs,
    ) -> bool:
        """False: download again (another format is wanted, or Telegram has lost the file)."""
        if not await self.restore_format(message, cached, service, db_session, cache_key):
            return False
        try:
            await self.send(message, cached, service=service, db_session=db_session, **kwargs)
        except (BotError, TelegramBadRequest) as e:
            if not dump_queue.file_lost(e):
                raise
            logger.warning(f"{cache_key} is gone from Telegram, downloading again: {e}")
            await delete_media_cache(db_session, cache_key)
            return False
        return True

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
            if is_private(content):
                cache_key = None

            # 2. Парсим медиа
            media_items, audio_items, gif_items, caption = parse_media(content)

            # Настройки нужны до дампа: видео загружается один раз, сразу в нужном виде
            settings = await self._settings(message, db_session)

            # The caller may have read cache/settings; never hold that transaction during upload.
            if db_session is not None:
                await db_session.commit()

            as_document = wants_document(settings, service, content)

            # 3. An inline message can only show a file that Telegram already has: upload it to the cache channel first
            if getattr(message, "inline_message_id", None):
                # the upload can take tens of seconds, keep the "uploading" indicator alive meanwhile
                if audio_items and not media_items:
                    dump_action = "upload_voice"
                elif any(getattr(m, "type", None) == MediaType.VIDEO for m in media_items + gif_items):
                    dump_action = "upload_video"
                else:
                    dump_action = "upload_photo"
                async with ChatActionSender(bot=message.bot, chat_id=message.chat.id, action=dump_action):
                    dumped = await self._cache.dump(message.bot, content, as_document)
                if dumped and cache_key and db_session and service:
                    await self._cache.save(content, cache_key, service, caption, db_session)
                await message.deliver(
                    content, as_document,
                    # Telegram itself writes "via @bot" above inline messages, no signature needed.
                    None if audio_items and not media_items else await inline_caption(caption, settings, service),
                )
                await record_success(message, db_session, service)
                return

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
                # chat forbids this media type for the bot (send_gif lets the raw TelegramBadRequest through):
                # offer a deep link that delivers it in DM instead. Either way it's the chat's setting, not our bug.
                if "not enough rights" not in str(e.message):
                    raise
                # Paid downloads must deliver here or be refunded; a DM link is not delivery.
                if on_delivered is None:
                    await self._cache.dump(message.bot, content, as_document)  # the DM link needs file_ids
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

            await record_message_history(message, sent_all, cache_key, service, caption)

            # 7. Реакции (оригинальная реакция Шарлотки на скачанный контент)
            await apply_reaction(message, settings, skip_reaction)

            # 8. The person has the file. Cache it now and copy it to the cache channel in the background
            if cache_key and db_session and service:
                files = dump_queue.new_files(content)
                await self._cache.keep_covers(message.bot, content)
                await self._cache.save(content, cache_key, service, caption, db_session)
                await dump_queue.push(cache_key, files)

            # 9. Логируем успешную отправку в статистику
            await record_success(message, db_session, service)

            logger.info(f"Successfully sent all media to chat {message.chat.id}")

        finally:
            # Срабатывает ВСЕГДА, даже если бот упал с ошибкой на этапе отправки
            await self._files.cleanup()
