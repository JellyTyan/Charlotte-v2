import asyncio
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from models.errors import BotError, ErrorCode
from test_stage1 import manager_module

ROOT = Path(__file__).resolve().parents[1]


def load_pin_script():
    spec = importlib.util.spec_from_file_location('pin_running_images', ROOT / 'scripts/pin-running-images.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ImagePinTests(unittest.TestCase):
    def test_selects_digest_matching_configured_repository(self):
        mod = load_pin_script()
        good = 'postgres@sha256:' + 'a' * 64
        wrong = 'example/other@sha256:' + 'b' * 64
        self.assertEqual(mod.choose_digest('docker.io/library/postgres:18.7-alpine', [wrong, good]), good)
        self.assertEqual(mod.repo_name('ghcr.io/jellytyan/media-core:latest'), 'ghcr.io/jellytyan/media-core')
        self.assertEqual(mod.repo_name('oliver006/redis_exporter:v1.99.0'), 'docker.io/oliver006/redis_exporter')

    def test_missing_and_ambiguous_digest_are_errors(self):
        mod = load_pin_script()
        with self.assertRaises(ValueError):
            mod.choose_digest('postgres:18.7-alpine', [])
        with self.assertRaises(ValueError):
            mod.choose_digest('postgres:18.7-alpine', ['postgres@sha256:' + 'a' * 64, 'postgres@sha256:' + 'b' * 64])


class DiscoveryTests(unittest.TestCase):
    def test_default_targets_empty_and_examples_valid(self):
        targets = ROOT / 'prometheus/targets'
        examples = ROOT / 'prometheus/target-examples'
        for path in examples.glob('*.json'):
            self.assertEqual(json.loads((targets / path.name).read_text()), [])
            example = json.loads(path.read_text())
            self.assertEqual(len(example), 1)
            self.assertRegex(example[0]['targets'][0], r'^[a-z0-9-]+:\d+$')

    def test_activation_and_deactivation_without_mutating_repository(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / 'scripts').mkdir()
            script = root / 'scripts/monitoring-target.sh'
            shutil.copy(ROOT / 'scripts/monitoring-target.sh', script)
            shutil.copytree(ROOT / 'prometheus/targets', root / 'prometheus/targets', ignore=shutil.ignore_patterns('*.local.json'))
            shutil.copytree(ROOT / 'prometheus/target-examples', root / 'prometheus/target-examples')
            subprocess.run(['bash', str(script), 'enable', 'media-core'], check=True)
            path = root / 'prometheus/targets/media-core.local.json'
            self.assertEqual(json.loads(path.read_text()), [{'targets': ['media-core:9108']}])
            subprocess.run(['bash', str(script), 'enable', 'media-core'], check=True)
            subprocess.run(['bash', str(script), 'disable', 'media-core'], check=True)
            self.assertFalse(path.exists())
            self.assertNotEqual(subprocess.run(['bash', str(script), 'enable', '../x'], capture_output=True).returncode, 0)


class BurstAdmissionTest(unittest.IsolatedAsyncioTestCase):
    async def test_thousand_requests_bounded_cancel_and_drain(self):
        manager = manager_module.TaskManager(max_active=10, max_pending=50, max_per_user=3)
        gate = asyncio.Event()
        ready = asyncio.Event()
        running = peak = 0

        async def hold():
            nonlocal running, peak
            running += 1
            peak = max(peak, running)
            if running == 10:
                ready.set()
            try:
                await gate.wait()
                return 'done'
            finally:
                running -= 1

        tasks = [asyncio.create_task(manager.run_download(i, 'fixture', hold())) for i in range(1000)]
        try:
            await asyncio.wait_for(ready.wait(), 10)
            self.assertEqual(manager.metrics_snapshot(), {'admitted': 60, 'active': 10, 'waiting': 50, 'capacity': 60, 'active_limit': 10})
            for i in range(30):
                self.assertTrue(await manager.cancel_user(i))
            await asyncio.wait_for(asyncio.gather(*tasks[:30], return_exceptions=True), 10)
            gate.set()
            results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), 15)
            self.assertEqual(sum(isinstance(x, manager_module.DownloadQueueFull) for x in results), 940)
            self.assertEqual(sum(isinstance(x, BotError) and x.code == ErrorCode.DOWNLOAD_CANCELLED for x in results), 30)
            self.assertEqual(results.count('done'), 30)
            self.assertLessEqual(peak, 10)
            self.assertEqual(running, 0)
            self.assertEqual(manager.metrics_snapshot()['admitted'], 0)
            self.assertEqual(manager.metrics_snapshot()['waiting'], 0)
            self.assertEqual(manager.metrics_snapshot()['active'], 0)
            self.assertFalse(manager._scheduler._user_locks)
            self.assertFalse(manager._scheduler.scopes._scopes)
        finally:
            gate.set()
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
