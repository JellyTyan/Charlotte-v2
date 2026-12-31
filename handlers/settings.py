import logging
from aiogram import Bot
from aiogram.enums.chat_member_status import ChatMemberStatus
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    InlineKeyboardMarkup,
    Message,
    InlineKeyboardButton,
    CallbackQuery,
    InaccessibleMessage
)
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramRetryAfter, TelegramBadRequest
from fluentogram import TranslatorRunner

from models.settings import ChatSettingsJson, UserSettingsJson
from models.service_list import Services
from storage.db.crud import update_user_settings, update_chat_settings, get_user_settings, get_chat_settings, create_user, create_chat
from middlewares.button_owner import register_message_owner
from aiogram import Router
router = Router()
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)
LANGUAGES = [
    { "code": "en", "name": "English", "flag": "🇺🇲" },
    { "code": "uk", "name": "Українська", "flag": "🇺🇦" },
    { "code": "be", "name": "Беларуская", "flag": "🇧🇾" },
    { "code": "ru", "name": "Русский", "flag": "🇷🇺" },
    { "code": "pl", "name": "Polski", "flag": "🇵🇱" },
    { "code": "cs", "name": "Čeština", "flag": "🇨🇿" },
    { "code": "de", "name": "Deutsch", "flag": "🇩🇪" },
    { "code": "fr", "name": "Français", "flag": "🇫🇷" },
    { "code": "es", "name": "Español", "flag": "🇪🇸" },
    { "code": "it", "name": "Italiano", "flag": "🇮🇹" },
    { "code": "pt", "name": "Português", "flag": "🇵🇹" },
    { "code": "tr", "name": "Türkçe", "flag": "🇹🇷" },
    { "code": "vi", "name": "Tiếng Việt", "flag": "🇻🇳" },
    { "code": "id", "name": "Bahasa Indonesia", "flag": "🇮🇩" },
    { "code": "fa", "name": "فارسی", "flag": "🇮🇷" },
    { "code": "zh-CN", "name": "中文 (简体)", "flag": "🇨🇳" },
    { "code": "ja", "name": "日本語", "flag": "🇯🇵" },
    { "code": "ko", "name": "한국어", "flag": "🇰🇷" },
    { "code": "hi", "name": "हिन्दी", "flag": "🇮🇳" }
]

LANGUAGES_MAP = {lang["code"]: lang for lang in LANGUAGES}

DESC_MAPPING = {
    "notifications": "send_notifications",
    "reactions": "send_reactions",
    "allow_playlists": "allow_playlists",
    "allow_nsfw": "allow_nsfw",
    "raw": "send_raw",
    "caption": "auto_caption",
    "translate_caption": "auto_translate_titles",
    "send_covers": "send_music_covers",
    "lossless": "lossless_mode",
    "negativity": "negativity_mode",
    "news_spam": "news_spam",
    "bot_sign": "bot_sign"
}

def get_language_flag(code: str) -> str:
    lang = LANGUAGES_MAP.get(code)
    if lang:
        return lang['flag']
    return code.upper()

# Settings whose button is not simply btn-<key>
BUTTON_MAPPING = {
    "reactions": "send-reactions",
    "raw": "send-raw",
    "send_covers": "send-music-covers",
    "caption": "auto-caption",
    "translate_caption": "auto-translate",
    "simple": "simple-mode",
}


def get_setting_name(key: str, i18n: TranslatorRunner) -> str:
    """The setting as its button calls it."""
    name = i18n.get(f"btn-{BUTTON_MAPPING.get(key, key.replace('_', '-'))}", is_enabled="true")
    return name.replace("🟢 ", "")


def get_desc(key: str, i18n: TranslatorRunner) -> str:
    mapped = str(DESC_MAPPING.get(key, key))
    return i18n.get(f"desc-{mapped.replace('_', '-')}")

async def get_settings_obj(db_session: AsyncSession, chat_id: int, user_id: int, *, for_update: bool = False) -> tuple[UserSettingsJson | ChatSettingsJson, bool]:
    is_group = chat_id < 0
    if is_group:
        if for_update:
            await create_chat(db_session, chat_id, user_id)
        return await get_chat_settings(db_session, chat_id, for_update=for_update), True
    if for_update:
        await create_user(db_session, user_id)
    return await get_user_settings(db_session, user_id, for_update=for_update), False

