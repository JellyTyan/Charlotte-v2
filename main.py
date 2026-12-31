import asyncio
import os

import httpx
from dotenv import load_dotenv

from core.bot_commands import set_default_commands
from core.config import settings
from core.error_handler import register_error_handler
from core.loader import create_bot_and_dispatcher
from core.logger import setup_logger
from core.observability import MetricsServer, telegram_metrics
from handlers import user_router, admin_router
from middlewares.ban_check import BanCheckMiddleware
from middlewares.button_owner import UserContextMiddleware, ButtonOwnerMiddleware
from middlewares.db import DbSessionMiddleware
from middlewares.i18n import TranslatorRunnerMiddleware
from middlewares.rate_limiter import RateLimiter
from modules.inline.handler import inline_router
from modules.payment.router import payment_router
from modules.services.router import service_router
from storage.cache.redis_client import close_redis, init_redis
from storage.db import database_manager
from storage.db.crud import sync_historical_donations
from tasks.scheduled import start_scheduled_tasks, stop_scheduled_tasks
from utils.i18n import create_translator_hub

load_dotenv()


async def main():
    logger = setup_logger()
    logger.info("🚀 Charlotte-v2 Bot starting...")

    logger.info("📁 Creating storage directories...")
    os.makedirs("storage/temp", exist_ok=True)
    logger.info("✅ Storage directories created")

    logger.info("📋 Initializing DataBase...")
    await database_manager.init_db()

    logger.info("📋 Initializing Redis Client...")
    await init_redis()

    logger.info("🔄 Checking and syncing historical donations...")
    try:
        async with database_manager.async_session() as session:
            synced_count = await sync_historical_donations(session)
            await session.commit()
            if synced_count > 0:
                logger.info(f"✅ Historical donations synced: {synced_count} users updated")
            else:
                logger.info("✅ Historical donations already up to date")
    except Exception as e:
        logger.error(f"⚠️ Failed to sync historical donations on startup: {e}")

    logger.info("📋 Loading configuration...")
    logger.info(f"✅ Configuration loaded. Admin ID: {settings.ADMIN_ID}")

    logger.info("🤖 Initializing Bot and Dispatcher...")
    bot, dp = create_bot_and_dispatcher(settings)

    if settings.METRICS_ENABLED:
        bot.session.middleware(telegram_metrics)

    bot_info = await bot.get_me()
    logger.info(f"✅ Bot initialized: @{bot_info.username} ({bot_info.first_name})")

    from modules.payment.video import refund_orphaned_video_payments
    try:
        n = await refund_orphaned_video_payments(bot, database_manager.async_session)
        if n:
            logger.info(f"💸 Refunded interrupted paid downloads: {n}")
    except Exception as e:
        logger.error(f"⚠️ Failed to refund orphaned payments: {e}")

    logger.info("⚙️ Setting up workflow data...")
    core_client = httpx.AsyncClient(
        base_url=settings.LOSSLESS_CORE_URL,
        timeout=None,  # noqa: S113 long-polling downloads, core has its own deadlines
    )
    dp.workflow_data.update(
        http_client=core_client,
        config=settings,
        logger=logger,
        dp=dp,
    )

    logger.info("⚙️ Setting up middlewares...")
    translator_hub = create_translator_hub()
    dp["_translator_hub"] = translator_hub

    dp.update.middleware(DbSessionMiddleware(database_manager.async_session))
    dp.update.middleware(TranslatorRunnerMiddleware())
    dp.update.middleware(BanCheckMiddleware())
    dp.update.outer_middleware(UserContextMiddleware())
    dp.callback_query.middleware(ButtonOwnerMiddleware())
    dp.message.middleware(RateLimiter(rate=10, per=60))
    logger.info("✅ All middlewares registered")

    logger.info("⚙️ Registering routers...")
    dp.include_router(user_router)
    dp.include_router(payment_router)
    dp.include_router(admin_router)
    dp.include_router(inline_router)
    dp.include_router(service_router)
    logger.info("✅ All handlers registered")

    register_error_handler(dp, bot)
    logger.info("✅ Error handler registered")

    dp.shutdown.register(on_shutdown)
    try:
        if settings.METRICS_ENABLED:
            from tasks.task_manager import task_manager
            server = MetricsServer(task_manager, database_manager.engine)
            try:
                await server.start("0.0.0.0", settings.METRICS_PORT)  # noqa: S104 - internal Compose network, no published port
                dp.workflow_data["metrics_server"] = server
            except Exception:
                logger.exception("Metrics endpoint unavailable; continuing without monitoring")
        logger.info("Setting default commands...")
        await set_default_commands(bot)
        # Preserve payments; the stale-update middleware discards old messages.
        await bot.delete_webhook(drop_pending_updates=False)
        dp.workflow_data["scheduled_tasks"] = start_scheduled_tasks(bot, translator_hub)
        logger.info("Bot ready to receive messages")
        await dp.start_polling(bot, tasks_shutdown_timeout=60)
    finally:
        # Also clean up if set_default_commands/delete_webhook/polling startup fails.
        await on_shutdown(dp)
        await bot.session.close()


async def on_shutdown(dispatcher):
    data = dispatcher.workflow_data
    if data.get("_shutdown_done", False):
        return
    data["_shutdown_done"] = True
    logger = data["logger"]
    await stop_scheduled_tasks(data.pop("scheduled_tasks", []))
    from handlers.admin_panel.background import stop as stop_admin_tasks
    await stop_admin_tasks()
    metrics_server = data.pop("metrics_server", None)
    if metrics_server is not None:
        try:
            await metrics_server.close()
        except Exception:
            logger.exception("Failed to stop metrics server")
    core_client = data.pop("http_client", None)
    if core_client is not None:
        try:
            await core_client.aclose()
        except Exception:
            logger.exception("Failed to close core HTTP client")
    await close_redis()
    await database_manager.close()


if __name__ == "__main__":
    asyncio.run(main())
