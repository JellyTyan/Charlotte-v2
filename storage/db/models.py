import datetime
from datetime import timezone
from typing import Any
from sqlalchemy import BigInteger, Boolean, Date, Integer, String, DateTime, JSON, Text, Index, Computed, UniqueConstraint, ForeignKey, func, text
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(AsyncAttrs, DeclarativeBase):
    pass

class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False)
    is_lifetime_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    stars_donated: Mapped[int] = mapped_column(Integer, default=0)
    premium_ends: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=True)
    last_used: Mapped[datetime.date] = mapped_column(Date, default=datetime.date.today, nullable=True)
    settings_json: Mapped[dict] = mapped_column(JSON, default=dict)
    # set when the user blocks the bot or deletes the account; cleaned up after 30 days (tasks.scheduled)
    blocked_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    language_code: Mapped[str | None] = mapped_column(String(16), nullable=True)  # Telegram client language, updated on use
    created_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.datetime.now(timezone.utc), nullable=True
    )

    @property
    def is_premium(self) -> bool:
        if self.is_lifetime_premium:
            return True
        if not self.premium_ends:
            return False

        premium_ends = self.premium_ends
        if isinstance(premium_ends, datetime.date) and not isinstance(premium_ends, datetime.datetime):
            premium_ends = datetime.datetime.combine(premium_ends, datetime.time.max)

        # If premium_ends is naive, compare with naive utcnow
        now = datetime.datetime.now(timezone.utc)
        if getattr(premium_ends, 'tzinfo', None) is None:
            now = now.replace(tzinfo=None)
        return premium_ends > now


class Chats(Base):
    __tablename__ = "chats"

    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    owner_id: Mapped[int] = mapped_column(BigInteger)
    settings_json: Mapped[dict] = mapped_column(JSON, default=dict)
    # the bot's own membership, kept fresh by my_chat_member events (handlers/membership.py)
    left_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    bot_status: Mapped[str | None] = mapped_column(String(16), nullable=True)
    can_post: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.datetime.now(timezone.utc), nullable=True
    )


class Statistics(Base):
    __tablename__ = "statistics"

    event_id: Mapped[int] = mapped_column(primary_key=True)
    service_name: Mapped[str] = mapped_column(String, nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    event_time: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.datetime.now(timezone.utc), nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), nullable=True)


class BotSetting(Base):
    __tablename__ = "bot_settings"

    key = mapped_column(String, primary_key=True)
    value = mapped_column(String)


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (UniqueConstraint("telegram_payment_charge_id", name="uq_payments_telegram_charge_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), nullable=False)
    payload: Mapped[str] = mapped_column(String, nullable=False)
    telegram_payment_charge_id: Mapped[str] = mapped_column(String, nullable=False)
    provider_payment_charge_id: Mapped[str] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="completed")
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.datetime.now(timezone.utc), nullable=False
    )


class PremiumCompensationCampaign(Base):
    __tablename__ = "premium_compensation_campaigns"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    admin_id: Mapped[int] = mapped_column(BigInteger)
    mode: Mapped[str] = mapped_column(String(16))
    note: Mapped[str] = mapped_column(Text)
    recipient_count: Mapped[int] = mapped_column(Integer, server_default="0")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PremiumCompensationNotice(Base):
    __tablename__ = "premium_compensation_notices"
    __table_args__ = (Index("ix_premium_compensation_notices_queue", "available_at",
                            postgresql_where=text("status IN ('pending', 'sending')")),)

    campaign_id: Mapped[str] = mapped_column(String(32), ForeignKey("premium_compensation_campaigns.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    status: Mapped[str] = mapped_column(String(16), server_default="pending")
    available_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    attempts: Mapped[int] = mapped_column(Integer, server_default="0")


class MediaCache(Base):
    __tablename__ = "mediacache"

    media_id: Mapped[int] = mapped_column(primary_key=True)

    # Unique key like "yt:dQw4w9WgXcQ" or "ig:p_123")
    cache_key: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    # ID file in Telgeram. May be null if gallery
    telegram_file_id: Mapped[str | None] = mapped_column(String, nullable=True)

    # ID raw file in Telegram.
    telegram_document_file_id: Mapped[str | None] = mapped_column(String, nullable=True)

    media_type: Mapped[str] = mapped_column(String, nullable=False)  # 'video', 'audio', 'gallery'
    platform: Mapped[str] = mapped_column(String, nullable=False)  # 'youtube', 'instagram', 'tiktok'

    data: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.datetime.now(timezone.utc),
        nullable=False
    )
    # last re-download by tasks/music_refresh.py (NULL = never)
    refreshed_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class UserSaves(Base):
    __tablename__ = "user_saves"
    __table_args__ = (
        Index("ix_user_saves_user_label", "user_id", "label"),
        Index("ix_user_saves_search_vector", "search_vector", postgresql_using="gin"),
        Index("ix_user_saves_label_trgm", "label", postgresql_using="gin", postgresql_ops={"label": "gin_trgm_ops"}),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(128), nullable=False)
    telegram_file_id: Mapped[str] = mapped_column(String, nullable=False)
    # NULL у записей, созданных до миграции b7c8d9e0f1a2 — для них дубли ищутся по telegram_file_id
    file_unique_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    media_type: Mapped[str] = mapped_column(String(16), nullable=False)  # 'video', 'photo', 'audio', 'gif'
    title: Mapped[str | None] = mapped_column(String(256), nullable=True)
    caption: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    uses_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.datetime.now(timezone.utc),
        nullable=False
    )
    # Заполняется самой БД (миграция a1b2c3d4e5f6); deferred — не тянем в каждый SELECT
    search_vector: Mapped[Any] = mapped_column(
        TSVECTOR,
        Computed(
            "to_tsvector('russian', coalesce(label, '') || ' ' || coalesce(title, '') || ' ' || coalesce(caption, ''))",
            persisted=True,
        ),
        deferred=True,
    )


class PublicSavesBan(Base):
    __tablename__ = "public_saves_bans"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.datetime.now(timezone.utc),
        nullable=False
    )


class PlaylistWatch(Base):
    """A playlist whose new tracks the user receives (tasks/playlist_watch.py)."""
    __tablename__ = "playlist_watches"
    __table_args__ = (
        UniqueConstraint("user_id", "service", "playlist_id", name="uq_playlist_watches_user_playlist"),
        Index("ix_playlist_watches_check_at", "check_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger)
    service: Mapped[str] = mapped_column(String(32))
    playlist_id: Mapped[str] = mapped_column(String(255))
    url: Mapped[str] = mapped_column(Text)
    title: Mapped[str] = mapped_column(Text)
    # ids and ISRCs of every track the user has got; never trimmed, a service may return an incomplete list
    seen: Mapped[list[str]] = mapped_column(JSONB, server_default="[]")
    # the same for tracks behind an unpressed "Download all" button
    offered: Mapped[list[str]] = mapped_column(JSONB, server_default="[]")
    fails: Mapped[int] = mapped_column(Integer, server_default="0")
    check_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