async def save_settings_obj(db_session: AsyncSession, chat_id: int, user_id: int, settings):
    is_group = chat_id < 0
    if is_group:
        await update_chat_settings(db_session, chat_id, settings)
    else:
        await update_user_settings(db_session, user_id, settings)
    await db_session.commit()  # Release the row lock before editing Telegram messages.


def build_main_keyboard(settings, i18n: TranslatorRunner, is_group: bool = False) -> InlineKeyboardMarkup:
    current_flag = get_language_flag(settings.profile.language)
    lang_code = settings.profile.language.upper()
    title_flag = get_language_flag(settings.profile.title_language)
    title_code = settings.profile.title_language.upper()
    keyboards = [
        [
            InlineKeyboardButton(text=f"🌐 {i18n.btn.language()}: {current_flag} {lang_code}", callback_data="settings_lang"),
            InlineKeyboardButton(text=f"📝 {i18n.btn.title.language()}: {title_flag} {title_code}", callback_data="settings_title_language"),
        ],
        [
            InlineKeyboardButton(
                text=i18n.btn.notifications(is_enabled='true' if settings.profile.notifications else 'false'),
                callback_data="menu_profile_notifications"
            ),
            InlineKeyboardButton(
                text=i18n.btn.send.reactions(is_enabled='true' if settings.profile.reactions else 'false'),
                callback_data="menu_profile_reactions"
            ),
        ],
        [
            InlineKeyboardButton(
                text=i18n.btn.negativity(is_enabled='true' if settings.profile.negativity else 'false'),
                callback_data="menu_profile_negativity"
            ),
            InlineKeyboardButton(
                text=i18n.btn.news.spam(is_enabled='true' if settings.profile.news_spam else 'false'),
                callback_data="menu_profile_news_spam"
            ),
        ],
        [
            InlineKeyboardButton(
                text=i18n.btn.bot.sign(is_enabled='true' if settings.profile.bot_sign else 'false'),
                callback_data="menu_profile_bot_sign"
            ),
            InlineKeyboardButton(
                text=i18n.get("btn-detect-links-anywhere", is_enabled='true' if settings.profile.detect_links_anywhere else 'false'),
                callback_data="menu_profile_detect_links_anywhere"
            ),
        ],
        [
            InlineKeyboardButton(text=i18n.btn.configure.services(), callback_data="settings_services")
        ]
    ]

    if is_group:
        keyboards.insert(2, [
            InlineKeyboardButton(
                text=i18n.btn.allow.playlists(is_enabled='true' if settings.profile.allow_playlists else 'false'),
                callback_data="menu_profile_allow_playlists"
            ),
            InlineKeyboardButton(
                text=i18n.btn.allow.nsfw(is_enabled='true' if settings.profile.allow_nsfw else 'false'),
                callback_data="menu_profile_allow_nsfw"
            )
        ])
        ban_btn_text = i18n.get("btn-chat-banned-users") or "🚫 Ban list"
        keyboards.append([
            InlineKeyboardButton(text=ban_btn_text, callback_data="chat_banned_users_menu")
        ])
        close_text = i18n.get("btn-close") or "✕ Close"
        keyboards.append([
            InlineKeyboardButton(text=close_text, callback_data="close_settings")
        ])
    else:
        keyboards.insert(-1, [
            InlineKeyboardButton(
                text=i18n.get("btn-tips", is_enabled='true' if settings.profile.tips else 'false'),
                callback_data="menu_profile_tips"
            ),
            InlineKeyboardButton(text=i18n.get("btn-playlist-watches"), callback_data="watch_list"),
        ])
        keyboards.append([
            InlineKeyboardButton(text=f"{i18n.get('btn-experimental')}", callback_data="settings_experimental")
        ])
    return InlineKeyboardMarkup(inline_keyboard=keyboards)

