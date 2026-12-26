"""Telegram delivery of media groups, audio and animations."""
import logging
from typing import List, Optional, Union

from aiogram import types
from aiogram.exceptions import (
    TelegramEntityTooLarge,
    TelegramNetworkError,
    TelegramAPIError,
)
from aiogram.utils.media_group import MediaGroupBuilder

from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.settings import UserSettingsJson, ChatSettingsJson
from utils import safe_truncate_html
from senders.captions import AD_TEXT, build_visual_caption
from senders.media_content import get_service_enum
from senders.media_files import check_file_size, get_input_media, get_thumb
from senders.retry import with_retry

logger = logging.getLogger("senders.media_sender")


def wants_document(settings, service: Optional[str], content: List[MediaContent]) -> bool:
    service_settings = getattr(settings.services, service, None) if service else None
    return bool(getattr(service_settings, "raw", False)) or any(item.as_document for item in content)


class TelegramSender:
    def __init__(self, chat_action_sender):
        # Use the same ChatActionSender implementation as the orchestrator.
        self._chat_action_sender = chat_action_sender

    @with_retry()
    async def safe_send(self, target_obj, method_name: str, **kwargs):
        """Универсальный и безопасный вызов любого метода aiogram"""
        if "request_timeout" not in kwargs:
            kwargs["request_timeout"] = 600
        method = getattr(target_obj, method_name)
        return await method(**kwargs)

    async def send_media_group(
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
        send_as_raw = wants_document(settings, service, content)

        for i in range(0, len(content), 10):
            group_items = content[i : i + 10]
            media_group = MediaGroupBuilder()

            # Обработка подписи и перевода (только для первого элемента)
            final_caption = ""
            if i == 0:
                final_caption = await build_visual_caption(caption, service_settings, settings, show_ad)

                if final_caption:
                    media_group.caption = safe_truncate_html(final_caption, 1024)

            # Сборка альбома
            for item in group_items:
                check_file_size(item, is_audio=False, as_document=send_as_raw)
                media_input = get_input_media(item, as_document=send_as_raw)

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
                        thumbnail=get_thumb(item.cover),
                    )

            # Отправка альбома
            action = "upload_document" if send_as_raw else "upload_video"

            try:
                async with self._chat_action_sender(bot=message.bot, chat_id=message.chat.id, action=action):
                    sent_messages = await self.safe_send(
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
                    service=get_service_enum(service) if service else None,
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
                        media_input = get_input_media(item, as_document=True)
                        raw_group.add_document(media=media_input)
                    try:
                        async with self._chat_action_sender(bot=message.bot, chat_id=message.chat.id, action="upload_document"):
                            sent_messages = await self.safe_send(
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
                if _is_ignorable_tg_error(e):
                    raise
                raise BotError(
                    code=ErrorCode.SEND_ERROR,
                    message=f"Failed to send media group: {e}",
                    service=get_service_enum(service) if service else None,
                    is_logged=True,
                    critical=True,
                ) from e

        return all_sent

    async def send_audio(
        self,
        message: types.Message,
        audio: MediaContent,
        settings: Union[UserSettingsJson, ChatSettingsJson],
        service: Optional[str] = None,
        caption: Optional[str] = None,
        show_ad: bool = True,
        skip_notification: bool = False,
    ) -> types.Message:
        check_file_size(audio, is_audio=True)
        media_input = get_input_media(audio, as_document=False)

        final_caption: Optional[str] = AD_TEXT if show_ad else None

        try:
            sent_msg = await self.safe_send(
                message,
                "answer_audio",
                audio=media_input,
                disable_notification=skip_notification or not settings.profile.notifications,
                thumbnail=get_thumb(audio.cover)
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
            from core.error_handler import _is_ignorable_tg_error
            if _is_ignorable_tg_error(e):
                raise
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
            cover_input = audio.full_cover_file_id or get_thumb(
                audio.full_cover or audio.cover
            )
            if cover_input:
                sent_cover = await self.safe_send(
                    message,
                    "answer_document",
                    document=cover_input,
                    disable_notification=skip_notification or not settings.profile.notifications,
                )
                if sent_cover.document:
                    audio.full_cover_file_id = sent_cover.document.file_id

        return sent_msg

    async def send_gif(
        self,
        message: types.Message,
        gif: MediaContent,
        settings: Union[UserSettingsJson, ChatSettingsJson],
        service: Optional[str] = None,
        caption: Optional[str] = None,
        show_ad: bool = True,
        skip_notification: bool = False,
    ) -> types.Message:
        service_settings = (
            getattr(settings.services, service, None) if service else None
        )
        send_as_raw = getattr(service_settings, "raw", False) or gif.as_document

        check_file_size(gif, is_audio=False, as_document=send_as_raw)
        media_input = get_input_media(gif, as_document=send_as_raw)

        action = "upload_document" if send_as_raw else "upload_video"
        method = "answer_document" if send_as_raw else "answer_animation"

        final_caption = await build_visual_caption(caption, service_settings, settings, show_ad)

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
            kwargs["thumbnail"] = get_thumb(gif.cover) if not gif.telegram_document_file_id else None
        else:
            kwargs["animation"] = media_input
            kwargs["thumbnail"] = get_thumb(gif.cover) if not gif.telegram_file_id else None
            kwargs["width"] = gif.width
            kwargs["height"] = gif.height
            kwargs["duration"] = gif.duration

        async with self._chat_action_sender(bot=message.bot, chat_id=message.chat.id, action=action):
            sent_msg = await self.safe_send(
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
