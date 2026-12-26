# Stage 3 — extended observability

> The parts about media-core, lossless-core and the separate gateway are obsolete:
> Prometheus now scrapes `engine` and `gateway` directly. See `deploy.md`.
> `monitoring-target.sh`, `pin-running-images.py` and the `production` profile are
> gone too: set `COMPOSE_PROFILES` in `.env`, exporters are found automatically.

These changes are opt-in except for the Prometheus config, new dashboard provisioning, native metrics env defaults and the Alloy patch release. No database migrations or Python dependency changes. Dev remains gateway- and monitoring-free. Do not change the existing production project name or volume names.

## Deploy base configuration

After applying the series, preserve the current production project name:

```sh
PROJECT=$(docker inspect charlotte_db --format '{{index .Config.Labels "com.docker.compose.project"}}')
docker compose -p "$PROJECT" --profile production config --quiet
docker compose -p "$PROJECT" --profile production up -d --no-deps prometheus grafana alloy
docker compose -p "$PROJECT" exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
```

If Prometheus already runs with the same mounts but a changed config, explicitly reload with `docker compose -p "$PROJECT" kill -s HUP prometheus` after validation; `up` alone will not reload changes to mounted file contents. Grafana dashboard provisioning reads the new files. Review the Alloy release notes; pin its previous digest if a rollback is required. Native and exporter targets are initially empty (no false unavailable alerts). Do not use `--profile '*' up` on production; it also starts opt-in services.

## Core endpoints

Implement `docs/core-metrics-contract.md` in the two core repositories. Build and test their images first; set the tested `MEDIA_CORE_IMAGE` / `LOSSLESS_CORE_IMAGE` tags or digests in production `.env`, then set `MEDIA_CORE_METRICS_ENABLED=true` and `LOSSLESS_CORE_METRICS_ENABLED=true` for compatible images only. Recreate only the corresponding core service(s) at a safe time (active downloads may be interrupted). Enable targets independently:

```sh
./scripts/monitoring-target.sh enable media-core
./scripts/monitoring-target.sh enable lossless-core
```

File discovery automatically sees the atomic local JSON update. Disable by replacing `enable` with `disable`. Scrape interval 15s; allow time for discovery and a successful scrape. Query `up{job=~"media-core|lossless-core"}` using `promtool query instant http://localhost:9090` inside Prometheus. Verify counters during one controlled test download. Use Grafana **Charlotte — Core & gateway**. Do not sum native core successes with Charlotte deliveries.

## Gateway endpoint (separate deployment)

Create dedicated external network on the same Docker host, e.g. `docker network create charlotte-gateway-metrics` (once; inspect if already exists). In the gateway project's Compose, attach only its gateway service to this network with alias `gateway-metrics`, keep the existing networks, and enable its new metrics listener on port 9108. Do not expose it on the host. A possible gateway Compose addition is:

```yaml
services:
  gateway:
    networks:
      charlotte-gateway-metrics:
        aliases: [gateway-metrics]
networks:
  charlotte-gateway-metrics:
    external: true
    name: charlotte-gateway-metrics
```

Merge this into the actual service's network mapping, retaining existing networks; this is not a full gateway Compose file. Restrict its metrics listener to the trusted metrics network. For Charlotte use the alternative entrypoint, **same** production project name:

```sh
docker compose -p "$PROJECT" -f docker-compose.gateway-metrics.yml --profile production config --quiet
docker compose -p "$PROJECT" -f docker-compose.gateway-metrics.yml --profile production up -d --no-deps prometheus
./scripts/monitoring-target.sh enable egress-gateway
```

Use the gateway-metrics entrypoint for subsequent Prometheus/stack updates after opting in, otherwise regular Compose can detach that network. For rollback disable the target first, then recreate Prometheus with the standard production entrypoint. No change to egress-proxy, the gateway API/SOCKS port or credentials. The separate network provides network separation, not a firewall for listeners bound to all interfaces. It must not be shared with unrelated workloads.

## System metrics (optional Linux rootful Docker only)

`host-metrics` runs cAdvisor and node_exporter. cAdvisor needs extensive host mounts, Docker socket and privileged access; read-only mounts do not make Docker API read-only. Enable only if this trust model is acceptable. On rootless Docker, nonstandard Docker data roots, or Docker Desktop, do not assume these settings work; adapt the runtime flags/mounts. The host collector deliberately limits its enabled collectors to CPU, memory, load and filesystem/disk; container network traffic comes from cAdvisor. It does not claim host NIC metrics from a bridged network namespace. The cAdvisor scrape retains only selected resources and Compose labels, excludes charlotte-dev and collects other Compose projects on the host (including gateway if it has Compose labels). Never expose these endpoints publicly.

```sh
docker compose -p "$PROJECT" --profile production --profile host-metrics up -d --no-deps cadvisor node-exporter
./scripts/monitoring-target.sh enable cadvisor
./scripts/monitoring-target.sh enable node
```

Use the gateway-metrics entrypoint instead if already opted in. Inspect logs and metrics; view **Charlotte — Infrastructure**. Root filesystem alert is only for `/`; if PostgreSQL/media data are on another filesystem, add its mountpoint alert. Container CPU is cores used, not percent of limit. To turn off, disable both targets, then stop the two exporters. Missing disk metrics mean unsupported runtime/collector, not zero usage.

