# Premium compensation

Open `/admin_panel` in a private chat, choose **Premium → Compensation +7 days**,
choose one audience, enter an apology and signature, review the recipient estimate,
and confirm within ten minutes. Do not run both audiences for the same incident:
they overlap and a new confirmed campaign intentionally grants another seven days.

- Active users: `users.last_used` within 30 calendar days, including today.
- Current temporary Premium: current non-lifetime premium, regardless of activity.
  This includes previously gifted premium, not just paid sponsors; users whose
  subscription expired during an outage are not included in this second audience.
- Both exclude lifetime premium, global bans and known blocked users.
- Seven days are added to existing valid expiry; free/expired accounts start today.
  Legacy `DATE` columns retain their existing inclusive calendar-day semantics;
  timestamp columns use UTC time. Neither Stars nor payment records change.
- Actual recipients are selected at confirmation; the preview is an estimate.
- The campaign ID prevents re-grant on replay. A DB transaction persists grants
  and notification queue together, before Telegram I/O. No DB locks are held
  while sending private messages. Notes are plain text and sent silently, even
  for users opted out of general news: these are notices of an account change.
  No group messages are sent. Telegram can reject DMs to users who never opened
  the bot. This does not undo the grant.
- Check **Compensation history** for counts. Pending messages survive restarts.
  FloodWait is retried; other Telegram failures are recorded. An interruption
  after Telegram accepted the message but before its DB status is saved may
  cause a duplicate notice on lease expiry, never a duplicate premium grant.
- New campaign and notice tables contain audit records and message text. No
  automatic retention/deletion policy is added. Downgrade drops the history and
  queue but does not revoke already granted premium.

Run Alembic upgrade before starting the new code. DEV/PROD continue to use their
own databases. Test on a dedicated dev bot/database first. The PostgreSQL CI
suite includes both DATE and timestamp schemas, replay, rollback, and lease recovery.
