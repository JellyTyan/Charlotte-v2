"""Media classification and service-name mapping for delivery."""
from typing import List, Optional, Tuple

from models.media import MediaContent, MediaType
from models.service_list import Services


def parse_media(
    content: List[MediaContent]
) -> Tuple[
    List[MediaContent], List[MediaContent], List[MediaContent], Optional[str]
]:
    """Разбивает массив медиа на категории"""
    media, audio, gif, caption = [], [], [], None
    for item in content:
        if not caption:
            # Предпочитаем description (HTML-caption) над title (чистый текст)
            caption = item.description or item.title

        if item.type in (MediaType.PHOTO, MediaType.VIDEO):
            media.append(item)
        elif item.type == MediaType.AUDIO:
            audio.append(item)
        elif item.type == MediaType.GIF:
            gif.append(item)

    return media, audio, gif, caption


def get_service_enum(service_name: str) -> Optional[Services]:
    """Маппинг строкового названия сервиса в Services Enum"""
    mapping = {
        "youtube": Services.YOUTUBE,
        "ytmusic": Services.YTMUSIC,
        "reddit": Services.REDDIT,
        "tiktok": Services.TIKTOK,
        "douyin": Services.DOUYIN,
        "instagram": Services.INSTAGRAM,
        "pinterest": Services.PINTEREST,
        "twitter": Services.TWITTER,
        "spotify": Services.SPOTIFY,
        "soundcloud": Services.SOUNDCLOUD,
        "pixiv": Services.PIXIV,
        "deezer": Services.DEEZER,
        "apple_music": Services.APPLE_MUSIC,
        "applemusic": Services.APPLE_MUSIC,
    }
    return mapping.get(service_name.lower())
