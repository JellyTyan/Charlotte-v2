"""Admin regression tests using real handler code and isolated Telegram/DB boundaries."""
import asyncio
import ast
import time
import unittest
from types import SimpleNamespace as NS
from html import escape
from unittest.mock import AsyncMock, Mock, patch

from test_stage1 import ROOT, load, module


class Message:
    def __init__(self, uid=42, chat_type="private", chat_id=None, text="test"):
        self.from_user = NS(id=uid)
        self.chat = NS(type=chat_type, id=uid if chat_id is None else chat_id)
        self.text = text
        self.answer = AsyncMock()


class CallbackQuery:
    def __init__(self, data, message=None, uid=42):
        self.data = data
        self.message = message
        self.from_user = NS(id=uid)
        self.answer = AsyncMock()
        self.bot = NS(send_message=AsyncMock())


class RetryAfter(Exception):
    retry_after = 0


class Forbidden(Exception):
    message = "forbidden"


class BadRequest(Exception):
    pass


class Observer:
    def __init__(self):
        self.handlers = []

    def __call__(self, *filters):
        def register(fn):
            self.handlers.append((fn, filters))
            return fn
        return register

    def middleware(self, _middleware):
        pass


class Router:
    def __init__(self, **kwargs):
        self.message = Observer()
        self.callback_query = Observer()


class FSM:
    def __init__(self):
        self.data = {}
        self.current = None

    async def get_data(self):
        return dict(self.data)

    async def update_data(self, **kwargs):
        self.data.update(kwargs)

    async def clear(self):
        self.data.clear()
        self.current = None

    async def set_state(self, state):
        self.current = getattr(state, "state", state)

    async def get_state(self):
        return self.current


# Isolated imports avoid requiring a Telegram token or installing aiogram.
router = Router()
news = NS(news_spam=NS(state="NewsSpamGroup:news_spam"), accept_news_spam=NS(state="NewsSpamGroup:accept_news_spam"))
base = {
    "aiogram": module("aiogram", types=NS(Message=Message), Bot=object, BaseMiddleware=object, Router=Router),
    "aiogram.types": module("aiogram.types", TelegramObject=object, Message=Message, CallbackQuery=CallbackQuery,
                           InlineKeyboardMarkup=NS, InlineKeyboardButton=NS, InaccessibleMessage=type("Inaccessible", (), {}), FSInputFile=NS),
    "aiogram.enums": module("aiogram.enums", ParseMode=NS(HTML="HTML", MARKDOWN="Markdown")),
    "aiogram.filters": module("aiogram.filters", Command=lambda name: name),
    "utils": module("utils", escape_html=escape),
    "aiogram.fsm.context": module("aiogram.fsm.context", FSMContext=FSM),
    "aiogram.exceptions": module("aiogram.exceptions", TelegramRetryAfter=RetryAfter, TelegramForbiddenError=Forbidden, TelegramBadRequest=BadRequest),
    "core.config": module("core.config", settings=NS(ADMIN_ID=42)),
    "fluentogram": module("fluentogram", TranslatorRunner=object, TranslatorHub=object),
    "states": module("states", NewsSpamGroup=news),
}
confirmation = load("admin_test_confirmation", "handlers/admin_panel/confirmation.py", {})
background = load("admin_test_background", "handlers/admin_panel/background.py", {})
middleware = load("admin_test_middleware", "middlewares/admin_check.py", base)
package = "admin_test_package"
show = AsyncMock()
notify = AsyncMock()
shared = module(package + ".shared", admin_router=router, show=show, panel_kb=NS(), statistic_kb=NS(),
                AdminStates=NS(waiting_for_user_id_info=object(), waiting_for_user_id_saves_ban=object(), waiting_for_user_id_saves_unban=object()), notify_premium_granted=notify)
deps = {**base, package: module(package, __path__=[], background=background),
        package + ".background": background, package + ".confirmation": confirmation, package + ".shared": shared,
        "middlewares.service_block": module("middlewares.service_block", SERVICE_PATTERNS={})}


