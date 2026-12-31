"""Tips: private chats only, one a day, each once, switched off by the user, never breaking a download."""
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch

import handlers.settings as settings_handlers
from models.settings import UserSettingsJson
from utils import tips


class Redis:
    def __init__(self):
        self.data = {}

    async def set(self, key, value, ex, nx):
        return None if key in self.data else self.data.setdefault(key, value)

    async def sadd(self, key, value):
        self.data.setdefault(key, set()).add(value)

    async def smembers(self, key):
        return self.data.get(key, set())


class TipsTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.redis = Redis()
        self.settings = UserSettingsJson()
        self.sponsor = self.saves = False
        self.delete = Mock()
        self.i18n = NS(get=lambda key, **kw: key)
        for target in (patch.object(tips.redis_module, 'redis_client', self.redis),
                       patch.object(tips, '_user', self.user), patch.object(tips, 'delete_later', self.delete)):
            target.start()
            self.addCleanup(target.stop)

    async def user(self, user_id, service):
        return tips.User(self.settings, service, self.sponsor, self.saves)

    def message(self, chat_id=5):
        return NS(chat=NS(id=chat_id), from_user=NS(id=5), answer=AsyncMock(return_value='sent'),
                  bot=NS(me=AsyncMock(return_value=NS(username='bot'))))

    async def shown(self, message, service='tiktok'):
        await tips.maybe_tip(message, 5, self.i18n, service)
        return [call.args[0].removeprefix('💡 tip-') for call in message.answer.await_args_list]

    async def all_for(self, service):
        self.redis.data.clear()
        message = self.message()
        for _ in range(20):
            self.redis.data.pop('tips:wait:5', None)
            texts = await self.shown(message, service)
        return texts

    async def test_one_a_day(self):
        message = self.message()
        self.assertEqual(await self.shown(message), ['share'])
        self.assertEqual(await self.shown(message), ['share'])
        self.delete.assert_called_once_with('sent', 60)

    async def test_tips_fit_the_service_and_the_person(self):
        common = ['save', 'groups', 'report', 'silent']
        self.assertEqual(await self.all_for('tiktok'), ['share', 'caption', *common])
        self.assertEqual(await self.all_for('soundcloud'), ['playlist', 'cancel', 'covers', *common])
        self.assertEqual(await self.all_for('youtube'), ['share', 'yt-audio', 'yt-quality', 'caption', *common])
        self.sponsor = self.saves = True
        self.settings.services.spotify.lossless = self.settings.services.pixiv.raw = True
        self.settings.profile.notifications = False
        self.assertIn('yt-trim', await self.all_for('youtube'))
        self.assertEqual(await self.all_for('spotify'), ['playlist', 'cancel', 'covers', 'groups', 'report'])
        self.assertNotIn('raw', await self.all_for('pixiv'))
        self.assertEqual({t for tip in tips.TIPS for t in tip.services or ()} - set(type(self.settings.services).model_fields), set())

    async def test_groups_and_switched_off(self):
        self.assertEqual(await self.shown(self.message(chat_id=-1)), [])
        self.settings.profile.tips = False
        self.assertEqual(await self.shown(self.message()), [])

    async def test_failure_is_silent_and_errors_give_no_tip(self):
        message = self.message()
        message.answer.side_effect = RuntimeError
        self.assertEqual(await tips.TipsMiddleware('tiktok')(AsyncMock(return_value='done'), message, {'i18n': self.i18n}), 'done')
        with patch.object(tips, 'maybe_tip', AsyncMock()) as tip, self.assertRaises(ValueError):
            await tips.TipsMiddleware('tiktok')(AsyncMock(side_effect=ValueError), message, {'i18n': self.i18n})
        tip.assert_not_awaited()

    async def test_no_tip_when_a_playlist_is_only_followed(self):
        with patch.object(tips, 'maybe_tip', AsyncMock()) as tip:
            following = tips.instead_of_download.set(AsyncMock())
            await tips.TipsMiddleware('spotify')(AsyncMock(), self.message(), {'i18n': self.i18n})
            tip.assert_not_awaited()
            tips.instead_of_download.reset(following)
            await tips.TipsMiddleware('spotify')(AsyncMock(), self.message(), {'i18n': self.i18n})
            tip.assert_awaited_once()

    async def test_off_button(self):
        user, save = UserSettingsJson(), AsyncMock()
        callback = NS(from_user=NS(id=5), message=None, answer=AsyncMock())
        with patch.object(settings_handlers, 'get_settings_obj', AsyncMock(return_value=(user, False))), \
             patch.object(settings_handlers, 'save_settings_obj', save):
            await settings_handlers.tips_off(callback, self.i18n, None)
        self.assertFalse(save.await_args.args[3].profile.tips)
