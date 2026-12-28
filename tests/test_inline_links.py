"""Inline mode: a link becomes a prepared message, and the message becomes the file."""
import asyncio
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import ChosenInlineResult, InlineQueryResultArticle, InlineQueryResultCachedVideo, User

import modules.inline.handler as inline
import modules.inline.links as links
import modules.services._visual_posts as visual
import modules.services.tiktok.handler as tiktok
import senders.media_sender as media_sender
from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.service_list import Services
from models.settings import UserSettingsJson

URL = 'https://www.tiktok.com/@a/video/123'
VIDEO = {'items': [{'type': 'video', 'path': None}]}


class InlineLinksTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.store = {}
        self.blocked = []
        self.bot = NS(me=AsyncMock(return_value=NS(username='charlotte_bot')), send_chat_action=AsyncMock(), id=1,
                      edit_message_media=AsyncMock(), edit_message_text=AsyncMock(), edit_message_reply_markup=AsyncMock())
        self.i18n = NS(get=lambda key, **kw: key, error=NS(generic=lambda: 'generic'))
        self.settings = UserSettingsJson()
        self.settings.services.tiktok.caption = True
        self.db = NS(commit=AsyncMock())
        self.download = AsyncMock(return_value=VIDEO)
        self.report = AsyncMock()

        async def dump(bot, content, as_document):
            for item in content:
                item.telegram_file_id = 'file'
            return True

        async def remember(key, value, ttl):
            self.store[key] = value

        for target in (
            patch.object(links, 'cache_set', remember),
            patch.object(links, 'cache_get', AsyncMock(side_effect=self.store.get)),
            patch.object(links, 'get_global_settings', AsyncMock(side_effect=lambda s: {'blocked_services': self.blocked})),
            patch.object(links, 'check_if_user_premium', AsyncMock(return_value=False)),
            patch.object(links, 'cache_check', AsyncMock(return_value=None)),
            patch.object(links, 'report_error', self.report),
            patch.object(tiktok, 'check_if_user_premium', AsyncMock(return_value=False)),
            patch.object(visual, 'cache_check', AsyncMock(return_value=None)),
            patch.object(visual.task_manager, 'run_media_download', self.download),
            patch.object(media_sender, 'get_user_settings', AsyncMock(return_value=self.settings)),
            patch.object(links, 'get_user_settings', AsyncMock(return_value=self.settings)),
            patch.object(media_sender, 'record_success', AsyncMock()),
            patch.object(media_sender.MediaCache, 'dump', AsyncMock(side_effect=dump)),
            patch.object(media_sender.MediaCache, 'save', AsyncMock()),
        ):
            target.start()
            self.addCleanup(target.stop)

    async def results(self, text):
        return await links.link_results(text, 5, self.bot, self.db, self.i18n)

    async def choose(self, url=URL):
        result = (await self.results(url))[0]
        chosen = ChosenInlineResult(result_id=result.id, from_user=User(id=5, is_bot=False, first_name='a'),
                                    query=url, inline_message_id='inline')
        await links.download_chosen(chosen, bot=self.bot, db_session=self.db, i18n=self.i18n, http_client=None, config=None)

    async def test_query_answers_without_downloading(self):
        self.assertIsNone(await self.results('cats'))
        self.assertIsNone(await self.results('https://example.com/a'))
        result = (await self.results(URL))[0]
        self.assertIsInstance(result, InlineQueryResultArticle)
        self.assertTrue(result.reply_markup.inline_keyboard[0][0].callback_data.startswith('inline_dl:'))
        self.download.assert_not_awaited()
        self.blocked = ['tiktok']
        self.assertEqual(await self.results(URL), [])

    async def test_cached_file_is_offered_at_once(self):
        item = MediaContent(MediaType.VIDEO, telegram_file_id='file', title='<b>Title</b>', description='About')
        with patch.object(links, 'cache_check', AsyncMock(return_value=[item])):
            result = (await self.results(URL))[0]
            self.assertIsInstance(result, InlineQueryResultCachedVideo)
            self.assertEqual((result.title, result.caption), ('Title', 'About'))
            item.is_nsfw = True
            self.assertIsInstance((await self.results(URL))[0], InlineQueryResultArticle)

    async def test_prepared_message_becomes_the_file(self):
        await self.choose()
        call = self.bot.edit_message_media.await_args.kwargs
        self.assertEqual((call['inline_message_id'], call['media'].media, call['reply_markup']), ('inline', 'file', None))
        self.report.assert_not_awaited()

    async def test_album_keeps_the_button_for_the_rest(self):
        self.download.return_value = {'items': VIDEO['items'] * 3}
        await self.choose()
        self.bot.edit_message_media.assert_awaited_once()
        self.assertIsNotNone(self.bot.edit_message_media.await_args.kwargs['reply_markup'])

    async def test_nsfw_and_playlists_stay_behind_the_button(self):
        self.download.return_value = {**VIDEO, 'is_nsfw': True}
        await self.choose()
        with patch('modules.services.spotify.handler.fetch_metadata', AsyncMock(return_value={'type': 'album'})), \
             patch('modules.services.spotify.handler.get_user_settings', AsyncMock(return_value=UserSettingsJson())):
            await self.choose('https://open.spotify.com/album/abc')
        self.bot.edit_message_media.assert_not_awaited()
        for call in self.bot.edit_message_text.await_args_list:
            self.assertEqual(call.args[0], 'inline-dm-msg')
            self.assertIn('?start=', call.kwargs['reply_markup'].inline_keyboard[0][0].url)
        self.assertEqual(self.bot.edit_message_text.await_count, 2)
        self.report.assert_not_awaited()

    async def test_failure_is_shown_in_the_same_message(self):
        self.download.side_effect = BotError(ErrorCode.NOT_FOUND)
        await self.choose()
        self.assertEqual(self.bot.edit_message_text.await_args.args[0], 'error-not-found')
        self.assertIsNotNone(self.bot.edit_message_text.await_args.kwargs['reply_markup'])
        self.assertFalse(self.report.await_args.kwargs['notify'])

    async def press(self):
        result = (await self.results(URL))[0]
        callback = NS(data=result.reply_markup.inline_keyboard[0][0].callback_data, inline_message_id='inline',
                      from_user=User(id=5, is_bot=False, first_name='a'), answer=AsyncMock())
        await links.press_wait_button(callback, i18n=self.i18n, bot=self.bot, db_session=self.db, http_client=None, config=None)
        callback.answer.assert_awaited_once()

    async def test_button_does_not_download_twice_but_can_retry(self):
        started, finish = asyncio.Event(), asyncio.Event()

        async def slow(**kwargs):
            started.set()
            await finish.wait()
            raise BotError(ErrorCode.INTERNAL_ERROR)

        self.download.side_effect = slow
        first = asyncio.create_task(self.choose())
        await started.wait()
        await self.press()
        self.assertEqual(self.download.await_count, 1)
        finish.set()
        await first
        self.assertEqual(self.bot.edit_message_text.await_args.kwargs['reply_markup'].inline_keyboard[0][0].text, '🔄')
        self.download.side_effect = None
        await self.press()
        self.assertEqual(self.download.await_count, 2)
        self.bot.edit_message_media.assert_awaited_once()

    async def test_description_follows_the_user_settings(self):
        self.download.return_value = {**VIDEO, 'title': 'About the video'}
        await self.choose()
        self.assertIn('About the video', self.bot.edit_message_media.await_args.kwargs['media'].caption)
        self.settings.services.tiktok.caption = False
        await self.choose()
        self.assertIsNone(self.bot.edit_message_media.await_args.kwargs['media'].caption)

    async def test_youtube_picks_a_free_format(self):
        import modules.services.youtube.handler as youtube
        options = [{'target_height': h, 'size_mb': mb} for h, mb in ((1080, 90), (720, 150), (480, 40), (360, 20))]
        full = AsyncMock(return_value=[MediaContent(MediaType.VIDEO)])
        with patch.object(links, 'cached_videos', AsyncMock(return_value=None)), \
             patch.object(youtube, 'cache_check', AsyncMock(return_value=None)), \
             patch.object(youtube, 'download_youtube_full', full), \
             patch.object(youtube, 'get_youtube_metadata', AsyncMock(return_value={'options': options})):
            await self.choose('https://youtu.be/abcdefghijk')
            self.assertEqual(full.await_args.kwargs['target_height'], 480)
            self.bot.edit_message_media.assert_awaited_once()
            del options[2:]
            await self.choose('https://youtu.be/abcdefghijk')
        full.assert_awaited_once()

    async def test_one_bad_file_does_not_hide_the_page(self):
        async def answer(results, **kwargs):
            if 'bad' in results:
                raise TelegramBadRequest(method=NS(), message='Bad Request: DOCUMENT_INVALID')
            return results
        query = NS(answer=AsyncMock(side_effect=answer))
        self.assertEqual(await inline._safe_answer_inline(query, ['bad', 'a', 'b', 'c']), ['b', 'c'])
        await inline._safe_answer_inline(query, [], i18n=self.i18n)
        self.assertEqual(query.answer.await_args.kwargs['button'].start_parameter, 'inline')

    async def test_file_sent_from_the_cache_by_telegram_is_counted(self):
        item = MediaContent(MediaType.VIDEO, telegram_file_id='file', title='cat')
        with patch.object(links, 'cache_check', AsyncMock(return_value=[item])):
            result = (await self.results(URL))[0]
        with patch.object(inline, 'log_download_event', AsyncMock()) as log:
            for result_id in (result.id, 'cached_0', 'cached_unknown:0', 'cached_apple_music:0_ab'):
                await inline.handle_chosen_inline_result(
                    ChosenInlineResult(result_id=result_id, from_user=User(id=5, is_bot=False, first_name='a'), query=URL),
                    self.db, self.i18n)
        self.assertEqual([call.args for call in log.await_args_list],
                         [(self.db, 5, Services.TIKTOK), (self.db, 5, Services.APPLE_MUSIC)])

    async def search(self, query, saves=(), tracks=(), memes=(), recents=(), copied=None):
        """Titles or file ids of the answer and the key of the button above it."""
        def rows(items, kind):
            return [NS(id=i, media_type=kind, telegram_file_id=f, label=f) for i, f in enumerate(items)]
        music = AsyncMock(return_value=[
            NS(telegram_file_id=f, cache_key=f, platform='spotify') for f in tracks])
        event = NS(query=query, from_user=NS(id=5), bot=self.bot, offset='', answer=AsyncMock())
        with patch.object(inline, 'search_user_saves', AsyncMock(return_value=rows(saves, 'gif'))), \
             patch.object(inline, 'search_public_saves', AsyncMock(return_value=rows(memes, 'photo'))), \
             patch.object(inline, 'search_cached_music', music), \
             patch.object(inline, 'get_recent_downloads', AsyncMock(return_value=[
                 {'file_id': f, 'media_type': 'video'} for f in recents])), \
             patch.object(inline, 'cache_get', AsyncMock(return_value=copied)):
            await inline.inline_main_handler(event, self.db, self.i18n)
        files = [next(v for k, v in r if k.endswith('_file_id')) for r in event.answer.await_args.args[0]]
        button = event.answer.await_args.kwargs['button']
        return files, button and button.text, music

    async def test_empty_query_shows_own_files_or_memes(self):
        copied = {'file_id': 'copy', 'media_type': 'photo'}
        files, button, _ = await self.search('', saves=['save', 'new'], memes=['meme'], recents=['new'], copied=copied)
        self.assertEqual((files, button), (['copy', 'new', 'save'], 'inline-btn-help'))
        self.assertEqual((await self.search('', memes=['meme']))[0], ['meme'])

    async def test_text_searches_everything(self):
        files, button, _ = await self.search('queen', saves=['save'], tracks=['song'], memes=['meme'])
        self.assertEqual((files, button), (['save', 'song', 'meme'], None))
        files, button, music = await self.search('qeen')
        self.assertEqual((files, button), ([], 'inline-btn-nothing'))
        self.assertEqual([c.kwargs.get('fuzzy', True) for c in music.await_args_list], [False, True])  # a typo is the last hope
        self.assertEqual((await self.search('qu', tracks=['song'], memes=['meme']))[0], ['meme'])
        self.assertEqual((await self.search('#music queen', tracks=['song'], memes=['meme']))[0], ['song'])
