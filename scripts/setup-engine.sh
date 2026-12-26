#!/bin/sh
# One-time preparation of the engine's secrets.
# Usage: scripts/setup-engine.sh tunnel-1.conf tunnel-2.conf tunnel-3.conf
# The first tunnel is tried first. Local tests need only two.
# Never run one WireGuard key on two machines at the same time.
set -eu
[ $# = 3 ] || { [ $# = 2 ] && [ "$(uname)" = Darwin ]; } || { echo "usage: $0 tunnel-1.conf tunnel-2.conf tunnel-3.conf" >&2; exit 2; }
cd "$(dirname "$0")/.."
mkdir -p secrets
chmod 700 secrets
[ -s secrets/gateway_token ] || openssl rand -hex 32 > secrets/gateway_token
n=1
for src in "$@"; do
    # Wireproxy misreads repeated Address lines, so join them into one.
    awk '
        { sub(/\r$/, ""); line[NR] = $0 }
        /^[ \t]*[Aa]ddress[ \t]*=/ {
            value = $0; sub(/^[^=]*=[ \t]*/, "", value); sub(/[ \t]*(#.*)?$/, "", value)
            all = all (all == "" ? "" : ", ") value
            if (!first) first = NR; else skip[NR] = 1
        }
        END { for (i = 1; i <= NR; i++) if (i == first) print "Address = " all; else if (!(i in skip)) print line[i] }
    ' "$src" > "secrets/wireguard-$n.conf"
    n=$((n + 1))
done
# Containers run as other users; the directory itself stays private.
chmod 444 secrets/gateway_token secrets/wireguard-*.conf
if [ "$(uname)" = Darwin ]; then # Wireproxy's sandbox cannot read macOS bind mounts, see compose.dev.yml
    for n in 1 2; do
        docker volume create "charlotte-dev-wg-$n" >/dev/null
        docker run --rm -i --network none -v "charlotte-dev-wg-$n:/v" alpine:3.23 sh -c '
            umask 077
            cat > /v/wireguard.conf
            printf "WGConfig = /etc/wireproxy/wireguard.conf\n\n[Socks5]\nBindAddress = 0.0.0.0:1080\n" > /v/wireproxy.conf
            chown -R 10001:10001 /v' < "secrets/wireguard-$n.conf"
    done
fi
echo "Engine secrets are ready."
