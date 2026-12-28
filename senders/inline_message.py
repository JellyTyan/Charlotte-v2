"""Stand-in for a Message when the target is an inline message in someone else's chat.

Service handlers and MediaSender use it like a private message from the user. It cannot
receive new messages: the prepared text is replaced with one file by its file_id.
"""
import logging
from types import SimpleNamespace
from typing import List

from aiogram import Bot, types

from models.errors import BotError, ErrorCode
from models.media import MediaContent, MediaType

logger = logging.getLogger("senders.media_sender")


class NeedsPrivateChat(Exception):
    """Albums, playlists, paid and 18+ files: the button under the inline message opens the bot."""


class InlineMessage:
    caption = None

    def __init__(self, bot: Bot, user: types.User, text: str, inline_message_id: str, button: types.InlineKeyboardMarkup):
        """button opens the private chat; it only appears when there is something to get there."""
        self.bot, self.from_user, self.text = bot, user, text
        self.inline_message_id = inline_message_id
        self.chat = SimpleNamespace(id=user.id, type="private")  # the user's own settings apply
        self._button = button
        self._delivered = False

    async def deliver(self, content: List[MediaContent], as_document: bool, caption: str | None = None) -> None:
        if any(item.is_nsfw for item in content):
            raise NeedsPrivateChat  # the chat it was sent to is unknown, and so is its 18+ setting
        if self._delivered:  # the post came in several batches
            await self.bot.edit_message_reply_markup(
                inline_message_id=self.inline_message_id, reply_markup=self._button,
            )
            return
        media = next((m for m in (_input_media(item, as_document, caption) for item in content) if m), None)
        if not media:
            raise BotError(code=ErrorCode.SEND_ERROR, message="No file_id for an inline message", critical=True)
        await self.bot.edit_message_media(
            media=media, inline_message_id=self.inline_message_id,
            reply_markup=self._button if len(content) > 1 else None,
        )
        self._delivered = True

    async def show(self, text: str, button: types.InlineKeyboardMarkup | None = None) -> None:
        if not self._delivered:
            await self.bot.edit_message_text(
                text, inline_message_id=self.inline_message_id, reply_markup=button or self._button,
            )


def _input_media(item: MediaContent, as_document: bool, caption: str | None):
    file_id = item.telegram_file_id
    # no file_id: Telegram refused the photo and has it only as a file
    if (as_document or not file_id) and item.type != MediaType.AUDIO and item.telegram_document_file_id:
        return types.InputMediaDocument(media=item.telegram_document_file_id, caption=caption)
    if not file_id:
        return None
    if item.type == MediaType.VIDEO:
        return types.InputMediaVideo(media=file_id, caption=caption, supports_streaming=True, has_spoiler=item.is_blurred)
    if item.type == MediaType.PHOTO:
        return types.InputMediaPhoto(media=file_id, caption=caption, has_spoiler=item.is_blurred)
    if item.type == MediaType.GIF:
        return types.InputMediaAnimation(media=file_id, caption=caption, has_spoiler=item.is_blurred)
    return types.InputMediaAudio(media=file_id, caption=caption)
