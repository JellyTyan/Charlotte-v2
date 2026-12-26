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
    dev = config("--env-file", ".env.dev", "-p", "charlotte-dev", "-f", "compose.yml", "-f", "compose.dev.yml")
    prod = config("--env-file", ".env", "-p", "charlotte-prod-check", "--profile", "monitoring")
    check(set(dev["services"]) == {"charlotte", "redis", "postgres", "migrations", "engine", "engine-queue", "storage-init", "gateway", "wg-1", "bgutil"}, "Unexpected dev services")
    for model in (dev, prod):
        services = model["services"]
        internal = {name for name, net in model["networks"].items() if net.get("internal")}
        for name in ("engine", "engine-queue", "bgutil"):
            check(set(services[name]["networks"]) <= internal, f"{name} can bypass the gateway")
        check("charlotte-net" not in services["gateway"]["networks"], "Gateway reachable from the bot's own services")
        for name in ("charlotte", "engine", "gateway", "wg-1", "bgutil"):
            check(services[name].get("read_only") and not services[name].get("ports"), f"{name} is writable or published")
        env = services["charlotte"]["environment"]
        check(env["MEDIA_CORE_URL"] == "http://engine:8080/media", "Bot does not use the engine")
        check(env["LOSSLESS_CORE_URL"] == "http://engine:8080/lossless", "Bot does not use the engine for music")
    warp = prod["services"]["warp"]
    check(warp["pull_policy"] == "never" and not warp.get("ports"), "WARP image can be pulled or is published")
    peer = prod["services"]["gateway"]["networks"]["warp-net"]["ipv4_address"]
    check(warp["environment"]["WARP_GATEWAY_IP"] == peer, "WARP does not admit the gateway")
    providers = {p["id"]: p for p in json.loads((ROOT / "engine/gateway.json").read_text())["providers"]}
    check(providers["warp"]["endpoint"] == warp["networks"]["warp-net"]["ipv4_address"] + ":1080", "Gateway has a wrong WARP address")
    routes = json.loads((ROOT / "engine/engine.json").read_text())["egress"]["resolve_providers"].values()
    check({p for r in routes for p in ([r] if isinstance(r, str) else r)} <= set(providers), "Route to an unknown provider")
    default = config("--env-file", ".env", "-p", "charlotte-prod-check", "--profile", "none")
    check({"telegram-bot-api", "pg_backup"} <= set(default["services"]), "Production services are optional")
    check(not {"loki", "alloy", "grafana", "prometheus"} & set(default["services"]), "Monitoring starts by default")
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
    print("Resolved dev/prod Compose contract passed")


if __name__ == "__main__":
    main()