## PostgreSQL and Valkey (optional)

The existing Charlotte DB/Redis probes continue even without exporters. Use a dedicated database role (never the application superuser). In an interactive `psql` session as database admin:

```sql
CREATE ROLE charlotte_metrics LOGIN;
GRANT pg_monitor TO charlotte_metrics;
\password charlotte_metrics
```

If the role exists, inspect it instead of blindly changing it; ensure CONNECT on the application database. Create a private `../charlotte-monitoring-secrets/` directory outside the build context. Put the same password into `../charlotte-monitoring-secrets/pg-metrics-password` (or `PG_METRICS_PASSWORD_FILE` in .env), without quotes, no extra spaces; use a private file and never commit it. The official exporter normally runs as UID/GID 65534; on rootful Linux set ownership/read permission accordingly, e.g. `sudo chown 65534:65534 ../charlotte-monitoring-secrets/pg-metrics-password && sudo chmod 0400 ../charlotte-monitoring-secrets/pg-metrics-password`. Check the actual image user if customized. Secret directory should not be world-readable. `POSTGRES_DB` should be a conventional URI-safe name; otherwise supply an encoded URI in a local override. Valkey has no auth in existing Compose; configure exporter credentials separately if ACLs/passwords are added. The exporter is trusted on the internal network; it is not an app user.

```sh
docker compose -p "$PROJECT" --profile production --profile database-metrics up -d --no-deps postgres-exporter redis-exporter
./scripts/monitoring-target.sh enable postgres
./scripts/monitoring-target.sh enable valkey
```

Verify `pg_up` and `redis_up` both 1, plus the real server sessions, transaction and memory panels. The Redis keyspace hit fraction is server-wide and is not the Charlotte media cache hit ratio.

## Telegram notifications (optional)

Use a separate Telegram bot token created for monitoring; add it to the private admin chat or group and send it `/start` in DM if applicable. This avoids dependence on Charlotte's bot/token/API. Put the token in `../charlotte-monitoring-secrets/alert-bot-token`, and signed numeric chat ID in `../charlotte-monitoring-secrets/alert-chat-id`; do not commit either. Set owner/read permissions appropriate for Alertmanager image user (usually 65534), as for the PostgreSQL exporter. Alternate secret paths are `ALERT_BOT_TOKEN_FILE`, `ALERT_CHAT_ID_FILE`. Compose file-backed secrets are bind mounts, not encrypted storage. The files must be readable by the service user; do not make them public.

```sh
docker compose -p "$PROJECT" --profile production --profile alerting up -d --no-deps alertmanager
docker compose -p "$PROJECT" --profile alerting exec -T alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
./scripts/monitoring-target.sh enable alertmanager
```

Both firing and resolved notifications; grouped by alert name/job, 30s group_wait, 5m group interval, repeat after 4h. No user/URL/token labels. To test delivery without interrupting prod:

```sh
docker compose -p "$PROJECT" --profile alerting exec -T alertmanager amtool --alertmanager.url=http://localhost:9093 alert add alertname=CharlotteMonitoringTest severity=warning job=manual --annotation=summary='Controlled notification test'
```

Check receipt, then inspect active alert and let it expire; do not keep sending test alerts. Check `alertmanager_notifications_failed_total` and logs if no message arrives. Because Alertmanager relies on the same host and outbound network, it cannot notify during a total host/network outage; add off-host uptime monitoring separately if required. To disable, remove alertmanager discovery target and stop alertmanager. Use the same Compose entrypoint for all commands if gateway network was enabled.

## Freeze running image versions (no pull, no restart)

```sh
mkdir -p deployment.local
umask 077
python scripts/pin-running-images.py --project "$PROJECT" > deployment.local/images.tmp && \
  mv deployment.local/images.tmp deployment.local/production-images.env
```

Review generated assignments, merge them deliberately into production `.env` replacing existing assignments rather than appending duplicates. Keep local copy for rollback. The script reads only running service container image IDs and matching RepoDigests; if required services are absent or a digest is missing/ambiguous, it fails rather than guessing. Optional inactive services are skipped. Does not pin Charlotte's locally built image (git commit + Dockerfile/lock) or external gateway (pin separately in its own project). No secrets are copied, no container is modified. Repeat for new core builds only after acceptance. Dev has separate DEV_*_IMAGE values and is not pinned to production.

## Upgrade Grafana/Loki

Do not change live versions just by applying these commits. See `docs/monitoring-upgrade.md` for the staged procedure and tests. Current baseline is Grafana 10.2.0/Loki 2.9.0; candidate images Grafana 13.4.0/Loki 3.7.11, with legacy Loki schema preserved first. Grafana can be tested with multiple image hops. Both synthetic rehearsals are manual workflow `Monitoring upgrade rehearsal`, and can be run locally. They use unique temporary volumes/network and synthetic data; they are not backups or tests of the real production volumes. Upgrade one component at a time.

## Tests

`uv run --locked --extra bot python -m unittest discover -s tests -v`. The synthetic burst test runs the real TaskManager against blocked local coroutines: no real core, DB or Telegram calls. It checks exact accepted/rejected/cancelled totals and gauge cleanup, not throughput, latency SLO or actual external site load. CI validates Compose, Prometheus rules/config and Alertmanager config using fake secrets; Docker integration and alert delivery must still be verified on a real host.