def build_experimental_keyboard(settings: UserSettingsJson, i18n: TranslatorRunner) -> InlineKeyboardMarkup:
    exp = getattr(settings, "experimental", None)
    ephemeral_enabled = exp.ephemeral_messages if exp else False
    btn_text = i18n.get("btn-ephemeral-messages", is_enabled="true" if ephemeral_enabled else "false")
    keyboards = [
        [
            InlineKeyboardButton(
                text=btn_text,
                callback_data="menu_experimental_ephemeral_messages"
            )
        ],
        [
            InlineKeyboardButton(text=f"{i18n.settings.back()}", callback_data="settings_main")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboards)

def build_services_keyboard(i18n: TranslatorRunner) -> InlineKeyboardMarkup:
    buttons = []
    for s in Services:
        buttons.append(InlineKeyboardButton(text=s.value, callback_data=f"settings_svc_{s.value.lower()}"))

    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(text=f"{i18n.settings.back()}", callback_data="settings_main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def build_service_settings_keyboard(settings, service: str, i18n: TranslatorRunner) -> InlineKeyboardMarkup:
    svc_settings = getattr(settings.services, service)
    keyboards = []

    if hasattr(svc_settings, 'caption'):
        keyboards.append([
            InlineKeyboardButton(
                text=i18n.btn.auto.caption(is_enabled='true' if svc_settings.caption else 'false'),
                callback_data=f"menu_service_{service}_caption"
            ),
            InlineKeyboardButton(
                text=i18n.btn.auto.translate(is_enabled='true' if svc_settings.translate_caption else 'false'),
                callback_data=f"menu_service_{service}_translate_caption"
            )
        ])
    if hasattr(svc_settings, 'ui_mode'):
        current_mode_name = i18n.get(f"yt-ui-mode-{svc_settings.ui_mode}")
        keyboards.append([
            InlineKeyboardButton(
                text=f"{i18n.get('btn-youtube-ui-mode')}: {current_mode_name} 🟢",
                callback_data=f"menu_service_{service}_ui_mode"
            )
        ])
    elif hasattr(svc_settings, 'simple'):
        keyboards.append([
            InlineKeyboardButton(
                text=i18n.btn.simple.mode(is_enabled='true' if svc_settings.simple else 'false'),
                callback_data=f"menu_service_{service}_simple"
            )
        ])
    if hasattr(svc_settings, 'raw'):
        keyboards.append([
            InlineKeyboardButton(
                text=i18n.btn.send.raw(is_enabled='true' if svc_settings.raw else 'false'),
                callback_data=f"menu_service_{service}_raw"
            )
        ])

    if hasattr(svc_settings, 'send_covers'):
        keyboards.append([
            InlineKeyboardButton(
                text=i18n.btn.send.music.covers(is_enabled='true' if svc_settings.send_covers else 'false'),
                callback_data=f"menu_service_{service}_send_covers"
            )
        ])
    if hasattr(svc_settings, 'lossless'):
        keyboards.append([
            InlineKeyboardButton(
                text=i18n.btn.lossless(is_enabled='true' if svc_settings.lossless else 'false'),
                callback_data=f"menu_service_{service}_lossless"
            )
        ])
    if isinstance(settings, ChatSettingsJson) and hasattr(settings.profile, 'blocked_services'):
        keyboards.append([
            InlineKeyboardButton(
                text=i18n.btn.service.enabled(is_enabled='false' if service in settings.profile.blocked_services else 'true'),
                callback_data=f"block_svc_{service}"
            )
        ])

    keyboards.append([InlineKeyboardButton(text=f"{i18n.settings.back()}", callback_data="settings_services")])
    return InlineKeyboardMarkup(inline_keyboard=keyboards)

def build_back_keyboard(i18n: TranslatorRunner, to="settings_main", text=None):
    if not text:
        text = i18n.settings.back()
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=text, callback_data=to)]]
    )

async def check_if_admin_or_owner(bot: Bot, chat_id: int, user_id: int) -> bool:
    chat_member = await bot.get_chat_member(chat_id, user_id)
    return chat_member.status in [ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR]

async def can_mutate_settings(callback: CallbackQuery, i18n: TranslatorRunner) -> bool:
    if callback.message is None:
        return False
    if callback.message.chat.id >= 0:
        return True
    if callback.bot and await check_if_admin_or_owner(callback.bot, callback.message.chat.id, callback.from_user.id):
        return True
    await callback.answer(i18n.get("settings-no-permission"), show_alert=True)
    return False


