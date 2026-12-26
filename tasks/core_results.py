"""Interpret terminal Core responses and preserve BotError semantics."""
from typing import Any, NoReturn, cast

from models.errors import BotError, ErrorCode
from models.service_list import Services

from .core_contracts import TaskResponse

MEDIA_CORE_ERROR_MAP: dict[str, ErrorCode] = {
    "not_found": ErrorCode.NOT_FOUND,
    "login_required": ErrorCode.PRIVATE_CONTENT,
    "private_media": ErrorCode.PRIVATE_CONTENT,
    "nsfw_not_allowed": ErrorCode.AGE_RESTRICTED,
    "media_too_large": ErrorCode.LARGE_FILE,
    "country_blocked": ErrorCode.REGION_RESTRICTED,
    "members_only": ErrorCode.PRIVATE_CONTENT,
    "invalid_url": ErrorCode.INVALID_URL,
    "not_supported": ErrorCode.NOT_SUPPORTED,
    "preview_only": ErrorCode.PREVIEW_ONLY,
    "track_not_found": ErrorCode.NOT_FOUND,
    "download_failed": ErrorCode.INTERNAL_ERROR,
    "rate_limited": ErrorCode.RATE_LIMITED,
    "internal_error": ErrorCode.INTERNAL_ERROR,
    "auth_expired": ErrorCode.AUTH_EXPIRED,
    "checkpoint_required": ErrorCode.AUTH_EXPIRED,
    "task_size_limit": ErrorCode.LARGE_FILE,
    "storage_full": ErrorCode.INTERNAL_ERROR,
}


def raise_media_core_error(err_data: TaskResponse, url: str, service: Services) -> NoReturn:
    """Map media-core error code string to BotError and raise it."""
    err_code_str = err_data.get("error", "internal_error")
    code = MEDIA_CORE_ERROR_MAP.get(err_code_str, ErrorCode.INTERNAL_ERROR)
    msg = err_data.get("message") or f"Download error: {err_code_str}"
    # INTERNAL_ERROR also covers codes this bot does not know yet: the admin must hear about them.
    is_critical = code in (ErrorCode.INTERNAL_ERROR, ErrorCode.RATE_LIMITED, ErrorCode.AUTH_EXPIRED)
    is_logged = is_critical or code in (ErrorCode.NOT_FOUND, ErrorCode.LARGE_FILE)
    if err_code_str == "auth_expired":
        msg = f"🔑 Сгорели куки/аккаунты сервиса — замените их. {msg}"
    elif err_code_str == "checkpoint_required":
        msg = f"🔑 Аккаунт сервиса просит подтверждение — войдите в него вручную. {msg}"
    elif err_code_str == "storage_full":
        msg = f"💾 На диске сервера кончилось место. {msg}"

    raise BotError(
        code=code,
        url=url,
        service=service,
        message=msg,
        is_logged=is_logged,
        critical=is_critical,
    )


def has_result_data(result_data: TaskResponse) -> bool:
    """An Asynq completed state alone does not contain a download result."""
    return isinstance(result_data.get("data"), dict) or isinstance(result_data.get("items"), list)


def handle_task_result(result_data: TaskResponse, url: str, service: Services) -> dict[str, Any]:
    """Process a finished media-core task result dictionary."""
    status = result_data.get("status")

    if status in ("completed", "success", "done") and has_result_data(result_data):
        data = result_data.get("data")
        return data if isinstance(data, dict) else cast(dict[str, Any], result_data)
    elif status in ("failed", "archived"):
        raise_media_core_error(result_data, url, service)
    elif status == "cancelled":
        raise BotError(
            code=ErrorCode.DOWNLOAD_CANCELLED,
            url=url,
            service=service,
            message="Загрузка отменена пользователем.",
            is_logged=False,
            critical=False,
        )
    elif status is None and isinstance(result_data.get("items"), list):
        return cast(dict[str, Any], result_data)
    else:
        raise BotError(
            code=ErrorCode.INTERNAL_ERROR,
            url=url,
            service=service,
            message=f"Invalid or incomplete task result: {status}",
            is_logged=True,
            critical=True,
        )
