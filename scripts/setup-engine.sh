#!/bin/sh
# One-time preparation of the engine's secrets.
# Usage: scripts/setup-engine.sh tunnel.conf
# Never run one WireGuard key on two machines at the same time.
set -eu
[ $# = 1 ] || { echo "usage: $0 tunnel.conf" >&2; exit 2; }
src=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
cd "$(dirname "$0")/.."
mkdir -p secrets
chmod 700 secrets
[ -s secrets/gateway_token ] || openssl rand -hex 32 > secrets/gateway_token
# Wireproxy misreads repeated Address lines, so join them into one.
rm -f secrets/wireguard-1.conf # read-only after the first run
awk '
    { sub(/\r$/, ""); line[NR] = $0 }
    /^[ \t]*[Aa]ddress[ \t]*=/ {
        value = $0; sub(/^[^=]*=[ \t]*/, "", value); sub(/[ \t]*(#.*)?$/, "", value)
        all = all (all == "" ? "" : ", ") value
        if (!first) first = NR; else skip[NR] = 1
    }
    END { for (i = 1; i <= NR; i++) if (i == first) print "Address = " all; else if (!(i in skip)) print line[i] }
' "$src" > secrets/wireguard-1.conf
# Containers run as other users; the directory itself stays private.
chmod 444 secrets/gateway_token secrets/wireguard-1.conf
if [ "$(uname)" = Darwin ]; then # Wireproxy's sandbox cannot read macOS bind mounts, see compose.dev.yml
    docker volume create charlotte-dev-wg-1 >/dev/null
    docker run --rm -i --network none -v charlotte-dev-wg-1:/v alpine:3.23 sh -c '
        umask 077
        cat > /v/wireguard.conf
        printf "WGConfig = /etc/wireproxy/wireguard.conf\n\n[Socks5]\nBindAddress = 0.0.0.0:1080\n" > /v/wireproxy.conf
        chown -R 10001:10001 /v' < secrets/wireguard-1.conf
fi
echo "Engine secrets are ready."
