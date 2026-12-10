import ast
import asyncio
import logging
import unittest
from pathlib import Path


class ShutdownTests(unittest.IsolatedAsyncioTestCase):
    async def test_cancel_and_join_scheduled_tasks(self):
        source = Path(__file__).resolve().parents[1] / "tasks/scheduled.py"
        tree = ast.parse(source.read_text())
        fn = next(node for node in tree.body if isinstance(node, ast.AsyncFunctionDef)
                  and node.name == "stop_scheduled_tasks")
        namespace = {"asyncio": asyncio, "logger": logging.getLogger(__name__)}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), "exec"), namespace)
        ready = asyncio.Event()
        cleaned = asyncio.Event()

        async def worker():
            try:
                ready.set()
                await asyncio.Event().wait()
            finally:
                cleaned.set()

        task = asyncio.create_task(worker())
        await ready.wait()
        await namespace["stop_scheduled_tasks"]([task])
        self.assertTrue(task.cancelled())
        self.assertTrue(cleaned.is_set())
