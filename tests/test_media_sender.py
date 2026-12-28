"""Stage 4.2 regression tests; isolate Telegram, Redis and DB I/O.

The fake Telegram boundary checks the arguments and orchestration, not the
Aiogram implementation itself. No bot token or running services are needed.
"""
import asyncio
import importlib
import sys
import tempfile
import unittest
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch

from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.media_cache import CacheMetadata
from models.settings import UserSettingsJson
from test_stage1 import ROOT, module, patched_modules, load


class ApiError(Exception):
    @property
    def message(self):
        return str(self)


class BadRequest(ApiError):
    pass


class RetryAfter(ApiError):
    retry_after = 2


class Group:
    def __init__(self):
        self.items = []
        self.caption = None

    def _add(self, kind, **kwargs):
        self.items.append(NS(type=kind, caption=None, **kwargs))

    def add_photo(self, **kwargs):
        self._add('photo', **kwargs)

    def add_video(self, **kwargs):
        self._add('video', **kwargs)

    def add_document(self, **kwargs):
        self._add('document', **kwargs)

    def build(self):
        self.items[0].caption = self.caption
        return self.items


@asynccontextmanager
async def action(**kwargs):
    yield


class Action:
    def __new__(cls, **kwargs):
        return action(**kwargs)

    upload_video = staticmethod(action)
    upload_photo = staticmethod(action)
    upload_voice = staticmethod(action)


class FSInputFile:
    def __init__(self, path):
        self.path = path


class BufferedInputFile:
    def __init__(self, data, filename):
        self.data, self.filename = data, filename


def sent(kind='photo', file_id='sent', message_id=1):
    result = NS(photo=None, video=None, document=None, audio=None, animation=None,
                message_id=message_id, chat=NS(id=42))
    value = NS(file_id=file_id, thumbnail=None)
    setattr(result, kind, [value] if kind == 'photo' else value)
    return result


def load_senders():
    types = NS(Message=object, InputFile=object, FSInputFile=FSInputFile,
               BufferedInputFile=BufferedInputFile, InlineKeyboardMarkup=NS,
               InlineKeyboardButton=NS)
    config = NS(TELEGRAM_LOCAL=False, DUMP_CHANNEL_ID=-100)
    utils = module('utils', __path__=[], delete_files=AsyncMock(),
                   translate_text=AsyncMock(return_value='translated'),
                   safe_truncate_html=lambda text, limit: text[:limit])
    cache = module('storage.cache.redis_client', redis_client=None, cache_set=AsyncMock())
    db_media = module('storage.db.repositories.media', get_media_cache=AsyncMock(return_value=None),
                      upsert_media_cache=AsyncMock(), delete_media_cache=AsyncMock())
    db_settings = module('storage.db.repositories.settings', get_user_settings=AsyncMock(),
                         get_chat_settings=AsyncMock())
    paths = load('stage42_paths', 'utils/media_paths.py', {})
    names = ('captions', 'media_content', 'media_files', 'retry', 'telegram_sender',
             'media_cache', 'dump_queue', 'dm_fallback', 'delivery_events', 'media_sender')
    replacements = {
        'senders': module('senders', __path__=[str(ROOT / 'senders')]),
        **{'senders.' + name: None for name in names},
        'aiogram': module('aiogram', types=types, Bot=object),
        'aiogram.exceptions': module('aiogram.exceptions', TelegramBadRequest=BadRequest,
                                     TelegramForbiddenError=type('Forbidden', (ApiError,), {}),
                                     TelegramRetryAfter=RetryAfter, TelegramAPIError=ApiError,
                                     TelegramEntityTooLarge=type('TooLarge', (ApiError,), {}),
                                     TelegramNetworkError=type('NetworkError', (ApiError,), {})),
        'aiogram.utils.chat_action': module('aiogram.utils.chat_action', ChatActionSender=Action),
        # Also support applying the separate safe-chat-action patch before this stage.
        'utils.chat_action': module('utils.chat_action', ChatActionSender=Action),
        'aiogram.utils.media_group': module('aiogram.utils.media_group', MediaGroupBuilder=Group),
        'core.config': module('core.config', Config=NS(instance=lambda: config)),
        'core.metrics': module('core.metrics', metrics=NS(observe=Mock())),
        'utils': utils, 'utils.media_paths': paths,
        'storage.cache': module('storage.cache', redis_client=cache),
        'storage.cache.redis_client': cache,
        'storage.db.repositories.media': db_media,
        'storage.db.repositories.settings': db_settings,
        'utils.statistics_helper': module('utils.statistics_helper', log_download_event=AsyncMock()),
    }
    with patched_modules(replacements):
        for name in names:
            sys.modules.pop('senders.' + name)
        modules = {name: importlib.import_module('senders.' + name) for name in names}
    return NS(**modules, config=config, redis=cache)


