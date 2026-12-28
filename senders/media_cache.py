"""Dump-channel uploads and persistence of reusable Telegram file IDs."""
import logging
from typing import List, Optional

from aiogram import Bot, types
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import Config
from models.media import MediaContent, MediaType
from models.media_cache import MediaCacheDTO, CacheMetadata, CacheItemMetadata
from storage.db.repositories.media import get_media_cache, upsert_media_cache
from utils.media_paths import checked_media_path, validate_media_items
from senders import media_files
from senders.media_files import get_input_media, get_thumb
from senders.telegram_sender import TelegramSender, photo_refused

logger = logging.getLogger("senders.media_sender")


def _has_format(item: MediaContent, as_document: bool) -> bool:
    return bool(item.telegram_document_file_id if as_document else item.telegram_file_id)


class MediaCache:
    def __init__(self, telegram: TelegramSender):
        self._telegram = telegram

    async def dump(
        self, bot: Bot, content: List[MediaContent], as_document: bool = False
    ) -> bool:
        validate_media_items(content)
        dump_channel_id = Config.instance().DUMP_CHANNEL_ID
        if not dump_channel_id:
            return False

        for item in content:
            if not item.path and not item.content:
                continue

            try:
                if item.type == MediaType.VIDEO:
                    if not _has_format(item, as_document):
                        await self._upload_video(
                            bot, item, get_input_media(item, as_document), as_document
                        )
                    continue

                media_standard = get_input_media(item, as_document=False)
                media_document = get_input_media(item, as_document=True)
                thumb = get_thumb(item.cover)

                # 1. Дамп стандартного формата (Photo/Video/Audio/Animation)
                if not item.telegram_file_id and (item.type == MediaType.AUDIO or not as_document):
                    if item.type == MediaType.PHOTO:
                        try:
                            msg = await self._telegram.safe_send(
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
                        except TelegramBadRequest as e:
                            if not photo_refused(e):
                                raise
                            logger.info(f"Caching the photo only as a file: {e}")

                    elif item.type == MediaType.AUDIO:
                        msg = await self._telegram.safe_send(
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
                        msg = await self._telegram.safe_send(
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

                # 2. Дамп в виде документа (Raw файл)
                if (
                    not item.telegram_document_file_id
                    and item.type != MediaType.AUDIO
                    and (as_document or not item.telegram_file_id)
                ):
                    msg = await self._telegram.safe_send(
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

                await self._upload_cover(bot, item)

            except Exception as e:
                logger.error(f"Failed to dump media to cache channel: {e}")
                return False

        return True

    async def _upload_cover(self, bot: Bot, item: MediaContent) -> None:
        cover = item.full_cover or item.cover
        if item.type != MediaType.AUDIO or item.full_cover_file_id or not cover:
            return
        msg = await self._telegram.safe_send(
            bot, "send_document", chat_id=Config.instance().DUMP_CHANNEL_ID,
            document=types.FSInputFile(checked_media_path(cover)), disable_notification=True,
        )
        item.full_cover_file_id = msg.document.file_id

    async def keep_covers(self, bot: Bot, content: List[MediaContent]) -> None:
        """Save full covers for people who asked for them: a cached track has only the small one inside."""
        if not Config.instance().DUMP_CHANNEL_ID:
            return
        for item in content:
            try:
                await self._upload_cover(bot, item)
            except Exception as e:
                logger.warning(f"Track cover is not cached: {e}")

    async def _upload_video(self, bot: Bot, item: MediaContent, media, as_document: bool) -> None:
        """Telegram stores bot videos untouched, so one upload in the wanted format is enough."""
        common = {
            "chat_id": Config.instance().DUMP_CHANNEL_ID,
            "thumbnail": get_thumb(item.cover),
            "disable_notification": True,
        }
        if as_document:
            msg = await self._telegram.safe_send(
                bot, "send_document", document=media, disable_content_type_detection=True, **common
            )
        else:
            msg = await self._telegram.safe_send(
                bot, "send_video", video=media, width=item.width, height=item.height,
                duration=item.duration, supports_streaming=True, **common,
            )
        sent = msg.video or msg.document
        if msg.video:
            item.telegram_file_id = sent.file_id
        elif sent:
            item.telegram_document_file_id = sent.file_id
        if sent and sent.thumbnail and not item.cover_file_id:
            item.cover_file_id = sent.thumbnail.file_id

    async def restore(self, bot: Bot, content: List[MediaContent], as_document: bool) -> bool:
        """Re-upload cached videos that exist in Telegram only in the other format.

        A file_id cannot change its type, so the file itself is taken back from Telegram.
        Returns False if something has to be downloaded again: a video that could not be converted, or a picture,
        because Telegram keeps only a compressed copy of it.
        """
        try:
            for item in content:
                other = item.telegram_file_id if as_document else item.telegram_document_file_id
                if item.type != MediaType.VIDEO or _has_format(item, as_document) or not other:
                    continue
                if media_files._IS_LOCAL_API:
                    # The API server has the file on its own disk: nothing passes through the bot.
                    file = await self._telegram.safe_send(bot, "get_file", file_id=other)
                    media = f"file://{file.file_path}"
                else:
                    data = await bot.download(other, timeout=600)
                    media = types.BufferedInputFile(data.read(), "video.mp4")
                await self._upload_video(bot, item, media, as_document)
                if not _has_format(item, as_document):
                    return False
            # ponytail: a picture that Telegram refuses as a photo is downloaded again every time; mark it if there are many
            return all(_has_format(item, as_document) for item in content if item.type in (MediaType.PHOTO, MediaType.GIF))
        except Exception as e:
            logger.warning(f"Can't convert cached video: {e}")
            return False

    async def save(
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
