"""Recoverable refunds for paid YouTube downloads."""
import logging

from sqlalchemy import select, update

from storage.db import database_manager
from storage.db.models import Payment

logger = logging.getLogger(__name__)


async def refund_video_payment(bot, charge_id: str, session_factory=None) -> bool:
    """Persist refund intent first; retry safely after a crash or API failure."""
    factory = session_factory or database_manager.async_session
    async with factory() as session:
        await session.execute(
            update(Payment).where(
                Payment.telegram_payment_charge_id == charge_id,
                Payment.status == "pending",
            ).values(status="refund_pending")
        )
        await session.commit()

    async with factory() as session:
        payment = (await session.execute(
            select(Payment).where(Payment.telegram_payment_charge_id == charge_id).with_for_update()
        )).scalar_one_or_none()
        if payment is None:
            return False
        if payment.status == "refunded":
            return True
        if payment.status != "refund_pending":
            return False
        try:
            await bot.refund_star_payment(payment.user_id, telegram_payment_charge_id=charge_id)
        except Exception as exc:
            if "ALREADY_REFUNDED" not in str(exc):
                logger.exception("Refund failed for %s; will retry", charge_id)
                return False
        payment.status = "refunded"
        await session.commit()
        return True


async def complete_video_payment(charge_id: str, session) -> None:
    await session.execute(
        update(Payment).where(
            Payment.telegram_payment_charge_id == charge_id,
            Payment.status == "pending",
        ).values(status="completed")
    )
    await session.commit()


async def recover_video_refunds(bot, session_factory, *, include_pending: bool = False) -> int:
    statuses = ("pending", "refund_pending") if include_pending else ("refund_pending",)
    async with session_factory() as session:
        rows = (await session.execute(
            select(Payment.telegram_payment_charge_id, Payment.user_id).where(
                Payment.status.in_(statuses), Payment.payload.startswith("yt_", autoescape=True)
            )
        )).all()
    refunded = 0
    for charge_id, user_id in rows:
        try:
            if await refund_video_payment(bot, charge_id, session_factory):
                refunded += 1
                try:
                    await bot.send_message(user_id, "Your interrupted download payment has been refunded.")
                except Exception:
                    logger.debug("Refund notification failed", exc_info=True)
        except Exception:
            logger.exception("Could not recover payment %s", charge_id)
    return refunded
