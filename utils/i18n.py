from fluentogram import TranslatorHub
from fluentogram.storage.file import FileStorage

def create_translator_hub() -> TranslatorHub:
    storage = FileStorage("locales/{locale}/")

    locales_map = {
        "en": ("en",),
        "uk": ("uk", "en"),
        "be": ("be", "en"),
        "ru": ("ru", "en"),
        "pl": ("pl", "en"),
        "cs": ("cs", "en"),
        "de": ("de", "en"),
        "fr": ("fr", "en"),
        "es": ("es", "en"),
        "it": ("it", "en"),
        "pt": ("pt", "en"),
        "tr": ("tr", "en"),
        "vi": ("vi", "en"),
        "id": ("id", "en"),
        "fa": ("fa", "en"),
        "zh-CN": ("zh-CN", "en"),
        "ja": ("ja", "en"),
        "ko": ("ko", "en"),
        "hi": ("hi", "en"),
    }

    hub = TranslatorHub(locales_map, storage=storage, root_locale="en")
    return hub
