"""Persist premium compensation campaigns and notification outbox."""
from alembic import op
import sqlalchemy as sa

revision = "9f5a2c7d1b40"
down_revision = "8e4f2a9c1b70"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "premium_compensation_campaigns",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("admin_id", sa.BigInteger(), nullable=False),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column("recipient_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "premium_compensation_notices",
        sa.Column("campaign_id", sa.String(32), sa.ForeignKey("premium_compensation_campaigns.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), primary_key=True),
        sa.Column("status", sa.String(16), server_default="pending", nullable=False),
        sa.Column("available_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
    )
    op.create_index("ix_premium_compensation_notices_queue", "premium_compensation_notices", ["available_at"],
                    postgresql_where=sa.text("status IN ('pending', 'sending')"))


def downgrade():
    # Granted premium is not revoked. Preserve audit data until deliberately downgrading.
    op.drop_table("premium_compensation_notices")
    op.drop_table("premium_compensation_campaigns")
