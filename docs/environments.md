# Development and production

Requires Docker Compose v2.24.4+ (`include`). The default `docker-compose.yml`
continues to mean production; never start the shared base directly.

## Dev

```sh
cp .env.dev.example .env.dev
# edit BOT_TOKEN, ADMIN_ID, DUMP_CHANNEL_ID (all separate from prod)
./scripts/dev-compose.sh config --quiet
./scripts/dev-compose.sh up -d --build
./scripts/dev-compose.sh logs -f charlotte
./scripts/dev-compose.sh down
```

Dev uses the public Telegram API, its own project (`charlotte-dev`), PostgreSQL,
Valkey, core services and `.dev/storage`. It does not publish ports, use the
external gateway network, mount gateway secrets or start monitoring, backups or
local Telegram API. Direct egress needs to be allowed on the dev host; sites
requiring the gateway may fail in dev. Large uploads and local Telegram behavior
must be tested in staging/prod-like infrastructure. Use distinct test credentials
and a separate dump channel; do not copy production `.env` or databases into dev.
Core versions can be overridden with DEV_*_IMAGE. Ensure `.dev/storage/temp`,
`.dev/logs` are writable by UID 1000 and the core containers.

## Prod

Keep the original Compose project name (check `docker inspect charlotte_db
--format '{{index .Config.Labels "com.docker.compose.project"}}'` on the host).
Do not change project names or delete volumes. Keep existing `.env`, gateway
network and secrets; see `config.local.yaml`. Check that the gateway is healthy
and reachable on `egress-proxy` before starting cores. The actual gateway is
managed separately, not deployed here. Its absence must not enable direct mode.

```sh
docker compose --profile production config --quiet
docker compose --profile production config --volumes
# compare the resolved postgres-data name in config with existing container mounts
# run after the database checks in postgres-upgrade.md
docker compose --profile production up -d --build
```

The `production` profile still enables the local Telegram API as before. If you
use the public API in prod, omit that profile and set TELEGRAM_LOCAL=false.
Set MEDIA_CORE_IMAGE, LOSSLESS_CORE_IMAGE and TELEGRAM_BOT_API_IMAGE to tested
release tags or digests in .env; legacy defaults are retained for existing
installations until actual deployed versions are known. Shared temp paths remain
`/app/storage/temp` in all containers; Charlotte no longer bind-mounts its Python
`storage` package. Ensure the host temp and log directories exist and are writable
by UID 1000. Existing core storage bind is preserved.

Do not run `docker compose config` in public CI logs with real secrets; use
`config --quiet` or synthetic fixtures. A successful Compose config is not a
runtime or gateway readiness test.
