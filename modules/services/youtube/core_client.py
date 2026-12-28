"""YouTube-specific Core metadata, payloads and media mapping."""
import logging
from pathlib import Path
from typing import Any, cast

import httpx

from core.config import settings

from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType
from models.service_list import Services
from tasks.core_contracts import TaskResponse
from tasks.core_results import MEDIA_CORE_ERROR_MAP, raise_media_core_error
from tasks.task_manager import task_manager
from utils import escape_html, build_caption, format_author_link

logger = logging.getLogger("modules.services.youtube.handler")


def handle_youtube_api_errors(res: httpx.Response, url: str):
    if res.status_code == 200:
        return

    err_msg = ""
    try:
        data = res.json()
    except Exception:
        data = None
        err_msg = res.text or ""
    if isinstance(data, dict):
        err_msg = str(data.get("message") or "")
        if data.get("error") in MEDIA_CORE_ERROR_MAP:
            raise_media_core_error(cast(TaskResponse, data), url, Services.YOUTUBE)

    err_msg_lower = err_msg.lower()

    is_error = res.status_code >= 400
    if res.status_code == 451 or (is_error and ("geo" in err_msg_lower or "country" in err_msg_lower or "region" in err_msg_lower or "geoblocked" in err_msg_lower)):
        raise BotError(
            code=ErrorCode.REGION_RESTRICTED,
            url=url,
            service=Services.YOUTUBE,
            message=f"Region blocked: {err_msg}",
            is_logged=False,
            critical=False
        )

    if res.status_code == 429:
        raise BotError(
            code=ErrorCode.RATE_LIMITED, url=url, service=Services.YOUTUBE,
            message=f"Rate limited: {err_msg}", is_logged=True, critical=False,
        )

    if res.status_code == 503 and "service auth expired" in err_msg_lower:
        raise BotError(
            code=ErrorCode.AUTH_EXPIRED, url=url, service=Services.YOUTUBE,
            message=err_msg, is_logged=True, critical=True,
        )

    if res.status_code == 401:
        if "members-only" in err_msg_lower or "private" in err_msg_lower:
            code = ErrorCode.PRIVATE_CONTENT
        else:
            code = ErrorCode.LOGIN_REQUIRED
        raise BotError(
            code=code,
            url=url,
            service=Services.YOUTUBE,
            message=f"Access denied: {err_msg}",
            is_logged=False,
            critical=False
        )

    if res.status_code == 404:
        raise BotError(
            code=ErrorCode.NOT_FOUND,
            url=url,
            service=Services.YOUTUBE,
            message=f"Not found: {err_msg}",
            is_logged=True,
            critical=False
        )

    if res.status_code == 413 or "too large" in err_msg_lower:
        raise BotError(
            code=ErrorCode.LARGE_FILE,
            url=url,
            service=Services.YOUTUBE,
            message=f"File too large: {err_msg}",
            is_logged=True,
            critical=False
        )

    raise BotError(
        code=ErrorCode.INTERNAL_ERROR,
        url=url,
        service=Services.YOUTUBE,
        message=f"Server error ({res.status_code}): {err_msg}",
        is_logged=True,
        critical=res.status_code >= 500
    )


async def get_youtube_metadata(http_client: httpx.AsyncClient, url: str) -> dict:
    payload = {"url": url}
    try:
        res = await http_client.post(
            f"{settings.MEDIA_CORE_URL.rstrip('/')}/youtube/metadata",
            json=payload,
            timeout=90.0
        )
    except Exception as e:
        logger.error(f"Failed to fetch YouTube metadata from media-core: {e}")
        raise BotError(
            code=ErrorCode.INTERNAL_ERROR,
            url=url,
            service=Services.YOUTUBE,
            message=f"Failed to connect to media-core: {e}",
            is_logged=True,
            critical=True
        ) from e

    handle_youtube_api_errors(res, url)

    try:
        res_json = res.json()
    except ValueError:
        res_json = None
    if (not isinstance(res_json, dict) or res_json.get("status") != "success"
            or not isinstance(res_json.get("data"), dict)):
        raise BotError(
            code=ErrorCode.INTERNAL_ERROR,
            url=url,
            service=Services.YOUTUBE,
            message="Invalid metadata response from Media-Core",
            is_logged=True,
            critical=True
        )

    return res_json["data"]