m = load_senders()


class HelperTests(unittest.IsolatedAsyncioTestCase):
    async def test_visual_caption_and_translation(self):
        settings = UserSettingsJson()
        settings.services.instagram.caption = True
        settings.services.instagram.translate_caption = True
        settings.profile.title_language = 'ru'
        translate = AsyncMock(return_value='translated')
        with patch.object(m.captions, 'translate_text', translate):
            value = await m.captions.build_visual_caption('original', settings.services.instagram, settings, True)
            self.assertEqual(value, 'translated\n\n' + m.captions.AD_TEXT)
            translate.assert_awaited_once_with('original', 'ru')
            self.assertEqual(await m.captions.build_visual_caption('original', None, settings, False), '')

    async def test_file_selection_and_cleanup_order(self):
        item = MediaContent(MediaType.PHOTO, content=b'raw', optimized_content=b'optimized', filename='a.jpg',
                            telegram_file_id='photo', telegram_document_file_id='document')
        self.assertEqual(m.media_files.get_input_media(item), 'photo')
        self.assertEqual(m.media_files.get_input_media(item, True), 'document')
        item.telegram_file_id = item.telegram_document_file_id = None
        self.assertEqual(m.media_files.get_input_media(item).data, b'optimized')
        self.assertEqual(m.media_files.get_input_media(item, True).data, b'raw')
        item.path, item.optimized_path, item.cover, item.full_cover = map(Path, ('a', 'b', 'c', 'd'))
        lifecycle = m.media_files.FileLifecycle()
        lifecycle.collect([item])
        delete = AsyncMock(side_effect=lambda paths: self.assertEqual(paths, list(map(Path, ('a', 'b', 'c', 'd')))))
        with patch.object(m.media_files, 'delete_files', delete):
            await lifecycle.cleanup()
            await lifecycle.cleanup()
        delete.assert_awaited_once()

    async def test_size_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'large'
            with path.open('wb') as f:
                f.truncate(51 * 1024 * 1024)
            item = MediaContent(MediaType.VIDEO, path=path)
            with self.assertRaises(BotError) as ctx:
                m.media_files.check_file_size(item)
            self.assertEqual(ctx.exception.code, ErrorCode.LARGE_FILE)
            with patch.object(m.media_files, '_IS_LOCAL_API', True):
                m.media_files.check_file_size(item)

    async def test_retry_timeout_and_floodwait(self):
        sender = m.telegram_sender.TelegramSender(Action)
        call = AsyncMock(side_effect=[RetryAfter('flood'), 'ok'])
        with patch.object(m.retry.asyncio, 'sleep', AsyncMock()) as sleep:
            self.assertEqual(await sender.safe_send(NS(send=call), 'send', text='test'), 'ok')
            sleep.assert_awaited_once_with(2)
        self.assertEqual(call.await_count, 2)
        self.assertEqual(call.await_args.kwargs, {'text': 'test', 'request_timeout': 600})


