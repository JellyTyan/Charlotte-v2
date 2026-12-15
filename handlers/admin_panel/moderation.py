"""Administrative moderation handlers."""
import logging
from aiogram import types
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
from fluentogram import TranslatorHub
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.saves import get_pending_public_save, moderate_public_save, get_save_by_id
from storage.db.repositories.settings import get_user_settings
from storage.db.repositories.moderation import ban_user_from_public_saves, unban_user_from_public_saves, list_public_saves_banned_users
from utils import escape_html
from .confirmation import parse_positive_id, parse_action
from .shared import admin_router, AdminStates, show

logger = logging.getLogger("handlers.admin")

async def show_pending_save(message: types.Message, db_session: AsyncSession) -> None:
    save = await get_pending_public_save(db_session)
    if not save:
        await message.answer("🧹 Очередь публичных мемов пуста.")
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Одобрить", callback_data=f"admin_save:approve:{save.id}"),
            InlineKeyboardButton(text="↩️ Оставить личным", callback_data=f"admin_save:reject:{save.id}"),
        ],
        [
            InlineKeyboardButton(text="🚫 Заблокировать автора", callback_data=f"admin_save:ban_author:{save.id}"),
        ],
    ])
    caption = f"<b>{escape_html(save.label or "Без названия")}</b>\n👤 Автор: <code>{save.user_id}</code>"
    send = {
        "photo": message.bot.send_photo,
        "video": message.bot.send_video,
        "audio": message.bot.send_audio,
        "gif": message.bot.send_animation,
    }.get(save.media_type, message.bot.send_document)
    await send(message.chat.id, save.telegram_file_id, caption=caption, parse_mode=ParseMode.HTML, reply_markup=keyboard)

@admin_router.message(Command("moderate_saves"))
async def moderate_saves(message: types.Message, db_session: AsyncSession) -> None:
    await show_pending_save(message, db_session)

@admin_router.callback_query(lambda c: c.data == "admin_saves_next")
async def moderate_saves_from_panel(callback: CallbackQuery, db_session: AsyncSession) -> None:
    if isinstance(callback.message, types.Message):
        await show_pending_save(callback.message, db_session)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data and c.data.startswith("admin_save:"))
async def moderate_save_callback(
    callback: CallbackQuery,
    db_session: AsyncSession,
    _translator_hub: TranslatorHub,
) -> None:
    parsed = parse_action(callback.data, "admin_save", {"approve", "reject", "ban_author"})
    if parsed is None or parsed[1] > 2**31 - 1:
        await callback.answer("Invalid moderation action.", show_alert=True)
        return
    action, save_id = parsed
    save = await get_save_by_id(db_session, save_id)
    if not save:
        await callback.answer("Сохранёнка не найдена", show_alert=True)
        return

    if not save.is_public or save.is_approved:
        await callback.answer("This submission has already been moderated.", show_alert=True)
        return

    owner_id = save.user_id
    label = save.label or "Без названия"

    # Действие: заблокировать автора от предложки мемов
    if action == "ban_author":
        moderated = await moderate_public_save(db_session, save_id, approve=False, commit=False)
        if moderated is None:
            await callback.answer("This submission has already been moderated or withdrawn.", show_alert=True)
            return
        # The ban helper commits both changes together.
        await ban_user_from_public_saves(db_session, owner_id)
        logger.info("Admin moderation: actor=%s action=%s save=%s owner=%s", callback.from_user.id, action, save_id, owner_id)

        if callback.bot and owner_id:
            try:
                settings = await get_user_settings(db_session, owner_id)
                lang = settings.profile.language if (settings and settings.profile) else "ru"
                user_i18n = _translator_hub.get_translator_by_locale(lang)
                await callback.bot.send_message(
                    chat_id=owner_id,
                    text=user_i18n.saves.mod.banned(),
                    parse_mode=ParseMode.HTML,
                )
            except Exception as e:
                logger.warning(f"Could not notify user {owner_id} about public saves ban: {e}")

        if isinstance(callback.message, types.Message):
            await callback.message.edit_reply_markup(reply_markup=None)
            await show_pending_save(callback.message, db_session)
        await callback.answer(f"🚫 Автор {owner_id} заблокирован от предложки", show_alert=True)
        return

    is_approve = action == "approve"
    moderated = await moderate_public_save(db_session, save_id, approve=is_approve)

    if moderated is None:
        await callback.answer("This submission has already been moderated or withdrawn.", show_alert=True)
        return
    logger.info("Admin moderation: actor=%s action=%s save=%s owner=%s", callback.from_user.id, action, save_id, owner_id)
    if callback.bot and owner_id:
        try:
            settings = await get_user_settings(db_session, owner_id)
            lang = settings.profile.language if (settings and settings.profile) else "ru"
            user_i18n = _translator_hub.get_translator_by_locale(lang)

            if is_approve:
                notif_text = user_i18n.saves.mod.approved(label=escape_html(label))
            else:
                notif_text = user_i18n.saves.mod.rejected(label=escape_html(label))

            await callback.bot.send_message(
                chat_id=owner_id,
                text=notif_text,
                parse_mode=ParseMode.HTML,
            )
        except (TelegramForbiddenError, TelegramBadRequest) as e:
            logger.warning(f"Could not send moderation notification to user {owner_id}: {e}")
        except Exception as e:
            logger.error(f"Unexpected error notifying user {owner_id} about moderation: {e}", exc_info=True)

    if isinstance(callback.message, types.Message):
        await callback.message.edit_reply_markup(reply_markup=None)
        await show_pending_save(callback.message, db_session)
    await callback.answer("Опубликовано" if moderated and is_approve else "Оставлено личным")