async def safe_edit_text(callback: CallbackQuery, text: str, reply_markup: InlineKeyboardMarkup, parse_mode: str = ParseMode.MARKDOWN):
    try:
        if isinstance(callback.message, InaccessibleMessage) or callback.message is None:
            if callback.bot is None:
                return
            await callback.bot.send_message(
                callback.from_user.id,
                text,
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
        else:
            if getattr(callback.message, "ephemeral_message_id", None) is not None:
                await callback.message.edit_ephemeral_text(
                    text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup
                )
            else:
                await callback.message.edit_text(
                    text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup
                )
    except TelegramRetryAfter as e:
        logger.warning(f"Flood control exceeded for user {callback.from_user.id}: retry after {e.retry_after}")
        try:
            await callback.answer(f"⏳ Please wait {e.retry_after} seconds.", show_alert=True)
        except Exception:
            logger.debug("best-effort call failed", exc_info=True)
    except TelegramBadRequest as e:
        if "message is not modified" in str(e).lower():
            pass
        else:
            raise

# === Handlers === #

# Main settings
@router.message(Command("settings"))
async def settings_command(message: Message, i18n: TranslatorRunner, db_session: AsyncSession) -> None:
    chat = message.chat
    if message.bot is None or message.from_user is None:
        return
    if chat.type in ("group", "supergroup"):
        is_admin = await check_if_admin_or_owner(message.bot, chat.id, message.from_user.id)
        if not is_admin:
            from utils.ephemeral import send_smart_message
            await send_smart_message(message, i18n.settings.no.permission(), for_user_id=message.from_user.id)
            return
        admins = await message.bot.get_chat_administrators(chat.id)
        owner_id = next((admin.user.id for admin in admins if admin.status == "creator"), message.from_user.id)
        await create_chat(db_session, chat.id, owner_id)
    else:
        await create_user(db_session, message.from_user.id)

    settings, is_group = await get_settings_obj(db_session, chat.id, message.from_user.id)
    from utils.ephemeral import send_smart_message
    sent = await send_smart_message(
        message,
        i18n.settings.welcome(),
        for_user_id=message.from_user.id,
        timeout=None,
        reply_markup=build_main_keyboard(settings, i18n, is_group)
    )
    if is_group and sent and getattr(sent, "ephemeral_message_id", None) is None:
        await register_message_owner(sent, message.from_user.id)

@router.callback_query(lambda c: c.data == "close_settings")
async def close_settings_callback(callback: CallbackQuery):
    if callback.message:
        from utils.ephemeral import delete_smart_message
        await delete_smart_message(callback.message)
    await callback.answer()

@router.callback_query(lambda c: c.data == "tips_off")
async def tips_off(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    """The button under a tip (utils/tips.py)."""
    user_id = callback.from_user.id
    settings, _ = await get_settings_obj(db_session, user_id, user_id, for_update=True)
    settings.profile.tips = False
    await save_settings_obj(db_session, user_id, user_id, settings)
    if callback.message:
        from utils.ephemeral import delete_smart_message
        await delete_smart_message(callback.message)
    await callback.answer(i18n.get("tips-off"), show_alert=True)

# Comeback
@router.callback_query(lambda c: c.data == "settings_main")
async def settings_main(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    await safe_edit_text(callback, i18n.settings.welcome(), build_main_keyboard(settings, i18n, is_group), ParseMode.HTML)
    await callback.answer()

# Service settings: choosing one
@router.callback_query(lambda c: c.data == "settings_services")
async def settings_services_menu(callback: CallbackQuery, i18n: TranslatorRunner):
    if callback.message is None: return
    text = i18n.settings.select.service()
    await safe_edit_text(callback, text, build_services_keyboard(i18n))
    await callback.answer()

# Experimental settings: choosing one
@router.callback_query(lambda c: c.data == "settings_experimental")
async def settings_experimental_menu(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    if is_group or not isinstance(settings, UserSettingsJson):
        await callback.answer(i18n.get("settings-no-allowed-groups"), show_alert=True)
        return
    text = i18n.get("desc-experimental-features")
    await safe_edit_text(callback, text, build_experimental_keyboard(settings, i18n), ParseMode.HTML)
    await callback.answer()

@router.callback_query(lambda c: c.data == "menu_experimental_ephemeral_messages")
async def menu_experimental_ephemeral_messages(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    if is_group or not isinstance(settings, UserSettingsJson):
        await callback.answer(i18n.get("settings-no-allowed-groups"), show_alert=True)
        return

    exp = getattr(settings, "experimental", None)
    current_value = exp.ephemeral_messages if exp else False
    new_value = not current_value

    toggle_text = f"⚪ {i18n.get('disable')}" if current_value else f"🟢 {i18n.get('enable')}"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=toggle_text,
                callback_data=f"toggle_experimental_ephemeral_messages_{new_value}"
            ),
        ],
        [InlineKeyboardButton(text=f"{i18n.get('back')}", callback_data="settings_experimental")]
    ])

    description = i18n.get("desc-ephemeral-messages")
    status_icon = "🟢" if current_value else "⚪"
    status_word = i18n.get('enabled') if current_value else i18n.get('disabled')
    status_text = f"{i18n.get('current-status', status=status_word)} {status_icon}"
    text = f"{description}\n\n{status_text}"

    await safe_edit_text(callback, text, kb)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("toggle_experimental_ephemeral_messages_"))
