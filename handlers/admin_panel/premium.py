"""Administrative premium handlers."""
import logging
import datetime
import secrets
import time
from aiogram import types
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from fluentogram import TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.premium import toggle_lifetime_premium, grant_sponsorship
from storage.db.premium_compensation import count_recipients, grant_compensation, notification_text, recent_campaigns
from utils import escape_html
from .confirmation import parse_positive_id
from .shared import admin_router, AdminStates, notify_premium_granted, show

logger = logging.getLogger("handlers.admin")

@admin_router.callback_query(lambda c: c.data == "admin_panel_premium")
async def admin_panel_premium(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🦐 Toggle MY lifetime", callback_data="admin_panel_toggle_premium"),
            InlineKeyboardButton(text="🍄 Toggle lifetime by ID", callback_data="admin_panel_toggle_lifetime_premium"),
        ],
        [
            InlineKeyboardButton(text="📅 Grant 1 Month", callback_data="admin_panel_grant_month_premium"),
        ],
        [InlineKeyboardButton(text="🎁 Compensation +7 days", callback_data="admin_compensation_menu")],
        [InlineKeyboardButton(text="Compensation history", callback_data="admin_compensation_history")],
        [
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back"),
        ]
    ])

    text = "✡ <b>Premium</b>\n\nTip: 🔎 User info shows a user's status and has the same actions."

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "admin_panel_toggle_premium")
async def admin_toggle_premium(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back"),
        ]
    ])

    premium_status = await toggle_lifetime_premium(session=db_session, user_id=callback.from_user.id)

    text = (f"Changed premium status to <code>{premium_status}</code>")

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "admin_panel_toggle_lifetime_premium")
async def handle_toggle_lifetime_premium_callback(callback: CallbackQuery, state: FSMContext):
    text = ("🆔 Please send the user ID:")

    await show(callback, text)
    await state.set_state(AdminStates.waiting_for_user_id)
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_user_id)
async def process_user_id(message: types.Message, state: FSMContext, db_session: AsyncSession, i18n: TranslatorRunner):
    message_text = message.text
    if message_text is None:
        return
    user_id_text = message_text.strip()

    user_id = parse_positive_id(user_id_text)
    if user_id is None:
        await message.answer("❌ Invalid user ID. Please send only numbers.")
        return


    await state.clear()
    premium_status = await toggle_lifetime_premium(session=db_session, user_id=user_id)
    await db_session.commit()

    await message.answer(
        (
            f"Changed premium status to <code>{premium_status}</code>"
        ),
        parse_mode=ParseMode.HTML,
    )

    if premium_status:
        await notify_premium_granted(message.bot, user_id, i18n)

    await state.clear()

@admin_router.callback_query(lambda c: c.data == "admin_panel_grant_month_premium")
async def handle_grant_month_premium_callback(callback: CallbackQuery, state: FSMContext):
    text = ("📅 Please send the user ID to grant 30 days of premium:")

    await show(callback, text)
    await state.set_state(AdminStates.waiting_for_user_id_grant_month)
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_user_id_grant_month)
async def process_grant_month_premium(message: types.Message, state: FSMContext, db_session: AsyncSession, i18n: TranslatorRunner):
    message_text = message.text
    if message_text is None:
        return
    user_id_text = message_text.strip()

    user_id = parse_positive_id(user_id_text)
    if user_id is None:
        await message.answer("❌ Invalid user ID. Please send only numbers.")
        return


    await state.clear()
    await grant_sponsorship(session=db_session, user_id=user_id, days=30)
    await db_session.commit()

    await message.answer(
        (
            f"✅ Granted 30 days of premium to user ID: <code>{user_id}</code>"
        ),
        parse_mode=ParseMode.HTML,
    )

    await notify_premium_granted(message.bot, user_id, i18n)

    await state.clear()

_COMPENSATION_AUDIENCES = {
    "active": "Active in the last 30 calendar days",
    "premium": "All current temporary Premium users",
}

_COMPENSATION_TTL = 600

def _private_admin_callback(callback: CallbackQuery) -> bool:
    return bool(callback.message and callback.message.chat.id == callback.from_user.id)

def _compensation_back() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Back to Premium", callback_data="admin_panel_premium"),
    ]])

@admin_router.callback_query(lambda c: c.data == "admin_compensation_menu")
async def compensation_menu(callback: CallbackQuery, state: FSMContext):
    if not _private_admin_callback(callback):
        await callback.answer("Open the admin panel in a private chat.", show_alert=True)
        return
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Active users · 30 days", callback_data="admin_compensation:active")],
        [InlineKeyboardButton(text="Current temporary Premium", callback_data="admin_compensation:premium")],
        [InlineKeyboardButton(text="Back", callback_data="admin_panel_premium")],
    ])
    await show(callback, "<b>Premium compensation: +7 days</b>\n\n"
               "Choose ONE audience. Both exclude lifetime Premium, banned and known blocked users. "
               "Existing temporary Premium is extended, not replaced. No Stars are charged or credited.", kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data in ("admin_compensation:active", "admin_compensation:premium"))
