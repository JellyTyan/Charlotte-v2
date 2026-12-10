import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import DefaultKeyBuilder, RedisStorage

from core.config import Config
from middlewares.stale_updates import StaleUpdatesMiddleware

bot: Bot | None = None
dp: Dispatcher | None = None


def create_bot_and_dispatcher(config: Config) -> tuple[Bot, Dispatcher]:
    global bot, dp

    from storage.cache.redis_client import redis_client

    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN is not set")

    session = None
    if config.TELEGRAM_LOCAL:
        session = AiohttpSession(
            api=TelegramAPIServer.from_base(config.TELEGRAM_SERVER_URL, is_local=True)
        )

    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        session=session,
    )

    storage = (
        RedisStorage(redis=redis_client, key_builder=DefaultKeyBuilder(with_destiny=True))
        if redis_client is not None
        else MemoryStorage()
    )

    dp = Dispatcher(storage=storage)
    # Drop expired messages before FSM reads state from Redis. Keep aiogram's
    # error and user-context middlewares in their original order.
    dp.update.outer_middleware.unregister(dp.fsm)
    dp.update.outer_middleware(StaleUpdatesMiddleware(config.UPDATE_MAX_AGE_SECONDS))
    dp.update.outer_middleware(dp.fsm)
    return bot, dp