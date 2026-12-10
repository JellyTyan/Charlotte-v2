import unittest
from utils import extract_url
from modules.services.apple_music.handler import APPLE_REGEX
from modules.services.deezer.handler import DEEZER_REGEX
from modules.services.douyin.handler import DOUYIN_REGEX
from modules.services.instagram.handler import INSTAGRAM_REGEX
from modules.services.pinterest.handler import PINTEREST_REGEX
from modules.services.pixiv.handler import PIXIV_REGEX
from modules.services.reddit.handler import REDDIT_REGEX
from modules.services.soundcloud.handler import SOUNDCLOUD_REGEX
from modules.services.spotify.handler import SPOTIFY_REGEX
from modules.services.tiktok.handler import TIKTOK_REGEX
from modules.services.twitter.handler import TWITTER_REGEX
from modules.services.youtube.handler import YOUTUBE_REGEX
from modules.services.ytmusic.handler import YTMUSIC_REGEX


class TestUrlExtraction(unittest.TestCase):
    def test_extract_url_none_or_empty(self):
        self.assertIsNone(extract_url(r"https?://example\.com", None))
        self.assertIsNone(extract_url(r"https?://example\.com", ""))
        self.assertIsNone(extract_url(r"https?://example\.com", "just some text without urls"))

    def test_apple_music_extraction(self):
        target = "https://music.apple.com/us/album/nevermind/1440783617"
        self.assertEqual(extract_url(APPLE_REGEX, target), target)
        self.assertEqual(
            extract_url(APPLE_REGEX, f"@charlotte_bot {target}!"),
            target,
        )
        self.assertEqual(
            extract_url(APPLE_REGEX, f"Listen to this ({target}) in your car."),
            target,
        )

    def test_deezer_extraction(self):
        target = "https://www.deezer.com/us/track/3135556"
        self.assertEqual(extract_url(DEEZER_REGEX, target), target)
        self.assertEqual(
            extract_url(DEEZER_REGEX, f"Check this deezer track: {target} @charlotte_bot"),
            target,
        )

    def test_douyin_extraction(self):
        for target in (
            "https://v.douyin.com/6-4REuKtgMs/",
            "https://www.douyin.com/video/7666062712649596593",
            "https://www.douyin.com/note/7666062712649596593",
            "https://www.iesdouyin.com/share/video/7666062712649596593/",
        ):
            self.assertEqual(extract_url(DOUYIN_REGEX, target), target)
            self.assertEqual(
                extract_url(DOUYIN_REGEX, f"7.41 复制打开抖音，看看 {target} @charlotte_bot"),
                target,
            )
        for other in (
            "https://www.douyin.com/user/MS4wLjABAAAA",
            "https://www.douyin.com/",
            "https://www.douyin.com/search/cats",
        ):
            self.assertIsNone(extract_url(DOUYIN_REGEX, other))

    def test_instagram_extraction(self):
        target = "https://www.instagram.com/p/C1234567890/"
        self.assertEqual(extract_url(INSTAGRAM_REGEX, target), target)
        self.assertEqual(
            extract_url(INSTAGRAM_REGEX, f"Hey @charlotte_bot look at this reel: {target}"),
            target,
        )
        self.assertEqual(
            extract_url(INSTAGRAM_REGEX, f"Look: {target}."),
            target,
        )

    def test_pinterest_extraction(self):
        target = "https://pin.it/7abcdef"
        self.assertEqual(extract_url(PINTEREST_REGEX, target), target)
        self.assertEqual(
            extract_url(PINTEREST_REGEX, f"Pinterest pin: {target}!"),
            target,
        )

    def test_pixiv_extraction(self):
        target = "https://www.pixiv.net/artworks/12345678"
        self.assertEqual(extract_url(PIXIV_REGEX, target), target)
        self.assertEqual(
            extract_url(PIXIV_REGEX, f"Check art ({target})."),
            target,
        )

    def test_reddit_extraction(self):
        target = "https://www.reddit.com/r/technology/comments/123456/sample_title/"
        self.assertEqual(extract_url(REDDIT_REGEX, target), target)
        self.assertEqual(
            extract_url(REDDIT_REGEX, f"Look at reddit post: {target}!"),
            target,
        )

    def test_soundcloud_extraction(self):
        target = "https://soundcloud.com/artist-name/track-name"
        self.assertEqual(extract_url(SOUNDCLOUD_REGEX, target), target)
        self.assertEqual(
            extract_url(SOUNDCLOUD_REGEX, f"@charlotte_bot {target}!"),
            target,
        )

    def test_spotify_extraction(self):
        target = "https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT"
        self.assertEqual(extract_url(SPOTIFY_REGEX, target), target)
        self.assertEqual(
            extract_url(SPOTIFY_REGEX, f"Song on spotify: {target}?"),
            target,
        )

    def test_tiktok_extraction(self):
        target = "https://vm.tiktok.com/ZMxxxxxx/"
        self.assertEqual(extract_url(TIKTOK_REGEX, target), target)
        self.assertEqual(
            extract_url(TIKTOK_REGEX, f"Hilarious video: {target}, watch it!"),
            target,
        )
        self.assertEqual(
            extract_url(TIKTOK_REGEX, f"@charlotte_bot ({target})"),
            target,
        )

    def test_twitter_extraction(self):
        target = "https://x.com/user/status/1234567890123456789"
        self.assertEqual(extract_url(TWITTER_REGEX, target), target)
        self.assertEqual(
            extract_url(TWITTER_REGEX, f"Tweet: {target}!"),
            target,
        )

    def test_youtube_extraction(self):
        target = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        self.assertEqual(extract_url(YOUTUBE_REGEX, target), target)
        self.assertEqual(
            extract_url(YOUTUBE_REGEX, f"Check this video: {target} @charlotte_bot"),
            target,
        )

    def test_ytmusic_extraction(self):
        target = "https://music.youtube.com/watch?v=dQw4w9WgXcQ"
        self.assertEqual(extract_url(YTMUSIC_REGEX, target), target)
        self.assertEqual(
            extract_url(YTMUSIC_REGEX, f"YT Music song ({target})!"),
            target,
        )


if __name__ == "__main__":
    unittest.main()
