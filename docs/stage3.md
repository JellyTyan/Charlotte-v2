# Stage 3 — runtime observability

Stage 2.1 is closed as a standalone milestone by project decision, not as proof that all remaining issues were fixed. Redis failure policy, full callback authorization review, Docker context isolation, database restore rehearsals and end-to-end/load tests remain technical debt.

## Deployment

Production Compose starts Prometheus on the private `charlotte-net` network and enables Charlotte's `/metrics` on port 9108. Neither service publishes its port to the host. Grafana retains Loki as its default datasource and adds a provisioned Prometheus datasource and dashboard **Charlotte — Runtime overview**. Dev stays unchanged (metrics listener disabled, no monitoring services, no gateway). Prometheus uses a separate named volume, 15-day retention and a 2 GB TSDB retention target (not a hard filesystem quota). No Alembic migration or dependency lock change is needed. The endpoint uses aiohttp already pinned transitively by aiogram; the small in-process registry implements Prometheus text 0.0.4 and does not expose IDs, URLs, payment charges, tokens or exception text.

```sh
docker compose --profile monitoring config --quiet
docker compose --profile monitoring up -d --build
docker compose ps
docker compose logs --tail=100 prometheus charlotte grafana
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
docker compose exec prometheus promtool query instant http://localhost:9090 'up{job="charlotte"}'
```

Expect the last query to report 1 after the first successful scrape. Use the existing Grafana access method, open the runtime dashboard, and send one test download; check the core and delivery outcome panels. Verify cancellation of a queued task and inspect queue gauges returning to zero. A missing series before the first observation is not a measured zero. Check DB/Redis panels after at least one minute.

For dev/local testing without Prometheus, set `METRICS_ENABLED=true` using a local Compose override for the charlotte service; don't publish the endpoint on a public interface. The standard dev Compose intentionally forces it off.

## Metric semantics

* `charlotte_download_admitted` counts scopes, including playlist scopes between tracks; `active`/`waiting` count actual slot holders/waiters. They are intentionally not a partition of admitted scopes. The queue histogram measures time to acquire both user and global slots. Rejections are counted by capacity/per-user reason.
* `charlotte_core_operation_duration_seconds` measures attempts at the Charlotte TaskManager boundary, including local admission, queue and backend completion. One user request may yield multiple attempts. It is not a native core metric or a count of successful user deliveries.
* `charlotte_delivery_duration_seconds` measures the MediaSender user-facing send stage, not the dump stage or cache maintenance. `deferred_dm`, `partial`, and `empty` are not confirmed deliveries. Telegram API histograms track individual calls, including retry attempts; long polling `GetUpdates` is excluded from delivery latency panels.
* PostgreSQL pool gauges are local to this process. A read-only probe checks connectivity and application tables once per 60 seconds with a 3s overall timeout. Outstanding payment/compensation gauges are omitted on a failed probe, not silently reported as zero. Payments created in the trailing 24 hours are grouped by their current status, not by refund event time or amount. These aggregate queries can scan payment rows: review cost on large production datasets before lowering the interval. Redis probes have a 2s timeout, don't reconnect missing clients, and cover logical DB 0/1 clients as configured by the bot.
* Counters and histograms reset on process restart; query with rate/increase. Labels are finite operation/service/outcome categories. No per-user labels. Monitoring endpoint is internal and unauthenticated; restrict access to trusted networks.

## Alerts

Prometheus rules identify a missing scrape, sustained queue saturation, pool overflow, failed DB/Redis probes, refund backlog, repeated core internal errors and Telegram flood waits. These rules are visible as ALERTS in Grafana. No Alertmanager or Telegram notification receiver is configured. Choose thresholds from real load before paging administrators.

## Remaining Stage 3 work

Native media-core/lossless-core and gateway metrics need their actual source/API contracts; don't assume `/metrics` exists. Host/container CPU, memory, disk and network exporters, full PostgreSQL/Valkey server metrics, alert delivery, actual load testing, Grafana/Loki persistent-data migrations, and pinning verified core/Telegram image versions are separate follow-ups. This patch does not change existing Loki/Grafana versions, gateway contracts, storage volumes or paid business logic. It does not claim database migration or production runtime verification.

Stage 3 continuation: [extended monitoring](stage3-extended.md), [native metrics contract](core-metrics-contract.md), and [monitoring upgrade rehearsal](monitoring-upgrade.md).