def load_handler(name):
    path = f"handlers/admin_panel/{name}.py"
    # Mock only repository boundaries declared by the real module.
    for node in ast.parse((ROOT / path).read_text()).body:
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("storage.db.repositories."):
            mod = deps.setdefault(node.module, module(node.module))
            for alias in node.names:
                if not hasattr(mod, alias.name):
                    setattr(mod, alias.name, AsyncMock())
    return load(package + "." + name, path, deps)


broadcast = load_handler("broadcast")
maintenance = load_handler("maintenance")
users = load_handler("users")
moderation = load_handler("moderation")
payment = load("admin_test_payment", "modules/payment/admin.py", {**base,
    "middlewares.admin_check": middleware,
    "storage.db.crud": module("storage.db.crud", **{name: AsyncMock() for name in (
        "get_global_settings", "update_global_settings", "get_payment_by_charge_id",
        "update_payment_status", "refund_donation_stars", "sync_historical_donations")}),
})


class AdminAccessTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Production has one event loop; unittest uses one loop per test.
        middleware._admin_lock = asyncio.Lock()
        self.middleware = middleware.AdminMiddleware()
        self.handler = AsyncMock(return_value="handled")
        self.db = AsyncMock()

    async def test_only_configured_admin_private_chat(self):
        for event in (Message(43), Message(42, "group", -100), CallbackQuery("x", None),
                      CallbackQuery("x", Message(42, "group", -100)), CallbackQuery("x", Message(42), uid=43)):
            await self.middleware(self.handler, event, {"db_session": self.db})
        self.handler.assert_not_awaited()
        self.db.commit.assert_not_awaited()
        self.assertEqual(await self.middleware(self.handler, Message(), {"db_session": self.db}), "handled")
        self.db.commit.assert_awaited_once()

    async def test_missing_admin_fails_closed(self):
        await self.middleware(self.handler, Message(), {"config": NS(ADMIN_ID=None)})
        self.handler.assert_not_awaited()

    async def test_stale_fsm_message_is_not_executed(self):
        await self.middleware(self.handler, Message(), {"state": FSM(), "raw_state": "old"})
        self.handler.assert_not_awaited()

    async def test_serializes_updates_and_commits(self):
        entered, release = asyncio.Event(), asyncio.Event()
        async def handler(event, data):
            if event.text == "first":
                entered.set()
                await release.wait()
        first = asyncio.create_task(self.middleware(handler, Message(text="first"), {"db_session": self.db}))
        await entered.wait()
        second = asyncio.create_task(self.middleware(self.handler, Message(), {"db_session": self.db}))
        await asyncio.sleep(0)
        self.handler.assert_not_awaited()
        release.set()
        await asyncio.gather(first, second)
        self.assertEqual(self.db.commit.await_count, 2)

    async def test_rollback_on_failure(self):
        self.handler.side_effect = ValueError("failure")
        with self.assertRaises(ValueError):
            await self.middleware(self.handler, Message(), {"db_session": self.db})
        self.db.rollback.assert_awaited_once()


