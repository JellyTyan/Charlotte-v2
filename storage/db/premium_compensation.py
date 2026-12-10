"""Atomic, idempotent grants and durable private notification queue."""
import datetime as dt

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

DAYS = 7
ACTIVITY_DAYS = 30
MODES = {"active", "premium"}

# Production migrations historically create premium_ends as DATE, whereas the ORM
# declares DateTime. For DATE, the existing is_premium property includes expiry day.
_ELIGIBLE = """
    u.user_id > 0 AND u.is_lifetime_premium IS FALSE
    AND u.is_banned IS FALSE AND u.blocked_at IS NULL
    AND (
        (:mode = 'active' AND u.last_used >= :cutoff)
        OR (:mode = 'premium' AND CASE
            WHEN pg_typeof(u.premium_ends) = 'date'::regtype
            THEN CAST(u.premium_ends AS timestamp) + INTERVAL '1 day' > :now
            ELSE CAST(u.premium_ends AS timestamp) > :now END)
    )
"""


def campaign_params(mode: str, now: dt.datetime | None = None) -> dict:
    if mode not in MODES:
        raise ValueError("Unknown compensation audience")
    now = now or dt.datetime.now(dt.timezone.utc)
    if now.tzinfo is not None:
        now = now.astimezone(dt.timezone.utc).replace(tzinfo=None)
    return {"mode": mode, "now": now, "cutoff": now.date() - dt.timedelta(days=ACTIVITY_DAYS - 1)}


def notification_text(note: str) -> str:
    return f"Charlotte Premium: +{DAYS} days\n\n{note}"


async def count_recipients(session: AsyncSession, mode: str) -> int:
    return (await session.execute(text(f"SELECT count(*) FROM users u WHERE {_ELIGIBLE}"),
                                  campaign_params(mode))).scalar_one()


async def grant_compensation(session: AsyncSession, campaign_id: str, admin_id: int,
                             mode: str, note: str, *, now: dt.datetime | None = None) -> int | None:
    """One transaction: record campaign, extend premium, enqueue notices. None = replay.

    No commits here; caller must commit before reporting success. PostgreSQL's row
    locks serialize this UPDATE with donation/refund and settings updates.
    """
    note = note.strip()
    if not note or len(note) > 1500:
        raise ValueError("Compensation message must contain 1–1500 characters")
    params = campaign_params(mode, now)
    params.update(id=campaign_id, admin_id=admin_id, note=note)
    inserted = (await session.execute(text("""
        INSERT INTO premium_compensation_campaigns (id, admin_id, mode, note)
        VALUES (:id, :admin_id, :mode, :note)
        ON CONFLICT (id) DO NOTHING RETURNING id
    """), params)).scalar_one_or_none()
    if inserted is None:
        return None
    # Cast to timestamp for calculations; PostgreSQL assigns it back to DATE on
    # older installations. Never alter stars_donated or is_lifetime_premium.
    count = (await session.execute(text(f"""
        WITH granted AS (
            UPDATE users AS u SET
                premium_ends = GREATEST(CAST(u.premium_ends AS timestamp), :now) + INTERVAL '7 days',
                settings_json = CAST(jsonb_set(
                    COALESCE(NULLIF(CAST(u.settings_json AS jsonb), 'null'::jsonb), '{{}}'::jsonb),
                    '{{premium_expired_notified}}', 'false'::jsonb) AS json)
            WHERE {_ELIGIBLE}
            RETURNING u.user_id
        ), queued AS (
            INSERT INTO premium_compensation_notices (campaign_id, user_id)
            SELECT :id, user_id FROM granted RETURNING user_id
        ) SELECT count(*) FROM queued
    """), params)).scalar_one()
    await session.execute(text("UPDATE premium_compensation_campaigns SET recipient_count = :count WHERE id = :id"),
                          {"count": count, "id": campaign_id})
    return count


async def recent_campaigns(session: AsyncSession) -> list:
    return list((await session.execute(text("""
        SELECT c.id, c.created_at, c.mode, c.recipient_count,
               count(*) FILTER (WHERE n.status = 'sent') AS sent,
               count(*) FILTER (WHERE n.status = 'failed') AS failed,
               count(*) FILTER (WHERE n.status = 'skipped') AS skipped
        FROM premium_compensation_campaigns c
        LEFT JOIN premium_compensation_notices n ON n.campaign_id = c.id
        GROUP BY c.id ORDER BY c.created_at DESC LIMIT 10
    """))).mappings().all())


async def claim_notice(session: AsyncSession) -> dict | None:
    """Lease a notice, committing before Telegram I/O; abandoned leases recover."""
    row = (await session.execute(text("""
        WITH next_notice AS (
            SELECT campaign_id, user_id FROM premium_compensation_notices
            WHERE status = 'pending' AND available_at <= now()
               OR status = 'sending' AND available_at <= now()
            ORDER BY available_at, campaign_id, user_id
            LIMIT 1 FOR UPDATE SKIP LOCKED
        ), claimed AS (
            UPDATE premium_compensation_notices n
            SET status = 'sending', available_at = now() + INTERVAL '5 minutes', attempts = attempts + 1
            FROM next_notice q WHERE n.campaign_id = q.campaign_id AND n.user_id = q.user_id
            RETURNING n.campaign_id, n.user_id, n.attempts
        )
        SELECT q.*, c.note, COALESCE(u.is_banned IS FALSE AND u.blocked_at IS NULL AND u.user_id IS NOT NULL, false) AS reachable
        FROM claimed q JOIN premium_compensation_campaigns c ON c.id = q.campaign_id
        LEFT JOIN users u ON u.user_id = q.user_id
    """))).mappings().one_or_none()
    return dict(row) if row is not None else None


async def finish_notice(session: AsyncSession, notice: dict, status: str, delay: int = 0) -> None:
    if status not in {"sent", "failed", "skipped", "pending"}:
        raise ValueError("Invalid notice status")
    # Fence a stale worker whose lease has been reclaimed.
    await session.execute(text("""
        UPDATE premium_compensation_notices SET status = :status,
            available_at = now() + make_interval(secs => :delay)
        WHERE campaign_id = :campaign_id AND user_id = :user_id
          AND status = 'sending' AND attempts = :attempts
    """), {"campaign_id": notice["campaign_id"], "user_id": notice["user_id"],
           "attempts": notice["attempts"], "status": status, "delay": float(delay)})
