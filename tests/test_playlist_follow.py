"""/playlists <link>: the usual service handlers read the playlist, but nothing is downloaded."""
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

from aiogram.types import Chat, Message, User

import middlewares.service_block as block
from handlers import playlists
from models.settings import UserSettingsJson
from modules.services import _music_collections as collections
from modules.services.spotify import handler as spotify

PLAYLIST = {'type': 'playlist', 'id': 'P', 'title': 'Mix <1>', 'author': 'a', 'track_count': 1,
            'tracks': [{'id': '1', 'isrc': 'I', 'artist': 'A', 'title': 'T'}]}


class FollowTests(unittest.IsolatedAsyncioTestCase):
    async def send(self, text, metadata=PLAYLIST, reply_to=None, watch_id=5, blocked=(), chat='private'):
        self.sent, self.added, self.read = [], AsyncMock(return_value=watch_id), AsyncMock(return_value=metadata)
        only_links = UserSettingsJson()
        only_links.profile.detect_links_anywhere = False  # must not hide a link after the command

        class Bot:
            id = 9

            async def __call__(bot, method, **kw):
                if hasattr(method, 'text'):
                    self.sent.append((method.text, method.reply_markup and method.reply_markup.inline_keyboard[0][0].callback_data))
                return AsyncMock()

            async def me(bot):
                return NS(username='bot')

        me, private = User(id=1, is_bot=False, first_name='a'), Chat(id=1, type=chat)
        bot = Bot()
        reply = reply_to and Message(message_id=1, date=0, chat=private, from_user=User(id=9, is_bot=True, first_name='b'), text=reply_to)
        message = Message(message_id=2, date=0, text=text, chat=private, from_user=me, reply_to_message=reply).as_(bot)
        i18n = NS(get=lambda key, **kw: key + (str(kw) if kw else ''), settings=NS(back=lambda: 'back'))
        with patch.object(block, 'get_global_settings', AsyncMock(return_value={'blocked_services': list(blocked)})), \
             patch.object(block, 'get_user_settings', AsyncMock(return_value=only_links)), \
             patch.object(spotify, 'get_user_settings', AsyncMock(return_value=only_links)), \
             patch.object(spotify, 'fetch_metadata', self.read), patch.object(playlists, 'add_watch', self.added), \
             patch.object(playlists, 'check_if_user_premium', AsyncMock(return_value=False)), \
             patch.object(playlists, 'list_watches', AsyncMock(return_value=[])), \
             patch.object(spotify, 'process_music_track', AsyncMock()) as download, \
             patch.object(collections, 'follow_button', AsyncMock()), \
             patch('utils.tips.maybe_tip', AsyncMock()):
            await playlists.router.propagate_event(
                'message', message, bot=bot, db_session=NS(commit=AsyncMock()), i18n=i18n, config=None, http_client=None, event_from_user=me)
        download.assert_not_awaited()
        self.assertIsNone(playlists.instead_of_download.get())
        return self.sent

    async def test_link_is_followed_without_a_download(self):
        link = 'https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M'
        for text, reply in ((f'/playlists {link}', None), (link, '➕ send me a link')):
            [(answer, button)] = await self.send(text, reply_to=reply)
            self.assertEqual((answer, button), ("watch-added{'title': 'Mix &lt;1&gt;', 'count': 1}", 'watch_off:5'))
            self.assertEqual(self.added.await_args.kwargs['seen'], ['1', 'I'])
            self.assertEqual(self.added.await_args.kwargs['url'], link)
        self.assertEqual(await self.send(link, reply_to='something else'), [])  # an ordinary link is not ours
        self.assertIn('watch-limit-free', (await self.send(f'/playlists {link}', watch_id=None))[0][0])

    async def test_everything_else_is_refused(self):
        self.assertEqual(await self.send('/playlists https://youtu.be/dQw4w9WgXcQ'), [('watch-not-playlist', None)])
        self.assertEqual(await self.send('/playlists https://open.spotify.com/track/1', {'type': 'song'}), [('watch-not-playlist', None)])
        self.added.assert_not_awaited()
        self.assertEqual((await self.send('/playlists'))[0], ("watch-list-empty{'limit': 3}", 'watch_add'))
        await self.send('/playlists https://open.spotify.com/playlist/1', blocked=['spotify'])
        self.read.assert_not_awaited()
        self.assertEqual(await self.send('/playlists', chat='group'), [])
