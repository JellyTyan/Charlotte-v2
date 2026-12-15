"""Administrative users handlers."""
import logging

from aiogram import types
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.premium import toggle_lifetime_premium, grant_sponsorship
from storage.db.repositories.users import get_user
from storage.db.repositories.saves import get_user_saves_count
from storage.db.repositories.moderation import is_user_public_saves_banned, ban_user, unban_user, ban_user_from_public_saves, unban_user_from_public_saves
from .confirmation import parse_positive_id, parse_action, create_confirmation, consume_confirmation
from .shared import admin_router, AdminStates, notify_premium_granted, show

logger = logging.getLogger("handlers.admin")


async def render_user_card(db_session: AsyncSession, user_id: int) -> tuple[str, InlineKeyboardMarkup]:
    user = await get_user(db_session, user_id)
    back = [InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back")]
    if not user:
        return f"🔎 User <code>{user_id}</code> not found in DB.", InlineKeyboardMarkup(inline_keyboard=[back])

    saves_banned = await is_user_public_saves_banned(db_session, user_id)
    saves_count = await get_user_saves_count(db_session, user_id)
    stars = user.stars_donated or 0

    if user.is_lifetime_premium:
        premium = "♾ lifetime"
    elif user.is_premium:
        premium = f"✅ until {user.premium_ends:%d.%m.%Y}"
    elif user.premium_ends:
        premium = f"❌ expired {user.premium_ends:%d.%m.%Y}"
    else:
        premium = "❌ never"
    last_used = f"{user.last_used:%d.%m.%Y}" if user.last_used else "—"

    text = (
        f"🔎 <b>User</b> <code>{user_id}</code>\n\n"
        f"👑 Premium: {premium}\n"
        f"⭐ Stars donated: {stars} (piggy bank {stars % 100}/100)\n"
        f"🚫 Banned: {'yes' if user.is_banned else 'no'}\n"
        f"🛑 Public saves ban: {'yes' if saves_banned else 'no'}\n"
        f"💾 Saves: {saves_count}\n"
        f"🕐 Last used: {last_used}"
    )

    def btn(label: str, action: str) -> InlineKeyboardButton:
        return InlineKeyboardButton(text=label, callback_data=f"admin_user:{action}:{user_id}")

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [btn("📅 +30 days", "grant30"), btn("♾ Lifetime off" if user.is_lifetime_premium else "♾ Lifetime on", "lifetime")],
        [btn("🤭 Unban" if user.is_banned else "🚫 Ban", "ban"), btn("🛑 Saves unban" if saves_banned else "🛑 Saves ban", "saves_ban")],
        [btn("🔄 Refresh", "refresh"), *back],
    ])
    return text, kb

@admin_router.callback_query(lambda c: c.data == "admin_panel_user_info")
async def handle_user_info_callback(callback: CallbackQuery, state: FSMContext):
    await show(callback, "🆔 Please send the user ID:")
    await state.set_state(AdminStates.waiting_for_user_id_info)
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_user_id_info)
async def process_user_info(message: types.Message, state: FSMContext, db_session: AsyncSession):
    raw = (message.text or "").strip()
    user_id = parse_positive_id(raw)
    if user_id is None:
        await message.answer("❌ Invalid user ID. Please send only numbers.")
        return
    await state.clear()
    text, kb = await render_user_card(db_session, user_id)
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=kb)

@admin_router.callback_query(lambda c: c.data and c.data.startswith("admin_user:"))
async def user_card_action(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession, i18n: TranslatorRunner):
    parsed = parse_action(callback.data, "admin_user", {"grant30", "lifetime", "ban", "saves_ban", "refresh"})
    if parsed is None:
        await callback.answer("Invalid action.", show_alert=True)
        return
    action, user_id = parsed
    if action == "ban" and user_id == callback.from_user.id:
        await callback.answer("You cannot ban your own administrator account.", show_alert=True)
        return
    if not await get_user(db_session, user_id):
        await callback.answer("User no longer exists.", show_alert=True)
        return
    if action == "refresh":
        await state.clear()
        text, kb = await render_user_card(db_session, user_id)
        await show(callback, text, kb)
        await callback.answer()
        return
    token = await create_confirmation(state, f"user:{action}:{user_id}")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Confirm", callback_data=f"au:{action}:{user_id}:{token}")],
        [InlineKeyboardButton(text="Cancel", callback_data=f"admin_user:refresh:{user_id}")],
    ])
    label = {"grant30": "grant 30 days of Premium", "lifetime": "toggle lifetime Premium",
             "ban": "toggle global ban", "saves_ban": "toggle public saves ban"}[action]
    await show(callback, f"<b>Confirm: {label}</b> for user <code>{user_id}</code>.\nExpires in 10 minutes.", kb)
    await callback.answer()


@admin_router.callback_query(lambda c: c.data and c.data.startswith("au:"))
async def confirm_user_action(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession, i18n: TranslatorRunner):
    parts = callback.data.split(":")
    parsed = parse_action(":".join(parts[:3]), "au", {"grant30", "lifetime", "ban", "saves_ban"})
    if len(parts) != 4 or parsed is None:
        await callback.answer("Invalid action.", show_alert=True)
        return
    action, user_id = parsed
    if not await consume_confirmation(state, f"user:{action}:{user_id}", parts[3]):
        await callback.answer("Confirmation expired or already used.", show_alert=True)
        return
    if action == "ban" and user_id == callback.from_user.id:
        await callback.answer("You cannot ban your own administrator account.", show_alert=True)
        return
    if not await get_user(db_session, user_id):
        await callback.answer("User no longer exists.", show_alert=True)
        return
    await callback.answer("Applying…")
    toast = None

    if action == "grant30":
        await grant_sponsorship(session=db_session, user_id=user_id, days=30)
        await db_session.commit()
        await notify_premium_granted(callback.bot, user_id, i18n)
        toast = "+30 days granted"
    elif action == "lifetime":
        status = await toggle_lifetime_premium(session=db_session, user_id=user_id)
        await db_session.commit()
        if status:
            await notify_premium_granted(callback.bot, user_id, i18n)
        toast = f"Lifetime: {status}"
    elif action == "ban":
        user = await get_user(db_session, user_id)
        if user and user.is_banned:
            await unban_user(session=db_session, user_id=user_id)
            toast = "Unbanned"
        else:
            await ban_user(session=db_session, user_id=user_id)
            toast = "Banned"
    elif action == "saves_ban":
        if await is_user_public_saves_banned(db_session, user_id):
            await unban_user_from_public_saves(db_session, user_id)
            toast = "Saves unbanned"
        else:
            await ban_user_from_public_saves(db_session, user_id)
            toast = "Saves banned"

    # Commit before re-reading and recording success.
    await db_session.commit()
    logger.info("Admin user action: actor=%s action=%s target=%s", callback.from_user.id, action, user_id)
    text, kb = await render_user_card(db_session, user_id)
    await show(callback, f"<b>{toast}</b>\n\n" + text, kb)
