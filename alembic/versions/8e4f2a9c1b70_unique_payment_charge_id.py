"""Enforce one payment per Telegram charge ID.

Revision ID: 8e4f2a9c1b70
Revises: f5a6b7c8d9e0
"""
from alembic import op
import sqlalchemy as sa

revision = "8e4f2a9c1b70"
down_revision = "f5a6b7c8d9e0"
branch_labels = None
depends_on = None


def upgrade():
    # Do not silently delete financial records or alter previously granted premium.
    duplicate = op.get_bind().execute(sa.text(
        "SELECT 1 FROM payments GROUP BY telegram_payment_charge_id HAVING count(*) > 1 LIMIT 1"
    )).scalar()
    if duplicate:
        raise RuntimeError("Duplicate Telegram charge IDs: reconcile payments before migration")
    op.create_unique_constraint("uq_payments_telegram_charge_id", "payments", ["telegram_payment_charge_id"])


def downgrade():
    op.drop_constraint("uq_payments_telegram_charge_id", "payments", type_="unique")
