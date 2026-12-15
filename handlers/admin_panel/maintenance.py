"""Administrative maintenance handlers."""
import logging
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.types import InaccessibleMessage, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, FSInputFile
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.settings import get_global_settings, toggle_global_blocked_service
from storage.db.repositories.media import clear_all_media_cache, delete_media_cache
from middlewares.service_block import SERVICE_PATTERNS
from .confirmation import create_confirmation, consume_confirmation
from .shared import admin_router, panel_kb, show

logger = logging.getLogger("handlers.admin")

@admin_router.callback_query(lambda c: c.data == "admin_panel_get_logs")
async def admin_panel_get_logs(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    message = callback.message
    if message is None:
        return
    if not isinstance(message, InaccessibleMessage):
        try:
            await message.delete()
        except TelegramBadRequest:
            pass
    await callback.bot.send_document(
        chat_id=callback.from_user.id,
        document=FSInputFile("logs/charlotte.log"),
        caption="Here's your logs"
    )

@admin_router.callback_query(lambda c: c.data == "admin_panel_bot_settings")
async def admin_panel_bot_settings(callback: CallbackQuery, state: FSMContext):
    text = (
        "Here's my settings"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🚫 Block Services", callback_data="settings_panel_block_services"),
        ],
        [
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_back"),
        ]
    ])

    await show(callback, text, kb)
    await callback.answer()

async def render_blocked_services(db_session: AsyncSession) -> tuple[str, InlineKeyboardMarkup]:
    settings = await get_global_settings(db_session)
    blocked = settings.get("blocked_services", [])
    rows = [
        [InlineKeyboardButton(
            text=f"{'🚫' if service in blocked else '✅'} {service}",
            callback_data=f"global_service_toggle_{service}",
        )]
        for service in SERVICE_PATTERNS
    ]
    rows.append([InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_bot_settings")])
    text = (
        "🚫 <b>Blocked Services</b> (everywhere: private chats and groups)\n\n"
        f"Currently blocked: {len(blocked)}\n"
        "Tap a service to toggle it."
    )
    return text, InlineKeyboardMarkup(inline_keyboard=rows)

@admin_router.callback_query(lambda c: c.data == "settings_panel_block_services")
async def blocked_services_menu(callback: CallbackQuery, db_session: AsyncSession):
    text, kb = await render_blocked_services(db_session)
    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data and c.data.startswith("global_service_toggle_"))
async def toggle_service(callback: CallbackQuery, db_session: AsyncSession):
    service = callback.data.removeprefix("global_service_toggle_").lower()
    if service not in SERVICE_PATTERNS:
        await callback.answer("Unknown service", show_alert=True)
        return

    await toggle_global_blocked_service(db_session, service)
    await db_session.commit()

    text, kb = await render_blocked_services(db_session)
    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "admin_panel_clear_db_cache")
async def admin_panel_clear_db_cache_handler(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    token = await create_confirmation(state, "clear_cache")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Confirm deletion", callback_data=f"admin_cache_confirm:{token}")],
        [InlineKeyboardButton(text="Cancel", callback_data="admin_panel_back")],
    ])
    await show(callback, "<b>Delete the entire PostgreSQL media cache?</b>\n"
               "Cached media will have to be downloaded again. Confirmation expires in 10 minutes.", kb)
    await callback.answer()


@admin_router.callback_query(lambda c: c.data and c.data.startswith("admin_cache_confirm:"))
async def confirm_clear_db_cache(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    token = callback.data.split(":", 1)[1]
    if not await consume_confirmation(state, "clear_cache", token):
        await callback.answer("Confirmation expired or already used.", show_alert=True)
        return
    await callback.answer("Clearing cache…")
    cleared_count = await clear_all_media_cache(db_session)
    await db_session.commit()
    
    text = f"✅ Кеш успешно сброшен!\nУдалено записей: <b>{cleared_count}</b>"
    
    logger.info("Admin cleared media cache: actor=%s rows=%s", callback.from_user.id, cleared_count)
    await show(callback, text, panel_kb)

@admin_router.callback_query(lambda c: c.data and c.data.startswith("purge_cache:"))
async def admin_purge_cache_handler(callback: CallbackQuery, db_session: AsyncSession):
    token = callback.data.split("purge_cache:", 1)[1]
    from utils.message_context import resolve_purge_key
    cache_key = await resolve_purge_key(token)
    if not cache_key:
        await callback.answer("Не удалось определить ключ кэша (возможно, устарел).", show_alert=True)
        return

    # 1. Удаляем из PostgreSQL
    await delete_media_cache(db_session, cache_key)

    # 2. Удаляем из Redis (оба инстанса)
    from storage.cache.redis_client import redis_client, media_redis_client, cache_delete
    await cache_delete(cache_key)
    await cache_delete(f"mediacache:{cache_key}")
    if redis_client:
        try:
            await redis_client.delete(cache_key)
            await redis_client.delete(f"mediacache:{cache_key}")
        except Exception:
            logger.debug("best-effort call failed", exc_info=True)
    if media_redis_client:
        try:
            await media_redis_client.delete(cache_key)
            await media_redis_client.delete(f"mediacache:{cache_key}")
        except Exception:
            logger.debug("best-effort call failed", exc_info=True)

    await callback.answer(f"Кэш для {cache_key[:150]} удалён!", show_alert=True)

    # 3. Обновляем клавиатуру, помечая кнопку как выполненную
    if callback.message and isinstance(callback.message, types.Message) and callback.message.reply_markup:
        new_keyboard = []
        for row in callback.message.reply_markup.inline_keyboard:
            new_row = []
            for btn in row:
                if btn.callback_data and btn.callback_data.startswith("purge_cache:"):
                    new_row.append(InlineKeyboardButton(text="✅ Кэш очищен", callback_data="noop"))
                else:
                    new_row.append(btn)
            new_keyboard.append(new_row)
        try:
            await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=new_keyboard))
        except Exception:
            logger.debug("best-effort call failed", exc_info=True)
