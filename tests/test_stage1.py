"""Regression tests for stage 1, using isolated core/DB boundaries.

Run: python -m unittest discover -s tests -v
No Telegram token, Redis or PostgreSQL server is required.
"""
import asyncio
from contextlib import contextmanager
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import httpx
from sqlalchemy.dialects import postgresql

from models.errors import BotError, ErrorCode
from models.service_list import Services

ROOT = Path(__file__).resolve().parents[1]


def module(name, **attrs):
    mod = types.ModuleType(name)
    mod.__dict__.update(attrs)
    return mod


@contextmanager
def patched_modules(replacements):
    missing = object()
    previous = {name: sys.modules.get(name, missing) for name in replacements}
    sys.modules.update(replacements)
    try:
        yield
    finally:
        for name, old in previous.items():
            if old is missing:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old


def load(name, path, dependencies):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    with patched_modules({**dependencies, name: mod}):
        spec.loader.exec_module(mod)
    return mod


# Load the real task package under a private namespace; its extracted modules
# must not retain mocked settings in the production tasks namespace.
with patched_modules({
    "stage1_tasks": module("stage1_tasks", __path__=[str(ROOT / "tasks")]),
    "core.config": module("core.config", settings=types.SimpleNamespace(
        MEDIA_CORE_URL="http://core", LOSSLESS_CORE_URL="http://lossless",
        DOWNLOAD_MAX_ACTIVE=10, DOWNLOAD_MAX_PENDING=50, DOWNLOAD_MAX_PER_USER=3)),
    "utils.progress": module("utils.progress", StatusMessage=Mock(from_context=Mock(return_value=None))),
}):
    try:
        manager_module = importlib.import_module("stage1_tasks.task_manager")
        task_modules = {
            name.rsplit(".", 1)[-1]: mod
            for name, mod in sys.modules.items() if name.startswith("stage1_tasks.")
        }
    finally:
        for name in tuple(sys.modules):
            if name.startswith("stage1_tasks."):
                del sys.modules[name]



def redis_modules(result=None):
    cache = module("storage.cache.redis_client", redis_client=None,
                   media_redis_client=types.SimpleNamespace(get=AsyncMock(return_value=result)))
    return {"storage.cache.redis_client": cache}


class TaskTests(unittest.IsolatedAsyncioTestCase):
    async def test_redis_terminal_errors_do_not_fall_back_to_http(self):
        for data, code in [(b'{"status":"failed","error":"not_found"}', ErrorCode.NOT_FOUND),
                           ('{"status":"cancelled","items":[]}', ErrorCode.DOWNLOAD_CANCELLED)]:
            with self.subTest(code=code), patched_modules(redis_modules(data)):
                client = AsyncMock()
                with self.assertRaises(BotError) as ctx:
                    await manager_module.wait_for_media_task("id", "url", Services.YOUTUBE, 1, client)
                self.assertEqual(ctx.exception.code, code)
                client.get.assert_not_awaited()

    async def test_timeout_sends_remote_cancel(self):
        client = AsyncMock()
        client.post.return_value = Mock(raise_for_status=Mock())
        with patched_modules(redis_modules()):
            with self.assertRaises(BotError):
                await manager_module.wait_for_media_task("id", "url", Services.YOUTUBE, 1, client, max_wait=-1)
        client.post.assert_awaited_once_with("http://core/cancel/id", timeout=5.0)

    async def test_cancel_active_and_queued_then_allow_new_download(self):
        tm = manager_module.TaskManager()
        entered = asyncio.Event()

        async def active():
            entered.set()
            await asyncio.Event().wait()

        async def fresh():
            return 42

        first = asyncio.create_task(tm.run_download(1, "url", active()))
        await asyncio.wait_for(entered.wait(), 1)
        second = asyncio.create_task(tm.run_download(1, "url", fresh()))
        await asyncio.sleep(0)
        self.assertTrue(await tm.cancel_user(1))
        results = await asyncio.wait_for(asyncio.gather(first, second, return_exceptions=True), 1)
        for exc in results:
            self.assertIsInstance(exc, BotError)
            self.assertEqual(exc.code, ErrorCode.DOWNLOAD_CANCELLED)
        self.assertFalse(tm._scheduler._user_locks)
        self.assertFalse(tm._scheduler.scopes._scopes)
        self.assertFalse(await tm.cancel_user(1))
        self.assertEqual(await tm.run_download(1, "url", fresh()), 42)

    async def test_external_cancellation_releases_waiting_user_lock(self):
        tm = manager_module.TaskManager()
        async def waiter():
            async with tm._scheduler._user_lock(1):
                self.fail("cancelled waiter acquired lock")
        async with tm._scheduler._user_lock(1):
            task = asyncio.create_task(waiter())
            await asyncio.sleep(0)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        self.assertFalse(tm._scheduler._user_locks)

    async def test_playlist_scope_remembers_cancel_between_tracks(self):
        tm = manager_module.TaskManager()
        async with tm.download_scope(1):
            self.assertTrue(await tm.cancel_user(1))
            self.assertTrue(tm.is_cancelled(1))
            async with tm.download_scope(1):
                self.assertTrue(tm.is_cancelled(1))
        self.assertFalse(tm.is_cancelled(1))
        self.assertFalse(tm._scheduler.scopes._scopes)

    async def test_cancel_during_enqueue_uses_returned_task_id(self):
        tm = manager_module.TaskManager()
        started, release = asyncio.Event(), asyncio.Event()
        paths = []
        async def respond(request):
            paths.append(request.url.path)
            if request.url.path == "/enqueue":
                started.set()
                await release.wait()
                return httpx.Response(202, json={"task_id": "actual-id"})
            return httpx.Response(200)
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            with patched_modules(redis_modules()):
                task = asyncio.create_task(tm.run_media_download(1, "url", Services.YOUTUBE, {}, client))
                await asyncio.wait_for(started.wait(), 1)
                self.assertTrue(await tm.cancel_user(1))
                release.set()
                with self.assertRaises(BotError) as ctx:
                    await asyncio.wait_for(task, 1)
                self.assertEqual(ctx.exception.code, ErrorCode.DOWNLOAD_CANCELLED)
        self.assertEqual(paths, ["/enqueue", "/cancel/actual-id"])
        self.assertFalse(tm._scheduler.scopes._scopes)


