# Development and production

Requires Docker Compose v2.24.4+. `compose.yml` is production; `compose.dev.yml`
holds only the differences of the local test bot.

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
Valkey, Charlotte Engine with its gateway, and `.dev/storage`. It publishes no ports
and starts no monitoring, backups or local Telegram API. Files over 50 MB need the
local Telegram API and cannot be tested in dev. Use distinct test credentials and a
separate dump channel; do not copy production `.env` or databases into dev.

## Prod

Keep the original Compose project name (check `docker inspect charlotte_db
--format '{{index .Config.Labels "com.docker.compose.project"}}'` on the host).
Do not change project names or delete volumes. Keep the existing `.env`. The engine
and its gateway are part of this stack; see `deploy.md` for the first deployment.

```sh
docker compose config --quiet
docker compose config --volumes
# compare the resolved postgres-data name in config with existing container mounts
# run after the database checks in postgres-upgrade.md
docker compose up -d --build
```

Optional parts are listed in `COMPOSE_PROFILES` in `.env`: `monitoring`,
`host-metrics`, `database-metrics`, `alerting`. Prometheus finds the exporters by
itself. To roll back, check out the previous commit for the bot, pin ENGINE_IMAGE or EGRESS_IMAGE in `.env`.

Do not run `docker compose config` in public CI logs with real secrets; use
`config --quiet` or synthetic fixtures.
