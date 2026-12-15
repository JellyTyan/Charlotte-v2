"""Administrative statistics handlers."""
import logging
import os
import datetime
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession
from storage.db.repositories.statistics import get_user_counts, get_top_services, get_status_stats, get_premium_and_donation_stats, get_db_overview_stats, get_cache_counts_by_service
from storage.db.repositories.premium import get_active_timed_sponsors
from storage.cache.redis_client import cache_get
from tasks import membership_check
from tasks.membership_check import LAST_KEY as LAST_CHECK_KEY
from .confirmation import create_confirmation, consume_confirmation
from . import background
from .shared import admin_router, show, statistic_kb

logger = logging.getLogger("handlers.admin")

@admin_router.callback_query(lambda c: c.data == "admin_panel_statistic")
async def admin_panel_stats(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    dl = await get_user_counts(db_session)
    status_stats = await get_status_stats(db_session)
    o = await get_db_overview_stats(db_session)
    u, c = o["users"], o["chats"]
    last_check = await cache_get(LAST_CHECK_KEY)

    def pct(part, whole):
        return f"{part / whole * 100:.0f}%" if whole else "—"

    total_requests = status_stats["complete"] + status_stats["error"]
    no_dm = (
        f"\n  └ 👥 never opened DM: {last_check['no_dm']:,} (check {_fmt_check_date(last_check)})"
        if last_check else ""
    )
    blocked_kept = f", {u['blocked_kept']} kept: banned/donors/premium" if u["blocked_kept"] else ""
    unknown = f" · ❔ {c['unknown']}" if c["unknown"] else ""
    cache_types = " · ".join(f"{t} {n:,}" for t, n in o["cache_by_type"].items())
    # client languages of people seen in 30 days, base code (pt-br → pt); * = no translation yet
    langs: dict[str, int] = {}
    for code, n in o["languages"]:
        key = code.split("-")[0].lower() if code else "?"
        langs[key] = langs.get(key, 0) + n
    translated = set(os.listdir("locales"))
    languages = " · ".join(
        f"{k}{'' if k in translated or k == '?' else '*'} {n}" for k, n in sorted(langs.items(), key=lambda x: -x[1])[:12]
    )

    text = (
        "📊 <b>Global Statistics</b>\n\n"
        f"👤 <b>Users: {u['total']:,}</b>\n"
        f"  ├ 🆕 new: {u['new_today']} today · {u['new_week']} week · {u['new_month']} month\n"
        f"  ├ 💤 inactive 30d+: {u['inactive']:,} ({pct(u['inactive'], u['total'])})\n"
        f"  {'├' if last_check else '└'} 🚫 blocked the bot: {u['blocked']:,} ({pct(u['blocked'], u['total'])}{blocked_kept})"
        f"{no_dm}\n\n"
        f"💬 <b>Chats (known): {c['total']:,}</b>\n"
        f"  ├ ✅ bot present: {c['present']} (👑 {c['admin']} · 👤 {c['member']} · 🔇 {c['muted']}{unknown})\n"
        f"  ├ 🆕 this month: {c['new_month']}\n"
        f"  └ 🚪 kicked / left: {c['left']}\n\n"
        f"🔥 <b>Seen</b> (any action): {u['seen_today']} today · {u['seen_week']} 7d · {u['seen_month']} 30d\n"
        f"🌐 <b>Languages</b> (30d, * = not translated): {languages}\n"
        f"📥 <b>Downloaders</b>: {dl['today']} today · {dl['yesterday']} yesterday · {dl['week']} 7d · {dl['month']} 30d\n\n"
        f"📨 <b>Requests (90 d): {total_requests:,}</b> · today {o['requests_today']:,}\n"
        f"  ✅ {pct(status_stats['complete'], total_requests)} · ❌ {pct(status_stats['error'], total_requests)}\n\n"
        f"💾 <b>Cache: {o['total_cached']:,}</b> files\n"
        f"  {cache_types}\n\n"
        f"🔍 Last full check: {_fmt_check_date(last_check) if last_check else 'never'}"
    )

    await show(callback, text, statistic_kb)
    await callback.answer()

def _fmt_check_date(check: dict) -> str:
    return datetime.datetime.fromisoformat(check["at"]).strftime("%d.%m %H:%M UTC")

@admin_router.callback_query(lambda c: c.data == "statistic_membership_check")
async def admin_membership_check(callback: CallbackQuery) -> None:
    if background.is_running("membership") or await membership_check.is_running():
        await callback.answer("Check is already running", show_alert=True)
        return
    await callback.answer("Started")
    status = await callback.bot.send_message(callback.from_user.id, "🔍 Checking users and chats…")

    async def progress(text: str) -> None:
        try:
            await status.edit_text(f"🔍 Checking… {text}")
        except TelegramBadRequest:
            pass

    async def run() -> None:
        try:
            result = await membership_check.run_check(callback.bot, progress)
            await status.edit_text(membership_check.format_report(result), parse_mode=ParseMode.HTML)
        except Exception:
            logger.exception("Membership check failed")
            await status.edit_text("❌ Check failed. See server logs.")

    background.start("membership", run)

@admin_router.callback_query(lambda c: c.data == "statistic_top_services")
async def admin_panel_top_services(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    text = "🏆 <b>Top Services (All Time)</b>\n\n"
    top_services = await get_top_services(db_session)

    medals = ["🥇", "🥈", "🥉"]
    for idx, (service, count) in enumerate(top_services):
        medal = medals[idx] if idx < 3 else f"{idx + 1}."
        text += f"{medal} <b>{service}</b>: {count}\n"

    await show(callback, text, statistic_kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "statistic_premium_stats")
async def admin_panel_prem_stats(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    stats = await get_premium_and_donation_stats(db_session)
    text = (
        "⭐ <b>Premium Statistics</b>\n\n"
        f"👑 Total premium users: {stats['total_premium_users']}\n"
        f"  ├ Lifetime: {stats['lifetime_premium_users']}\n"
        f"  └ Timed (sponsors / granted): {stats['timed_premium_users']}\n"
        f"💝 Donors: {stats['donors_count']}\n"
        f"⭐ Total stars donated: {stats['total_stars_donated']}\n"
    )

    sponsors = await get_active_timed_sponsors(db_session)
    if sponsors:
        # premium_ends is a DATE column in prod and DateTime in the model; compare as dates
        soon = datetime.date.today() + datetime.timedelta(days=7)
        text += "\n<b>Active timed sponsors:</b>\n"
        for u in sponsors[:30]:
            ends = u.premium_ends.date() if isinstance(u.premium_ends, datetime.datetime) else u.premium_ends
            mark = " ⏳" if ends <= soon else ""
            text += f"• <code>{u.user_id}</code> until {u.premium_ends:%d.%m.%Y} · {u.stars_donated or 0}⭐{mark}\n"
        if len(sponsors) > 30:
            text += f"…and {len(sponsors) - 30} more\n"

    await show(callback, text, statistic_kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "statistic_service_usage")
async def admin_panel_service_usage(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):

    from sqlalchemy import select, func, case
    from storage.db.models import Statistics
    import datetime

    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)

    result = await db_session.execute(
        select(
            Statistics.service_name,
            func.count(Statistics.event_id).label('total'),
            func.sum(case((Statistics.status == 'success', 1), else_=0)).label('success'),
            func.sum(case((Statistics.status == 'failed_download', 1), else_=0)).label('failed'),
            func.count(func.distinct(Statistics.user_id)).label('unique_users')
        )
        .where(Statistics.event_time >= since)
        .group_by(Statistics.service_name)
        .order_by(func.count(Statistics.event_id).desc())
    )

    stats = result.all()
    cache_counts = await get_cache_counts_by_service(db_session)

    text = "📊 <b>Service Usage (Last 30 days)</b>\n\n"
    total_all = 0
    success_all = 0
    failed_all = 0

    music_platforms = {"applemusic", "spotify", "soundcloud", "deezer", "ytmusic"}
    total_music_cache = sum(cache_counts.get(p, 0) for p in music_platforms)

    for service, total, success, failed, unique_users in stats:
        success_rate = (success / total * 100) if total > 0 else 0
        
        service_lower = service.lower()
        if service_lower in music_platforms:
            cached_count = total_music_cache
        else:
            cached_count = cache_counts.get(service_lower, 0)

        text += f"<b>{service}</b>\n"
        text += f"  👥 Users: {unique_users}\n"
        text += f"  Total requests: {total}\n"
        text += f"  ✅ Success: {success} ({success_rate:.1f}%)\n"
        text += f"  ❌ Failed: {failed}\n"
        text += f"  📦 Cached files: {cached_count}\n\n"
        total_all += total
        success_all += success
        failed_all += failed

    overall_rate = (success_all / total_all * 100) if total_all > 0 else 0
    text += "<b>━━━━━━━━━━━━━━━</b>\n"
    text += f"<b>Total Downloads:</b> {total_all}\n"
    text += f"<b>Overall Success Rate:</b> {overall_rate:.1f}%"

    await show(callback, text, statistic_kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data == "statistic_clean_old")
async def admin_panel_clean_stats(callback: CallbackQuery, state: FSMContext):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🗑 Clean 30+ days", callback_data="clean_stats_30"),
            InlineKeyboardButton(text="🗑 Clean 60+ days", callback_data="clean_stats_60"),
        ],
        [
            InlineKeyboardButton(text="🗑 Clean 90+ days", callback_data="clean_stats_90"),
            InlineKeyboardButton(text="🔙 Back", callback_data="admin_panel_statistic"),
        ]
    ])

    text = "⚠️ <b>Clean Old Statistics</b>\n\nSelect period to clean:"

    await show(callback, text, kb)
    await callback.answer()

