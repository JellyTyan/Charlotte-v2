import unittest
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, patch

from models.errors import BotError, ErrorCode
from models.media_cache import CacheMetadata, MediaCacheDTO
from senders.media_cache import MediaCache
from tasks import music_refresh


class MusicRefreshTests(unittest.IsolatedAsyncioTestCase):
    async def test_track_is_uploaded_and_replaced(self):
        """autospec: fails when the cache methods the refresh relies on are renamed again."""
        row = MediaCacheDTO(cache_key='QZ9Y21761517:default', platform='deezer', media_type='audio', telegram_file_id='old',
                            data=CacheMetadata(title='Song', author='Artist', duration=181))
        track = {'audio_path': '/t/a.mp3', 'small_cover_path': '/t/s.jpg', 'large_cover_path': '/t/l.jpg'}

        async def dump(_self, _bot, content, as_document=False):
            content[0].telegram_file_id = 'new'
            return True

        @asynccontextmanager
        async def session():
            yield 'db'

        with patch.object(music_refresh.task_manager, 'run_media_download', AsyncMock(return_value=track)) as download, \
                patch.object(MediaCache, 'dump', autospec=True, side_effect=dump), \
                patch.object(MediaCache, 'save', autospec=True) as save, \
                patch.object(music_refresh, 'delete_files', AsyncMock()) as delete, \
                patch.object(music_refresh.database_manager, 'async_session', session):
            await music_refresh.refresh_one(None, None, row)
        self.assertEqual(download.call_args.kwargs['payload']['isrc'], 'QZ9Y21761517')
        self.assertEqual(download.call_args.kwargs['payload']['search_query'], 'Artist - Song')
        _, content, key, platform, *_ = save.call_args.args
        self.assertEqual((content[0].telegram_file_id, key, platform), ('new', row.cache_key, 'deezer'))
        delete.assert_awaited_once()

    async def test_pass_adds_copies_and_forgives_a_missing_source(self):
        def row(isrc, quality='default'):
            return MediaCacheDTO(cache_key=f'{isrc}:{quality}', platform='spotify', media_type='audio', data=CacheMetadata(title='T', author='A'))

        both = ['default', 'lossless']
        rows = [(9, row('OLD'), both), (8, row('FRESH'), ['lossless']), (7, row('ABSENT'), ['lossless']),
                (6, row('FLAC', 'lossless'), ['lossless', 'default']), (5, row('BROKEN'), both), (4, row('NOSOURCE'), both), None]
        asked = []

        async def refresh_one(_bot, _http, row, quality):
            asked.append((row.cache_key, quality))
            isrc = row.cache_key.split(':')[0]
            if isrc == 'ABSENT' or (isrc, quality) == ('FLAC', 'default'):
                raise BotError(code=ErrorCode.NOT_FOUND)
            if isrc == 'BROKEN':
                raise BotError(code=ErrorCode.INTERNAL_ERROR)
            if isrc == 'NOSOURCE' and quality == 'lossless':
                raise BotError(code=ErrorCode.NOT_SUPPORTED)

        with patch.object(music_refresh, '_next', AsyncMock(side_effect=rows)) as next_row, \
                patch.object(music_refresh, 'refresh_one', refresh_one), patch.object(music_refresh, '_mark', AsyncMock()) as mark, \
                patch.object(music_refresh.asyncio, 'sleep', AsyncMock()):
            await music_refresh._pass(None, None, 'since')
        self.assertEqual(asked, [('OLD:default', 'default'), ('OLD:default', 'lossless'), ('FRESH:default', 'lossless'), ('ABSENT:default', 'lossless'),
                                 ('FLAC:lossless', 'lossless'), ('FLAC:lossless', 'default'), ('BROKEN:default', 'default'), ('BROKEN:default', 'lossless'),
                                 ('NOSOURCE:default', 'default'), ('NOSOURCE:default', 'lossless')])
        # a new copy, a broken download and an engine without the source leave no mark
        self.assertEqual([(c.args[0], list(c.args[1]) if len(c.args) > 1 else None, c.kwargs.get('refreshed', True)) for c in mark.await_args_list],
                         [('OLD:default', None, True), ('ABSENT:default', ['no_lossless'], False), ('FLAC:lossless', None, True), ('FLAC:lossless', ['no_default'], False), ('NOSOURCE:default', None, True)])
        self.assertEqual([c.args[2] for c in next_row.await_args_list], [True] * 6 + [False])

    async def test_only_ordinary_failures_pause_the_pass(self):
        for quality, pauses in (('lossless', 0), ('default', 1)):
            row = MediaCacheDTO(cache_key='X:default', platform='spotify', media_type='audio', data=CacheMetadata(title='T', author='A'))
            with patch.object(music_refresh, '_next', AsyncMock(side_effect=[(9, row, [quality])] * 6 + [None])), \
                    patch.object(music_refresh, 'refresh_one', AsyncMock(side_effect=BotError(code=ErrorCode.INTERNAL_ERROR))), \
                    patch.object(music_refresh.asyncio, 'sleep', AsyncMock()) as sleep:
                await music_refresh._pass(None, None, 'since')
            self.assertEqual([c.args[0] for c in sleep.await_args_list].count(3600), pauses, quality)
