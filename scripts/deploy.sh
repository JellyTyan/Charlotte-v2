#!/bin/sh
# Update this host: the bot is built here from git, the engine and Egress come as
# published images. Run in the production checkout.
# --remove-orphans removes containers of services that left Compose
# (media-core, lossless-core); volumes and ./storage are never removed.
set -eu
cd "$(dirname "$0")/.."
for f in .env secrets/gateway_token secrets/wireguard-1.conf; do
    [ -s "$f" ] || { echo "missing $f, see docs/deploy.md" >&2; exit 1; }
done
git pull --ff-only
docker compose config --quiet
warp=$(docker compose config --images warp)
docker image inspect "$warp" >/dev/null 2>&1 || { echo "missing image $warp, build it as in docs/deploy.md" >&2; exit 1; }
docker compose pull --ignore-buildable
docker compose build
docker compose up -d --no-build --remove-orphans --wait --wait-timeout 180 engine charlotte
docker compose up -d --no-build
docker image prune -f >/dev/null # the bot's previous build
docker compose ps
