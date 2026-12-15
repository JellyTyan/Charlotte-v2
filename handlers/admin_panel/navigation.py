"""Administrative navigation handlers."""
from aiogram import types
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from .shared import admin_router, panel_kb, show

@admin_router.message(Command("admin_panel"))
async def admin_panel(message: types.Message, state: FSMContext) -> None:
    await state.clear()

    await message.answer(
        (
            "Hey, Jelly! Here's your buttons to play with\n"
        ),
        parse_mode=ParseMode.HTML,
        reply_markup=panel_kb,
    )

@admin_router.callback_query(lambda c: c.data == "admin_panel_back")
async def settings_back(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    text = ("Hey, Jelly! Here's your buttons to play with\n")

    await show(callback, text, panel_kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "noop")
async def admin_noop_handler(callback: CallbackQuery):
    await callback.answer()