class AdminConfirmationTests(unittest.IsolatedAsyncioTestCase):
    async def test_positive_id_and_action_validation(self):
        for raw in ("", "0", "-1", "²", "１２", "9" * 10000, str(2**63)):
            self.assertIsNone(confirmation.parse_positive_id(raw))
        self.assertEqual(confirmation.parse_positive_id(str(2**63 - 1)), 2**63 - 1)
        self.assertIsNone(confirmation.parse_action("admin_save:typo:7", "admin_save", {"approve"}))
        self.assertIsNone(confirmation.parse_action("admin_save:approve:7:8", "admin_save", {"approve"}))

    async def test_one_use_bound_to_action_and_state(self):
        state = FSM()
        token = await confirmation.create_confirmation(state, "cache")
        self.assertFalse(await confirmation.consume_confirmation(state, "other", token))
        self.assertFalse(await confirmation.consume_confirmation(state, "cache", "wrong"))
        self.assertTrue(await confirmation.consume_confirmation(state, "cache", token))
        self.assertFalse(await confirmation.consume_confirmation(state, "cache", token))
        token = await confirmation.create_confirmation(state, "cache")
        await state.set_state("new input")
        self.assertFalse(await confirmation.consume_confirmation(state, "cache", token))

    async def test_expired_and_replaced_confirmation(self):
        state = FSM()
        old = await confirmation.create_confirmation(state, "cache")
        new = await confirmation.create_confirmation(state, "cache")
        self.assertFalse(await confirmation.consume_confirmation(state, "cache", old))
        state.data["admin_confirmation"]["expires"] = time.time() - 1
        self.assertFalse(await confirmation.consume_confirmation(state, "cache", new))

    async def test_full_cache_delete_requires_confirmation(self):
        state, db = FSM(), AsyncMock()
        maintenance.clear_all_media_cache.reset_mock(return_value=True)
        maintenance.clear_all_media_cache.return_value = 7
        await maintenance.admin_panel_clear_db_cache_handler(CallbackQuery("admin_panel_clear_db_cache"), state, db)
        maintenance.clear_all_media_cache.assert_not_awaited()
        token = state.data["admin_confirmation"]["token"]
        cb = CallbackQuery(f"admin_cache_confirm:{token}")
        await maintenance.confirm_clear_db_cache(cb, state, db)
        await maintenance.confirm_clear_db_cache(cb, state, db)
        maintenance.clear_all_media_cache.assert_awaited_once_with(db)

    async def test_grant_requires_confirmation_and_is_not_replayed(self):
        state, db = FSM(), AsyncMock()
        users.get_user.return_value = NS()
        users.grant_sponsorship.reset_mock()
        with patch.object(users, "render_user_card", AsyncMock(return_value=("card", NS()))):
            await users.user_card_action(CallbackQuery("admin_user:grant30:9"), state, db, None)
            users.grant_sponsorship.assert_not_awaited()
            token = state.data["admin_confirmation"]["token"]
            cb = CallbackQuery(f"au:grant30:9:{token}")
            await users.confirm_user_action(cb, state, db, None)
            await users.confirm_user_action(cb, state, db, None)
        users.grant_sponsorship.assert_awaited_once_with(session=db, user_id=9, days=30)

    async def test_self_ban_refused(self):
        state, db = FSM(), AsyncMock()
        users.ban_user.reset_mock()
        await users.user_card_action(CallbackQuery("admin_user:ban:42"), state, db, None)
        users.ban_user.assert_not_awaited()
        self.assertFalse(state.data)


