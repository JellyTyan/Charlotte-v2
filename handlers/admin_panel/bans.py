"""Administrative bans handlers."""
from aiogram import types
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.moderation import ban_user, unban_user, list_of_banned_users
from .confirmation import parse_positive_id
from .shared import admin_router, AdminStates, show

@admin_router.callback_query(lambda c: c.data == "admin_panel_banlist")
async def admin_panel_banlist(callback: CallbackQuery, state: FSMContext):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🚫 Ban user", callback_data="ban_panel_ban_user"),
            InlineKeyboardButton(text="🤭 Pardon user", callback_data="ban_panel_pardon_user"),
        ],
        [
            InlineKeyboardButton(text="🐒 Ban List", callback_data="ban_panel_list"),
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back"),
        ]
    ])

    text = "🚫 Ban Management Panel\n\nChoose what to do:"

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "ban_panel_list")
async def ban_panel_list(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_banlist"),
        ]
    ])

    banned_users = await list_of_banned_users(db_session)
    if banned_users:
        text = "🐒 <b>Banned users:</b>\n\n" + "\n".join(f"• <code>{u.user_id}</code>" for u in banned_users)
    else:
        text = "🐒 Nobody is banned."

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "ban_panel_ban_user")
async def handle_ban_user_callback(callback: CallbackQuery, state: FSMContext):
    text = ("🆔 Please send the user ID:")

    await show(callback, text)
    await state.set_state(AdminStates.waiting_for_user_id_ban)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "ban_panel_pardon_user")
async def handle_pardon_user_callback(callback: CallbackQuery, state: FSMContext):
    text = ("🆔 Please send the user ID:")

    await show(callback, text)
    await state.set_state(AdminStates.waiting_for_user_id_pardon)
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_user_id_ban)
async def process_ban(message: types.Message, state: FSMContext, db_session: AsyncSession):
    message_text = message.text
    if message_text is None:
        return
    user_id_text = message_text.strip()

    user_id = parse_positive_id(user_id_text)
    if user_id is None:
        await message.answer("❌ Invalid user ID. Please send only numbers.")
        return


    if user_id == message.from_user.id:
        await message.answer("You cannot ban your own administrator account.")
        return
    await ban_user(session=db_session, user_id=user_id)
    await db_session.commit()

    await message.answer(
        (
            f"Banned user ID: <code>{user_id}</code>"
        ),
        parse_mode=ParseMode.HTML,
    )
    await state.clear()

@admin_router.message(AdminStates.waiting_for_user_id_pardon)
async def process_pardon(message: types.Message, state: FSMContext, db_session: AsyncSession):
    message_text = message.text
    if message_text is None:
        return
    user_id_text = message_text.strip()

    user_id = parse_positive_id(user_id_text)
    if user_id is None:
        await message.answer("❌ Invalid user ID. Please send only numbers.")
        return


    await unban_user(session=db_session, user_id=user_id)
    await db_session.commit()

    await message.answer(
        (
            f"Pardon user ID: <code>{user_id}</code>"
        ),
        parse_mode=ParseMode.HTML,
    )
    await state.clear()