async def apply_experimental_ephemeral(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return
    val_str = callback.data.replace("toggle_experimental_ephemeral_messages_", "")
    val = val_str == "True"
    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, for_update=True)
    if is_group or not isinstance(settings, UserSettingsJson):
        await callback.answer(i18n.get("settings-no-allowed-groups"), show_alert=True)
        return

    if not hasattr(settings, "experimental") or settings.experimental is None:
        from models.settings import ExperimentalSettings
        settings.experimental = ExperimentalSettings()

    settings.experimental.ephemeral_messages = val
    await save_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, settings)

    status_icon = "🟢" if val else "⚪"
    status_word = i18n.get('enabled') if val else i18n.get('disabled')
    status_text = f"{status_word} {status_icon}"
    text = i18n.get("setting-changed", setting=get_setting_name("ephemeral_messages", i18n), status=status_text)
    await safe_edit_text(callback, text, build_back_keyboard(i18n, "settings_experimental"))
    await callback.answer(i18n.get('setting-updated'))

# Service settings
@router.callback_query(lambda c: c.data.startswith("settings_svc_"))
async def settings_svc_menu(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    if callback.data is None: return
    service = callback.data.replace("settings_svc_", "")
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    name = service.replace("_", " ").title()
    text = i18n.settings.service.title(name=name)
    await safe_edit_text(callback, text, build_service_settings_keyboard(settings, service, i18n))
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("menu_profile_"))
async def menu_profile_setting(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    if callback.data is None: return
    key = callback.data.replace("menu_profile_", "")
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    current_value = getattr(settings.profile, key)

    new_value = not current_value
    toggle_text = f"⚪ {i18n.get('disable')}" if current_value else f"🟢 {i18n.get('enable')}"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=toggle_text,
                callback_data=f"toggle_profile_{key}_{new_value}"
            ),
        ],
        [InlineKeyboardButton(text=f"{i18n.get('back')}", callback_data="settings_main")]
    ])

    description = get_desc(key, i18n)
    status_icon = "🟢" if current_value else "⚪"
    status_word = i18n.get('enabled') if current_value else i18n.get('disabled')
    status_text = f"{i18n.get('current-status', status=status_word)} {status_icon}"
    text = f"{description}\n\n{status_text}"

    await safe_edit_text(callback, text, kb)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("menu_service_"))
