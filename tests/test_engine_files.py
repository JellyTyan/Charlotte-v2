"""Acknowledgement of engine results and the rule against shared caching."""
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch

import httpx

from utils import engine_files


class EngineFilesTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        engine_files._by_path.clear()
        self.calls = []
        client = httpx.AsyncClient
        def respond(request):
            self.calls.append(request.url.path)
            return httpx.Response(200)
        patcher = patch.object(engine_files.httpx, 'AsyncClient',
                               lambda **_: client(transport=httpx.MockTransport(respond)))
        patcher.start()
        self.addCleanup(patcher.stop)

    async def test_ack_only_after_the_last_file(self):
        engine_files.register({'items': [{'path': '/t/a'}], 'audio': {'path': '/t/c'},
                               'children': [{'items': [{'path': '/t/b'}]}]}, 'http://e/media/tasks/1/ack')
        await engine_files.release(['/t/a', '/t/cover'])
        await engine_files.release(['/t/b'])
        self.assertEqual(self.calls, [])
        await engine_files.release(['/t/c'])
        await engine_files.release(['/t/c'])
        self.assertEqual(self.calls, ['/media/tasks/1/ack'])
        self.assertFalse(engine_files._by_path)

    def test_account_results_are_private(self):
        engine_files.register({'items': [{'path': '/t/a'}], 'extra': {'cache_scope': 'no_shared_cache'}}, 'u')
        engine_files.register({'audio_path': '/t/b', 'cache_scope': 'no_shared_cache'}, 'u')
        engine_files.register({'items': [{'path': '/t/c'}], 'extra': {'cache_scope': 'sponsors'}}, 'u')
        for path, private in (('/t/a', True), ('/t/b', True), ('/t/c', False), ('/t/unknown', False), (None, False)):
            with self.subTest(path=path):
                self.assertEqual(engine_files.is_private([NS(path=path)]), private)

    def test_forgotten_results_are_bounded(self):
        with patch.object(engine_files, 'MAX_RESULTS', 2):
            for n in range(5):
                engine_files.register({'audio_path': f'/t/{n}'}, 'u')
        self.assertEqual(list(engine_files._by_path), ['/t/3', '/t/4'])


if __name__ == '__main__':
    unittest.main()
