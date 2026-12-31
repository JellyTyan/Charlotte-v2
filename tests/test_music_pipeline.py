"""Music handler regression tests without Telegram, Core or a database."""
import asyncio
import json
import re
import unittest
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch

import httpx

from models.errors import BotError, ErrorCode
from models.service_list import Services
from models.settings import ChatSettingsJson, UserSettingsJson
from core.metrics import metrics
from test_stage1 import load, module, manager_module, patched_modules, task_modules


@asynccontextmanager
async def action(**kwargs):
    yield


class Action:
    record_voice = staticmethod(action)
    choose_sticker = staticmethod(action)


class Router:
    def __init__(self, **kwargs):
        pass

    def message(self, *args):
        return lambda func: func


async def legacy_run(**kwargs):
    return await kwargs['coro']


@asynccontextmanager
async def scope(user_id):
    yield


manager = NS(run_media_download=AsyncMock(), run_download=AsyncMock(side_effect=legacy_run),
             download_scope=Mock(side_effect=scope), is_cancelled=Mock(return_value=False))
cache = AsyncMock()
sender = NS(send=AsyncMock(), send_cached=AsyncMock(return_value=True))
report = AsyncMock()
follow = AsyncMock()
user_settings = AsyncMock()
chat_settings = AsyncMock()
resolve = AsyncMock()
settings = NS(LOSSLESS_CORE_URL='http://lossless-custom/')
dependencies = {
    'aiogram': module('aiogram', F=NS(text=NS(regexp=lambda expr, **kw: expr)), Router=Router),
    'aiogram.enums': module('aiogram.enums', ParseMode=NS(HTML='HTML')),
    'aiogram.types': module('aiogram.types', Message=object),
    'aiogram.utils.chat_action': module('aiogram.utils.chat_action', ChatActionSender=Action),
    'utils.chat_action': module('utils.chat_action', ChatActionSender=Action),
    'fluentogram': module('fluentogram', TranslatorRunner=object),
    'core.config': module('core.config', Config=object, settings=settings),
    'senders.media_sender': module('senders.media_sender', MediaSender=lambda: sender),
    'storage.db.repositories.media': module('storage.db.repositories.media', get_media_cache=cache),
    'storage.db.repositories.settings': module('storage.db.repositories.settings',
                                              get_chat_settings=chat_settings, get_user_settings=user_settings),
    'tasks.task_manager': module('tasks.task_manager', task_manager=manager, resolve_url=resolve,
                                 DownloadQueueFull=manager_module.DownloadQueueFull),
    'utils': module('utils', handle_lossless_response=lambda response, url, service: response,
                    extract_url=lambda regex, text: re.search(regex, text)[0] if re.search(regex, text) else None),
    'core.error_handler': module('core.error_handler', report_error=report),
    'utils.playlist_follow': module('utils.playlist_follow', follow_button=follow, instead_of_download=NS(get=lambda: None)),
}
tracks = load('stage44_tracks', 'modules/services/_music_tracks.py', dependencies)
collections = load('stage44_collections', 'modules/services/_music_collections.py', dependencies)
handlers = {name: load('stage44_' + name, f'modules/services/{name}/handler.py', {
    **dependencies, 'modules.services._music_tracks': tracks,
    'modules.services._music_collections': collections,
}) for name in ('spotify', 'apple_music', 'deezer', 'soundcloud', 'ytmusic')}

TRACK = {'isrc': 'ISRC', 'artist': 'Artist', 'title': 'Track', 'duration': '23'}
RESULT = {'audio_path': '/tmp/song', 'small_cover_path': '/tmp/small',
          'large_cover_path': '/tmp/large', 'download_type': 'standard'}
CACHED = NS(telegram_file_id='audio', telegram_document_file_id='document',
            data=NS(cover='small', full_cover='large', title='Cached', author='Artist', duration=23))


def album(*items):
    return {'type': 'playlist', 'title': 'Collection', 'author': 'Artist',
            'description': 'Description', 'release_date': '2020', 'track_count': len(items),
            'cover': 'https://example.com/cover', 'tracks': list(items)}


class MusicTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        for mock in (cache, sender.send, sender.send_cached, report, manager.run_media_download, manager.run_download,
                     manager.download_scope, manager.is_cancelled, user_settings, chat_settings, resolve):
            mock.reset_mock(side_effect=True, return_value=True)
        manager.run_download.side_effect = legacy_run
        manager.download_scope.side_effect = scope
        manager.is_cancelled.return_value = False
        manager.run_media_download.return_value = RESULT.copy()
        cache.return_value = None
        self.db = NS(commit=AsyncMock())
        self.http = NS(post=AsyncMock(return_value=RESULT.copy()))
        self.message = NS(bot=object(), chat=NS(id=1), from_user=NS(id=1),
                          answer=AsyncMock(), reply=AsyncMock(), answer_photo=AsyncMock())
        self.i18n = NS(get=lambda key, **kw: key + (str(kw) if kw else ''))

    async def track(self, name, lossless=False):
        args = (TRACK, self.message, self.db, self.http)
        if name in ('spotify', 'apple_music', 'deezer'):
            args += (lossless,)
        return await handlers[name].process_track(*args, 'url', 1)

    async def dispatch(self, metadata, callback, service=Services.SPOTIFY, **kwargs):
        return await collections.dispatch_music(metadata, self.message, self.db, self.i18n,
                                                'collection-url', 1, None, callback,
                                                service=service, logger=Mock(), **kwargs)

    async def test_cached_track_preserves_all_ids_and_skips_download(self):
        cache.return_value = CACHED
        self.assertTrue(await self.track('apple_music', True))
        cache.assert_awaited_once_with(self.db, 'ISRC:lossless')
        _, [content], service, _, cache_key = sender.send_cached.await_args.args
        self.assertEqual((content.telegram_file_id, content.telegram_document_file_id,
                          content.cover_file_id, content.full_cover_file_id, content.title),
                         ('audio', 'document', 'small', 'large', 'Cached'))
        self.assertEqual((service, cache_key), ('applemusic', 'ISRC:lossless'))
        self.assertTrue(sender.send_cached.await_args.kwargs['skip_reaction'])
        sender.send.assert_not_awaited()
        manager.run_media_download.assert_not_awaited()
        self.db.commit.assert_not_awaited()

    async def test_selectable_quality_uses_actual_download_type(self):
        manager.run_media_download.return_value = {**RESULT, 'download_type': 'lossless'}
        await self.track('spotify', True)
        self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'ISRC:lossless')
        self.assertEqual(manager.run_media_download.await_args.kwargs['payload'], {
            'isrc': 'ISRC', 'search_query': 'Artist - Track', 'lossless': True,
            'user_id': 1, 'url': 'url'})
        self.assertEqual(manager.run_media_download.await_args.kwargs['base_url'], settings.LOSSLESS_CORE_URL)
        self.assertEqual(self.db.commit.await_count, 2)
        content = sender.send.await_args.kwargs['content'][0]
        self.assertEqual((content.path, content.duration, content.title, content.performer),
                         (Path('/tmp/song'), 23, 'Track', 'Artist'))

    async def test_lossless_failure_uses_cached_standard(self):
        cache.side_effect = [None, CACHED]
        manager.run_media_download.side_effect = BotError(ErrorCode.NOT_FOUND)
        await self.track('spotify', True)
        self.assertEqual([x.args[1] for x in cache.await_args_list], ['ISRC:lossless', 'ISRC:default'])
        manager.run_media_download.assert_awaited_once()
        self.assertEqual(sender.send_cached.await_args.args[1][0].telegram_file_id, 'audio')

    async def test_lossless_failure_downloads_standard(self):
        manager.run_media_download.side_effect = [BotError(ErrorCode.INTERNAL_ERROR), RESULT]
        await self.track('apple_music', True)
        self.assertEqual([x.kwargs['payload']['lossless'] for x in manager.run_media_download.await_args_list], [True, False])
        self.assertEqual(self.db.commit.await_count, 3)
        self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'ISRC:default')

    async def test_cancellation_and_queue_full_do_not_fallback(self):
        for error in (BotError(ErrorCode.DOWNLOAD_CANCELLED), manager_module.DownloadQueueFull(ErrorCode.RATE_LIMITED)):
            with self.subTest(error=error):
                cache.reset_mock(); manager.run_media_download.reset_mock()
                manager.run_media_download.side_effect = error
                with self.assertRaises(type(error)) as ctx:
                    await self.track('spotify', True)
                self.assertIs(ctx.exception, error)
                cache.assert_awaited_once()
                manager.run_media_download.assert_awaited_once()
        sender.send.assert_not_awaited()

    async def test_selectable_services_share_queued_transport(self):
        manager.run_media_download.return_value = {**RESULT, 'download_type': 'lossless'}
        for name, service in [('spotify', Services.SPOTIFY), ('apple_music', Services.APPLE_MUSIC),
                              ('deezer', Services.DEEZER)]:
            with self.subTest(name=name):
                manager.run_media_download.reset_mock()
                await self.track(name, True)
                manager.run_media_download.assert_awaited_once_with(
                    user_id=1, url='url', service=service,
                    payload={'isrc': 'ISRC', 'search_query': 'Artist - Track', 'lossless': True,
                             'user_id': 1, 'url': 'url'},
                    http_client=self.http, base_url=settings.LOSSLESS_CORE_URL,
                )
                self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'ISRC:lossless')
        self.http.post.assert_not_awaited()
        manager.run_download.assert_not_awaited()

    async def test_deezer_lossless_fallback_uses_queued_transport(self):
        manager.run_media_download.side_effect = [BotError(ErrorCode.NOT_FOUND), RESULT]
        await self.track('deezer', True)
        self.assertEqual([x.kwargs['payload']['lossless'] for x in manager.run_media_download.await_args_list], [True, False])
        self.assertTrue(all(x.kwargs['service'] == Services.DEEZER for x in manager.run_media_download.await_args_list))
        self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'ISRC:default')
        self.http.post.assert_not_awaited()
        manager.run_download.assert_not_awaited()

    async def test_deezer_real_manager_http_status_fallback(self):
        tm = manager_module.TaskManager()
        core = task_modules['core_client']
        calls = []

        def respond(request):
            calls.append((request.method, request.url.path))
            if request.url.path == '/enqueue':
                return httpx.Response(202, json={'task_id': 'deezer-job'})
            return httpx.Response(200, json={'status': 'done', 'data': RESULT})

        progress = Mock(update=AsyncMock(), close=AsyncMock())
        with patch.object(tracks, 'task_manager', tm), \
             patch.object(settings, 'LOSSLESS_CORE_URL', 'http://lossless'), \
             patch.object(core.StatusMessage, 'from_context', return_value=progress):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                self.http = client
                self.assertTrue(await self.track('deezer'))
        self.assertEqual(calls, [('POST', '/enqueue'), ('GET', '/status/deezer-job')])
        progress.update.assert_awaited_once()
        progress.close.assert_awaited_once()
        self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'ISRC:default')
        self.assertFalse(tm.is_user_busy(1))

    async def test_deezer_real_manager_cancel_stops_lossless_without_fallback(self):
        tm = manager_module.TaskManager()
        core = task_modules['core_client']
        started, release = asyncio.Event(), asyncio.Event()
        calls = []

        async def respond(request):
            calls.append((request.method, request.url.path))
            if request.url.path == '/enqueue':
                started.set()
                await release.wait()
                return httpx.Response(202, json={'task_id': 'deezer-job'})
            return httpx.Response(200)

        progress = Mock(close=AsyncMock())
        with patch.object(tracks, 'task_manager', tm), \
             patch.object(settings, 'LOSSLESS_CORE_URL', 'http://lossless'), \
             patch.object(core.StatusMessage, 'from_context', return_value=progress):
            async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
                self.http = client
                task = asyncio.create_task(self.track('deezer', True))
                try:
                    await asyncio.wait_for(started.wait(), 1)
                    self.assertTrue(await tm.cancel_user(1))
                    release.set()
                    with self.assertRaises(BotError) as ctx:
                        await asyncio.wait_for(task, 1)
                    self.assertEqual(ctx.exception.code, ErrorCode.DOWNLOAD_CANCELLED)
                finally:
                    if not task.done():
                        task.cancel()
                        await asyncio.gather(task, return_exceptions=True)
        self.assertEqual(calls, [('POST', '/enqueue'), ('POST', '/cancel/deezer-job')])
        sender.send.assert_not_awaited()
        progress.close.assert_awaited_once()
        self.assertFalse(tm.is_user_busy(1))

    async def test_standard_only_service_preserves_quality_and_commit_count(self):
        manager.run_media_download.return_value = {**RESULT, 'download_type': 'lossless'}
        for name, count in [('soundcloud', 1), ('ytmusic', 2)]:
            with self.subTest(name=name):
                self.db.commit.reset_mock(); cache.reset_mock(); manager.run_media_download.reset_mock()
                await self.track(name)
                cache.assert_awaited_once_with(self.db, 'ISRC:default')
                self.assertEqual(self.db.commit.await_count, count)
                self.assertFalse(manager.run_media_download.await_args.kwargs['payload']['lossless'])
                self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'ISRC:default')

    async def test_selectable_standard_keeps_second_lookup(self):
        await self.track('spotify')
        self.assertEqual([x.args[1] for x in cache.await_args_list], ['ISRC:default', 'ISRC:default'])

    async def test_playlist_mixed_results_and_cover_fallback(self):
        self.message.answer_photo.side_effect = RuntimeError('cover unavailable')
        callback = AsyncMock(side_effect=[True, BotError(ErrorCode.INTERNAL_ERROR), RuntimeError('unexpected')])
        await self.dispatch(album({**TRACK, 'url': 'track-url'}, {'title': 'missing artist'}, TRACK, TRACK), callback)
        self.assertEqual([x.args[1] for x in callback.await_args_list], ['track-url', 'collection-url', 'collection-url'])
        self.assertIn('Collection by Artist', self.message.answer.await_args_list[0].args[0])
        self.assertEqual([type(c.args[0]) for c in report.await_args_list], [BotError, RuntimeError])
        self.assertTrue(all(c.kwargs['notify'] is False for c in report.await_args_list))
        self.assertEqual(self.message.answer.await_args.args[0], "download-stats{'success': 1, 'failed': 3}")
        manager.download_scope.assert_called_once_with(1)

    async def test_playlist_titles_are_escaped(self):
        metadata = album({**TRACK, 'title': 'iro ha <Gensoumangekyou OP>'}, TRACK)
        metadata.update(title='A <3', author='B & C', description='<a href="spotify:x">Rock</a> &amp; <roll')
        callback = AsyncMock(side_effect=[BotError(ErrorCode.NOT_FOUND), True])
        await self.dispatch(metadata, callback)
        self.assertEqual(callback.await_count, 2)
        caption = self.message.answer_photo.await_args.kwargs['caption']
        self.assertIn('A &lt;3 by B &amp; C\n<i>Rock &amp; &lt;roll</i>', caption)
        self.assertIn('iro ha &lt;Gensoumangekyou OP&gt;', self.message.answer.await_args_list[0].args[0])

    async def test_skipped_tracks_say_why(self):
        callback = AsyncMock(side_effect=[BotError(ErrorCode.TRACK_NOT_FOUND), BotError(ErrorCode.REGION_RESTRICTED), RuntimeError])
        await self.dispatch(album(TRACK, TRACK, TRACK, {}), callback)
        name = f"{TRACK['artist']} — {TRACK['title']}"
        self.assertEqual([c.args[0] for c in self.message.answer.await_args_list if 'skipped' in c.args[0]],
                         [f"skipped-track{{'title': '{title}'}}\n{reason}" for title, reason in (
                             (name, 'error-track-not-found'), (name, 'error-region-restricted'),
                             (name, 'error-internal'), ('№ 4', 'error-track-not-found'))])

    async def test_missing_recording_is_not_a_bad_link(self):
        manager.run_media_download.side_effect = BotError(ErrorCode.NOT_FOUND)
        for name in ('spotify', 'soundcloud'):
            with self.assertRaises(BotError) as ctx:
                await self.track(name)
            self.assertEqual(ctx.exception.code, ErrorCode.TRACK_NOT_FOUND)

    async def test_playlist_cancellation_does_not_send_summary(self):
        manager.is_cancelled.side_effect = [False, True]
        callback = AsyncMock(return_value=True)
        await self.dispatch(album(TRACK, TRACK), callback)
        callback.assert_awaited_once()
        self.message.answer.assert_not_awaited()  # /cancel has already answered

    async def test_playlist_queue_full_policies(self):
        error = manager_module.DownloadQueueFull(ErrorCode.RATE_LIMITED)
        for stop in (True, False):
            self.message.answer.reset_mock(); report.reset_mock()
            callback = AsyncMock(side_effect=[error, True])
            await self.dispatch(album(TRACK, TRACK), callback, stop_on_queue_full=stop)
            if stop:
                callback.assert_awaited_once()
                self.message.answer.assert_awaited_once_with('playlist-stopped')
                report.assert_not_awaited()
            else:
                self.assertEqual(callback.await_count, 2)
                self.assertEqual(self.message.answer.await_args.args[0], "download-stats{'success': 1, 'failed': 1}")

    async def test_playlist_stops_when_every_track_would_fail(self):
        for code, attempts in ((ErrorCode.AUTH_EXPIRED, 2), (ErrorCode.INTERNAL_ERROR, 4)):
            self.message.answer.reset_mock()
            callback = AsyncMock(side_effect=[True] + [BotError(code)] * 29)
            with self.assertRaises(BotError):
                await self.dispatch(album(*[TRACK] * 30), callback)
            self.assertEqual(callback.await_count, attempts)
            self.assertEqual(self.message.answer.await_args.args[0], "download-stats{'success': 1, 'failed': 29}")

    async def test_dead_lossless_account_is_reported_but_track_is_sent(self):
        manager.run_media_download.side_effect = [BotError(ErrorCode.AUTH_EXPIRED), RESULT]
        await self.track('spotify', True)
        report.assert_awaited_once()
        self.assertFalse(report.await_args.kwargs['notify'])
        sender.send.assert_awaited_once()

    async def test_metadata_failure_is_a_known_error(self):
        self.http.post.side_effect = httpx.ConnectError('refused')
        with self.assertRaises(BotError) as ctx:
            await collections.fetch_metadata(self.message, self.db, self.http, 'url', Services.SPOTIFY, Action)
        self.assertEqual((ctx.exception.code, ctx.exception.critical), (ErrorCode.INTERNAL_ERROR, True))

    async def test_soundcloud_unexpected_error_and_external_cancel_propagate(self):
        for error in (RuntimeError('unexpected'), asyncio.CancelledError()):
            with self.assertRaises(type(error)):
                await self.dispatch(album(TRACK), AsyncMock(side_effect=error),
                                    service=Services.SOUNDCLOUD, skip_unexpected_errors=False)
        self.message.answer.assert_not_awaited()

    async def test_artist_behind_a_short_link_is_ignored_in_groups(self):
        callback = AsyncMock(return_value=True)
        artist = {**album(TRACK), 'id': 'artist-7'}
        await self.dispatch(artist, callback)
        callback.assert_awaited_once()
        self.message.chat.id = -100
        await self.dispatch(artist, callback)
        callback.assert_awaited_once()

    async def test_group_playlist_permission_and_unknown_type(self):
        self.message.chat.id = -100
        group = ChatSettingsJson()
        group.profile.allow_playlists = False
        callback = AsyncMock()
        with self.assertRaises(BotError) as ctx:
            await collections.dispatch_music(album(TRACK), self.message, self.db, self.i18n, 'url', 1, group,
                                             callback, service=Services.DEEZER, logger=Mock())
        self.assertEqual(ctx.exception.code, ErrorCode.NOT_ALLOWED)
        self.message.answer_photo.assert_not_awaited()
        callback.assert_not_awaited()
        with self.assertRaises(BotError) as ctx:
            await self.dispatch({'type': 'future'}, callback)
        self.assertEqual(ctx.exception.code, ErrorCode.NOT_FOUND)

    async def test_handler_normalization_and_metadata_request(self):
        cases = [('spotify', 'spotify_handler', 'https://open.spotify.com/intl-pl/track/abc', 'https://open.spotify.com/track/abc'),
                 ('apple_music', 'apple_handler', 'https://music.apple.com/album/123', 'https://music.apple.com/us/album/123'),
                 ('deezer', 'deezer_handler', 'https://deezer.com/track/123', 'https://www.deezer.com/en/track/123'),
                 ('spotify', 'spotify_handler', 'https://open.spotify.com/intl-pl/artist/abc', 'https://open.spotify.com/artist/abc'),
                 ('apple_music', 'apple_handler', 'https://music.apple.com/artist/x/123', 'https://music.apple.com/us/artist/x/123'),
                 ('deezer', 'deezer_handler', 'https://deezer.com/artist/123', 'https://www.deezer.com/en/artist/123'),
                 ('soundcloud', 'soundcloud_handler', 'https://soundcloud.com/user/song', 'https://soundcloud.com/user/song'),
                 ('ytmusic', 'ytmusic_handler', 'https://music.youtube.com/watch?v=abc', 'https://music.youtube.com/watch?v=abc')]
        user_settings.return_value = UserSettingsJson()
        self.http.post.return_value = {**TRACK, 'type': 'song'}
        for name, handler, url, expected in cases:
            with self.subTest(name=name):
                self.message.text = url
                self.http.post.reset_mock(); self.db.commit.reset_mock()
                with patch.object(handlers[name], 'process_track', new_callable=AsyncMock) as callback:
                    await getattr(handlers[name], handler)(self.message, None, self.i18n, self.db, self.http)
                self.http.post.assert_awaited_once_with('http://lossless-custom/metadata', json={'url': expected},
                                                       timeout=collections.METADATA_TIMEOUT)
                self.assertEqual(callback.await_args.args[-2:], (expected, 1))
                self.assertEqual(self.db.commit.await_count, 1 if name == 'soundcloud' else 2)