# Load the real SQLAlchemy models and CRUD without initializing the production DB/Redis clients.
db_models = load("stage1_db.models", "storage/db/models.py", {})
cache = module("storage.cache.redis_client", cache_get=AsyncMock(), cache_set=AsyncMock(),
               cache_delete=AsyncMock(), orm_to_dict=Mock(), dict_to_orm=Mock())
search_utils = load("stage1_search_utils", "utils/search_utils.py", {})
# Import the repository package under an isolated name, without executing
# storage.db.__init__ (which would construct the production database engine).
db_package = module("stage1_db", __path__=[str(ROOT / "storage/db")])
with patched_modules({
    "stage1_db": db_package,
    "stage1_db.models": db_models,
    "storage.cache.redis_client": cache,
    "utils.search_utils": search_utils,
}):
    try:
        crud = importlib.import_module("stage1_db.crud")
        repository_modules = {
            name.rsplit(".", 1)[-1]: mod
            for name, mod in sys.modules.items()
            if name.startswith("stage1_db.repositories.")
        }
        crud_statistics = importlib.import_module("stage1_db.crud_statistics")
    finally:
        for name in tuple(sys.modules):
            if name.startswith("stage1_db.") and name != "stage1_db.models":
                del sys.modules[name]
refunds = load("stage1_refunds", "modules/payment/refunds.py", {
    "storage.db": module("storage.db", database_manager=Mock()),
    "storage.db.models": db_models,
})


class PaymentTests(unittest.IsolatedAsyncioTestCase):
    async def test_payment_insert_uses_conflict_guard_and_returning(self):
        session = AsyncMock()
        result = Mock()
        result.scalar_one_or_none.side_effect = [1, None]
        session.execute.return_value = result
        with patched_modules({"stage1_db.models": db_models}):
            args = (session, 1, 5, "XTR", "yt_hash_720_0", "charge-id")
            self.assertTrue(await crud.create_payment_log(*args, status="pending"))
            self.assertFalse(await crud.create_payment_log(*args, status="pending"))
        sql = str(session.execute.await_args.args[0].compile(dialect=postgresql.dialect()))
        self.assertIn("ON CONFLICT (telegram_payment_charge_id) DO NOTHING", sql)
        self.assertIn("RETURNING payments.id", sql)

    async def test_refund_api_failure_persists_intent(self):
        first, second = AsyncMock(), AsyncMock()
        first.__aenter__.return_value = first
        second.__aenter__.return_value = second
        payment = types.SimpleNamespace(status="refund_pending", user_id=1)
        second.execute.return_value = Mock(scalar_one_or_none=Mock(return_value=payment))
        factory = Mock(side_effect=[first, second])
        bot = AsyncMock()
        bot.refund_star_payment.side_effect = RuntimeError("Telegram unavailable")
        with self.assertLogs("stage1_refunds", level="ERROR"):
            self.assertFalse(await refunds.refund_video_payment(bot, "charge", factory))
        first.commit.assert_awaited_once()
        self.assertEqual(payment.status, "refund_pending")
        second.commit.assert_not_awaited()

    async def test_already_refunded_api_response_is_recoverable(self):
        first, second = AsyncMock(), AsyncMock()
        first.__aenter__.return_value = first
        second.__aenter__.return_value = second
        payment = types.SimpleNamespace(status="refund_pending", user_id=1)
        second.execute.return_value = Mock(scalar_one_or_none=Mock(return_value=payment))
        bot = AsyncMock()
        bot.refund_star_payment.side_effect = RuntimeError("CHARGE_ALREADY_REFUNDED")
        self.assertTrue(await refunds.refund_video_payment(bot, "charge", Mock(side_effect=[first, second])))
        self.assertEqual(payment.status, "refunded")
        second.commit.assert_awaited_once()

    async def test_completed_payment_not_refunded(self):
        first, second = AsyncMock(), AsyncMock()
        first.__aenter__.return_value = first
        second.__aenter__.return_value = second
        payment = types.SimpleNamespace(status="completed", user_id=1)
        second.execute.return_value = Mock(scalar_one_or_none=Mock(return_value=payment))
        bot = AsyncMock()
        self.assertFalse(await refunds.refund_video_payment(bot, "charge", Mock(side_effect=[first, second])))
        bot.refund_star_payment.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
