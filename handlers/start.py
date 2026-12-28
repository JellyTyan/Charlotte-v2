import re
from aiogram import Dispatcher, Router
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, Update
from aiogram.utils.keyboard import InlineKeyboardBuilder
from fluentogram import TranslatorHub, TranslatorRunner
from sqlalchemy.ext.asyncio import AsyncSession

from storage.cache.redis_client import cache_get
from storage.db.crud import create_user, create_chat, get_user_settings, update_user_settings


def _md_escape(text: str) -> str:
    """Escape legacy Markdown control chars in user-provided text (first name) so Telegram can parse the entity."""
    return re.sub(r"([_*`\[])", r"\\\1", text)


router = Router()

SUPPORTED_LANGS = {"be", "cs", "de", "en", "es", "fa", "pl", "ru", "uk"}


def _resolve_lang(language_code: str | None) -> str:
    if not language_code:
        return "en"
    lang = language_code.split("-")[0].lower()
    return lang if lang in SUPPORTED_LANGS else "en"


@router.message(CommandStart())
async def start_command(
    message: Message,
    command: CommandObject,
    state: FSMContext,
    i18n: TranslatorRunner,
    db_session: AsyncSession,
    _translator_hub: TranslatorHub,
    dispatcher: Dispatcher,
):
    if not message.from_user:
        return None

    if command.args and command.args.startswith("dm_") and message.chat.type == "private":
        # deep link from a chat where the bot had no media rights (MediaSender._offer_dm)
        data = await cache_get(f"dm:{command.args[3:]}")
        if not data:
            return await message.answer(i18n.get("dm-expired"))
        await create_user(session=db_session, user_id=message.from_user.id)
        from models.media import MediaContent, MediaType
        from senders.media_sender import MediaSender
        content = [MediaContent(**{**d, "type": MediaType(d["type"])}) for d in data["items"]]
        sender = MediaSender()
        await sender.restore_format(message, content, data.get("service"), db_session)
        await sender.send(message, content, skip_reaction=True, service=data.get("service"), db_session=db_session)
        return None

    if command.args and command.args != "inline":
        url_hash = command.args

        cached_data = await cache_get(f"inline_url:{url_hash}")
        url = cached_data.get('url') if cached_data else None

        if not url:
            return await message.answer(i18n.inline.url.expired())

        await message.answer(i18n.inline.url.received(url=url))

        new_message = message.model_copy(update={"text": url, "entities": None})

        await dispatcher.feed_update(message.bot, Update(update_id=0, message=new_message))
        return None

    if message.chat.type == "private":
        _, is_new = await create_user(session=db_session, user_id=message.from_user.id)

        if is_new:
            lang = _resolve_lang(message.from_user.language_code)
            if lang != "en":
                settings = await get_user_settings(session=db_session, user_id=message.from_user.id, for_update=True)
                settings.profile.language = lang
                await update_user_settings(session=db_session, user_id=message.from_user.id, settings=settings)
                i18n = _translator_hub.get_translator_by_locale(lang)

        await db_session.commit()
        bot = await message.bot.me()

        if command.args == "inline":  # the button above inline results
            builder = InlineKeyboardBuilder()
            builder.button(text=i18n.get("tips-btn-share"), switch_inline_query="")
            return await message.answer(
                i18n.get("inline-help", bot_username=bot.username), reply_markup=builder.as_markup(),
            )

        builder = InlineKeyboardBuilder()
        builder.button(
            text=i18n.btn.add.group(),
            url=f"https://t.me/{bot.username}?startgroup=true",
        )
        builder.button(
            text=i18n.btn.my.settings(),
            callback_data="settings_main",
        )
        builder.adjust(1)

        await message.answer(
            i18n.msg.hello(name=_md_escape(message.from_user.first_name)),
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=builder.as_markup()
        )
    else:
        admins = await message.chat.get_administrators()
        owner_id = next((admin.user.id for admin in admins if admin.status == "creator"), message.from_user.id)
        await create_chat(session=db_session, chat_id=message.chat.id, owner_id=owner_id)

        from utils.ephemeral import send_smart_message
        await send_smart_message(
            message,
            i18n.msg.hello(name=_md_escape(message.from_user.first_name)),
            parse_mode=ParseMode.MARKDOWN,
        )
    return None