import unittest
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, patch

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
