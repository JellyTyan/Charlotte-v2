"""Deliver compensation notices at a conservative rate, outside DB transactions."""
import asyncio
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramRetryAfter

from storage.db import database_manager
from storage.db.premium_compensation import claim_notice, finish_notice, notification_text

logger = logging.getLogger(__name__)


async def premium_compensation_loop(bot: Bot) -> None:
    while True:
        try:
            async with database_manager.async_session() as session:
                notice = await claim_notice(session)
                await session.commit()
            if notice is None:
                await asyncio.sleep(10)
                continue
            status, delay = "skipped", 0
            if notice["reachable"]:
                try:
                    await asyncio.wait_for(bot.send_message(
                        chat_id=notice["user_id"], text=notification_text(notice["note"]),
                        parse_mode=None, disable_notification=True,
                    ), timeout=30)
                    status = "sent"
                except TelegramRetryAfter as exc:
                    status, delay = "pending", max(1, int(exc.retry_after) + 1)
                except Exception as exc:
                    # No grant rollback: group/inline users may not have opened a DM.
                    logger.info("Compensation notice failed for %s: %s", notice["user_id"], type(exc).__name__)
                    status = "failed"
            async with database_manager.async_session() as session:
                await finish_notice(session, notice, status, delay)
                await session.commit()
            await asyncio.sleep(delay or 0.1)  # at most 10 DMs/s in one process
        except Exception:
            logger.exception("Compensation notification worker failed")
            await asyncio.sleep(10)
