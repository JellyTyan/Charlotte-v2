"""Telegram delivery of media groups, audio and animations."""
import logging
import re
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


def photo_refused(error: Exception) -> bool:
    """Telegram can't show the image as a photo: broken, too large or too long. A file still works."""
    return any(reason in str(error) for reason in ("IMAGE_PROCESS_FAILED", "PHOTO_INVALID_DIMENSIONS"))


def _only_file(item: MediaContent) -> bool:
    """Already refused as a photo: the cache channel has it only as a file."""
    return item.type == MediaType.PHOTO and not item.telegram_file_id and bool(item.telegram_document_file_id)


def _only_photo(item: MediaContent) -> bool:
    """The original is not at hand (a DM link from a group): a compressed photo is better than an error."""
    return item.type == MediaType.PHOTO and not (item.telegram_document_file_id or item.path or item.content)


def _refused_items(error: Exception, items: List[MediaContent]) -> List[MediaContent]:
    number = re.search(r"message #(\d+)", str(error))
    if number and 0 < int(number[1]) <= len(items):
        return [items[int(number[1]) - 1]]
    return [item for item in items if item.type == MediaType.PHOTO] or items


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
        final_caption = safe_truncate_html(
            await build_visual_caption(caption, service_settings, settings, show_ad) or "", 1024
        )

        # Telegram doesn't mix files with photos in one album: refused photos go last, on their own
        as_document = wants_document(settings, service, content)
        as_files = [c for c in content if (not _only_photo(c) if as_document else _only_file(c))]
        as_media = [c for c in content if not any(c is f for f in as_files)]
        queue = [
            (items[i : i + 10], as_document)
            for items, as_document in ((as_media, False), (as_files, True))
            for i in range(0, len(items), 10)
        ]

        while queue:
            group_items, send_as_raw = queue.pop(0)
            media_group = MediaGroupBuilder()

            # Подпись только у первого элемента
            if not all_sent and final_caption:
                media_group.caption = final_caption

            # Сборка альбома
            for item in group_items:
                check_file_size(item, is_audio=False, as_document=send_as_raw)
                media_input = get_input_media(item, as_document=send_as_raw)

                if send_as_raw:
                    media_group.add_document(media=media_input, disable_content_type_detection=True)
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
                if photo_refused(e) and not send_as_raw:
                    refused = _refused_items(e, group_items)
                    logger.warning(f"{e} in media group, sending {len(refused)} of {len(group_items)} as documents")
                    accepted = [c for c in group_items if not any(c is f for f in refused)]
                    if accepted:
                        queue.insert(0, (accepted, False))
                    queue.append((refused, True))
                    continue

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
            kwargs["disable_content_type_detection"] = True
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
