#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ ! -f .env.dev ]]; then
    echo 'Copy .env.dev.example to .env.dev and configure a separate test bot.' >&2
    exit 1
fi
mkdir -p .dev/storage/temp .dev/storage/cookies .dev/logs
# Local tests go straight out over home IPv4: a flapping tunnel must not look like a bug.
# DEV_TUNNELS=1 keeps the routes of engine/engine.json and starts the tunnel: stop the server's one first, the key is the same.
python3 - <<'EOF'
import json, os
config = json.load(open('engine/engine.json'))
if os.environ.get('DEV_TUNNELS') != '1':
    routes = config['egress']['resolve_providers']
    routes.update(dict.fromkeys(routes, 'direct-v4'))
with open('.dev/engine.json', 'w') as f:
    json.dump(config, f, indent=2)
EOF
[[ ${DEV_TUNNELS:-} != 1 ]] || export COMPOSE_PROFILES=tunnels
exec docker compose --env-file .env.dev -p charlotte-dev -f compose.yml -f compose.dev.yml "$@"
