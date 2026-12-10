# Monitoring migration

Promtail is EOL. Replace it with Alloy first, without changing Loki or Grafana's
on-disk formats at the same time. Existing Loki/Grafana versions are deliberately
retained in this commit; they are old and need a separate, staged upgrade.

1. Back up Loki and Grafana volumes consistently while their writers are stopped;
   export dashboards and save existing config. Record images/digests.
2. Before starting Alloy, validate its config:
   `docker run --rm -v "$PWD/alloy/config.alloy:/etc/alloy/config.alloy:ro" grafana/alloy:v1.22.0 validate /etc/alloy/config.alloy`.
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
