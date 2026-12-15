# Stage 4.6 — admin panel decomposition and hardening

## Structure and compatibility

`handlers/admin.py` remains the router entry point. Its public handlers are
re-exported; implementation lives in `handlers/admin_panel/`: navigation,
statistics, premium, users, bans, moderation, broadcast, maintenance, shared
FSM/keyboards, confirmations and background task tracking.

The existing `/admin_panel`, `/moderate_saves`, report purge buttons and
payment administration commands are retained. Run administrative commands only
in the configured administrator's private chat. Group or inline callbacks are
not authorized, even when clicked by the administrator. The payment admin
router uses the same middleware. No schema, environment or dependency changes.

## Safety changes

- Both admin routers are serialized within one bot process, including their
  database commit. Stale FSM message handlers are dropped. Failed handlers
  roll back their current transaction. Existing repository-level commits are
  retained unless explicitly stated below.
- Full PostgreSQL media cache deletion, statistics cleanup (30/60/90 days
  only), and user-card mutations need a one-use, 10-minute confirmation tied
  to the operation, target and FSM state. Open a new panel to discard a draft.
- Positive IDs are validated before conversion. Global self-ban is refused.
  Unknown moderation actions are rejected instead of being treated as rejection.
- Public saves moderation uses a conditional UPDATE ... RETURNING. Rejecting a
  pending submission and banning its author from public saves are committed in
  the same transaction. Old buttons cannot ban the author of an already
  moderated or withdrawn submission. A withdrawn submission that is later
  resubmitted under the same ID is not versioned by this change.
- Log delivery targets the administrator's private chat, retains the panel,
  and handles a missing log file. User-provided supporter names are HTML-escaped.
- News drafts accept plain text only (max 3500 UTF-16 units); preview and
  delivery disable parse mode. A send confirmation belongs to one draft and
  expires after 10 minutes. Old send callbacks are rejected. Cancellation can
  close an expired or stale preview, but only the matching draft is cleared.
  An empty audience leaves the draft and its original expiry intact, allowing
  a different audience to be selected or the preview to be cancelled.
  Recipients are deduplicated and exclude the sender. One broadcast per bot
  process can run at a time; FloodWait retries are bounded at three retries
  after the first attempt. Membership checks also use tracked background tasks.
  Shutdown cancels and joins tracked tasks before closing Redis/PostgreSQL.
- Manual recorded refunds commit accounting before reporting success. On
  accounting failure after Telegram accepts the refund, the local transaction
  rolls back and the administrator is warned to reconcile, not retry blindly.
  Historical donation synchronization commits before reporting success.
- Successful user-card mutations, moderation, bulk deletions, broadcasts and
  recorded refunds have administrative log entries. This is not a dedicated
  durable or tamper-resistant audit log.

## Limits and operator checks

The serialization and task registry are process-local. Do not run multiple
active bot replicas with these assumptions; that would require distributed
locking and durable confirmation consumption. A broadcast interrupted by a
restart is not resumed automatically; no delivery outbox is added. Existing
bulk compensation uses its separate durable mechanism and is unchanged.
The direct `/refund <charge_id> <user_id>` recovery path remains available.
Telegram refunds and PostgreSQL cannot be committed atomically; an unknown
Telegram result or failed accounting requires reconciliation. No automatic
retries or changes to payment calculation logic are introduced.

After applying, reopen `/admin_panel` in a private chat. In DEV, verify user
lookup and confirmation cancellation; group admin command rejection; moderation
of a test submission; a broadcast draft preview and cancellation (do not send
a test to all production recipients); report purge; statistics; log retrieval.
Do not confirm full cache deletion or test refunds on production merely to
validate the patch.

```sh
uv run --locked --extra bot python -m unittest discover -s tests -p test_admin_panel.py -v
uv run --locked --extra bot python -m unittest discover -s tests -p test_repositories.py -v
uv run --locked --extra bot ruff check handlers/admin.py handlers/admin_panel middlewares/admin_check.py modules/payment/admin.py storage/db/repositories/saves.py main.py
```
