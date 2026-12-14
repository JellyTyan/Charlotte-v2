"""Build visual-media captions; the caller controls Telegram truncation."""
from typing import Optional

from utils import translate_text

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
