import hashlib
import logging
import re
import traceback

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramNetworkError
from aiogram.types import Chat, ErrorEvent, Message, User
from fluentogram import TranslatorRunner

from core.alert_manager import send_admin_alert
from models.errors import BotError, ErrorCode
from models.service_list import Services
from storage.db import database_manager
from storage.db.crud import get_chat_settings, get_user_settings

logger = logging.getLogger(__name__)

# Telegram's own wording. None of these is a fault of the bot, and nobody can act on them.
_IGNORABLE_TG_ERRORS = (
    "topic_closed",
    "topic_deleted",
    "chat_write_forbidden",
    "message is not modified",
    "message to delete not found",
    "message to edit not found",
    "message to be replied not found",
    "not enough rights to send text messages",
    "query is too old",
)


_EXPECTED_CODES = {
    ErrorCode.QUEUE_FULL,
    ErrorCode.NOT_FOUND,
    ErrorCode.TRACK_NOT_FOUND,
    ErrorCode.AGE_RESTRICTED,
    ErrorCode.PRIVATE_CONTENT,
    ErrorCode.LOGIN_REQUIRED,
    ErrorCode.NSFW_SPONSOR_ONLY,
    ErrorCode.NSFW_DISABLED,
    ErrorCode.REGION_RESTRICTED,
    ErrorCode.INVALID_URL,
    ErrorCode.LARGE_FILE,
    ErrorCode.DOWNLOAD_CANCELLED,
    ErrorCode.NOT_ALLOWED,
    ErrorCode.NOT_SUPPORTED,
}


def _is_ignorable_tg_error(exception: Exception) -> bool:
    if isinstance(exception, TelegramForbiddenError):  # blocked by the user, kicked from the group
        return True
    text = str(exception).lower()
    return isinstance(exception, TelegramBadRequest) and any(part in text for part in _IGNORABLE_TG_ERRORS)


def _extract_message(update) -> Message | None:
    if update.message:
        return update.message
    if update.callback_query:
        return update.callback_query.message
    return None


def _extract_user_and_chat(update) -> tuple[User | None, Chat | None]:
    if update.message:
        return update.message.from_user, update.message.chat
    if update.callback_query:
        chat = update.callback_query.message.chat if update.callback_query.message else None
        return update.callback_query.from_user, chat
    return None, None


async def _resolve_language(chat: Chat | None, user: User | None) -> str:
    try:
        async with database_manager.async_session() as session:
            if chat and chat.type != "private":
                settings = await get_chat_settings(session, chat.id)
            elif user:
                settings = await get_user_settings(session, user.id)
            else:
                return "en"
            return settings.profile.language if settings else "en"
    except Exception as db_err:
        logger.error(f"Failed to resolve language: {db_err}")
        return "en"


async def report_error(
    exception: Exception,
    *,
    bot: Bot,
    message: Message,
    user_id: int | None,
    i18n: TranslatorRunner | None = None,
    service: Services | None = None,
    notify: bool = True,
) -> None:
    """The only place that decides what a failure means for the user, the admin, logs and statistics.

    Background downloads and playlists call it directly: their exceptions never reach aiogram.
    `service` is used when the exception does not name one. Never raises.
    """
    where = f"user={user_id} chat={message.chat.id}"
    if _is_ignorable_tg_error(exception):
        logger.info(f"Ignoring non-actionable Telegram error: {exception} {where}")
        return

    is_bot_error = isinstance(exception, BotError)
    code = exception.code if is_bot_error else ErrorCode.INTERNAL_ERROR
    service = (exception.service if is_bot_error else None) or service
    service_name = service.value if service else None
    if is_bot_error:
        # one line per BotError; expected user-facing outcomes are not errors
        level = logging.WARNING if code in _EXPECTED_CODES else logging.ERROR
        logger.log(level, f"BotError {code.value} service={service_name} {where} url={exception.url} msg={exception.message}")
    else:
        logger.error(f"Unhandled error: {type(exception).__name__}: {exception} {where}", exc_info=exception)

    # The user comes first: statistics and alerts need the database, Redis and more Telegram calls.
    # /cancel has already answered, a second message would only repeat it.
    if notify and code != ErrorCode.DOWNLOAD_CANCELLED and (not is_bot_error or exception.send_user_message):
        try:
            await _notify_user(message, exception, i18n, user_id)
        except Exception as e:
            logger.warning(f"Failed to notify user: {e}")

    if service and user_id:
        try:
            await _log_download_failure(service, code, user_id)
        except Exception as e:
            logger.error(f"Failed to log download failure: {e}")

    context = {
        "Service": service_name,
        "URL": exception.url if is_bot_error else None,
        "Error Code": code.value if is_bot_error else None,
        "User ID": user_id,
        "Chat ID": message.chat.id,
    }
    if is_bot_error and exception.critical:
        text = exception.message or f"Code {code.value}"
        # Different causes share a code; task ids and numbers must not make every alert unique.
        cause = re.sub(r"\S*\d\S*", "", text)
        await send_admin_alert(
            bot=bot, title=f"Service Alert: {service_name or 'Unknown'}", message=text, context=context,
            alert_key=f"boterror_{service_name}_{code.value}_{_short_hash(cause)}",
        )
    elif not is_bot_error and not isinstance(exception, TelegramNetworkError):
        await send_admin_alert(
            bot=bot, title=f"Unhandled Exception: {type(exception).__name__}", message=str(exception),
            context=context, traceback_str="".join(traceback.format_exception(exception)),
            alert_key=_exception_key(exception),
        )


