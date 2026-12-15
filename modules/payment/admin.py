import logging
from html import escape
from aiogram import Router, Bot
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from storage.db.crud import (
    get_global_settings,
    update_global_settings,
    get_payment_by_charge_id,
    update_payment_status,
    refund_donation_stars,
    sync_historical_donations,
)
from middlewares.admin_check import AdminMiddleware

admin_router = Router(name="payment_admin")
admin_router.message.middleware(AdminMiddleware())
logger = logging.getLogger(__name__)

@admin_router.message(Command("add_supporter"))
async def add_supporter_command(message: Message, db_session: AsyncSession):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: /add_supporter <name>")
        return

    supporter_name = args[1].strip()

    settings = await get_global_settings(db_session)
    supporters = settings.get("supporters", [])

    if supporter_name in supporters:
        await message.answer(f"⚠️ {escape(supporter_name)} is already in the supporters list.")
        return

    supporters.append(supporter_name)
    await update_global_settings(db_session, "supporters", supporters)

    await message.answer(f"✅ Added {escape(supporter_name)} to supporters list!")

@admin_router.message(Command("remove_supporter"))
async def remove_supporter_command(message: Message, db_session: AsyncSession):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: /remove_supporter <name>")
        return

    supporter_name = args[1].strip()

    settings = await get_global_settings(db_session)
    supporters = settings.get("supporters", [])

    if supporter_name not in supporters:
        await message.answer(f"⚠️ {escape(supporter_name)} is not in the supporters list.")
        return

    supporters.remove(supporter_name)
    await update_global_settings(db_session, "supporters", supporters)

    await message.answer(f"✅ Removed {escape(supporter_name)} from supporters list!")

@admin_router.message(Command("list_supporters"))
async def list_supporters_command(message: Message, db_session: AsyncSession):
    settings = await get_global_settings(db_session)
    supporters = settings.get("supporters", [])

    if not supporters:
        await message.answer("💝 No supporters yet.")
        return

    text = "💝 <b>Supporters List:</b>\n\n"
    for idx, supporter in enumerate(supporters, 1):
        text += f"{idx}. {escape(supporter)}\n"

    await message.answer(text, parse_mode=ParseMode.HTML)

@admin_router.message(Command("refund"))
async def refund_command(message: Message, bot: Bot, db_session: AsyncSession):
    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "Usage:\n"
            "• `/refund <telegram_payment_charge_id>` (if payment exists in database)\n"
            "• `/refund <telegram_payment_charge_id> <user_id>` (if payment not found in database)",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    charge_id = args[1].strip()
    user_id = None
    if len(args) >= 3:
        try:
            user_id = int(args[2].strip())
        except ValueError:
            await message.answer("❌ User ID must be an integer.")
            return

    payment = await get_payment_by_charge_id(db_session, charge_id)

    if not payment:
        if not user_id:
            await message.answer(
                "❌ Payment not found in database.\n"
                "To attempt a refund for a payment not in the database, please specify the User ID:\n"
                "Usage: `/refund <telegram_payment_charge_id> <user_id>`",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            await bot.refund_star_payment(
                user_id=user_id,
                telegram_payment_charge_id=charge_id
            )
            await message.answer(
                f"✅ Successfully refunded payment <code>{escape(charge_id)}</code> to user <code>{user_id}</code> (directly, bypassed DB)",
                parse_mode=ParseMode.HTML
            )
        except Exception as e:
            logger.error(f"Direct refund failed: {e}")
            await message.answer("❌ Refund failed. See server logs.")
        return

    if payment.status == "refunded":
        await message.answer("❌ This payment was already refunded")
        return

    telegram_refunded = False
    try:
        await bot.refund_star_payment(
            payment.user_id,
            telegram_payment_charge_id=charge_id,
        )
        telegram_refunded = True
        await update_payment_status(db_session, charge_id, "refunded")

        if payment.payload.startswith("support_") or payment.payload.startswith("sponsor_"):
            new_stars, new_end = await refund_donation_stars(db_session, payment.user_id, payment.amount)
            end_str = new_end.strftime("%d.%m.%Y") if new_end else "None"
            text = (
                f"✅ Refunded {payment.amount} {payment.currency} to user <code>{payment.user_id}</code>.\n"
                f"⭐ Remaining stars: <b>{new_stars}</b> | Premium ends: <b>{end_str}</b>"
            )
        else:
            text = f"✅ Refunded {payment.amount} {payment.currency} to user {payment.user_id}"
        # Persist local accounting before attempting to notify the administrator.
        await db_session.commit()
    except Exception:
        await db_session.rollback()
        logger.exception("Admin refund failed; telegram_refunded=%s charge_id=%s", telegram_refunded, charge_id)
        if telegram_refunded:
            await message.answer("Telegram accepted the refund, but local accounting failed. "
                                 "Reconcile the payment in the database; do not retry blindly.")
        else:
            await message.answer("❌ Refund failed or the result is unknown. Check Telegram and server logs before retrying.")
        return
    logger.info("Admin refund committed: actor=%s charge_id=%s", message.from_user.id, charge_id)
    await message.answer(text, parse_mode=ParseMode.HTML)


@admin_router.message(Command("sync_donations"))
async def sync_donations_command(message: Message, db_session: AsyncSession):
    msg = await message.answer("🔄 Syncing historical donations...")
    try:
        synced_count = await sync_historical_donations(db_session)
        await db_session.commit()
    except Exception:
        await db_session.rollback()
        logger.exception("Sync donations failed")
        await msg.edit_text("❌ Sync failed. See server logs.")
        return
    await msg.edit_text(f"✅ Historical donations synced successfully!\nUpdated <b>{synced_count}</b> users.", parse_mode=ParseMode.HTML)