class BroadcastTests(unittest.IsolatedAsyncioTestCase):
    async def asyncTearDown(self):
        await background.stop()

    async def test_preview_rejects_nontext_and_preserves_literal_text(self):
        state = FSM()
        msg = Message(text=None)
        await broadcast.proccess_spam_news(msg, state)
        self.assertFalse(state.data)
        msg = Message(text="<b>literal</b> \\ * _")
        await broadcast.proccess_spam_news(msg, state)
        self.assertEqual(state.data["message_text"], msg.text)
        self.assertIsNone(msg.answer.await_args.kwargs["parse_mode"])

    async def test_old_buttons_and_wrong_token_cannot_send(self):
        state, db = FSM(), AsyncMock()
        await broadcast.proccess_spam_news(Message(text="new draft"), state)
        for data in ("news_spam_force_all", "news_send:all:old", "news_send:unknown:old"):
            await broadcast.process_spam_news_to_chats(CallbackQuery(data), state, db)
        self.assertFalse(background.is_running("broadcast"))
        self.assertEqual(state.data["message_text"], "new draft")

    async def test_broadcast_deduplicates_and_consumes_draft(self):
        state, db = FSM(), AsyncMock()
        await broadcast.proccess_spam_news(Message(text="news"), state)
        token = state.data["news_token"]
        broadcast.get_list_user_ids.return_value = [42, 7, 7]
        broadcast.get_all_chat_ids.return_value = [-100, -100]
        started = asyncio.Event()
        async def worker(*args):
            started.set()
            await asyncio.Event().wait()
        with patch.object(broadcast, "_run_broadcast", AsyncMock(side_effect=worker)) as run:
            cb = CallbackQuery(f"news_send:all:{token}")
            await broadcast.process_spam_news_to_chats(cb, state, db)
            await started.wait()
            await broadcast.process_spam_news_to_chats(cb, state, db)
            run.assert_awaited_once_with(cb.bot, 42, [7, -100], "news")
            self.assertFalse(state.data)
            self.assertTrue(background.is_running("broadcast"))

    async def test_empty_subscribers_keeps_preview_and_allows_cancel(self):
        state, db = FSM(), AsyncMock()
        await broadcast.proccess_spam_news(Message(text="news"), state)
        original = dict(state.data)
        token = original["news_token"]
        # The administrator is not an eligible recipient, even if subscribed.
        with patch.object(broadcast, "get_news_subscribers_ids", AsyncMock(return_value=[42, 42])), \
                patch.object(broadcast, "_run_broadcast", AsyncMock()) as run:
            cb = CallbackQuery(f"news_send:sub:{token}")
            await broadcast.process_spam_news_to_chats(cb, state, db)
            self.assertEqual(state.data, original)
            self.assertEqual(await state.get_state(), news.accept_news_spam.state)
            self.assertIn("No eligible subscribers", cb.answer.await_args.args[0])
            run.assert_not_awaited()
            self.assertFalse(background.is_running("broadcast"))
        with patch.object(broadcast, "show", AsyncMock()) as render:
            cancel = CallbackQuery(f"news_cancel:{token}")
            await broadcast.decline_spam_news(cancel, state)
            self.assertFalse(state.data)
            self.assertIsNone(await state.get_state())
            self.assertEqual(render.await_args.args[1], "Broadcast cancelled.")

    async def test_empty_subscribers_allows_explicit_all_send(self):
        state, db = FSM(), AsyncMock()
        await broadcast.proccess_spam_news(Message(text="news"), state)
        token = state.data["news_token"]
        with patch.object(broadcast, "get_news_subscribers_ids", AsyncMock(return_value=[])), \
                patch.object(broadcast, "get_list_user_ids", AsyncMock(return_value=[7])), \
                patch.object(broadcast, "get_all_chat_ids", AsyncMock(return_value=[])), \
                patch.object(broadcast, "_run_broadcast", AsyncMock()) as run:
            await broadcast.process_spam_news_to_chats(CallbackQuery(f"news_send:sub:{token}"), state, db)
            run.assert_not_called()
            cb = CallbackQuery(f"news_send:all:{token}")
            await broadcast.process_spam_news_to_chats(cb, state, db)
            await asyncio.sleep(0)
            run.assert_awaited_once_with(cb.bot, 42, [7], "news")
            self.assertFalse(state.data)

    async def test_expired_preview_cannot_send_but_can_cancel(self):
        state, db = FSM(), AsyncMock()
        await broadcast.proccess_spam_news(Message(text="expired"), state)
        token = state.data["news_token"]
        state.data["news_expires"] = time.time() - 1
        with patch.object(broadcast, "get_news_subscribers_ids", AsyncMock()) as recipients, \
                patch.object(broadcast, "show", AsyncMock()) as render:
            await broadcast.process_spam_news_to_chats(CallbackQuery(f"news_send:sub:{token}"), state, db)
            recipients.assert_not_awaited()
            await broadcast.decline_spam_news(CallbackQuery(f"news_cancel:{token}"), state)
            self.assertFalse(state.data)
            self.assertIsNone(await state.get_state())
            self.assertEqual(render.await_args.args[1], "Broadcast cancelled.")

    async def test_old_cancel_closes_preview_without_clearing_new_draft(self):
        state = FSM()
        await broadcast.proccess_spam_news(Message(text="old"), state)
        old_token = state.data["news_token"]
        await broadcast.proccess_spam_news(Message(text="new"), state)
        original = dict(state.data)
        with patch.object(broadcast, "show", AsyncMock()) as render:
            for data in (f"news_cancel:{old_token}", "news_spam_decline"):
                cb = CallbackQuery(data)
                await broadcast.decline_spam_news(cb, state)
                self.assertEqual(state.data, original)
                self.assertEqual(await state.get_state(), news.accept_news_spam.state)
                render.assert_awaited_with(cb, "Broadcast preview closed.")

    async def test_consumed_preview_can_close_without_stopping_broadcast(self):
        state = FSM()
        started = asyncio.Event()
        async def worker():
            started.set()
            await asyncio.Event().wait()
        self.assertTrue(background.start("broadcast", worker))
        await started.wait()
        with patch.object(broadcast, "show", AsyncMock()) as render:
            cb = CallbackQuery("news_cancel:consumed")
            await broadcast.decline_spam_news(cb, state)
            render.assert_awaited_once_with(cb, "Broadcast preview closed.")
            self.assertTrue(background.is_running("broadcast"))

    async def test_retry_bounded_and_plain_text(self):
        bot = NS(send_message=AsyncMock(side_effect=RetryAfter()))
        self.assertFalse(await broadcast.send_message_safe(bot, 7, "<literal>"))
        self.assertEqual(bot.send_message.await_count, broadcast.MAX_RETRIES + 1)
        self.assertIsNone(bot.send_message.await_args.kwargs["parse_mode"])

    async def test_background_shutdown_and_duplicate_prevention(self):
        ready, cleaned = asyncio.Event(), asyncio.Event()
        async def work():
            try:
                ready.set()
                await asyncio.Event().wait()
            finally:
                cleaned.set()
        self.assertTrue(background.start("test", work))
        self.assertFalse(background.start("test", work))
        await ready.wait()
        await background.stop()
        self.assertTrue(cleaned.is_set())
        self.assertFalse(background.is_running("test"))