@admin_router.callback_query(lambda c: c.data == "admin_panel_saves_bans")
async def admin_panel_saves_bans(callback: CallbackQuery, state: FSMContext):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🚫 Заблокировать по ID", callback_data="saves_ban_user"),
            InlineKeyboardButton(text="✅ Разблокировать по ID", callback_data="saves_unban_user"),
        ],
        [
            InlineKeyboardButton(text="📋 Список заблокированных", callback_data="saves_ban_list"),
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back"),
        ]
    ])
    text = "🛑 <b>Управление блокировкой предложки мемов</b>\n\nВыберите действие:"

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "saves_ban_list")
async def saves_ban_list(callback: CallbackQuery, db_session: AsyncSession):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_saves_bans")]
    ])
    banned = await list_public_saves_banned_users(db_session)
    if not banned:
        text = "📋 Список заблокированных от предложки пуст."
    else:
        text = "🛑 <b>Заблокированные от предложки пользователи:</b>\n\n" + "\n".join(f"• <code>{uid}</code>" for uid in banned)

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "saves_ban_user")
async def handle_saves_ban_callback(callback: CallbackQuery, state: FSMContext):
    text = "🆔 Введите Telegram ID пользователя для блокировки предложки:"
    await show(callback, text)
    await state.set_state(AdminStates.waiting_for_user_id_saves_ban)
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_user_id_saves_ban)
async def process_saves_ban(message: types.Message, state: FSMContext, db_session: AsyncSession):
    raw = (message.text or "").strip()
    user_id = parse_positive_id(raw)
    if user_id is None:
        await message.answer("❌ ID должен содержать только цифры. Попробуйте ещё раз:")
        return
    await ban_user_from_public_saves(db_session, user_id)
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 К управлению предложкой", callback_data="admin_panel_saves_bans")]
    ])
    await message.answer(f"🚫 Пользователь <code>{user_id}</code> заблокирован от предложения мемов в публичную библиотеку!", parse_mode=ParseMode.HTML, reply_markup=kb)

@admin_router.callback_query(lambda c: c.data == "saves_unban_user")
async def handle_saves_unban_callback(callback: CallbackQuery, state: FSMContext):
    text = "🆔 Введите Telegram ID пользователя для разблокировки предложки:"
    await show(callback, text)
    await state.set_state(AdminStates.waiting_for_user_id_saves_unban)
    await callback.answer()

@admin_router.message(AdminStates.waiting_for_user_id_saves_unban)
async def process_saves_unban(message: types.Message, state: FSMContext, db_session: AsyncSession):
    raw = (message.text or "").strip()
    user_id = parse_positive_id(raw)
    if user_id is None:
        await message.answer("❌ ID должен содержать только цифры. Попробуйте ещё раз:")
        return
    await unban_user_from_public_saves(db_session, user_id)
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 К управлению предложкой", callback_data="admin_panel_saves_bans")]
    ])
    await message.answer(f"✅ Пользователь <code>{user_id}</code> разблокирован и снова может предлагать мемы!", parse_mode=ParseMode.HTML, reply_markup=kb)