async def compensation_select(callback: CallbackQuery, state: FSMContext):
    if not _private_admin_callback(callback):
        await callback.answer("Private chat only.", show_alert=True)
        return
    mode = callback.data.split(":", 1)[1]
    await state.clear()
    await state.update_data(compensation_mode=mode)
    await state.set_state(AdminStates.waiting_for_compensation_note)
    await show(callback, f"<b>{_COMPENSATION_AUDIENCES[mode]}</b>\n\n"
               "Send the apology text and signature (1–1500 characters). "
               "Recipients will receive it in a silent private message with a +7 days heading.",
               _compensation_back())
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_compensation_note)
async def compensation_note(message: types.Message, state: FSMContext, db_session: AsyncSession):
    if message.from_user is None or message.chat.id != message.from_user.id:
        return
    note = (message.text or "").strip()
    if not note or len(note) > 1500:
        await message.answer("Send 1–1500 characters of plain text.")
        return
    mode = (await state.get_data()).get("compensation_mode")
    if mode not in _COMPENSATION_AUDIENCES:
        await state.clear()
        await message.answer("Draft expired. Reopen Premium compensation.")
        return
    count = await count_recipients(db_session, mode)
    await db_session.commit()
    token = secrets.token_hex(16)
    await state.update_data(compensation_token=token, compensation_note=note,
                            compensation_deadline=time.time() + _COMPENSATION_TTL)
    await state.set_state(AdminStates.waiting_for_compensation_confirm)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"Confirm +7 days (~{count})", callback_data=f"admin_comp_confirm:{token}")],
        [InlineKeyboardButton(text="Cancel", callback_data="admin_panel_premium")],
    ])
    await message.answer(
        f"<b>Confirm compensation</b>\n{_COMPENSATION_AUDIENCES[mode]}\n"
        f"Estimated recipients: <b>{count}</b> (recalculated at confirmation).\n"
        "This is a new grant, not a notification-only action. Do not run both audiences for the same outage.\n"
        "Confirmation expires in 10 minutes.\n\n"
        f"<b>Private message preview:</b>\n{escape_html(notification_text(note))}",
        parse_mode=ParseMode.HTML, reply_markup=kb,
    )

@admin_router.callback_query(lambda c: c.data and c.data.startswith("admin_comp_confirm:"))
async def compensation_confirm(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    if not _private_admin_callback(callback):
        await callback.answer("Private chat only.", show_alert=True)
        return
    token = callback.data.split(":", 1)[1]
    draft = await state.get_data()
    mode, note = draft.get("compensation_mode"), draft.get("compensation_note")
    if (await state.get_state() != AdminStates.waiting_for_compensation_confirm.state
            or token != draft.get("compensation_token") or mode not in _COMPENSATION_AUDIENCES
            or not note or time.time() >= draft.get("compensation_deadline", 0)):
        await callback.answer("This confirmation has expired or was already used.", show_alert=True)
        return
    await callback.answer("Applying compensation…")
    count = await grant_compensation(db_session, token, callback.from_user.id, mode, note)
    await db_session.commit()  # grant and outbox must be durable before any Telegram side effect
    # Do not let an old callback erase a newer draft.
    if (await state.get_data()).get("compensation_token") == token:
        await state.clear()
    if count is None:
        await show(callback, "This campaign was already committed. No additional days were granted.", _compensation_back())
        return
    logger.info("Premium compensation %s committed: audience=%s recipients=%s", token, mode, count)
    await show(callback, f"<b>Compensation committed</b>\nGranted: {count} users.\n"
               "Private notices are queued. See Compensation history for delivery progress.", _compensation_back())

@admin_router.callback_query(lambda c: c.data == "admin_compensation_history")
async def compensation_history(callback: CallbackQuery, db_session: AsyncSession):
    if not _private_admin_callback(callback):
        await callback.answer("Private chat only.", show_alert=True)
        return
    campaigns = await recent_campaigns(db_session)
    await db_session.commit()
    lines = ["<b>Compensation history (last 10)</b>"]
    for c in campaigns:
        waiting = c["recipient_count"] - c["sent"] - c["failed"] - c["skipped"]
        lines.append(f"{c['created_at'].astimezone(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · {c['mode']}\n"
                     f"Granted: {c['recipient_count']} | Sent: {c['sent']} | "
                     f"Failed: {c['failed']} | Skipped: {c['skipped']} | Pending: {waiting}")
    if not campaigns:
        lines.append("No campaigns yet.")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Refresh", callback_data="admin_compensation_history")],
        [InlineKeyboardButton(text="Back", callback_data="admin_panel_premium")],
    ])
    await show(callback, "\n\n".join(lines), kb)
    await callback.answer()
