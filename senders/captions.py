"""Build visual-media captions; the caller controls Telegram truncation."""
from typing import Optional

from utils import translate_text
from utils.text_utils import safe_truncate_html

AD_TEXT = "<a href='https://t.me/CharlotteFox_Bot'>Charlotte 🧡</a>"


async def build_visual_caption(
    caption: Optional[str], service_settings, settings, show_ad: bool
) -> str:
    final_caption = ""
    if caption and getattr(service_settings, "caption", False):
        if getattr(service_settings, "translate_caption", False):
            caption = await translate_text(
                caption, str(settings.profile.title_language)
            )
        final_caption = caption

    if show_ad:
        final_caption = (final_caption + "\n\n" if final_caption else "") + AD_TEXT

    return final_caption


async def inline_caption(caption: Optional[str], settings, service: Optional[str]) -> Optional[str]:
    """The caption of a file sent through inline mode, by the same user settings as in private."""
    service_settings = getattr(settings.services, service, None) if service else None
    text = await build_visual_caption(caption, service_settings, settings, show_ad=False)
    return safe_truncate_html(text, 1024) if text else None
