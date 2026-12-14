"""Delivery side effects: message context, history, reactions and statistics."""
import logging
import random
from typing import Optional, List, Union

from aiogram import types
from sqlalchemy.ext.asyncio import AsyncSession

from models.settings import UserSettingsJson, ChatSettingsJson
from utils.statistics_helper import log_download_event
from senders.media_content import get_service_enum

logger = logging.getLogger("senders.media_sender")

REACTION_EMOJIS = [
    "👍",
    "❤",
    "🔥",
    "🥰",
    "👏",
    "😁",
    "🤔",
    "🤯",
    "😱",
    "🎉",
    "🤩",
    "🙏",
    "👌",
    "🕊",
    "😍",
    "🐳",
    "❤‍🔥",
    "🌭",
    "💯",
    "🤣",
    "⚡",
    "🍌",
    "🏆",
    "🍾",
    "💋",
    "👻",
    "👨‍💻",
    "👀",
    "🎃",
    "😇",
    "😨",
    "🤝",
    "✍",
    "🤗",
    "🫡",
    "🎅",
    "🎄",
    "☃",
    "💅",
    "🤪",
    "🆒",
    "💘",
    "🦄",
    "😘",
    "😎",
    "👾",
]

NEGATIVITY_EMOJIS = [
    "🤬",
    "😢",
    "🤮",
    "💩",
    "🤡",
    "🥱",
    "🥴",
    "🌚",
    "💔",
    "🤨",
    "😐",
    "🍓",
    "🖕",
    "😈",
    "😴",
    "😭",
    "🤓",
    "🙈",
    "🗿",
    "🙉",
    "💊",
    "🙊",
    "🤷‍♂",
    "🤷",
    "🤷‍♀",
    "😡",
]


async def record_message_history(
    message: types.Message, sent_all: List[types.Message], cache_key: Optional[str],
    service: Optional[str], caption: Optional[str],
) -> None:
    if sent_all:
        from utils.message_context import save_message_context
        from utils.recent_downloads import extract_media_from_message, push_recent_download

        user_id = message.from_user.id if message.from_user else None
        ctx_payload = {
            "cache_key": cache_key,
            "service": service,
            "original_url": getattr(message, "text", None),
            "user_id": user_id,
        }
        for sm in sent_all:
            if sm and hasattr(sm, "message_id"):
                await save_message_context(sm.chat.id, sm.message_id, ctx_payload)

        if user_id:
            saved_count = 0
            for sm in sent_all:
                if sm and hasattr(sm, "message_id"):
                    fid, mtype, ftitle = extract_media_from_message(sm)
                    if fid and mtype in ("video", "photo", "gif"):
                        await push_recent_download(
                            user_id=user_id,
                            file_id=fid,
                            media_type=mtype,
                            title=ftitle or caption,
                        )
                        saved_count += 1
                        if saved_count >= 2:
                            break


async def apply_reaction(
    message: types.Message, settings: Union[UserSettingsJson, ChatSettingsJson],
    skip_reaction: bool,
) -> None:
    if not skip_reaction:
        if settings.profile.reactions:
            emoji_pool = (
                REACTION_EMOJIS + NEGATIVITY_EMOJIS
                if settings.profile.negativity
                else REACTION_EMOJIS
            )
            from utils.effects import react_safe
            await react_safe(message, random.choice(emoji_pool))
        else:
            try:
                await message.react([])
            except Exception:
                logger.debug("best-effort call failed", exc_info=True)


async def record_success(
    message: types.Message, db_session: Optional[AsyncSession], service: Optional[str],
) -> None:
    if db_session and service:
        service_enum = get_service_enum(service)
        if service_enum:
            user_id = message.from_user.id if message.from_user else message.chat.id
            await log_download_event(db_session, user_id, service_enum, "success")
