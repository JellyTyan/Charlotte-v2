#!/usr/bin/env bash
# Atomic update of file_sd targets; no Docker restart/reload required after first deployment.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# != 2 ]]; then echo 'Usage: monitoring-target.sh enable|disable TARGET' >&2; exit 2; fi
case "$2" in media-core|lossless-core|egress-gateway|cadvisor|node|postgres|valkey|alertmanager) ;; *) echo 'Unknown target' >&2; exit 2;; esac
out="prometheus/targets/$2.local.json"
case "$1" in
  enable)
    tmp=$(mktemp "prometheus/targets/.target.XXXXXX")
    trap 'rm -f "$tmp"' EXIT
    cp "prometheus/target-examples/$2.json" "$tmp"
    chmod 644 "$tmp"
    mv "$tmp" "$out"
    ;;
  disable) rm -f "$out" ;;
  *) echo 'Expected enable or disable' >&2; exit 2;;
esac
