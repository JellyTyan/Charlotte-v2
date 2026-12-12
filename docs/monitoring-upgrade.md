# Monitoring migration

Promtail is EOL. Replace it with Alloy first, without changing Loki or Grafana's
on-disk formats at the same time. Existing Loki/Grafana versions are deliberately
retained in this commit; they are old and need a separate, staged upgrade.

1. Back up Loki and Grafana volumes consistently while their writers are stopped;
   export dashboards and save existing config. Record images/digests.
2. Before starting Alloy, validate its config:
   `docker run --rm -v "$PWD/alloy/config.alloy:/etc/alloy/config.alloy:ro" grafana/alloy:v1.22.1 validate /etc/alloy/config.alloy`.
3. Stop the old collector: `docker stop charlotte_promtail` (if present).
   Start Alloy with `docker compose --profile production up -d alloy`.
   Check logs and Grafana Explore `{container="charlotte_bot"}`; confirm
   `container`, `stream`, and `job` labels and that dev logs are not ingested.
   Alloy persists its own offsets in alloy-data. Promtail used a temporary
   positions file; switching may replay recent logs or leave a short gap.
   Keep the old stopped container until acceptance; remove it only then.
4. Test restart and new log delivery. Roll back by stopping Alloy and restarting
   the old collector; never run both against the same source simultaneously.

Alloy still needs the Docker API socket for discovery/log reads; `:ro` does not
restrict Docker API methods. Treat the collector as privileged/trusted; plan a
restricted socket proxy or different log transport separately. Only dev logs are
excluded; collection of other host containers is retained from the old config.

For subsequent Grafana/Loki upgrades, use a copy of the production volumes with
isolated credentials and no live ingestion. Inspect Loki's real storage schema
and config (`/etc/loki/local-config.yaml` currently comes from the image) before
moving to 3.x, follow version-specific schema/config changes and test historic
queries and writes. Grafana should follow the documented major-version upgrade
path; check migrations, data sources, dashboards and plugins. LOKI_IMAGE and
GRAFANA_IMAGE allow explicit staging overrides, but changing those variables is
not a migration. Do not mount upgraded data back into old versions.

## Stage 3 continuation: rehearse before selecting new images

The 2.9.0 image specifically copies `loki-docker-config.yaml` into
`/etc/loki/local-config.yaml`; its stock Docker schema is boltdb-shipper/v11 with
path prefix `/loki`, not the upstream non-Docker sample's `/tmp/loki`. Verify
actual values on the server before making changes:

```sh
docker exec charlotte_loki cat /etc/loki/local-config.yaml
docker inspect charlotte_loki --format '{{json .Mounts}}'
docker inspect charlotte_grafana --format '{{json .Mounts}}'
```

Do not publish config output if you customized it to contain secrets. The
following *synthetic* tests never read live volumes:

```sh
./scripts/rehearse-monitoring-upgrade.sh loki grafana/loki:2.9.0 grafana/loki:3.7.11
./scripts/rehearse-monitoring-upgrade.sh grafana grafana/grafana:10.2.0 grafana/grafana:13.4.0
```

Grafana script accepts additional exact intermediate image tags between old and
new; review each major version upgrade guide and plugin requirements first.
The Loki test writes a marker with 2.9.0, shuts down, validates the candidate
config, starts 3.7.11 on the same disposable volume, queries the legacy marker
and writes/queries a new one. Grafana test writes a dashboard and datasource on
old SQLite volume and verifies both after each upgrade. If any hop fails, stop
and investigate; never point the old image at the modified candidate volume.
`Monitoring upgrade rehearsal` workflow runs both on demand.

### Production procedure (manual approval gates)

1. Record running digests with `scripts/pin-running-images.py`. Check free disk
   space and snapshot actual configurations, Grafana provisioning/plugins and
   secrets (including any customized `GF_SECURITY_SECRET_KEY`). Export important
   dashboards. Pause Alloy ingestion, stop Loki/Grafana cleanly, snapshot their
   named volumes with an offline backup that preserves ownership. Verify backup
   readability; resume original services if not immediately migrating. Do not
   delete old containers/volumes as part of the backup.
2. Restore the snapshots into separate staging volumes, never mount the original
   production volumes read-write in staging. Run on a separate internal network
   with no live Alloy, alert destinations or production credentials (use staged
   credentials; if Grafana encrypted data must be checked, protect and preserve
   the original key). Compare representative historical log queries, dashboard
   UIDs, datasources, plugins and permissions before/after. Validate new writes,
   restart and repeat. Rehearsal script above only tests synthetic data; it does
   not automatically clone or test real backups.
3. For Loki 2.9.0 -> 3.7.11, keep existing v11 schema period(s), storage paths and
   volume. `monitoring/loki-v11-compat.yml` is a candidate for the *stock Docker*
   config, not an automatic migration of custom config. Loki 3 requires TSDB/v13
   for structured metadata, so disable it for the first hop. Compare the old
   flags/config (including queue settings) with candidate; use
   `-verify-config=true` on candidate. The existing Compose embeds old CLI flags;
   once staging passes, explicitly set the candidate `LOKI_IMAGE`, mount reviewed
   config on `/etc/loki/local-config.yaml:ro`, and use just
   `-config.file=/etc/loki/local-config.yaml` unless additional flags have been
   validated. Do not let a new image silently use its bundled default config.
4. After v11 reads/writes work on Loki 3, plan a separate TSDB/v13 schema cutover:
   preserve all historic `schema_config.configs` entries and append a period with
   a future UTC date, `store: tsdb`, `object_store: filesystem`, `schema: v13`,
   `index: {prefix: tsdb_index_, period: 24h}`. Configure `storage_config.tsdb_shipper`
   paths inside the same persistent `/loki` volume as required by the selected
   release. Validate before restarting. Keep `allow_structured_metadata: false`
   until the UTC cutover and validation of old/new time ranges. Never delete or
   rewrite old schema periods. Do not jump to Loki 4 while legacy indexes remain.
5. Upgrade Grafana separately with rehearsed exact versions; preserve volume,
   provisioning, secret key and compatible plugins. Verify Loki and Prometheus
   datasources, existing dashboards and new dashboards. After acceptance, pin
   digests. Roll back using original pre-upgrade snapshot and old image/config,
   not the changed on-disk files. New data after snapshot is not in the rollback
   copy; plan acceptable downtime and data loss before cutover.

References: https://grafana.com/docs/loki/latest/setup/upgrade/ ;
https://grafana.com/docs/loki/latest/operations/storage/schema/ ;
https://github.com/grafana/loki/blob/v2.9.0/cmd/loki/loki-docker-config.yaml ;
https://grafana.com/docs/grafana/latest/upgrade-guide/ ;
https://grafana.com/docs/grafana/latest/administration/back-up-grafana/ .
