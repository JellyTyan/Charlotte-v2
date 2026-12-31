"""Links are found anywhere in a message, and settings apply to every address of a service."""
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

import middlewares.service_block as block
from aiogram.types import Chat, Message, User
from middlewares.service_block import SERVICES, ServiceBlockMiddleware
from models.settings import ChatSettingsJson, UserSettingsJson
from modules.services.router import service_router

LINKS = {
    'tiktok': 'https://vt.tiktok.com/abc', 'pinterest': 'https://pin.it/abc', 'reddit': 'https://redd.it/abc',
    'soundcloud': 'https://on.soundcloud.com/abc', 'spotify': 'https://spotify.link/abc',
    'twitter': 'https://fxtwitter.com/a/status/1', 'deezer': 'https://deezer.page.link/abc',
    'instagram': 'https://www.instagram.com/some.user/p/abc/', 'youtube': 'https://m.youtube.com/watch?app=desktop&v=abc',
}


class ServiceLinksTests(unittest.IsolatedAsyncioTestCase):
    async def feed(self, text, *, chat_id=1, settings=None, blocked=()):
        """Service whose handler was called, or None."""
        message = Message(message_id=1, date=0, text=text, chat=Chat(id=chat_id, type='private' if chat_id > 0 else 'supergroup'),
                          from_user=User(id=1, is_bot=False, first_name='a')).as_(AsyncMock())
        called = []
        with patch.object(block, 'get_global_settings', AsyncMock(return_value={'blocked_services': list(blocked)})), \
             patch.object(block, 'get_user_settings', AsyncMock(return_value=settings or UserSettingsJson())), \
             patch.object(block, 'get_chat_settings', AsyncMock(return_value=settings or ChatSettingsJson())), \
             patch.object(block, 'bot_can_post', AsyncMock(return_value=True)):
            handlers = [(r.name, r.message.handlers[0]) for r in service_router.sub_routers]
            originals = [h.callback for _, h in handlers]
            try:
                for name, handler in handlers:
                    async def fake(event, name=name, **kwargs):
                        called.append(name)
                    handler.callback = fake
                    handler.varkw = True
                await service_router.propagate_event('message', message, db_session=NS(commit=AsyncMock()))
            finally:
                for (_, handler), original in zip(handlers, originals, strict=True):
                    handler.callback = original
        return called[0] if called else None

    def test_every_router_can_be_blocked(self):
        self.assertEqual(set(SERVICES), {r.name for r in service_router.sub_routers})

    async def test_link_inside_text_follows_the_setting(self):
        only_links = UserSettingsJson()
        only_links.profile.detect_links_anywhere = False
        for service, link in LINKS.items():
            self.assertEqual(await self.feed(f'look at this {link}'), service)
            self.assertIsNone(await self.feed(f'look at this {link}', settings=only_links))
            self.assertEqual(await self.feed(link, settings=only_links), service)

    async def test_blocks_cover_short_links(self):
        for service, link in LINKS.items():
            self.assertIsNone(await self.feed(link, blocked=[service]), link)
            chat = ChatSettingsJson()
            chat.profile.blocked_services = {service}
            self.assertIsNone(await self.feed(link, chat_id=-5, settings=chat), link)

    async def test_artists_only_in_private_chats(self):
        for service, link in (('spotify', 'https://open.spotify.com/intl-de/artist/abc'), ('deezer', 'https://www.deezer.com/en/artist/27'),
                              ('applemusic', 'https://music.apple.com/us/artist/daft-punk/5468295'), ('deezer', 'https://deezer.com/artist/27')):
            self.assertEqual(await self.feed(link), service)
            self.assertIsNone(await self.feed(link, chat_id=-5), link)
            self.assertEqual(await self.feed(link.replace('artist', 'album'), chat_id=-5), service)

    async def test_plain_text_and_unsupported_links_are_ignored(self):
        for text in ('hello', 'https://example.com/p/abc', 'https://www.youtube.com/live/abcdefghijk'):
            self.assertIsNone(await self.feed(text))