async def menu_service_setting(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return

    service_map = {s.value.lower(): s.value.lower() for s in Services}
    target_service = None
    for svc_name in service_map:
        if callback.data.startswith(f"menu_service_{svc_name}_"):
            target_service = svc_name
            break
    if not target_service: return

    key = callback.data.replace(f"menu_service_{target_service}_", "")
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)

    svc_settings = getattr(settings.services, target_service)

    if key == "ui_mode":
        modes = ["simple", "balance", "advanced"]
        buttons = []
        for m in modes:
            prefix = "🟢 " if getattr(svc_settings, "ui_mode", "simple") == m else "⚪ "
            buttons.append([
                InlineKeyboardButton(
                    text=f"{prefix}{i18n.get(f'yt-ui-mode-{m}')}",
                    callback_data=f"set_uimode_{target_service}_{m}"
                )
            ])
        buttons.append([InlineKeyboardButton(text=f"{i18n.get('back')}", callback_data=f"settings_svc_{target_service}")])
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)

        description = i18n.get("desc-youtube-ui-mode")
        title = i18n.settings.service.title(name=target_service.replace('_', ' ').title())
        text = f"{title}\n\n{description}"
        await safe_edit_text(callback, text, kb)
        await callback.answer()
        return

    current_value = getattr(svc_settings, key)
    new_value = not current_value
    toggle_text = f"⚪ {i18n.get('disable')}" if current_value else f"🟢 {i18n.get('enable')}"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=toggle_text,
                callback_data=f"toggle_service_{target_service}_{key}_{new_value}"
            ),
        ],
        [InlineKeyboardButton(text=f"{i18n.get('back')}", callback_data=f"settings_svc_{target_service}")]
    ])

    description = get_desc(key, i18n)
    status_icon = "🟢" if current_value else "⚪"
    status_word = i18n.get('enabled') if current_value else i18n.get('disabled')
    status_text = f"{i18n.get('current-status', status=status_word)} {status_icon}"
    title = i18n.settings.service.title(name=target_service.replace('_', ' ').title())
    text = f"{title}\n\n{description}\n\n{status_text}"

    await safe_edit_text(callback, text, kb)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("block_svc_"))
async def menu_service_block(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return

    service = callback.data.replace("block_svc_", "")

    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, for_update=True)
    if not isinstance(settings, ChatSettingsJson):
        logger.error(f"Not a chat settings: {type(settings)}")
        return

    if service in settings.profile.blocked_services:
        settings.profile.blocked_services.remove(service)
    else:
        settings.profile.blocked_services.add(service)

    await save_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, settings)

    name = service.replace("_", " ").title()
    text = i18n.settings.service.title(name=name)

    await safe_edit_text(callback, text, build_service_settings_keyboard(settings, service, i18n))
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("toggle_profile_"))
async def apply_profile_setting(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return
    data = callback.data.replace("toggle_profile_", "")
    last_uscores = data.rfind("_")
    key = data[:last_uscores]
    new_value = data[last_uscores+1:] == "True"

    chat_id = callback.message.chat.id

    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, chat_id, callback.from_user.id, for_update=True)
    setattr(settings.profile, key, new_value)
    await save_settings_obj(db_session, chat_id, callback.from_user.id, settings)

    status_icon = "🟢" if new_value else "⚪"
    status_text = f"{i18n.get('enabled') if new_value else i18n.get('disabled')} {status_icon}"
    text = i18n.get('setting-changed', setting=get_setting_name(key, i18n), status=status_text)
    await safe_edit_text(callback, text, build_back_keyboard(i18n, "settings_main"))
    await callback.answer(i18n.get('setting-updated'))

@router.callback_query(lambda c: c.data.startswith("toggle_service_"))
async def apply_service_setting(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return

    service_map = {s.value.lower(): s.value.lower() for s in Services}
    target_service = None
    for svc_name in service_map:
        if callback.data.startswith(f"toggle_service_{svc_name}_"):
            target_service = svc_name
            break
    if not target_service: return

    data = callback.data.replace(f"toggle_service_{target_service}_", "")
    last_uscores = data.rfind("_")
    key = data[:last_uscores]
    new_value = data[last_uscores+1:] == "True"

    chat_id = callback.message.chat.id
    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, chat_id, callback.from_user.id, for_update=True)
    svc_settings = getattr(settings.services, target_service)
    setattr(svc_settings, key, new_value)
    await save_settings_obj(db_session, chat_id, callback.from_user.id, settings)

    status_icon = "🟢" if new_value else "⚪"
    status_text = f"{i18n.get('enabled') if new_value else i18n.get('disabled')} {status_icon}"
    text = i18n.get('setting-changed', setting=get_setting_name(key, i18n), status=status_text)
    await safe_edit_text(callback, text, build_back_keyboard(i18n, f"settings_svc_{target_service}"))
    await callback.answer(i18n.get('setting-updated'))