def map_items_to_media(data: dict, extra_metadata: dict | None = None) -> list[MediaContent]:
    extra_metadata = extra_metadata or {}
    media_content = []
    plain_title = str(data.get("title") or extra_metadata.get("title") or "").strip()

    author_obj = data.get("author") if isinstance(data.get("author"), dict) else {}
    author = (
        author_obj.get("username")
        or author_obj.get("name")
        or data.get("author_username")
        or data.get("uploader")
        or extra_metadata.get("uploader")
        or ""
    )
    author_url = (
        author_obj.get("url")
        or data.get("uploader_url")
        or data.get("channel_url")
        or extra_metadata.get("uploader_url")
        or extra_metadata.get("channel_url")
        or ""
    )
    if not author_url and author and author.startswith("@"):
        author_url = f"https://www.youtube.com/{author}"

    author_link = format_author_link(author, author_url, icon="👤")

    title_esc = escape_html(plain_title)
    if author_link and title_esc:
        header = f"{author_link}\n<b>{title_esc}</b>"
    elif author_link:
        header = author_link
    else:
        header = f"<b>{title_esc}</b>" if title_esc else ""

    raw_description = str(
        extra_metadata.get("description")
        or data.get("description")
        or data.get("caption")
        or ""
    ).strip()

    if raw_description.lower().strip() == plain_title.lower().strip():
        raw_description = ""

    desc_esc = escape_html(raw_description)

    caption = build_caption(header=header, description=desc_esc)

    for item in data.get("items", []):
        item_type = item.get("type", "video")
        path_str = item.get("path")
        if not path_str:
            continue

        cover_str = (
            item.get("cover_path")
            or item.get("cover")
            or item.get("thumbnail")
            or data.get("thumbnail")
            or data.get("cover_path")
            or extra_metadata.get("thumbnail")
        )
        cover_path = Path(cover_str) if cover_str and Path(cover_str).exists() else None

        media_content.append(
            MediaContent(
                type=MediaType.AUDIO if item_type == "audio" else MediaType.VIDEO,
                path=Path(path_str),
                title=plain_title if item_type == "audio" else caption,
                description=caption,
                performer=author,
                width=item.get("width"),
                height=item.get("height"),
                duration=item.get("duration"),
                cover=cover_path
            )
        )
    return media_content



async def download_youtube_full(
    http_client: httpx.AsyncClient,
    url: str,
    target_height: int,
    is_audio_only: bool,
    sponsor: bool,
    user_id: int,
    is_topich: bool = False,
    extra_metadata: dict | None = None
) -> list[MediaContent]:
    yt_opts: dict[str, Any] = {}
    if is_topich:
        yt_opts["topich"] = True
    else:
        if target_height > 0:
            yt_opts["target_height"] = target_height
        if is_audio_only:
            yt_opts["is_audio_only"] = True

    payload: dict[str, Any] = {
        "user_id": user_id,
        "url": url,
        "sponsor": sponsor,
        "nsfw": False,
    }
    if yt_opts:
        payload["yt_opts"] = yt_opts

    data = await task_manager.run_media_download(
        user_id=user_id,
        url=url,
        service=Services.YOUTUBE,
        payload=payload,
        http_client=http_client,
    )

    items = map_items_to_media(data, extra_metadata=extra_metadata)
    if is_topich:
        for item in items:
            item.as_document = True
    return items


async def download_youtube_clip(
    http_client: httpx.AsyncClient,
    url: str,
    target_height: int,
    is_audio_only: bool,
    start_time: str,
    end_time: str,
    sponsor: bool,
    user_id: int,
    extra_metadata: dict | None = None
) -> list[MediaContent]:
    yt_opts: dict[str, Any] = {}
    if target_height > 0:
        yt_opts["target_height"] = target_height
    if is_audio_only:
        yt_opts["is_audio_only"] = True
    if start_time:
        yt_opts["start_time"] = start_time
    if end_time:
        yt_opts["end_time"] = end_time

    payload: dict[str, Any] = {
        "user_id": user_id,
        "url": url,
        "sponsor": sponsor,
        "nsfw": False,
        "yt_opts": yt_opts
    }

    data = await task_manager.run_media_download(
        user_id=user_id,
        url=url,
        service=Services.YOUTUBE,
        payload=payload,
        http_client=http_client,
    )

    return map_items_to_media(data, extra_metadata=extra_metadata)
