"""Payments database operations."""
from sqlalchemy import select, update, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert


async def create_payment_log(session: AsyncSession, user_id: int, amount: int, currency: str, payload: str,
                            telegram_payment_charge_id: str, provider_payment_charge_id: str = None,
                            status: str = "completed") -> bool:
    """Register a charge once; return True only for the transaction that inserted it."""
    from ..models import Payment
    stmt = insert(Payment).values(
        user_id=user_id,
        amount=amount,
        currency=currency,
        payload=payload,
        telegram_payment_charge_id=telegram_payment_charge_id,
        provider_payment_charge_id=provider_payment_charge_id,
        status=status,
    )
    stmt = stmt.on_conflict_do_nothing(
        index_elements=[Payment.telegram_payment_charge_id]
    ).returning(Payment.id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None


async def update_payment_status(session: AsyncSession, telegram_payment_charge_id: str, status: str):
    from ..models import Payment
    await session.execute(
        update(Payment)
        .where(Payment.telegram_payment_charge_id == telegram_payment_charge_id)
        .values(status=status)
    )


async def get_pending_video_payments(session: AsyncSession):
    """Оплаты за тяжёлые загрузки (yt_*), по которым скачивание не завершилось (status=pending)."""
    from ..models import Payment
    result = await session.execute(
        select(Payment).where(Payment.status == "pending", Payment.payload.like("yt_%"))
    )
    return result.scalars().all()


async def get_last_payment(session: AsyncSession, user_id: int):
    from ..models import Payment
    result = await session.execute(
        select(Payment)
        .where(Payment.user_id == user_id)
        .order_by(desc(Payment.created_at))
        .limit(1)
    )
    return result.scalar_one_or_none()


async def get_payment_by_charge_id(session: AsyncSession, telegram_payment_charge_id: str):
    from ..models import Payment
    result = await session.execute(
        select(Payment)
        .where(Payment.telegram_payment_charge_id == telegram_payment_charge_id)
    )
    return result.scalar_one_or_none()