class TelegramTests(unittest.IsolatedAsyncioTestCase):
    async def test_group_chunks_and_caption_only_on_first(self):
        sender = m.telegram_sender.TelegramSender(Action)
        settings = UserSettingsJson()
        settings.services.instagram.caption = True
        items = [MediaContent(MediaType.PHOTO, telegram_file_id=f'old-{i}') for i in range(11)]
        send = AsyncMock(side_effect=[[sent(file_id=f'new-{i}') for i in range(10)], [sent(file_id='new-10')]])
        message = NS(bot=object(), chat=NS(id=42), answer_media_group=send)
        result = await sender.send_media_group(message, items, 'caption', settings, 'instagram', False, True)
        self.assertEqual(len(result), 11)
        first, second = [c.kwargs for c in send.await_args_list]
        self.assertEqual([len(first['media']), len(second['media'])], [10, 1])
        self.assertEqual(first['media'][0].caption, 'caption')
        self.assertIsNone(second['media'][0].caption)
        self.assertTrue(first['disable_notification'])
        self.assertEqual([item.telegram_file_id for item in items], [f'new-{i}' for i in range(11)])

    async def test_photo_document_fallback(self):
        sender = m.telegram_sender.TelegramSender(Action)
        settings = UserSettingsJson()
        item = MediaContent(MediaType.PHOTO, telegram_file_id='photo', telegram_document_file_id='raw')
        send = AsyncMock(side_effect=[BadRequest('PHOTO_INVALID_DIMENSIONS'), [sent('document')]])
        result = await sender.send_media_group(NS(bot=object(), chat=NS(id=1), answer_media_group=send),
                                               [item], None, settings)
        self.assertEqual(len(result), 1)
        first, second = [c.kwargs['media'][0] for c in send.await_args_list]
        self.assertEqual((first.type, second.type, second.media), ('photo', 'document', 'raw'))
        self.assertEqual(first.caption, second.caption)

    async def test_only_the_refused_photo_becomes_a_file(self):
        sender = m.telegram_sender.TelegramSender(Action)
        photos = [MediaContent(MediaType.PHOTO, content=str(i).encode(), filename=f'{i}.jpg') for i in range(3)]
        bot = NS(send_document=AsyncMock(side_effect=[sent('document', f'd{i}') for i in range(3)]),
                 send_photo=AsyncMock(side_effect=[sent(file_id='p0'), BadRequest('PHOTO_INVALID_DIMENSIONS'), sent(file_id='p2')]))
        settings = UserSettingsJson()
        settings.services.tiktok.caption = True

        async def answer(media, **kwargs):
            if media[0].type == 'photo' and any(getattr(x.media, 'data', None) == b'1' for x in media):
                raise BadRequest('failed to send message #2 with the error message "PHOTO_INVALID_DIMENSIONS"')
            return [sent(x.type, f'{x.type}-{i}') for i, x in enumerate(media)]

        async def albums():
            send = AsyncMock(side_effect=answer)
            result = await sender.send_media_group(NS(bot=object(), chat=NS(id=1), answer_media_group=send),
                                                   photos, 'text', settings, 'tiktok', False)
            self.assertEqual(len(result), 3)
            return [([x.type for x in c.kwargs['media']], c.kwargs['media'][0].caption) for c in send.await_args_list]

        # no cache channel: the refusal comes from the album itself
        delivered = [(['photo', 'photo'], 'text'), (['document'], None)]
        self.assertEqual(await albums(), [(['photo'] * 3, 'text'), *delivered])
        # with the channel the photo is known to be refused before the album is sent
        for photo in photos:
            photo.telegram_file_id = photo.telegram_document_file_id = None
        self.assertTrue(await m.media_cache.MediaCache(sender).dump(bot, photos))
        self.assertEqual([(p.telegram_file_id, p.telegram_document_file_id) for p in photos],
                         [('p0', None), (None, 'd0'), ('p2', None)])
        self.assertEqual(await albums(), delivered)

    async def test_audio_cover_and_notifications(self):
        sender = m.telegram_sender.TelegramSender(Action)
        settings = UserSettingsJson()
        settings.services.spotify.send_covers = True
        item = MediaContent(MediaType.AUDIO, telegram_file_id='audio', full_cover_file_id='cover')
        message = NS(answer_audio=AsyncMock(return_value=sent('audio', 'new-audio')),
                     answer_document=AsyncMock(return_value=sent('document', 'new-cover')))
        result = await sender.send_audio(message, item, settings, 'spotify', 'not audio caption', False, True)
        self.assertEqual(result.audio.file_id, 'new-audio')
        self.assertEqual(item.full_cover_file_id, 'new-cover')
        self.assertIsNone(message.answer_audio.await_args.kwargs['caption'])
        self.assertTrue(message.answer_document.await_args.kwargs['disable_notification'])

    async def test_cache_merge_keeps_existing_file_ids(self):
        cache = m.media_cache.MediaCache(m.telegram_sender.TelegramSender(Action))
        existing = NS(telegram_file_id='old-photo', telegram_document_file_id='old-raw',
                      data=CacheMetadata(cover='old-cover'))
        item = MediaContent(MediaType.PHOTO, telegram_document_file_id='new-raw')
        upsert = AsyncMock()
        with patch.object(m.media_cache, 'get_media_cache', AsyncMock(return_value=existing)), \
             patch.object(m.media_cache, 'upsert_media_cache', upsert):
            await cache.save([item], 'key', 'instagram', 'caption', object())
        dto = upsert.await_args.args[1]
        self.assertEqual((dto.telegram_file_id, dto.telegram_document_file_id, dto.data.cover),
                         ('old-photo', 'new-raw', 'old-cover'))

    async def test_dump_channel_uploads_only_the_wanted_format(self):
        cache = m.media_cache.MediaCache(m.telegram_sender.TelegramSender(Action))
        item = MediaContent(MediaType.PHOTO, content=b'photo', filename='a.jpg')
        original = MediaContent(MediaType.PHOTO, content=b'photo', filename='a.jpg')
        bot = NS(send_photo=AsyncMock(return_value=sent('photo', 'p')),
                 send_document=AsyncMock(return_value=sent('document', 'd')))
        self.assertTrue(await cache.dump(bot, [item]))
        bot.send_document.assert_not_awaited()
        self.assertTrue(await cache.dump(bot, [original], as_document=True))
        bot.send_photo.assert_awaited_once()
        self.assertEqual((item.telegram_file_id, item.telegram_document_file_id), ('p', None))
        self.assertEqual((original.telegram_file_id, original.telegram_document_file_id), (None, 'd'))
        self.assertEqual(bot.send_photo.await_args.kwargs['chat_id'], -100)
        self.assertTrue(bot.send_document.await_args.kwargs['disable_content_type_detection'])

    async def test_gif_raw_path_and_caption(self):
        sender = m.telegram_sender.TelegramSender(Action)
        item = MediaContent(MediaType.GIF, telegram_document_file_id='raw', as_document=True)
        settings = UserSettingsJson()
        settings.services.instagram.caption = True
        message = NS(bot=object(), chat=NS(id=42), answer_document=AsyncMock(return_value=sent('document', 'new')))
        await sender.send_gif(message, item, settings, 'instagram', 'caption', False)
        self.assertEqual(item.telegram_document_file_id, 'new')
        self.assertEqual(message.answer_document.await_args.kwargs['caption'], 'caption')
        self.assertEqual(message.answer_document.await_args.kwargs['document'], 'raw')

    async def test_dm_payload_excludes_local_paths(self):
        item = MediaContent(MediaType.PHOTO, telegram_file_id='photo', path=Path('local.jpg'), content=b'bytes')
        message = NS(chat=NS(id=42), bot=NS(me=AsyncMock(return_value=NS(username='bot'))), reply=AsyncMock())
        store = AsyncMock()
        with patched_modules({'utils.progress': module('utils.progress', current_context=NS(get=lambda: None))}), \
             patch.object(m.dm_fallback, 'cache_set', store):
            self.assertTrue(await m.dm_fallback.offer_dm(message, [item, MediaContent(MediaType.VIDEO)], 'instagram'))
        key, payload = store.await_args.args
        self.assertTrue(key.startswith('dm:'))
        self.assertEqual(store.await_args.kwargs['ttl'], 48 * 3600)
        self.assertEqual(len(payload['items']), 1)
        self.assertEqual(payload['items'][0]['telegram_file_id'], 'photo')
        self.assertNotIn('path', payload['items'][0])
        self.assertNotIn('content', payload['items'][0])
        self.assertEqual(message.reply.await_args.kwargs['reply_markup'].inline_keyboard[0][0].url,
                         'https://t.me/bot?start=dm_' + key[3:])

    async def test_history_records_context_and_limits_recent_items(self):
        context, recent = AsyncMock(), AsyncMock()
        extract = Mock(side_effect=[('one', 'photo', None), ('two', 'video', 'title')])
        with patched_modules({
            'utils.message_context': module('utils.message_context', save_message_context=context),
            'utils.recent_downloads': module('utils.recent_downloads', extract_media_from_message=extract, push_recent_download=recent),
        }):
            await m.delivery_events.record_message_history(NS(from_user=NS(id=42), text='url'),
                                                           [sent(message_id=i) for i in range(3)], 'key', 'instagram', 'caption')
        self.assertEqual(context.await_count, 3)
        self.assertEqual(recent.await_count, 2)
        self.assertEqual(recent.await_args_list[0].kwargs['title'], 'caption')
        self.assertEqual(recent.await_args_list[1].kwargs['title'], 'title')


class DeliveryTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.sender = m.media_sender.MediaSender()
        self.sender._cache.dump = AsyncMock(return_value=True)
        self.sender._cache.save = AsyncMock()
        self.sender._cache.keep_covers = AsyncMock()
        self.push = self.enterContext(patch.object(m.media_sender.dump_queue, 'push', AsyncMock()))
        self.sender._telegram.send_media_group = AsyncMock(return_value=[sent()])
        self.sender._files.cleanup = AsyncMock()
        self.message = NS(bot=object(), chat=NS(id=42), from_user=NS(id=42), text='url')
        self.items = [MediaContent(MediaType.PHOTO, telegram_file_id='cached')]
        self.history = self.enterContext(patch.object(m.media_sender, 'record_message_history', AsyncMock()))
        self.reaction = self.enterContext(patch.object(m.media_sender, 'apply_reaction', AsyncMock()))
        self.stats = self.enterContext(patch.object(m.media_sender, 'record_success', AsyncMock()))
        self.dm = self.enterContext(patch.object(m.media_sender, 'offer_dm', AsyncMock(return_value=True)))
        self.observe = self.enterContext(patch.object(m.media_sender.metrics, 'observe', Mock()))

    async def test_commit_and_paid_callback_order(self):
        order = []
        def track(name, result=None):
            async def call(*args, **kwargs):
                order.append(name)
                return result
            return call
        session = NS(commit=AsyncMock(side_effect=track('commit')))
        self.sender._cache.dump.side_effect = track('dump', True)
        self.sender._cache.save.side_effect = track('cache')
        self.push.side_effect = track('queue')
        self.sender._telegram.send_media_group.side_effect = track('send', [sent()])
        self.history.side_effect = track('history')
        self.reaction.side_effect = track('reaction')
        self.stats.side_effect = track('stats')
        self.sender._files.cleanup.side_effect = track('cleanup')
        with patch.object(m.media_sender, 'get_user_settings', AsyncMock(side_effect=track('settings', UserSettingsJson()))):
            await self.sender.send(self.message, self.items, service='instagram', cache_key='key',
                                   db_session=session, on_delivered=track('paid'))
        self.assertEqual(order, ['settings', 'commit', 'commit', 'send', 'paid',
                                 'history', 'reaction', 'cache', 'queue', 'stats', 'cleanup'])
        self.push.assert_awaited_once_with('key', [('photo', 'cached')])
        self.assertEqual(self.observe.call_args.kwargs, {'service': 'Instagram', 'outcome': 'delivered'})

    async def test_partial_paid_delivery_does_not_finalize(self):
        self.items.append(MediaContent(MediaType.PHOTO, telegram_file_id='other'))
        delivered = AsyncMock()
        with self.assertRaises(BotError) as ctx:
            await self.sender.send(self.message, self.items, on_delivered=delivered)
        self.assertEqual(ctx.exception.code, ErrorCode.SEND_ERROR)
        delivered.assert_not_awaited()
        self.history.assert_not_awaited()
        self.sender._files.cleanup.assert_awaited_once()
        self.assertEqual(self.observe.call_args.kwargs['outcome'], 'partial')

    async def test_dm_fallback_is_not_paid_delivery(self):
        self.sender._telegram.send_media_group.side_effect = BadRequest('not enough rights')
        await self.sender.send(self.message, self.items)
        self.sender._cache.dump.assert_awaited_once()  # nothing else gives the DM link its file_ids
        self.dm.assert_awaited_once()
        self.history.assert_not_awaited()
        self.assertEqual(self.observe.call_args.kwargs['outcome'], 'deferred_dm')
        self.dm.reset_mock()
        delivered = AsyncMock()
        with self.assertRaises(BotError) as ctx:
            await self.sender.send(self.message, self.items, on_delivered=delivered)
        self.assertEqual(ctx.exception.code, ErrorCode.NOT_ALLOWED)
        self.dm.assert_not_awaited()
        delivered.assert_not_awaited()

    async def test_cancellation_keeps_metric_and_cleanup(self):
        self.sender._telegram.send_media_group.side_effect = asyncio.CancelledError()
        with self.assertRaises(asyncio.CancelledError):
            await self.sender.send(self.message, self.items)
        self.sender._files.cleanup.assert_awaited_once()
        self.assertEqual(self.observe.call_args.kwargs['outcome'], 'cancelled')

    async def test_lost_file_is_forgotten_and_downloaded_again(self):
        self.sender.restore_format = AsyncMock(return_value=True)
        send = self.sender._telegram.send_media_group
        args = (self.message, self.items, 'instagram', NS(commit=AsyncMock()), 'key')
        with patch.object(m.media_sender, 'get_user_settings', AsyncMock(return_value=UserSettingsJson())), \
             patch.object(m.media_sender, 'delete_media_cache', AsyncMock()) as delete:
            self.assertTrue(await self.sender.send_cached(*args))
            self.push.assert_not_awaited()  # it is in the channel already
            send.side_effect = BotError(ErrorCode.SEND_ERROR, message='Bad Request: wrong file identifier/HTTP URL specified')
            self.assertFalse(await self.sender.send_cached(*args))
            delete.assert_awaited_once()
            send.side_effect = BotError(ErrorCode.SEND_ERROR, message='chat not found')
            with self.assertRaises(BotError):
                await self.sender.send_cached(*args)
            delete.assert_awaited_once()


    def test_saved_track_is_named_after_the_song(self):
        name = m.media_files.track_filename
        track = lambda title, performer='AC/DC', path='/t/media_music.flac': MediaContent(MediaType.AUDIO, path=Path(path), title=title, performer=performer)  # noqa: E731
        self.assertEqual(name(track('Who "Made" Who?')), 'AC DC - Who Made Who.flac')
        self.assertEqual(name(track('Пьяную\nдомой', None, '/t/media_music.mp3')), 'Пьяную домой.mp3')
        self.assertEqual(len(name(track('я' * 500))), 125)
        self.assertIsNone(name(track(None, None)))
        self.assertIsNone(name(MediaContent(MediaType.VIDEO, path=Path('/t/a.mp4'), title='x')))


if __name__ == '__main__':
    unittest.main()
