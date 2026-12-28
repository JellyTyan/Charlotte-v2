"""Visual service regression tests against isolated Telegram/Core/DB boundaries."""
import unittest
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch

import httpx

from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.service_list import Services
from test_stage1 import load, module, patched_modules


class Router:
    def __init__(self, **kwargs):
        pass

    def message(self, *args):
        return lambda func: func


events = []


def action(name):
    @asynccontextmanager
    async def context(**kwargs):
        events.append(name + ':enter')
        try:
            yield
        finally:
            events.append(name + ':exit')
    return staticmethod(context)


class Action:
    choose_sticker = action('choose')
    record_video_note = action('record')


manager = NS(run_media_download=AsyncMock(), is_user_busy=Mock())
cache = AsyncMock()
premium = AsyncMock()
chat_settings = AsyncMock()
resolve = AsyncMock()
react = AsyncMock()
notify = AsyncMock()
sender = NS(send=AsyncMock(), send_cached=AsyncMock(return_value=True))
text_utils = load('stage45_text_utils', 'utils/text_utils.py', {})
deps = {
    'aiogram': module('aiogram', F=NS(text=NS(regexp=lambda expr, **kw: expr)), Router=Router),
    'aiogram.types': module('aiogram.types', Message=object),
    'aiogram.utils.chat_action': module('aiogram.utils.chat_action', ChatActionSender=Action),
    'utils.chat_action': module('utils.chat_action', ChatActionSender=Action),
    'core.config': module('core.config', Config=object, settings=NS(MEDIA_CORE_URL='http://custom-core:9547/')),
    'senders.media_sender': module('senders.media_sender', MediaSender=lambda: sender),
    'storage.db.repositories.media': module('storage.db.repositories.media', get_media_cache=AsyncMock()),
    'storage.db.repositories.premium': module('storage.db.repositories.premium', check_if_user_premium=premium),
    'storage.db.repositories.settings': module('storage.db.repositories.settings', get_chat_settings=chat_settings),
    'tasks.task_manager': module('tasks.task_manager', task_manager=manager, resolve_url=resolve),
    'utils': module('utils', **{name: getattr(text_utils, name) for name in
                              ('build_caption', 'escape_html', 'format_author_link', 'extract_url')}),
    'utils.effects': module('utils.effects', react_safe=react),
    'utils.ephemeral': module('utils.ephemeral', notify_already_downloading_if_ephemeral=notify),
}
shared = load('stage45_shared', 'modules/services/_shared.py', deps)
deps['modules.services._shared'] = shared
visual = load('stage45_visual', 'modules/services/_visual_posts.py', deps)
deps['modules.services._visual_posts'] = visual
handlers = {name: load('stage45_' + name, f'modules/services/{name}/handler.py', deps)
            for name in ('douyin', 'instagram', 'pinterest', 'pixiv', 'reddit', 'tiktok', 'twitter')}
youtube = load('stage45_youtube', 'modules/services/youtube/core_client.py', deps)


class VisualTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        events.clear()
        for mock in (cache, premium, chat_settings, resolve, react, notify, sender.send,
                     manager.run_media_download, manager.is_user_busy):
            mock.reset_mock(side_effect=True, return_value=True)
        visual.cache_check = cache
        premium.return_value = True
        chat_settings.return_value = NS(profile=NS(allow_nsfw=True))
        manager.is_user_busy.return_value = False
        self.result = {'author': {'username': 'author', 'name': 'Author'}, 'caption': '<caption>',
                       'items': [{'type': 'photo', 'path': '/tmp/photo', 'width': 100}]}
        async def cache_lookup(session, key):
            events.append('cache:' + key)
            return None
        async def download(**kwargs):
            events.append('download')
            return self.result
        async def record(*args, **kwargs):
            events.append('send')
        async def commit():
            events.append('commit')
        async def resolve_url(*args):
            events.append('resolve')
            return self.resolved
        async def reaction(*args):
            events.append('react')
        cache.side_effect = cache_lookup
        manager.run_media_download.side_effect = download
        sender.send.side_effect = record
        resolve.side_effect = resolve_url
        react.side_effect = reaction
        self.session = NS(commit=AsyncMock(side_effect=commit))
        self.http = AsyncMock()
        self.message = NS(text=None, caption=None, from_user=NS(id=17), chat=NS(id=-123), bot=object())
        self.resolved = None

    async def invoke(self, name, url, *, caption=False):
        self.message.text = None if caption else url
        self.message.caption = url if caption else None
        args = (self.message, self.session, self.http)
        if name in ('twitter', 'pixiv'):
            args += (object(),)
        with patched_modules(deps):
            await getattr(handlers[name], name + '_handler')(*args)

    def assert_payload(self, name, url, *, sponsor=True, nsfw=False):
        manager.run_media_download.assert_awaited_once_with(
            user_id=17, url=url, service=Services[name.upper()],
            payload={'user_id': 17, 'url': url, 'sponsor': sponsor, 'nsfw': nsfw},
            http_client=self.http,
        )

    async def test_all_seven_canonical_downloads(self):
        examples = [
            ('douyin', 'https://www.douyin.com/video/123', 'dy:123:sponsor', False),
            ('tiktok', 'https://www.tiktok.com/@a/video/123', 'tt:123:sponsor', False),
            ('instagram', 'https://www.instagram.com/p/ABC/', 'ig:ABC:sponsor', False),
            ('pinterest', 'https://www.pinterest.com/pin/123/', 'pin:123', False),
            ('pixiv', 'https://www.pixiv.net/artworks/123', 'px:123', True),
            ('reddit', 'https://www.reddit.com/r/x/comments/abc', 'rd:abc', True),
            ('twitter', 'https://x.com/a/status/123', 'tw:123', True),
        ]
        for name, url, key, nsfw in examples:
            with self.subTest(name=name):
                self.setUp()
                await self.invoke(name, url)
                self.assert_payload(name, url, sponsor=name != 'pinterest', nsfw=nsfw)
                cache.assert_awaited_once_with(self.session, key)
                self.session.commit.assert_awaited_once()
                self.assertEqual(sender.send.await_args.kwargs['cache_key'], key)
                self.assertEqual(sender.send.await_args.args[1][0].type, MediaType.PHOTO)
                self.assertIn('&lt;caption&gt;', sender.send.await_args.args[1][0].title)
                self.assertLess(events.index('commit'), events.index('download'))
                self.assertEqual(events.index('send') < events.index('record:exit'), name == 'pinterest')
                self.assertEqual(premium.await_count, int(name != 'pinterest'))
                self.assertEqual(chat_settings.await_count, int(nsfw))

    async def test_tiktok_original_cache_fallback(self):
        self.resolved = 'https://www.tiktok.com/@a/video/123#fragment'
        url = 'https://vm.tiktok.com/abc/'
        cached = [MediaContent(type=MediaType.VIDEO, telegram_file_id='cached')]
        cache.side_effect = [None, cached]
        manager.is_user_busy.return_value = True
        await self.invoke('tiktok', url, caption=True)
        self.assertEqual([c.args[1] for c in cache.await_args_list],
                         ['tt:123:sponsor', handlers['tiktok'].get_cache_key(url, True)])
        sender.send_cached.assert_awaited_once_with(
            self.message, cached, 'tiktok', self.session, handlers['tiktok'].get_cache_key(url, True))
        notify.assert_awaited_once_with(self.message, 17)
        self.session.commit.assert_not_awaited()
        manager.run_media_download.assert_not_awaited()
        self.assertLess(events.index('choose:enter'), events.index('resolve'))

    async def test_unconvertible_cached_video_is_downloaded_again(self):
        cache.side_effect = None
        cache.return_value = [MediaContent(type=MediaType.VIDEO, telegram_file_id='cached')]
        self.addCleanup(setattr, cache, 'return_value', None)
        with patch.object(sender, 'send_cached', AsyncMock(return_value=False)):
            await self.invoke('tiktok', 'https://www.tiktok.com/@a/video/123', caption=True)
        manager.run_media_download.assert_awaited_once()
        sender.send.assert_awaited_once()
        self.assertIsNotNone(sender.send.await_args.kwargs['cache_key'])

    async def test_douyin_short_url_and_background_audio(self):
        self.resolved = 'https://www.douyin.com/note/321#fragment'
        self.result['audio'] = {'path': '/tmp/song', 'title': 'Track'}
        await self.invoke('douyin', 'https://v.douyin.com/abc/', caption=True)
        self.assert_payload('douyin', 'https://www.douyin.com/note/321')
        content = sender.send.await_args.args[1]
        self.assertEqual([m.type for m in content], [MediaType.PHOTO, MediaType.AUDIO])
        self.assertIn('Author', content[0].title)
        self.assertNotIn('<a href=', content[0].title)

    async def test_instagram_resolves_before_reaction_and_rejects_bad_shortcode(self):
        self.resolved = 'https://www.instagram.com/reel/ABC/?share=1'
        await self.invoke('instagram', 'https://www.instagram.com/share/reel/abc/')
        self.assert_payload('instagram', 'https://www.instagram.com/reel/ABC/')
        self.assertLess(events.index('resolve'), events.index('react'))
        self.setUp()
        with self.assertRaises(BotError) as err:
            await self.invoke('instagram', 'https://www.instagram.com/p/abcdefghijklmnop/')
        self.assertEqual(err.exception.code, ErrorCode.INVALID_URL)
        react.assert_not_awaited()
        premium.assert_not_awaited()

    async def test_reddit_short_url_and_subreddit(self):
        self.resolved = 'https://www.reddit.com/r/test/comments/abc?share_id=1'
        self.result['extra'] = {'subreddit': 'test'}
        await self.invoke('reddit', 'https://redd.it/abc')
        self.assert_payload('reddit', 'https://www.reddit.com/r/test/comments/abc', nsfw=True)
        self.assertLess(events.index('react'), events.index('resolve'))
        self.assertIn('https://www.reddit.com/r/test', sender.send.await_args.args[1][0].title)
        notify.assert_not_awaited()

    async def test_protected_cache_is_closed_when_the_chat_disables_nsfw(self):
        for name, url in [('twitter', 'https://x.com/a/status/1'), ('pixiv', 'https://www.pixiv.net/i/1'),
                          ('reddit', 'https://redd.it/a')]:
            with self.subTest(name=name):
                self.setUp()
                self.resolved = 'https://www.reddit.com/r/a/comments/a'
                cache.side_effect = None
                cache.return_value = [MediaContent(type=MediaType.PHOTO, is_nsfw=True)]
                chat_settings.return_value = NS(profile=NS(allow_nsfw=False))
                with self.assertRaises(BotError) as err:
                    await self.invoke(name, url)
                self.assertEqual(err.exception.code, ErrorCode.NSFW_DISABLED)
                sender.send.assert_not_awaited()
                manager.run_media_download.assert_not_awaited()
                self.session.commit.assert_not_awaited()

    async def test_engine_nsfw_refusal_names_the_reason(self):
        for sponsor, allowed, code in ((False, False, ErrorCode.NSFW_SPONSOR_ONLY), (True, False, ErrorCode.NSFW_DISABLED),
                                       (True, True, ErrorCode.AGE_RESTRICTED)):
            with self.subTest(sponsor=sponsor, allowed=allowed):
                self.setUp()
                premium.return_value = sponsor
                chat_settings.return_value = NS(profile=NS(allow_nsfw=allowed))
                manager.run_media_download.side_effect = BotError(ErrorCode.AGE_RESTRICTED)
                with self.assertRaises(BotError) as err:
                    await self.invoke('pixiv', 'https://www.pixiv.net/i/123')
                self.assertEqual(err.exception.code, code)

    async def test_fresh_nsfw_denied_before_delivery(self):
        self.result['is_sensitive'] = True
        premium.return_value = False
        with self.assertRaises(BotError) as err:
            await self.invoke('pixiv', 'https://www.pixiv.net/i/123')
        self.assertEqual(err.exception.code, ErrorCode.NSFW_SPONSOR_ONLY)
        self.assert_payload('pixiv', 'https://www.pixiv.net/artworks/123', sponsor=False, nsfw=True)
        sender.send.assert_not_awaited()

    async def test_twitter_parent_second_delivery_and_parent_only(self):
        self.result['children'] = [{'title': 'parent', 'items': [{'type': 'video', 'path': '/tmp/v'}]}]
        await self.invoke('twitter', 'https://fxtwitter.com/a/status/1')
        self.assert_payload('twitter', 'https://x.com/a/status/1', nsfw=True)
        first, second = sender.send.await_args_list
        self.assertEqual(first.kwargs['cache_key'], 'tw:1')
        self.assertIsNone(second.kwargs['cache_key'])
        self.assertTrue(second.kwargs['skip_reaction'])
        self.assertTrue(second.kwargs['skip_notification'])
        self.assertLess(events.index('record:exit'), events.index('send'))
        self.setUp()
        self.result.update(items=[], children=[{'title': 'parent', 'items': [{'path': '/tmp/v'}]}])
        await self.invoke('twitter', 'https://x.com/a/status/1')
        self.assertEqual(sender.send.await_count, 1)
        self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'tw:1')
        self.assertIn('parent', sender.send.await_args.args[1][0].title)

    async def test_pinterest_collection_keys_order_and_action(self):
        self.resolved = 'https://ru.pinterest.com/pin/100/'
        self.result = {'children': [{'id': '100', 'items': []}, {'id': '101', 'path': '/tmp/p', 'type': 'photo'},
                                    {'id': '102', 'items': [{'path': '/tmp/v'}]}]}
        await self.invoke('pinterest', 'https://pin.it/abc')
        self.assert_payload('pinterest', 'https://www.pinterest.com/pin/100/', sponsor=False)
        self.assertEqual([c.kwargs['cache_key'] for c in sender.send.await_args_list], ['pin:101', 'pin:102'])
        self.assertTrue(all(c.kwargs['skip_notification'] for c in sender.send.await_args_list))
        self.assertLess(events.index('send'), events.index('record:exit'))

    async def test_pinterest_no_id_then_core_id(self):
        self.result['id'] = '456'
        await self.invoke('pinterest', 'https://www.pinterest.com/a/board')
        cache.assert_not_awaited()
        self.assertEqual(sender.send.await_args.kwargs['cache_key'], 'pin:456')

    async def test_empty_result_and_core_error_do_not_send(self):
        self.result['items'] = []
        await self.invoke('instagram', 'https://www.instagram.com/p/ABC/')
        sender.send.assert_not_awaited()
        self.setUp()
        error = BotError(code=ErrorCode.DOWNLOAD_CANCELLED, service=Services.TIKTOK)
        manager.run_media_download.side_effect = error
        with self.assertRaises(BotError) as err:
            await self.invoke('tiktok', 'https://www.tiktok.com/@a/video/123')
        self.assertIs(err.exception, error)
        sender.send.assert_not_awaited()
        self.assertEqual(events[-1], 'record:exit')

    async def test_youtube_full_and_topich_payload(self):
        self.result = {'title': 'Title', 'items': [{'type': 'video', 'path': '/tmp/v'}]}
        result = await youtube.download_youtube_full(self.http, 'url', 1080, False, True, 17, is_topich=True)
        self.assertEqual(manager.run_media_download.await_args.kwargs['payload'],
                         {'user_id': 17, 'url': 'url', 'sponsor': True, 'nsfw': False, 'yt_opts': {'topich': True}})
        self.assertTrue(result[0].as_document)
        self.assertEqual(result[0].path, Path('/tmp/v'))

    async def test_youtube_clip_payload_and_audio_caption(self):
        self.result = {'title': 'Title', 'items': [{'type': 'audio', 'path': '/tmp/a'}]}
        result = await youtube.download_youtube_clip(self.http, 'url', 0, True, '00:01:00', 'inf', True, 17)
        self.assertEqual(manager.run_media_download.await_args.kwargs['payload']['yt_opts'],
                         {'is_audio_only': True, 'start_time': '00:01:00', 'end_time': 'inf'})
        self.assertEqual(result[0].type, MediaType.AUDIO)
        self.assertEqual(result[0].title, 'Title')

    async def test_youtube_metadata_and_error_contract(self):
        self.http.post.return_value = httpx.Response(200, json={'status': 'success', 'data': {'title': 'Title'}})
        self.assertEqual(await youtube.get_youtube_metadata(self.http, 'url'), {'title': 'Title'})
        self.http.post.assert_awaited_once_with('http://custom-core:9547/youtube/metadata', json={'url': 'url'}, timeout=90.0)
        with self.assertRaises(BotError) as err:
            youtube.handle_youtube_api_errors(httpx.Response(451, json={'message': 'region'}), 'url')
        self.assertEqual(err.exception.code, ErrorCode.REGION_RESTRICTED)

    async def test_youtube_metadata_invalid_envelopes(self):
        for response in (httpx.Response(200, text='invalid json'), httpx.Response(200, json=[]),
                         httpx.Response(200, json={'status': 'success', 'data': None})):
            self.http.post.return_value = response
            with self.assertRaises(BotError) as err:
                await youtube.get_youtube_metadata(self.http, 'url')
            self.assertEqual(err.exception.code, ErrorCode.INTERNAL_ERROR)

    async def test_youtube_metadata_rate_limit_and_expired_auth(self):
        for status, message, code, critical in (
            (429, 'rate limit reached or captcha triggered', ErrorCode.RATE_LIMITED, False),
            (503, 'service auth expired: replace cookies or accounts', ErrorCode.AUTH_EXPIRED, True),
            (503, 'egress unavailable', ErrorCode.INTERNAL_ERROR, True),
        ):
            with self.subTest(status=status, message=message), self.assertRaises(BotError) as err:
                youtube.handle_youtube_api_errors(httpx.Response(status, json={'message': message}), 'url')
            self.assertEqual(err.exception.code, code)
            self.assertEqual(err.exception.critical, critical)


if __name__ == '__main__':
    unittest.main()
