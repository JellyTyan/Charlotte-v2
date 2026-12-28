"""Telegram file sources and temporary-file lifecycle."""
import logging
import os
import re
from pathlib import Path
from typing import List, Optional, Union

from aiogram import types

from core.config import Config
from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from utils import delete_files
from utils.media_paths import checked_media_path

logger = logging.getLogger("senders.media_sender")
_IS_LOCAL_API = Config.instance().TELEGRAM_LOCAL


def track_filename(item: MediaContent) -> Optional[str]:
    """"Artist - Title.flac" for people who save the track; None keeps the name on disk."""
    name = " - ".join(part for part in (item.performer, item.title) if part)
    name = " ".join(re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", name).split())[:120].strip(" .")
    if item.type != MediaType.AUDIO or not item.path or not name:
        return None
    return name + Path(item.path).suffix


def get_input_media(
    item: MediaContent, as_document: bool = False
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
        return types.FSInputFile(abs_path, filename=track_filename(item))

    if item.content and item.filename:
        return types.BufferedInputFile(item.content, item.filename)

    # Only the other format is known: Telegram still delivers it, in its own type.
    if item.telegram_file_id or item.telegram_document_file_id:
        return item.telegram_file_id or item.telegram_document_file_id

    raise BotError(
        code=ErrorCode.SEND_ERROR, message="Missing file source", is_logged=True
    )


def get_thumb(cover_path: Optional[Union[Path, str]]) -> Optional[types.FSInputFile]:
    """Возвращает обложку, если файл действительно существует на диске"""
    if not cover_path:
        return None
    abs_path = checked_media_path(cover_path)
    if not os.path.isfile(abs_path):
        return None
    return types.FSInputFile(abs_path)


def check_file_size(item: MediaContent, is_audio: bool = False, as_document: bool = False) -> None:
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


class FileLifecycle:
    """Track files for one MediaSender instance, including failed sends."""

    def __init__(self):
        self._paths: List[Path] = []

    def collect(self, content: List[MediaContent]) -> None:
        for item in content:
            if item.path:
                self._paths.append(item.path)
            if item.optimized_path:
                self._paths.append(item.optimized_path)
            if item.cover:
                self._paths.append(item.cover)
            if item.full_cover:
                self._paths.append(item.full_cover)

    async def cleanup(self) -> None:
        if self._paths:
            logger.debug(f"Cleaning up {len(self._paths)} files")
            await delete_files(self._paths)
            self._paths.clear()
