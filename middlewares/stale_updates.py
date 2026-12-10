"""Discard expired message updates without discarding payment or migration events."""
import logging
from datetime import UTC, datetime, timedelta
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update

from core.metrics import metrics

logger = logging.getLogger(__name__)

_MESSAGE_FIELDS = (
    "message",
    "edited_message",
    "channel_post",
    "edited_channel_post",
    "business_message",
    "edited_business_message",
)


class StaleUpdatesMiddleware(BaseMiddleware):
    def __init__(self, max_age_seconds: int = 60) -> None:
        if max_age_seconds <= 0:
            raise ValueError("max_age_seconds must be positive")
        self.max_age = timedelta(seconds=max_age_seconds)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, Update):
            for field in _MESSAGE_FIELDS:
                message = getattr(event, field, None)
                if message is None:
                    continue

                # Never lose charged/refunded payments or group migrations.
                if any(
                    getattr(message, name, None) is not None
                    for name in (
                        "successful_payment", "refunded_payment",
                        "migrate_to_chat_id", "migrate_from_chat_id",
                    )
                ):
                    break

                date = message.date
                if field.startswith("edited_"):
                    date = message.edit_date or date
                if date.tzinfo is None:
                    date = date.replace(tzinfo=UTC)

                if datetime.now(UTC) - date > self.max_age:
                    metrics.inc("charlotte_stale_updates_total", kind=field)
                    logger.debug("Ignoring expired %s update %s", field, event.update_id)
                    return None
                break

        # Membership, pre-checkout, and undated callback/inline updates pass
        # through. Callback message.date describes the original message, not
        # when the user pressed its button.
        return await handler(event, data)
