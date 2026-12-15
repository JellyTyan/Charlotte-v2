"""Administrative broadcast handlers."""
import logging
import datetime
import asyncio
import secrets
import time
from aiogram import types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramRetryAfter, TelegramForbiddenError, TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.membership import get_list_user_ids, get_news_subscribers_ids, get_all_chat_ids
from states import NewsSpamGroup
from . import background
from .shared import admin_router, show

logger = logging.getLogger("handlers.admin")

BROADCAST_TTL = 600
MAX_TEXT_LENGTH = 3500
MAX_RETRIES = 3


@admin_router.callback_query(lambda c: c.data == "admin_panel_news")
async def admin_panel_news(callback: CallbackQuery, state: FSMContext):
    if background.is_running("broadcast"):
        await callback.answer("A broadcast is already running.", show_alert=True)
        return
    await state.clear()
    await state.set_state(NewsSpamGroup.news_spam)
    await show(callback, "Send plain text for the news (up to 3500 characters).",
               InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Cancel", callback_data="admin_panel_back")]]))
    await callback.answer()


@admin_router.message(NewsSpamGroup.news_spam)
async def proccess_spam_news(message: types.Message, state: FSMContext) -> None:
    text = message.text
    if not text or not text.strip() or len(text.encode("utf-16-le")) // 2 > MAX_TEXT_LENGTH:
        await message.answer("Send 1–3500 characters of plain text.")
        return
    token = secrets.token_hex(12)
    await state.update_data(message_text=text, news_token=token, news_expires=time.time() + BROADCAST_TTL)
    await state.set_state(NewsSpamGroup.accept_news_spam)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="To subscribers", callback_data=f"news_send:sub:{token}")],
        [InlineKeyboardButton(text="Force to all users and groups", callback_data=f"news_send:all:{token}")],
        [InlineKeyboardButton(text="Cancel", callback_data=f"news_cancel:{token}")],
    ])
    await message.answer("Broadcast preview (plain text; expires in 10 minutes):\n\n" + text,
                         reply_markup=kb, parse_mode=None)


async def _draft(state: FSMContext, token: str):
    data = await state.get_data()
    if (await state.get_state() != NewsSpamGroup.accept_news_spam.state
            or data.get("news_token") != token or time.time() >= data.get("news_expires", 0)
            or not data.get("message_text")):
        return None
    return data["message_text"]


@admin_router.callback_query(lambda c: c.data and (c.data.startswith("news_send:") or c.data in {"news_spam_subscribers", "news_spam_force_all"}))
async def process_spam_news_to_chats(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession) -> None:
    parts = callback.data.split(":")
    if len(parts) != 3 or parts[1] not in {"sub", "all"}:
        await callback.answer("Old confirmation. Create a new draft.", show_alert=True)
        return
    message_text = await _draft(state, parts[2])
    if message_text is None:
        await callback.answer("Confirmation expired or already used.", show_alert=True)
        return
    if background.is_running("broadcast"):
        await callback.answer("A broadcast is already running.", show_alert=True)
        return
    if parts[1] == "sub":
        user_ids = await get_news_subscribers_ids(db_session)
    else:
        user_ids = await get_list_user_ids(db_session) + await get_all_chat_ids(db_session)
    sender_id = callback.from_user.id
    user_ids = [uid for uid in dict.fromkeys(user_ids) if uid != sender_id]
    await db_session.commit()
    if not user_ids:
        # An empty audience is not a send: keep the draft and its original TTL.
        audience = "subscribers" if parts[1] == "sub" else "recipients"
        await callback.answer(f"No eligible {audience}. Draft kept; choose another audience or cancel.")
        return
    await state.clear()
    if background.start("broadcast", lambda: _run_broadcast(callback.bot, sender_id, user_ids, message_text)):
        logger.info("Admin broadcast started: actor=%s audience=%s recipients=%s", sender_id, parts[1], len(user_ids))
        await callback.answer(f"Broadcast started: {len(user_ids)} recipients")
        await show(callback, f"Broadcast started for {len(user_ids)} recipients.",
                   InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Back", callback_data="admin_panel_back")]]))


async def _run_broadcast(bot: Bot, sender_id: int, user_ids: list[int], message_text: str) -> None:
    start_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    success_send = 0
    error_send = 0

    for user_id in user_ids:

        if await send_message_safe(bot, user_id, message_text):
            success_send += 1
        else:
            error_send += 1

        await asyncio.sleep(0.05)

    end_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    done_message = (
        "The mailing has been completed\n"
        "Beginning at {start_time}\n"
        "Ended at {end_time}\n"
        "Number of chats: {total_chat}\n"
        "Successfully sent: {success_send}\n"
        "Errors: {error_send}"
    ).format(
        start_time=start_time,
        end_time=end_time,
        total_chat=len(user_ids),
        success_send=success_send,
        error_send=error_send,
    )

    logger.info("Admin broadcast finished: actor=%s sent=%s failed=%s", sender_id, success_send, error_send)
    await bot.send_message(chat_id=sender_id, text=done_message, parse_mode=None)

async def _remember_gone(chat_id: int, reason: str) -> None:
    """Broadcasts run as a background task without the request's db_session."""
    from storage.db import database_manager
    from storage.db.crud import mark_chat_gone, mark_user_blocked
    try:
        async with database_manager.async_session() as session:
            if chat_id > 0:
                await mark_user_blocked(session, chat_id, blocked=True)
            else:
                await mark_chat_gone(session, chat_id, reason)
            await session.commit()
    except Exception as e:
        logger.warning(f"Could not mark {chat_id} as gone: {e}")

async def send_message_safe(bot: Bot, user_id: int, text: str) -> bool:
    """
    Функция отправки сообщения с обработкой ошибок и ретраями.
    Возвращает True, если отправлено успешно, иначе False.
    """
    for attempt in range(MAX_RETRIES + 1):
        try:
            await bot.send_message(chat_id=user_id, text=text, parse_mode=None)
            return True
        except TelegramRetryAfter as e:
            logger.warning("Broadcast rate limited; retry_after=%s", e.retry_after)
            if attempt == MAX_RETRIES:
                return False
            await asyncio.sleep(e.retry_after)
        except TelegramForbiddenError as e:
            await _remember_gone(user_id, e.message)
            return False
        except TelegramBadRequest as e:
            logger.debug("Broadcast bad request for %s: %s", user_id, e)
            return False
        except Exception:
            logger.exception("Broadcast send failed for %s", user_id)
            return False
    return False


@admin_router.callback_query(lambda c: c.data and (c.data.startswith("news_cancel:") or c.data == "news_spam_decline"))
async def decline_spam_news(callback: CallbackQuery, state: FSMContext) -> None:
    token = callback.data.removeprefix("news_cancel:")
    data = await state.get_data()
    # Expiry prevents sending, not closing the preview. Only the matching
    # draft may be cleared; an old cancel button must not discard a new one.
    if (callback.data.startswith("news_cancel:")
            and await state.get_state() == NewsSpamGroup.accept_news_spam.state
            and data.get("news_token") == token):
        await state.clear()
        await callback.answer("Cancelled")
        await show(callback, "Broadcast cancelled.",
                   InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Back", callback_data="admin_panel_back")]]))
        return
    # A legacy, replaced or already consumed preview can still be closed.
    # Do not offer the global Back action here: it would clear a newer draft.
    await callback.answer("Preview closed")
    await show(callback, "Broadcast preview closed.")
