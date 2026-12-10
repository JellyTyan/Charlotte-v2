import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from aiogram.types import Audio, Message, PhotoSize, Video

from utils.recent_downloads import (
    extract_media_from_message,
    get_recent_downloads,
    push_recent_download,
)


class TestRecentDownloads(unittest.IsolatedAsyncioTestCase):
    def test_extract_media_video(self):
        msg = MagicMock(spec=Message)
        msg.video = MagicMock(spec=Video, file_id="vid_123", file_name="cool_video.mp4")
        msg.animation = None
        msg.photo = None
        msg.audio = None
        msg.voice = None
        msg.video_note = None
        msg.document = None

        fid, mtype, title = extract_media_from_message(msg)
        self.assertEqual(fid, "vid_123")
        self.assertEqual(mtype, "video")
        self.assertEqual(title, "cool_video.mp4")

    def test_extract_media_photo(self):
        msg = MagicMock(spec=Message)
        msg.video = None
        msg.animation = None
        photo_mock = MagicMock(spec=PhotoSize, file_id="photo_999")
        msg.photo = [photo_mock]
        msg.audio = None
        msg.voice = None
        msg.video_note = None
        msg.document = None

        fid, mtype, title = extract_media_from_message(msg)
        self.assertEqual(fid, "photo_999")
        self.assertEqual(mtype, "photo")
        self.assertIsNone(title)

    def test_extract_media_audio(self):
        msg = MagicMock(spec=Message)
        msg.video = None
        msg.animation = None
        msg.photo = None
        msg.audio = MagicMock(spec=Audio, file_id="audio_456", title="Song", performer="Artist")
        msg.voice = None
        msg.video_note = None
        msg.document = None

        fid, mtype, title = extract_media_from_message(msg)
        self.assertEqual(fid, "audio_456")
        self.assertEqual(mtype, "audio")
        self.assertEqual(title, "Artist - Song")

    @patch("utils.recent_downloads.r_module")
    async def test_push_and_get_recent_downloads(self, mock_r_module):
        mock_redis = AsyncMock()
        mock_r_module.redis_client = mock_redis

        # Audio should be ignored
        await push_recent_download(12345, "audio_id", "audio", "Some Song")
        mock_redis.pipeline.assert_not_called()

        # Visual media should be stored
        mock_redis.lrange = AsyncMock(return_value=[])
        pipe_mock = MagicMock()
        pipe_mock.delete = MagicMock()
        pipe_mock.rpush = MagicMock()
        pipe_mock.expire = MagicMock()
        pipe_mock.execute = AsyncMock()
        mock_redis.pipeline = MagicMock(return_value=pipe_mock)

        await push_recent_download(12345, "vid_123", "video", "Funny Video")
        pipe_mock.delete.assert_called_once_with("recent:12345")
        pipe_mock.expire.assert_called_once_with("recent:12345", 12 * 3600)
        pipe_mock.execute.assert_awaited_once()

    @patch("utils.recent_downloads.r_module")
    async def test_get_recent_downloads_parsing(self, mock_r_module):
        mock_redis = AsyncMock()
        mock_r_module.redis_client = mock_redis
        mock_redis.lrange.return_value = [
            '{"file_id": "vid_1", "media_type": "video", "title": "Vid 1"}',
            '{"file_id": "photo_2", "media_type": "photo", "title": "Photo 2"}',
        ]

        items = await get_recent_downloads(12345, limit=5)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["file_id"], "vid_1")
        self.assertEqual(items[1]["media_type"], "photo")


if __name__ == "__main__":
    unittest.main()
