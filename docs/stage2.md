# Stage 2: concurrency and resource limits

Baseline: `819bea87593fd0197fb567d2bf941a32f0fa92aa`.

- Core requests and Telegram uploads now have explicit transaction boundaries. The session itself still lives for the update; commits release pooled connections. Not every short Telegram request in the project has been audited for this boundary.
- Users, chat settings, public-save bans and global settings are read from PostgreSQL, not Redis. This deliberately trades additional indexed reads for authoritative state. Existing Redis keys are ignored by these readers. Do not mix old and new bot versions during rollout. Measure DB QPS and pool wait time with representative group traffic before production. Other Redis uses (FSM, URL, membership hints, file context) remain unchanged.
- User/chat creation uses `ON CONFLICT`; settings write paths acquire `FOR UPDATE` before reading and merging, preserving fields unknown to the settings models. Group mutation callbacks check current Telegram administrator permissions. No schema migration is necessary. A future settings writer must use the same lock-before-read rule.
- Admission limits are per Charlotte process: 10 active core calls, 60 admitted request scopes total (10 + 50), and 3 scopes per user by default. A playlist is one scope; this is not a bound on all Aiogram updates or the number of tracks per playlist. Limits are configurable in `.env`/`.env.dev`. Redis rate-limiter failures are fail-open with local admission still active. Payment handling and `/cancel` bypass the message rate limiter.
- Only paths inside `storage/temp` are accepted for media reads and cleanup. Symlinks and special files are rejected. This is a containment check, not protection against a malicious core changing the filesystem concurrently. Confirm both core versions return paths under the shared `/app/storage/temp` mount; URLs are not accepted as local cover paths.

## Checks before merging

```sh
uv run --locked --extra bot python -m unittest discover -s tests -v
./scripts/dev-compose.sh up -d --build
```

The `postgres-concurrency` CI job uses a dedicated PostgreSQL service and disposable random schemas. For a local test, use a dedicated database, never production:

```sh
CHARLOTTE_TEST_DATABASE_URL=postgresql+asyncpg://user:pass@127.0.0.1:5432/charlotte_test \
DATABASE_URL=postgresql+asyncpg://user:pass@127.0.0.1:5432/charlotte_test \
uv run --locked --extra bot python -m unittest discover -s tests -p test_stage2_postgres.py -v
```

In dev, check each core, cached sends, playlists, paid downloads, cancellation, overloaded queues, group-admin changes and Redis outage behavior. PostgreSQL migration rehearsal from Stage 1.5 remains required. This series does not update dependencies or Docker tags. Remaining Stage 2 work: complete audit of callback ownership, other Redis failure paths and transaction lifetimes outside download flows; benchmark direct DB reads.
