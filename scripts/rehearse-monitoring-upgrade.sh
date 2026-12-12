#!/usr/bin/env bash
# Completely disposable fixture; never mounts or reads production volumes.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mode=${1:-}; shift || true
case "$mode" in loki|grafana) ;; *) echo 'Usage: rehearse-monitoring-upgrade.sh loki OLD NEW | grafana OLD NEW [NEW...]' >&2; exit 2;; esac
[[ $# -ge 2 ]] || { echo 'Specify old and new image(s)' >&2; exit 2; }
if [[ $mode == loki && $# != 2 ]]; then echo 'Loki rehearsal expects exactly two images' >&2; exit 2; fi
command -v docker >/dev/null
id="charlotte-monitoring-rehearsal-$$-$(date +%s)"
net="$id-net"; vol="$id-data"; svc="$id-server"
client_image=${REHEARSAL_CLIENT_IMAGE:-python:3.13-slim}
cleanup() {
  rc=$?
  if [[ $rc != 0 ]]; then docker logs --tail 100 "$svc" >&2 || true; fi
  docker rm -f "$svc" >/dev/null 2>&1 || true
  docker volume rm "$vol" >/dev/null 2>&1 || true
  docker network rm "$net" >/dev/null 2>&1 || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
# Pull before creating the isolated internal network.
for image in "$client_image" "$@"; do docker pull "$image" >/dev/null; done
docker network create --internal "$net" >/dev/null
docker volume create "$vol" >/dev/null
start_loki() {
  local image=$1; shift
  docker run -d --name "$svc" --network "$net" --network-alias loki \
    --mount "type=volume,source=$vol,target=/loki" "$@" "$image" \
    -config.file=/etc/loki/local-config.yaml -ingester.flush-on-shutdown=true >/dev/null
}
start_grafana() {
  docker run -d --name "$svc" --network "$net" --network-alias grafana \
    --mount "type=volume,source=$vol,target=/var/lib/grafana" \
    -e GF_SECURITY_ADMIN_USER=admin -e GF_SECURITY_ADMIN_PASSWORD=rehearsal-only-123 \
    -e GF_ANALYTICS_REPORTING_ENABLED=false -e GF_ANALYTICS_CHECK_FOR_UPDATES=false \
    "$1" >/dev/null
}
probe() {
  docker run --rm --network "$net" -i "$client_image" python - "$mode" "$1" <<'PY'
import base64, json, sys, time, urllib.error, urllib.parse, urllib.request
mode, phase = sys.argv[1:]
base = 'http://loki:3100' if mode == 'loki' else 'http://grafana:3000'
headers = {'Content-Type': 'application/json'}
if mode == 'grafana':
    headers['Authorization'] = 'Basic ' + base64.b64encode(b'admin:rehearsal-only-123').decode()
def request(path, data=None):
    with urllib.request.urlopen(urllib.request.Request(base + path, None if data is None else json.dumps(data).encode(), headers=headers), timeout=5) as r:
        body = r.read()
        return json.loads(body) if body.startswith((b'{', b'[')) else body

def retry(fn):
    last = None
    for _ in range(90):
        try:
            return fn()
        except (OSError, ValueError, AssertionError) as exc:
            last = exc
            time.sleep(2)
    raise RuntimeError('Smoke check timed out') from last

if mode == 'loki':
    retry(lambda: request('/ready'))
    def push(marker):
        request('/loki/api/v1/push', {'streams': [{'stream': {'job': 'charlotte-rehearsal'}, 'values': [[str(time.time_ns()), marker]]}]})
    def verify(marker):
        params = urllib.parse.urlencode({'query': '{job="charlotte-rehearsal"}', 'start': str(time.time_ns() - 3_600_000_000_000), 'end': str(time.time_ns()), 'limit': 100})
        result = request('/loki/api/v1/query_range?' + params)
        assert result['status'] == 'success'
        assert any(line == marker for stream in result['data']['result'] for _, line in stream['values']), marker
    if phase == 'seed':
        push('legacy-marker')
        retry(lambda: verify('legacy-marker'))
    else:
        retry(lambda: verify('legacy-marker'))
        push('candidate-marker')
        retry(lambda: verify('candidate-marker'))
else:
    def ready():
        health = request('/api/health')
        assert health['database'] == 'ok'
    retry(ready)
    if phase == 'seed':
        request('/api/datasources', {'name': 'Rehearsal', 'type': 'prometheus', 'uid': 'rehearsal-ds', 'url': 'http://unused:9090', 'access': 'proxy'})
        request('/api/dashboards/db', {'dashboard': {'id': None, 'uid': 'rehearsal-dashboard', 'title': 'Rehearsal dashboard', 'schemaVersion': 38, 'panels': []}, 'overwrite': False})
    dashboard = request('/api/dashboards/uid/rehearsal-dashboard')
    assert dashboard['dashboard']['title'] == 'Rehearsal dashboard'
    assert request('/api/datasources/uid/rehearsal-ds')['name'] == 'Rehearsal'
print(mode, phase, 'passed')
PY
}
stop_old() {
  docker stop -t 90 "$svc" >/dev/null
  # Do not call rm -v: preserve the named scratch volume.
  docker rm "$svc" >/dev/null
}
if [[ $mode == loki ]]; then
  old=$1; new=$2
  start_loki "$old"
  probe seed
  stop_old
  candidate="$PWD/monitoring/loki-v11-compat.yml"
  docker run --rm --network none -v "$candidate:/etc/loki/local-config.yaml:ro" "$new" \
    -config.file=/etc/loki/local-config.yaml -verify-config=true
  start_loki "$new" -v "$candidate:/etc/loki/local-config.yaml:ro"
  probe verify
else
  start_grafana "$1"
  probe seed
  shift
  for image in "$@"; do
    stop_old
    start_grafana "$image"
    probe verify
  done
fi
printf 'Synthetic %s upgrade rehearsal passed; production data NOT tested.\n' "$mode"