@router.callback_query(lambda c: c.data is not None and c.data.startswith("set_uimode_"))
async def apply_service_uimode(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return
    parts = callback.data.split("_")
    if len(parts) < 4: return
    target_service = parts[2]
    new_mode = parts[3]

    chat_id = callback.message.chat.id
    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, chat_id, callback.from_user.id, for_update=True)
    svc_settings = getattr(settings.services, target_service)
    svc_settings.ui_mode = new_mode
    if hasattr(svc_settings, "simple"):
        svc_settings.simple = new_mode == "simple"
    await save_settings_obj(db_session, chat_id, callback.from_user.id, settings)

    mode_title = f"{i18n.get(f'yt-ui-mode-{new_mode}')} 🟢"
    setting_name = i18n.get('btn-youtube-ui-mode')
    text = i18n.get('setting-changed', setting=setting_name, status=mode_title)
    await safe_edit_text(callback, text, build_back_keyboard(i18n, f"settings_svc_{target_service}"))
    await callback.answer(i18n.get('setting-updated'))


@router.callback_query(lambda c: c.data == "settings_lang")
async def settings_lang_menu(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    settings, _ = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    current_lang = settings.profile.language

    lang_buttons = [
        ("en", "English 🇺🇲"),
        ("uk", "Українська 🇺🇦"),
        ("be", "Беларуская 🇧🇾"),
        ("ru", "Русский 🇷🇺"),
        ("pl", "Polski 🇵🇱"),
        ("cs", "Čeština 🇨🇿"),
        ("de", "Deutsch 🇩🇪"),
        ("fr", "Français 🇫🇷"),
        ("es", "Español 🇪🇸"),
        ("it", "Italiano 🇮🇹"),
        ("pt", "Português 🇵🇹"),
        ("tr", "Türkçe 🇹🇷"),
        ("vi", "Tiếng Việt 🇻🇳"),
        ("id", "Bahasa Indonesia 🇮🇩"),
        ("fa", "فارسی 🇮🇷"),
        ("zh-CN", "中文 (简体) 🇨🇳"),
        ("ja", "日本語 🇯🇵"),
        ("ko", "한국어 🇰🇷"),
        ("hi", "हिन्दी 🇮🇳"),
    ]

    # LANGUAGES = [
    #     {"code": "id", "name": "Bahasa Indonesia", "flag": "🇮🇩"},
    #     {"code": "fa", "name": "فارسی", "flag": "🇮🇷"},
    #     {"code": "zh-CN", "name": "中文 (简体)", "flag": "🇨🇳"},
    #     {"code": "ja", "name": "日本語", "flag": "🇯🇵"},
    #     {"code": "ko", "name": "한국어", "flag": "🇰🇷"},
    #     {"code": "hi", "name": "हिन्दी", "flag": "🇮🇳"},
    # ]

    buttons = []
    for code, label in lang_buttons:
        text = f"🟢 {label}" if code == current_lang else label
        buttons.append(InlineKeyboardButton(text=text, callback_data=f"settings_lang_set_{code}"))

    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(text=f"{i18n.get('back')}", callback_data="settings_main")])

    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    text = i18n.get('pick-language')
    await safe_edit_text(callback, text, kb)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("settings_lang_set_"))
async def settings_lang_set(callback: CallbackQuery, state: FSMContext, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return
    lang = callback.data.replace("settings_lang_set_", "")
    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, for_update=True)
    settings.profile.language = lang
    await save_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, settings)

    await state.clear()
    text = i18n.get('language-changed', language=LANGUAGES_MAP[lang]["name"])
    await safe_edit_text(callback, text, build_back_keyboard(i18n, "settings_main"))
    await callback.answer(i18n.get('language-updated'))


