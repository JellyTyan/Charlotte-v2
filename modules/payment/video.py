import logging

from aiogram import Router, F, Bot
from aiogram.types import LabeledPrice, Message, PreCheckoutQuery
from sqlalchemy.ext.asyncio import AsyncSession

from storage.db.crud import create_payment_log
from modules.payment.refunds import refund_video_payment, recover_video_refunds
from utils.url_cache import get_url

video_payment_router = Router(name="payment_video")
logger = logging.getLogger(__name__)

class PaymentService:
    @staticmethod
    async def create_single_download_invoice(chat_id: int, payload: str, provider_token: str = ""):
        return {
            "chat_id": chat_id,
            "title": "🚀 Support Heavy Download",
            "description": "This large file (>100MB) requires extra server resources. Your support helps keep Charlotte running for everyone!",
            "payload": payload,
            "provider_token": provider_token,
            "currency": "XTR",
            "prices": [LabeledPrice(label="Support Download", amount=5)],
            "start_parameter": "support-download"
        }

@video_payment_router.pre_checkout_query(lambda query: query.invoice_payload.startswith("yt_"))
async def video_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    # Verify hash is still in cache before taking payment
    payload = pre_checkout_query.invoice_payload
    parts = payload.split("_")
    if len(parts) >= 4:
        url_hash = parts[1]
        url = await get_url(url_hash)
        if not url:
            await pre_checkout_query.answer(ok=False, error_message="Link expired. Please request the download again.")
            return
            
    await pre_checkout_query.answer(ok=True)

@video_payment_router.message(F.successful_payment, lambda msg: msg.successful_payment.invoice_payload.startswith("yt_"))
async def video_successful_payment(message: Message, bot: Bot, db_session: AsyncSession):
    payment = message.successful_payment
    payload = payment.invoice_payload

    logger.info(f"Successful video payment: {payment.total_amount} {payment.currency} from {message.from_user.id}")

    created = await create_payment_log(
        session=db_session,
        user_id=message.from_user.id,
        amount=payment.total_amount,
        currency=payment.currency,
        payload=payload,
        telegram_payment_charge_id=payment.telegram_payment_charge_id,
        provider_payment_charge_id=payment.provider_payment_charge_id,
        status="pending",  # станет completed после доставки файла, иначе refunded
    )
    if not created:
        return
    # Фоновая задача открывает свою сессию: строка должна быть закоммичена до её старта
    await db_session.commit()

    try:
        parts = payload.split("_")
        if len(parts) < 4 or parts[3] not in ("0", "1"):
            raise ValueError("Invalid payment payload")
        url_hash = parts[1]
        target_height = int(parts[2])
        is_audio_only = parts[3] == "1"
        url = await get_url(url_hash)
        if not url:
            raise ValueError("Payment link expired")

        # A failed acknowledgement must not prevent delivery or refund.
        try:
            await message.answer("✅ Thank you for supporting Charlotte! Starting download...")
        except Exception:
            logger.debug("Payment acknowledgement failed", exc_info=True)

        from modules.services.youtube.handler import process_youtube_download, run_background_task

        run_background_task(process_youtube_download(
            message=message,
            url=url,
            target_height=target_height,
            is_audio_only=is_audio_only,
            user_id=message.from_user.id,
            db_session=db_session,
            payment_charge_id=payment.telegram_payment_charge_id,
        ))
    except Exception:
        logger.exception("Error processing payment payload")
        refunded = await refund_video_payment(bot, payment.telegram_payment_charge_id)
        try:
            await message.answer(
                "❌ Download failed. Your payment has been refunded." if refunded
                else "❌ Download failed. Your refund is pending."
            )
        except Exception:
            logger.debug("Payment failure notification failed", exc_info=True)


async def refund_orphaned_video_payments(bot: Bot, session_factory) -> int:
    """Only at startup, when no download in this process can still be active."""
    return await recover_video_refunds(bot, session_factory, include_pending=True)
