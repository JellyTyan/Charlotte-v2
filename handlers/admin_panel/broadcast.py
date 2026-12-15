"""Administrative broadcast handlers."""
import logging
import datetime
import asyncio
from aiogram import types, Bot
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramRetryAfter, TelegramForbiddenError, TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.membership import get_list_user_ids, get_news_subscribers_ids, get_all_chat_ids
from states import NewsSpamGroup
from utils import escape_markdown
from .shared import admin_router, show

logger = logging.getLogger("handlers.admin")

@admin_router.callback_query(lambda c: c.data == "admin_panel_news")
async def admin_panel_news(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(NewsSpamGroup.news_spam)
    text = "Send a message with the news"

    await show(callback, text)

@admin_router.message(NewsSpamGroup.news_spam)
async def proccess_spam_news(message: types.Message, state: FSMContext) -> None:
    escaped_text = escape_markdown(str(message.text))
    text = "Are you sure you want to send such a message?\n" f"> {escaped_text}"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="To subscribers", callback_data="news_spam_subscribers"),
            InlineKeyboardButton(text="Force to all", callback_data="news_spam_force_all"),
        ],
        [
            InlineKeyboardButton(text="Cancel", callback_data="news_spam_decline"),
        ]
    ])

    await state.update_data(message_text=escaped_text)
    await state.set_state(NewsSpamGroup.accept_news_spam)
    await message.answer(
        text, reply_markup=kb, parse_mode=ParseMode.MARKDOWN_V2
    )

@admin_router.callback_query(lambda c: c.data in ["news_spam_subscribers", "news_spam_force_all"])
async def process_spam_news_to_chats(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession) -> None:
    data = await state.get_data()
    chat_id = callback.from_user.id
    message_text = data.get("message_text", "")

    await callback.answer("Mailing list started")
    await state.clear()

    if callback.data == "news_spam_subscribers":
        user_ids = await get_news_subscribers_ids(db_session)
    else:
        user_ids = await get_list_user_ids(db_session)
        chat_ids = await get_all_chat_ids(db_session)
        user_ids.extend(chat_ids)

    asyncio.create_task(
        _run_broadcast(callback.bot, chat_id, user_ids, message_text)
    )

async def _run_broadcast(bot: Bot, sender_id: int, user_ids: list[int], message_text: str) -> None:
    start_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    success_send = 0
    error_send = 0

    for user_id in user_ids:
        if user_id == sender_id:
            continue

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

    await bot.send_message(chat_id=sender_id, text=done_message)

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
    try:
        await bot.send_message(chat_id=user_id, text=text, parse_mode=ParseMode.MARKDOWN_V2)
        return True

    except TelegramRetryAfter as e:
        # Если словили лимит, ждем указанное время и пробуем снова (рекурсия)
        logger.warning(f"Rate limit hit for user {user_id}, waiting {e.retry_after}s")
        await asyncio.sleep(e.retry_after)
        return await send_message_safe(bot, user_id, text)

    except TelegramForbiddenError as e:
        # Пользователь заблокировал бота / бота выгнали из чата — отмечаем, через 30 дней запись удалится
        await _remember_gone(user_id, e.message)
        return False

    except TelegramBadRequest as e:
        # Ошибка запроса (например, чат не найден)
        logger.debug(f"Bad request for user {user_id}: {e}")
        return False

    except Exception as e:
        # Любая другая непредвиденная ошибка
        logger.error(f"Unexpected error sending message to {user_id}: {e}")
        return False

@admin_router.callback_query(lambda c: c.data == "news_spam_decline")
async def decline_spam_news(callback: CallbackQuery, state: FSMContext) -> None:
    try:
        await callback.message.delete()
    except TelegramBadRequest:
        pass
    await state.clear()
    await callback.answer()
