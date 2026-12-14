# Stage 4.1 — database repositories

This change is a structural extraction, not a rewrite of database operations.
No database migration, new dependency, cache policy change or transaction-boundary change is required.

## Modules

`storage/db/repositories/` contains domain operations:

| Module | Responsibility |
| --- | --- |
| users | User registration, reads, activity and blocked state |
| chats | Chat registration, status, permissions and migration |
| settings | User, chat and global settings; JSON merge |
| premium | Premium status, sponsorship and cumulative donations |
| payments | Payment registration, reads and state changes |
| moderation | User bans and public-save bans |
| membership | Departed account cleanup and broadcast audiences |
| statistics | Usage, admin reports and statistics queries |
| media | Media cache |
| saves | Saved media, public-save search and moderation |
| music | Cached music search |
| search | Shared query forms and word-prefix matching |

`storage.db.crud` and `storage.db.crud_statistics` re-export the same functions, not wrappers.
`storage.db.__init__` is unchanged. Existing callers can remain unchanged until their own refactor.
New code may import from the relevant repository directly. Repositories never import the compatibility facades.
The existing premium compensation module is independent and remains at `storage/db/premium_compensation.py`.

## Invariants

- Preserve SQL expressions, search thresholds and index-compatible literal expressions.
- Preserve row locks, conflict guards, cache operations and existing commit placement.
- Preserve existing log category `storage.db.crud` for operational log queries.
- Preserve existing function signatures and return values.
- Do not introduce repository classes, new database sessions or implicit transactions.

Some legacy operations commit internally; others leave commit/rollback to the caller. This extraction deliberately preserves both patterns. Consolidating transaction ownership is a separate behavior-changing task, not part of this migration-free refactor.

## Validation

Run the existing suite plus the repository regression tests:

```sh
uv run --locked --extra bot python -m unittest discover -s tests -v
uv run --locked --extra bot ruff check storage/db
```

The existing opt-in PostgreSQL concurrency suite (`test_stage2_postgres.py`) should also run in CI against an isolated test database. Never point `CHARLOTTE_TEST_DATABASE_URL` at production.

In dev, smoke-test settings, cached music search, saves, cached media delivery, admin statistics and payments before deployment. No production schema or image-tag changes are needed for Stage 4.1.
