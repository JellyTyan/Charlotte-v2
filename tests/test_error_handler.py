"""What a failure means for the user and the admin."""
import unittest
from contextlib import asynccontextmanager
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

import httpx
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramNetworkError

import core.alert_manager as alerts
import core.error_handler as handler
from models.errors import BotError, ErrorCode
from models.service_list import Services
from tasks.core_results import raise_media_core_error
from utils.service_utils import handle_lossless_response


class Redis(dict):
    def __bool__(self):
        return True

    async def set(self, key, value, ex=None, nx=False):
        if nx and key in self:
            return None
        self[key] = value
        return True

    async def incr(self, key):
        self[key] = self.get(key, 0) + 1

    async def delete(self, key):
        self.pop(key, None)


@asynccontextmanager
async def database():
    yield NS(commit=AsyncMock())


@asynccontextmanager
async def database_with_rollback():
    yield NS(commit=AsyncMock(), rollback=AsyncMock())


def broken_database():
    raise ConnectionError('database is down')


def engine_error(code):
    try:
        raise_media_core_error({'error': code}, 'url', Services.INSTAGRAM)
    except BotError as e:
        return e


class ReportErrorTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.user, self.stats = [], AsyncMock()
        self.bot = NS(send_message=AsyncMock())
        self.message = NS(chat=NS(id=5))
        self.i18n = NS(get=lambda key, **kw: key, error=NS(generic=lambda: 'generic'))

        async def smart(message, text, **kwargs):
            self.user.append(text)
            return NS(message_id=1, chat=message.chat)

        for target in (
            patch('utils.ephemeral.send_smart_message', smart),
            patch('middlewares.button_owner.register_message_owner', AsyncMock()),
            patch('utils.message_context.save_message_context', AsyncMock()),
            patch('utils.statistics_helper.log_download_event', self.stats),
            patch.object(handler.database_manager, 'async_session', database),
            patch.object(alerts, 'settings', NS(ADMIN_ID=1)),
            patch.object(alerts, 'r_module', NS(redis_client=Redis())),
        ):
            target.start()
            self.addCleanup(target.stop)

    async def report(self, error, **kwargs):
        """(texts sent to the user, alerts sent to the admin)"""
        self.user.clear()
        self.bot.send_message.reset_mock()
        await handler.report_error(error, bot=self.bot, message=self.message, user_id=5, i18n=self.i18n, **kwargs)
        return list(self.user), self.bot.send_message.await_count

    async def test_telegram_errors_nobody_can_fix_are_silent(self):
        for text in ('message is not modified: specified new message content', 'message to edit not found',
                     'message to delete not found', 'message to be replied not found', 'TOPIC_CLOSED',
                     'not enough rights to send text messages to the chat'):
            error = TelegramBadRequest(method=NS(), message=f'Bad Request: {text}')
            self.assertEqual(await self.report(error), ([], 0), text)
        blocked = TelegramForbiddenError(method=NS(), message='Forbidden: bot was blocked by the user')
        self.assertEqual(await self.report(blocked), ([], 0))
        real = TelegramBadRequest(method=NS(), message="Bad Request: can't parse entities")
        self.assertEqual(await self.report(real), (['generic'], 1))
        blip = TelegramNetworkError(method=NS(), message='timeout')
        self.assertEqual(await self.report(blip), (['generic'], 0))

    async def test_engine_codes(self):
        for code, text, alert in (
            ('auth_expired', 'error-internal', 1), ('checkpoint_required', 'error-internal', 1),
            ('storage_full', 'error-internal', 1), ('some_new_code', 'error-internal', 1),
            ('task_size_limit', 'error-large-file', 0), ('not_found', 'error-not-found', 0),
            ('login_required', 'error-login-required', 0),
        ):
            self.assertEqual(await self.report(engine_error(code)), ([text], alert), code)

    async def test_dead_music_account_reaches_the_admin(self):
        response = httpx.Response(503, json={'status': 'error', 'error': 'auth_expired', 'message': 'expired'})
        with self.assertRaises(BotError) as ctx:
            handle_lossless_response(response, 'url', Services.APPLE_MUSIC)
        self.assertEqual(await self.report(ctx.exception), (['error-internal'], 1))

    async def test_user_is_answered_when_the_database_is_down(self):
        with patch.object(handler.database_manager, 'async_session', broken_database):
            result = await self.report(BotError(ErrorCode.NOT_FOUND, service=Services.TIKTOK))
        self.assertEqual(result, (['error-not-found'], 0))

    async def test_alerts_are_grouped_by_cause(self):
        def failed(text):
            return BotError(ErrorCode.INTERNAL_ERROR, service=Services.TIKTOK, message=text, critical=True)
        self.assertEqual((await self.report(failed('Task 1a2b abandoned: no result')))[1], 1)
        self.assertEqual((await self.report(failed('Task 9f8e abandoned: no result')))[1], 0)
        self.assertEqual((await self.report(failed('network transport <nil> unavailable')))[1], 1)
        self.assertIn('&lt;nil&gt;', self.bot.send_message.await_args.args[1])

    async def test_undelivered_alert_does_not_silence_the_next_one(self):
        self.bot.send_message.side_effect = TelegramNetworkError(method=NS(), message='timeout')
        await self.report(engine_error('auth_expired'))
        self.bot.send_message.side_effect = None
        self.assertEqual((await self.report(engine_error('auth_expired')))[1], 1)

    async def test_youtube_background_download_uses_the_same_path(self):
        import modules.services.youtube.handler as youtube

        async def download(error, **kwargs):
            self.user.clear()
            self.bot.send_message.reset_mock()
            with patch.object(youtube, 'get_user', AsyncMock(return_value=None)), \
                 patch.object(youtube, 'cache_check', AsyncMock(return_value=None)), \
                 patch.object(youtube, 'download_youtube_full', AsyncMock(side_effect=error)), \
                 patch.object(youtube, 'download_youtube_clip', AsyncMock(side_effect=error)), \
                 patch('storage.db.database_manager.async_session', database_with_rollback), \
                 patch.multiple(youtube.ChatActionSender, _run=AsyncMock(), _stop=AsyncMock()):
                if kwargs:
                    await youtube.process_clip_download(message, NS(delete=AsyncMock()), 'url', 720, False,
                                                        '0', '1', 5, None, i18n=self.i18n)
                else:
                    await youtube.process_youtube_download(message, 'url', 720, False, 5, None, i18n=self.i18n)
            return list(self.user), self.bot.send_message.await_count

        message = NS(bot=self.bot, chat=NS(id=-5))
        self.assertEqual(await download(KeyError('items')), (['generic'], 1))
        self.assertEqual(await download(ValueError('bad'), clip=True), (['generic'], 1))
        self.assertEqual(await download(BotError(ErrorCode.DOWNLOAD_CANCELLED)), ([], 0))
        self.assertEqual(await download(BotError(ErrorCode.NOT_FOUND)), (['error-not-found'], 0))

    async def test_background_failures(self):
        try:
            raise KeyError('items')
        except KeyError as e:
            with self.assertLogs(handler.logger, 'ERROR') as logs:
                self.assertEqual(await self.report(e, service=Services.YOUTUBE), (['generic'], 1))
        self.assertIsNotNone(logs.records[0].exc_info)
        self.assertEqual(self.stats.await_args.kwargs['service'], Services.YOUTUBE)
        self.assertEqual(await self.report(engine_error('auth_expired'), notify=False), ([], 1))
        self.assertEqual(await self.report(BotError(ErrorCode.DOWNLOAD_CANCELLED)), ([], 0))
