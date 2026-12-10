#!/usr/bin/env bash
# Disposable PostgreSQL clusters and synthetic data only. Never uses production Compose.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
old_image=${1:-postgres:17.12-alpine}
new_image=${2:-postgres:18.7-alpine}
command -v docker >/dev/null
prefix="charlotte-pg-rehearsal-$$-$(date +%s)"
old="$prefix-old"; new="$prefix-new"; app="$prefix-app"; net="$prefix-net"
work=$(mktemp -d)
cleanup() {
    docker rm -fv "$old" "$new" >/dev/null 2>&1 || true
    docker network rm "$net" >/dev/null 2>&1 || true
    docker image rm "$app" >/dev/null 2>&1 || true
    rm -rf "$work"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
docker network create "$net" >/dev/null
docker build -t "$app" .
for pair in "$old|$old_image" "$new|$new_image"; do
    name=${pair%%|*}; image=${pair#*|}
    docker run -d --name "$name" --network "$net" \
        -e POSTGRES_USER=charlotte -e POSTGRES_PASSWORD=rehearsal-only -e POSTGRES_DB=charlotte "$image" >/dev/null
    # Check TCP rather than initdb's temporary Unix-socket server.
    for i in {1..90}; do
        if docker exec "$name" pg_isready -h 127.0.0.1 -U charlotte -d charlotte >/dev/null 2>&1; then break; fi
        sleep 1
    done
    docker exec "$name" pg_isready -h 127.0.0.1 -U charlotte -d charlotte
done
sql() { docker exec -i "$1" psql -X -v ON_ERROR_STOP=1 -U charlotte -d charlotte "${@:2}"; }
migrate() {
    docker run --rm --network "$net" \
        -e "DATABASE_URL=postgresql+asyncpg://charlotte:rehearsal-only@$1/charlotte" \
        -e REDIS_URL=redis://unused:6379 -e ADMIN_ID=1 -e DUMP_CHANNEL_ID=-1001 \
        -e TELEGRAM_API_ID=0 -e TELEGRAM_API_HASH=test -e TELEGRAM_LOCAL=false \
        -e TELEGRAM_SERVER_URL=https://api.telegram.org -e MEDIA_CORE_URL=http://unused:9546 \
        -e LOSSLESS_CORE_URL=http://unused:7856 "$app" alembic upgrade "$2"
}
# Start from the schema immediately before Stage 1's unique charge migration.
migrate "$old" f5a6b7c8d9e0
sql "$old" <<'SQL'
INSERT INTO users (user_id,is_banned,is_lifetime_premium,stars_donated,settings_json)
VALUES (101,false,false,5,'{"lang":"ru"}');
INSERT INTO payments (user_id,amount,currency,payload,telegram_payment_charge_id,status,created_at)
VALUES (101,5,'XTR','fixture','fixture-charge','completed','2026-01-01T00:00:00Z');
INSERT INTO user_saves (user_id,label,telegram_file_id,media_type,is_public,is_approved,uses_count,created_at)
VALUES (101,'Тест музыки','fixture-file','audio',false,false,0,'2026-01-01T00:00:00Z');
INSERT INTO mediacache (cache_key,telegram_file_id,media_type,platform,data,created_at)
VALUES ('yt:fixture','fixture-file','audio','youtube','{"title":"Тест","author":"Fixture"}','2026-01-01T00:00:00Z');
SQL
# Compare all pre-upgrade application tables, including generated fields and JSON contents.
# New compensation tables are checked separately for existence and emptiness below.
snapshot() {
    sql "$1" -At <<'SQL'
SET TIME ZONE 'UTC';
SELECT format('SELECT %L, count(*), coalesce(md5(string_agg(to_jsonb(t)::text, E''\\n'' ORDER BY to_jsonb(t)::text COLLATE "C")), md5('''')) FROM %I.%I t;',tablename,schemaname,tablename)
FROM pg_tables WHERE schemaname='public' AND tablename NOT IN ('alembic_version','premium_compensation_campaigns','premium_compensation_notices') ORDER BY tablename COLLATE "C"
\gexec
SQL
}
snapshot "$old" > "$work/before"
# Use the target-version client to dump the older server; never copy PGDATA across majors.
docker exec -e PGPASSWORD=rehearsal-only "$new" pg_dump -h "$old" -U charlotte -d charlotte -Fc > "$work/db.dump"
docker exec -i "$new" pg_restore --exit-on-error --single-transaction -U charlotte -d charlotte < "$work/db.dump"
snapshot "$new" > "$work/restored"
diff -u "$work/before" "$work/restored"
migrate "$new" head
snapshot "$new" > "$work/migrated"
diff -u "$work/before" "$work/migrated"
# pg_dump does not preserve all custom changes to extension-owned functions.
# Restore the pg_trgm cost tuning applied by c4d5e6f7a8b9.
sql "$new" <<'SQL'
ALTER FUNCTION strict_word_similarity(text,text) COST 100;
ALTER FUNCTION strict_word_similarity_op(text,text) COST 100;
ALTER FUNCTION strict_word_similarity_commutator_op(text,text) COST 100;
ALTER FUNCTION similarity(text,text) COST 100;
DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM premium_compensation_campaigns) OR EXISTS (SELECT 1 FROM premium_compensation_notices) THEN RAISE EXCEPTION 'new compensation tables not empty'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname='pg_trgm') THEN RAISE EXCEPTION 'pg_trgm missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='uq_payments_telegram_charge_id' AND contype='u') THEN RAISE EXCEPTION 'payment uniqueness missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE indexname='ix_mediacache_doc_trgm') THEN RAISE EXCEPTION 'trigram index missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM user_saves WHERE search_vector @@ plainto_tsquery('russian','музыка')) THEN RAISE EXCEPTION 'full text search failed'; END IF;
 IF NOT EXISTS (SELECT 1 FROM mediacache WHERE data->>'title'='Тест') THEN RAISE EXCEPTION 'JSONB lookup failed'; END IF;
 BEGIN
    INSERT INTO payments (user_id,amount,currency,payload,telegram_payment_charge_id,status,created_at)
    VALUES (101,5,'XTR','fixture','fixture-charge','completed',now());
    RAISE EXCEPTION 'duplicate charge accepted';
 EXCEPTION WHEN unique_violation THEN
    IF NOT EXISTS (SELECT 1 FROM payments WHERE telegram_payment_charge_id='fixture-charge') THEN RAISE; END IF;
 END;
 INSERT INTO payments (user_id,amount,currency,payload,telegram_payment_charge_id,status,created_at)
 VALUES (101,2,'XTR','fixture','new-charge','pending',now());
END $$;
ANALYZE;
SQL
sql "$new" -c 'SHOW server_version' -c 'SELECT version_num FROM alembic_version'
echo "PostgreSQL rehearsal passed: $old_image -> $new_image"
