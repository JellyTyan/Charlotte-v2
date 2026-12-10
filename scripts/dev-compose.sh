#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ ! -f .env.dev ]]; then
    echo 'Copy .env.dev.example to .env.dev and configure a separate test bot.' >&2
    exit 1
fi
mkdir -p .dev/storage/temp .dev/storage/cookies .dev/logs
exec docker compose --env-file .env.dev -p charlotte-dev -f docker-compose.dev.yml "$@"
