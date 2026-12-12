#!/usr/bin/env python3
"""Read immutable digests of running Compose containers; print env assignments, never pull/restart."""
import argparse
import json
import re
import subprocess
import sys

SERVICES = {
    'media-core': 'MEDIA_CORE_IMAGE', 'lossless-core': 'LOSSLESS_CORE_IMAGE',
    'telegram-bot-api': 'TELEGRAM_BOT_API_IMAGE', 'bgutil': 'BGUTIL_IMAGE',
    'redis': 'VALKEY_IMAGE', 'postgres': 'POSTGRES_IMAGE',
    'pg_backup': 'POSTGRES_BACKUP_IMAGE', 'loki': 'LOKI_IMAGE',
    'grafana': 'GRAFANA_IMAGE', 'alloy': 'ALLOY_IMAGE', 'prometheus': 'PROMETHEUS_IMAGE',
    'cadvisor': 'CADVISOR_IMAGE', 'node-exporter': 'NODE_EXPORTER_IMAGE',
    'postgres-exporter': 'POSTGRES_EXPORTER_IMAGE', 'redis-exporter': 'REDIS_EXPORTER_IMAGE',
    'alertmanager': 'ALERTMANAGER_IMAGE',
}
REQUIRED = {'media-core', 'lossless-core', 'bgutil', 'redis', 'postgres', 'pg_backup', 'loki', 'grafana', 'alloy', 'prometheus'}


def repo_name(ref):
    repo = ref.split('@', 1)[0]
    if ':' in repo.rsplit('/', 1)[-1]:
        repo = repo.rsplit(':', 1)[0]
    first = repo.split('/', 1)[0]
    if '/' not in repo:
        return 'docker.io/library/' + repo
    if '.' not in first and ':' not in first and first != 'localhost':
        return 'docker.io/' + repo
    if first in ('docker.io', 'index.docker.io', 'registry-1.docker.io'):
        path = repo.split('/', 1)[1]
        return 'docker.io/' + (path if '/' in path else 'library/' + path)
    return repo


def choose_digest(configured, digests):
    matches = sorted({d for d in digests if re.fullmatch(r'[^\s@]+@sha256:[0-9a-f]{64}', d)
                      and repo_name(d) == repo_name(configured)})
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one matching repository digest for {configured!r}; found {len(matches)}')
    return matches[0]


def docker(*args):
    return subprocess.check_output(['docker', *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, help='Existing production Compose project name')
    parser.add_argument('--compose-file', default='docker-compose.yml')
    args = parser.parse_args()
    if args.project == 'charlotte-dev':
        parser.error('Refusing to lock dev images as production')
    compose = ('compose', '-p', args.project, '-f', args.compose_file, '--profile', '*')
    # Accumulate before printing, so any error leaves stdout empty.
    lines = ['# Running production images; review before adding to .env']
    for service, key in SERVICES.items():
        ids = docker(*compose, 'ps', '-q', service).splitlines()
        if not ids:
            if service in REQUIRED:
                raise RuntimeError(f'Required service {service} is not running')
            print(f'Skipping inactive optional service {service}', file=sys.stderr)
            continue
        values = set()
        for cid in ids:
            image_id, configured = docker('inspect', '--format', '{{.Image}} {{.Config.Image}}', cid).split(' ', 1)
            digests = json.loads(docker('image', 'inspect', '--format', '{{json .RepoDigests}}', image_id)) or []
            values.add(choose_digest(configured, digests))
        if len(values) != 1:
            raise RuntimeError(f'{service} replicas use different images')
        lines.append(f'{key}={values.pop()}')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