class ModerationTests(unittest.IsolatedAsyncioTestCase):
    async def test_unknown_action_does_not_reject_submission(self):
        moderation.get_save_by_id.reset_mock()
        await moderation.moderate_save_callback(CallbackQuery("admin_save:typo:7"), AsyncMock(), None)
        moderation.get_save_by_id.assert_not_awaited()

    async def test_withdrawn_submission_cannot_trigger_author_ban(self):
        moderation.get_save_by_id.return_value = NS(is_public=True, is_approved=False, user_id=9, label="test")
        moderation.moderate_public_save.return_value = None
        moderation.ban_user_from_public_saves.reset_mock()
        db = AsyncMock()
        await moderation.moderate_save_callback(CallbackQuery("admin_save:ban_author:7"), db, None)
        moderation.moderate_public_save.assert_awaited_with(db, 7, approve=False, commit=False)
        moderation.ban_user_from_public_saves.assert_not_awaited()


class PaymentAdminTests(unittest.IsolatedAsyncioTestCase):
    async def test_refund_commit_precedes_ui_notification(self):
        payment.get_payment_by_charge_id.return_value = NS(status="completed", user_id=9, payload="support_x", amount=100, currency="XTR")
        payment.refund_donation_stars.return_value = (0, None)
        db, bot = AsyncMock(), NS(refund_star_payment=AsyncMock())
        message = Message(text="/refund charge")
        async def answer(*args, **kwargs):
            db.commit.assert_awaited_once()
            raise BadRequest("UI error")
        message.answer.side_effect = answer
        with self.assertRaises(BadRequest):
            await payment.refund_command(message, bot, db)
        db.rollback.assert_not_awaited()
        bot.refund_star_payment.assert_awaited_once()

    async def test_refund_db_error_rolls_back_and_warns_against_retry(self):
        payment.get_payment_by_charge_id.return_value = NS(status="completed", user_id=9, payload="support_x", amount=100, currency="XTR")
        db, bot = AsyncMock(), NS(refund_star_payment=AsyncMock())
        message = Message(text="/refund charge")
        with patch.object(payment, "refund_donation_stars", AsyncMock(side_effect=RuntimeError("DB error"))):
            with self.assertLogs(payment.logger, level="ERROR"):
                await payment.refund_command(message, bot, db)
        db.rollback.assert_awaited_once()
        db.commit.assert_not_awaited()
        self.assertIn("do not retry blindly", message.answer.await_args.args[0])
