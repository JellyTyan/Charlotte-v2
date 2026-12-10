# PostgreSQL upgrades: rehearsal, backup and rollback

The archived Compose targets PostgreSQL 18, but does not prove which version
is running on the host. First record:

```sh
docker exec charlotte_db sh -c 'psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SHOW server_version" -c "SHOW data_directory"'
docker inspect charlotte_db --format '{{range .Mounts}}{{println .Name .Source .Destination}}{{end}}'
docker inspect charlotte_db --format '{{index .Config.Labels "com.docker.compose.project"}}'
```

Keep the original project and original database volume. PostgreSQL 18's official
image mounts `/var/lib/postgresql` (17 and older usually used
`/var/lib/postgresql/data`). Changing a major version or mount layout without
migration can create an empty cluster or fail to start. Never use `down -v`,
`volume prune` or attach old PGDATA to a newer major image.

## Disposable synthetic rehearsal

```sh
./scripts/rehearse-postgres-upgrade.sh postgres:17.12-alpine postgres:18.7-alpine
# Optional future major release; not the production default:
./scripts/rehearse-postgres-upgrade.sh postgres:18.7-alpine postgres:19.0-alpine
```

Requires Docker, registry access and an internally consistent uv.lock. Creates
randomly named isolated containers, seeds Charlotte's actual pre-Stage-1 Alembic
schema, dumps/restores using the target client, checks all application tables,
runs the current migrations, checks JSONB, full-text search, pg_trgm, unique
payment charges and insertion/sequence behavior. No production env or volume is
used. This test is synthetic; it does not certify the actual production database.

## Production minor upgrade (18.x -> 18.7)

Read PostgreSQL release notes, check extensions and available disk, take and
restore-test a backup, stop writers, then set `POSTGRES_IMAGE=postgres:18.7-alpine`
in .env (default is 18.7-alpine; do not deploy before confirming the existing major). Preserve the mount
and project/volume name. Pull the pinned image and start postgres alone; inspect
logs and verify the actual version, row counts, extension state and application
queries. Run `docker compose run --rm migrations` before starting the bot.
If the old database is not 18.x, do not follow this minor procedure.

## Production major upgrade (e.g. 17 -> 18)

1. Rehearse on a **copy of a recent backup** in an isolated private staging
   network. Never start the Telegram bot with production credentials in staging.
   Record server version, encoding, collation, roles/ownership, extensions,
   database list, row counts, sequence values, payment duplicates and Alembic
   revision. Check sufficient disk for old cluster, dump, and new cluster.
2. Schedule a maintenance window. Stop Charlotte and any other DB writers; keep
   the old PostgreSQL server running for the final dump. Save a verified physical
   backup or volume snapshot and a logical backup. Use the target major's patched
   `pg_dump -Fc` and `pg_dumpall --globals-only`; securely store both, checksum
   and verify with `pg_restore --list`. Globals contain role password hashes:
   restrict access, review before restoring, do not blindly overwrite existing
   roles. Use authenticated access on a private network or local trusted socket.
3. Create a **new named volume** and a separate target PostgreSQL container,
   initializing with the source database's compatible encoding/locale/roles. Use
   a temporary network or unique alias; do not let the bot connect. Restore into
   an empty database with target `pg_restore --exit-on-error --single-transaction`.
   No `--clean` on the live source. Restore roles/ownership/privileges as needed.
4. Compare source/target counts and sampled data (users, chats, payments, saves,
   media cache, statistics), sequences, indexes/constraints, roles and grants.
   Verify `pg_trgm` and manually reapply extension function cost tuning from
   `alembic/versions/c4d5e6f7a8b9_mediacache_jsonb_and_music_trgm.py` because
   logical dumps may omit modifications to extension-owned functions:

   ```sql
   ALTER FUNCTION strict_word_similarity(text,text) COST 100;
   ALTER FUNCTION strict_word_similarity_op(text,text) COST 100;
   ALTER FUNCTION strict_word_similarity_commutator_op(text,text) COST 100;
   ALTER FUNCTION similarity(text,text) COST 100;
   ANALYZE;
   SELECT telegram_payment_charge_id, count(*) FROM payments
   GROUP BY 1 HAVING count(*) > 1;
   ```

   Resolve duplicates explicitly before Stage 1 migrations. Run Alembic against
   the target only, verify head and repeat checks. Check representative search
   plans and read/write operations. `pg_dump` does not replace checking grants,
   extension versions and collations. Retain pre- and post-migration reports.
5. Cutover only after successful rehearsal: stop old DB, stop temporary target
   DB (never run two servers on one PGDATA), set `POSTGRES_IMAGE` and
   `POSTGRES_VOLUME_NAME` to the new volume in production `.env`, preserve the
   project name. If targeting another major, set matching `POSTGRES_BACKUP_IMAGE`
   with a client at least as new as the server. Confirm resolved volume matches
   the intended name. Start postgres alone, check health and actual data, run
   migrations, then start Charlotte and backups. Test a new backup and restore.
6. Rollback before enabling writes: stop target, restore old image, mount layout
   and volume configuration (use the old Compose revision if needed), start old
   server and bot code compatible with its schema. After writes begin, reverting
   would lose new payments/data; reconcile them or perform a planned forward
   recovery instead. Keep old volume and backups until acceptance.

References: https://www.postgresql.org/docs/18/upgrading.html,
https://www.postgresql.org/docs/18/app-pgdump.html,
https://hub.docker.com/_/postgres .
