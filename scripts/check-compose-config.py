"""Check resolved Compose contracts; run with synthetic .env and .env.dev in CI."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def config(*args):
    result = subprocess.run(  # noqa: S603, S607 - fixed local CLI and controlled arguments
        ["docker", "compose", *args, "config", "--format", "json"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    dev = config("--env-file", ".env.dev", "-p", "charlotte-dev", "-f", "docker-compose.dev.yml")
    prod = config("--env-file", ".env", "-p", "charlotte-prod-check", "--profile", "production")
    check(set(dev["services"]) == {"charlotte", "redis", "postgres", "migrations", "bgutil", "media-core", "lossless-core"}, "Unexpected dev services")
    check("egress-proxy" not in dev["networks"], "Dev references gateway network")
    for name in ("media-core", "lossless-core"):
        d = dev["services"][name]
        p = prod["services"][name]
        check(str(d["environment"]["EGRESS_GATEWAY_ENABLED"]).lower() == "false", "Dev gateway enabled")
        check(str(p["environment"]["EGRESS_GATEWAY_ENABLED"]).lower() == "true", "Prod gateway disabled")
        check("egress-proxy" in p["networks"], "Prod gateway network missing")
        check(not any(k.startswith("EGRESS_GATEWAY_") and k != "EGRESS_GATEWAY_ENABLED" for k in d["environment"]), "Dev gateway credentials leaked")
        check(not any("/run/secrets/" in v["target"] for v in d.get("volumes", [])), "Dev secret mount")
        check(sum(v["target"].startswith("/run/secrets/") for v in p.get("volumes", [])) == 2, "Prod secret mounts missing")
    for svc in dev["services"].values():
        check(not svc.get("container_name") and not svc.get("ports"), "Dev uses fixed name or published port")
    for model in (dev, prod):
        check(not any(v["target"] == "/app/storage" for v in model["services"]["charlotte"]["volumes"]), "Python storage package shadowed")
        check(model["services"]["migrations"]["depends_on"]["postgres"]["condition"] == "service_healthy", "Migrations before database readiness")
    check(dev["services"]["charlotte"]["environment"]["TELEGRAM_LOCAL"].lower() == "false", "Dev local API enabled")
    check(dev["volumes"]["postgres-data"]["name"] == "charlotte-dev_postgres-data", "Unexpected dev database volume")
    check(prod["volumes"]["postgres-data"]["name"] == "charlotte-prod-check_postgres-data", "Prod volume name changed")
    check("alloy" in prod["services"] and "promtail" not in prod["services"], "Invalid collector configuration")
    check("prometheus" not in dev["services"], "Dev unexpectedly starts monitoring")
    check(str(dev["services"]["charlotte"]["environment"]["METRICS_ENABLED"]).lower() == "false", "Dev metrics enabled")
    check(str(prod["services"]["charlotte"]["environment"]["METRICS_ENABLED"]).lower() == "true", "Production metrics disabled")
    check(str(prod["services"]["charlotte"]["environment"]["METRICS_PORT"]) == "9108", "Metrics port mismatch")
    for service in ("prometheus", "charlotte"):
        check(not prod["services"][service].get("ports"), f"{service} publishes ports")
    check("prometheus-data" in prod["volumes"], "Prometheus data is not persisted")
    optional = {"cadvisor", "node-exporter", "postgres-exporter", "redis-exporter", "alertmanager"}
    # Compose config may include inactive profiles depending on version. Verify profiles, not exclusion alone.
    full = config("--env-file", ".env", "-p", "charlotte-prod-check", "--profile", "*")
    for service in optional:
        svc = full["services"][service]
        check(svc.get("profiles"), f"{service} starts without an explicit profile")
        check(not svc.get("ports"), f"{service} publishes ports")
        check(service not in dev["services"], f"{service} in dev")
    gateway = config("--env-file", ".env", "-p", "charlotte-prod-check", "-f", "docker-compose.gateway-metrics.yml", "--profile", "production")
    check("charlotte-gateway-metrics" in gateway["services"]["prometheus"]["networks"], "Gateway metrics network not connected")
    check("charlotte-net" in gateway["services"]["prometheus"]["networks"], "Charlotte metrics network lost")
    check("egress-proxy" not in gateway["services"]["prometheus"]["networks"], "Prometheus attached to proxy network")
    for service in ("media-core", "lossless-core"):
        check(str(dev["services"][service]["environment"]["METRICS_ENABLED"]).lower() == "false", "Dev native metrics enabled")
    print("Resolved dev/prod Compose contract passed")


if __name__ == "__main__":
    main()