def _short_hash(text: str) -> str:
    return hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()[:12]


def _exception_key(exception: Exception) -> str:
    frames = traceback.extract_tb(exception.__traceback__)
    place = f"{frames[-1].filename}:{frames[-1].lineno}" if frames else ""
    return f"unhandled_{type(exception).__name__}_{_short_hash(place)}"


async def _log_download_failure(service: Services, code: ErrorCode, user_id: int) -> None:
    from utils.statistics_helper import log_download_event
    async with database_manager.async_session() as session:
        await log_download_event(
            session, user_id=user_id, service=service, status="failed_download", error_code=code,
        )
        await session.commit()


async def _notify_user(
    message: Message,
    exception: Exception,
    i18n: TranslatorRunner | None,
    owner_id: int | None,
) -> None:
    from middlewares.button_owner import register_message_owner
    from utils.ephemeral import send_smart_message
    from utils.error_messages import get_error_keyboard, get_i18n_error_message
    if not i18n:
        text = "❌ An error occurred. Please try again later."
    elif isinstance(exception, BotError):
        text = get_i18n_error_message(exception.code, i18n)
    else:
        text = i18n.error.generic()
    sent = await send_smart_message(
        message, text, for_user_id=owner_id, reply_markup=get_error_keyboard(i18n, owner_id=owner_id),
    )
    if not sent:
        return
    if owner_id and getattr(sent, "ephemeral_message_id", None) is None:
        await register_message_owner(sent, owner_id)
    if isinstance(exception, BotError) and hasattr(sent, "message_id"):
        from utils.message_context import save_message_context
        await save_message_context(sent.chat.id, sent.message_id, {
            "url": exception.url,
            "service": exception.service.value if exception.service else None,
            "error_code": exception.code.value,
            "error_message": exception.message,
        })


def register_error_handler(dp: Dispatcher, bot: Bot) -> None:
    @dp.error()
    async def global_error_handler(event: ErrorEvent):
        exception = event.exception
        user, chat = _extract_user_and_chat(event.update)
        message = _extract_message(event.update)
        if message:
            hub = dp.workflow_data.get("_translator_hub")
            if not hub:
                logger.error("TranslatorHub not found in workflow_data")
            i18n = hub.get_translator_by_locale(await _resolve_language(chat, user)) if hub else None
            owner = user or message.from_user
            await report_error(
                exception, bot=bot, message=message, user_id=owner.id if owner else None, i18n=i18n,
            )
            return

        if _is_ignorable_tg_error(exception):
            logger.info(f"Ignoring non-actionable Telegram error: {exception}")
            return
        logger.error(f"Error without message context: {exception}", exc_info=exception)
        event_type = getattr(event.update, "event_type", "unknown")
        await send_admin_alert(
            bot=bot, title=f"Error in {event_type} Update", message=str(exception),
            traceback_str="".join(traceback.format_exception(exception)),
            alert_key=_exception_key(exception),
        )
