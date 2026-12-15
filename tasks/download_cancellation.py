"""Cancellation shared by the Core transport and local scheduler."""
import asyncio

from models.errors import BotError, ErrorCode


def check_cancelled(event: asyncio.Event) -> None:
    if event.is_set():
        raise BotError(code=ErrorCode.DOWNLOAD_CANCELLED, message="Загрузка отменена пользователем.")
