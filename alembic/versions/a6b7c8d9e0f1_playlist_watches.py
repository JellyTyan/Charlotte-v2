"""playlist_watches: playlists whose new tracks a user wants to receive

Revision ID: a6b7c8d9e0f1
Revises: 9f5a2c7d1b40
Create Date: 2026-12-31 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = "a6b7c8d9e0f1"
down_revision = "9f5a2c7d1b40"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "playlist_watches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("service", sa.String(32), nullable=False),
        sa.Column("playlist_id", sa.String(255), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("seen", JSONB(), server_default="[]", nullable=False),
        sa.Column("offered", JSONB(), server_default="[]", nullable=False),
        sa.Column("fails", sa.Integer(), server_default="0", nullable=False),
        sa.Column("check_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "service", "playlist_id", name="uq_playlist_watches_user_playlist"),
    )
    op.create_index("ix_playlist_watches_check_at", "playlist_watches", ["check_at"])


def downgrade() -> None:
    op.drop_table("playlist_watches")