@router.callback_query(lambda c: c.data == "settings_title_language")
async def settings_title_language_menu(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None: return
    settings, _ = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    current_title_lang = settings.profile.title_language

    buttons = []
    for lang in LANGUAGES:
        label = f"{lang['name']} {lang['flag']}"
        text = f"🟢 {label}" if lang['code'] == current_title_lang else label
        buttons.append(
            InlineKeyboardButton(
                text=text,
                callback_data=f"settings_title_lang_set_{lang['code']}"
            )
        )

    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    kb = InlineKeyboardMarkup(
        inline_keyboard=rows + [[InlineKeyboardButton(text=f"{i18n.get('back')}", callback_data="settings_main")]]
    )

    await safe_edit_text(callback, i18n.get('pick-title-language'), kb)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("settings_title_lang_set_"))
async def settings_title_language_set(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None: return
    lang = callback.data.replace("settings_title_lang_set_", "")

    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, for_update=True)

    if hasattr(settings.profile, 'title_language'):
        settings.profile.title_language = lang

    await save_settings_obj(db_session, callback.message.chat.id, callback.from_user.id, settings)

    text = i18n.get('title-language-changed', language=LANGUAGES_MAP[lang]["name"])
    await safe_edit_text(callback, text, build_back_keyboard(i18n, "settings_main"))
    await callback.answer(i18n.get('title-language-updated'))


def build_chat_banlist_keyboard(banned_users: set[int], i18n: TranslatorRunner) -> InlineKeyboardMarkup:
    buttons = []
    for uid in sorted(banned_users):
        unban_text = i18n.get("btn-unban-user", user_id=uid) or f"❌ Unban {uid}"
        buttons.append([InlineKeyboardButton(text=unban_text, callback_data=f"cunban_user_{uid}")])
    buttons.append([InlineKeyboardButton(text=f"{i18n.settings.back()}", callback_data="settings_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.callback_query(lambda c: c.data == "chat_banned_users_menu")
async def chat_banned_users_menu(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None:
        return
    settings, is_group = await get_settings_obj(db_session, callback.message.chat.id, callback.from_user.id)
    if not is_group or not isinstance(settings, ChatSettingsJson):
        await callback.answer(i18n.get("settings-no-allowed-dm"), show_alert=True)
        return

    banned_users = settings.profile.banned_users
    if not banned_users:
        text = f"{i18n.get('cbanlist-title')}\n\n{i18n.get('cbanlist-empty')}"
    else:
        user_list = "\n".join(f"• <code>{uid}</code>" for uid in sorted(banned_users))
        text = f"{i18n.get('cbanlist-title')}\n\n{user_list}"

    kb = build_chat_banlist_keyboard(banned_users, i18n)
    await safe_edit_text(callback, text, kb, parse_mode=ParseMode.HTML)
    await callback.answer()


@router.callback_query(lambda c: c.data is not None and c.data.startswith("cunban_user_"))
async def cunban_user_callback(callback: CallbackQuery, i18n: TranslatorRunner, db_session: AsyncSession):
    if callback.message is None or callback.data is None:
        return
    target_id_str = callback.data.replace("cunban_user_", "")
    try:
        target_id = int(target_id_str)
    except ValueError:
        return

    chat_id = callback.message.chat.id
    if not await can_mutate_settings(callback, i18n):
        return
    settings, is_group = await get_settings_obj(db_session, chat_id, callback.from_user.id, for_update=True)
    if not is_group or not isinstance(settings, ChatSettingsJson):
        await callback.answer(i18n.get("settings-no-allowed-dm"), show_alert=True)
        return

    if target_id in settings.profile.banned_users:
        settings.profile.banned_users.remove(target_id)
        await save_settings_obj(db_session, chat_id, callback.from_user.id, settings)

    banned_users = settings.profile.banned_users
    if not banned_users:
        text = f"{i18n.get('cbanlist-title')}\n\n{i18n.get('cbanlist-empty')}"
    else:
        user_list = "\n".join(f"• <code>{uid}</code>" for uid in sorted(banned_users))
        text = f"{i18n.get('cbanlist-title')}\n\n{user_list}"

    kb = build_chat_banlist_keyboard(banned_users, i18n)
    await safe_edit_text(callback, text, kb, parse_mode=ParseMode.HTML)
    await callback.answer(i18n.get("cunban-success", user_id=target_id))