@admin_router.callback_query(lambda c: c.data and c.data.startswith("clean_stats_"))
async def admin_clean_stats_confirm(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    raw = callback.data.removeprefix("clean_stats_")
    if raw not in {"30", "60", "90"}:
        await callback.answer("Invalid period.", show_alert=True)
        return
    token = await create_confirmation(state, f"clean_stats:{raw}")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"Confirm {raw}+ days", callback_data=f"admin_stats_confirm:{raw}:{token}")],
        [InlineKeyboardButton(text="Cancel", callback_data="admin_panel_back")],
    ])
    await show(callback, f"<b>Delete statistics older than {raw} days?</b>\nConfirmation expires in 10 minutes.", kb)
    await callback.answer()


@admin_router.callback_query(lambda c: c.data and c.data.startswith("admin_stats_confirm:"))
async def confirm_clean_stats(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    parts = callback.data.split(":")
    if len(parts) != 3 or parts[1] not in {"30", "60", "90"} or not await consume_confirmation(state, f"clean_stats:{parts[1]}", parts[2]):
        await callback.answer("Confirmation expired or invalid.", show_alert=True)
        return
    days = int(parts[1])
    await callback.answer("Cleaning statistics…")

    from sqlalchemy import delete
    from storage.db.models import Statistics
    import datetime

    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    result = await db_session.execute(
        delete(Statistics).where(Statistics.event_time < cutoff)
    )
    await db_session.commit()
    deleted = result.rowcount

    text = f"✅ Cleaned {deleted} records older than {days} days"
    logger.info("Admin cleaned statistics: actor=%s days=%s rows=%s", callback.from_user.id, days, deleted)
    await show(callback, text, statistic_kb)
