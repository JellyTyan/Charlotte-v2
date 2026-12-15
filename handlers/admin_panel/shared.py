"""Administrative shared handlers."""
import logging
from typing import Optional
from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import InaccessibleMessage, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from fluentogram import TranslatorRunner
from utils.effects import send_message_with_effect, EFFECT_FIREWORKS
from aiogram import Router
from middlewares.admin_check import AdminMiddleware

admin_router = Router()
admin_router.message.middleware(AdminMiddleware())
admin_router.callback_query.middleware(AdminMiddleware())

logger = logging.getLogger("handlers.admin")

class AdminStates(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_user_id_ban = State()
    waiting_for_user_id_pardon = State()
    waiting_for_user_id_grant_month = State()
    waiting_for_user_id_saves_ban = State()
    waiting_for_user_id_saves_unban = State()
    waiting_for_user_id_info = State()
    waiting_for_compensation_note = State()
    waiting_for_compensation_confirm = State()
    waiting_for_action_confirm = State()

statistic_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👯 Global Stats", callback_data="admin_panel_statistic"),
            InlineKeyboardButton(text="📈 Top Services", callback_data="statistic_top_services"),
        ],
        [
            InlineKeyboardButton(text="😔 User Premium stats", callback_data="statistic_premium_stats"),
            InlineKeyboardButton(text="📊 Service Stats", callback_data="statistic_service_usage"),
        ],
        [
            InlineKeyboardButton(text="🔍 Check DB", callback_data="statistic_membership_check"),
            InlineKeyboardButton(text="🗑 Clean Old Stats", callback_data="statistic_clean_old"),
        ],
        [
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back"),
        ],
    ])

panel_kb = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✡ Premium", callback_data="admin_panel_premium"),
        InlineKeyboardButton(text="📈 Statistic", callback_data="admin_panel_statistic"),
    ],
    [
        InlineKeyboardButton(text="😔 Ban List", callback_data="admin_panel_banlist"),
        InlineKeyboardButton(text="🐀 Bot Settings", callback_data="admin_panel_bot_settings"),
    ],
    [
        InlineKeyboardButton(text="📝 Get Logs", callback_data="admin_panel_get_logs"),
        InlineKeyboardButton(text="📰 News spam", callback_data="admin_panel_news"),
    ],
    [
        InlineKeyboardButton(text="🗑 Сбросить кеш БД", callback_data="admin_panel_clear_db_cache"),
        InlineKeyboardButton(text="🧹 Модерация мемов", callback_data="admin_saves_next"),
    ],
    [
        InlineKeyboardButton(text="🛑 Бан предложки мемов", callback_data="admin_panel_saves_bans"),
        InlineKeyboardButton(text="🔎 User info", callback_data="admin_panel_user_info"),
    ],
])

async def show(callback: CallbackQuery, text: str, reply_markup: Optional[InlineKeyboardMarkup] = None) -> None:
    """Edits the panel message in place, or sends a new one if it can't be edited."""
    message = callback.message
    if message is None or isinstance(message, InaccessibleMessage):
        if callback.bot:
            await callback.bot.send_message(callback.from_user.id, text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        return
    try:
        await message.edit_text(text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        # Re-tapping the same screen with unchanged data
        if "message is not modified" not in str(e):
            raise

async def notify_premium_granted(bot: Optional[Bot], user_id: int, i18n: TranslatorRunner) -> None:
    if bot is None:
        return
    try:
        await send_message_with_effect(bot, user_id, i18n.get("premium-granted"), effect_id=EFFECT_FIREWORKS)
    except Exception as e:
        logger.error(f"Failed to send premium notification to user {user_id}: {e}")
