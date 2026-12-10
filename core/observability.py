"""Runtime instrumentation. Monitoring failures must not stop downloads."""
import asyncio
import logging
import time

from core.metrics import metrics, timed

logger = logging.getLogger(__name__)


def telegram_outcome(exc):
    # Match the finite set of aiogram exception classes, never raw messages.
    return {
        'TelegramRetryAfter': 'flood_wait',
        'TelegramForbiddenError': 'forbidden',
        'TelegramBadRequest': 'bad_request',
        'TelegramNetworkError': 'network_error',
        'CancelledError': 'cancelled',
    }.get(type(exc).__name__, 'error')


async def telegram_metrics(make_request, bot, method):
    name = type(method).__name__
    operation = name if name in {
        'GetUpdates', 'SendMessage', 'SendMediaGroup', 'SendPhoto', 'SendVideo',
        'SendAudio', 'SendAnimation', 'SendDocument', 'CopyMessage', 'CopyMessages',
        'EditMessageText', 'EditMessageReplyMarkup', 'AnswerCallbackQuery',
        'AnswerInlineQuery', 'SendInvoice', 'AnswerPreCheckoutQuery', 'RefundStarPayment',
        'GetChatMember', 'GetFile', 'SendChatAction', 'DeleteMessage',
    } else 'other'
    with timed('charlotte_telegram_request_duration_seconds', classify=telegram_outcome, method=operation):
        return await make_request(bot, method)


class MetricsServer:
    def __init__(self, manager, engine, *, probe_interval=60):
        self.manager = manager
        self.engine = engine
        self.probe_interval = probe_interval
        self.runner = None
        self.task = None
        self.started = time.time()
        self.probes = {}

    def gauges(self):
        for name, value in self.manager.metrics_snapshot().items():
            yield 'charlotte_download_' + name, (), value
        pool = self.engine.pool
        for name, value in (
            ('checked_out', pool.checkedout()), ('size', pool.size()),
            ('overflow', max(0, pool.overflow())), ('checked_in', pool.checkedin()),
        ):
            yield 'charlotte_db_pool_connections', (('state', name),), value
        yield 'charlotte_process_start_time_seconds', (), self.started
        yield from ((name, labels, value) for (name, labels), value in self.probes.items())

    async def _probe_redis(self, name, client):
        start = time.monotonic()
        ok = 0
        try:
            if client is not None:
                async with asyncio.timeout(2):
                    ok = int(bool(await client.ping()))
        except Exception:
            logger.debug('Metrics Redis probe failed', exc_info=True)
        labels = (('database', name),)
        self.probes['charlotte_redis_up', labels] = ok
        if client is not None:
            metrics.observe('charlotte_redis_ping_duration_seconds', time.monotonic() - start,
                            database=name, outcome='success' if ok else 'error')

    async def _probe_db(self):
        from sqlalchemy import text
        key = ('charlotte_db_probe_up', ())
        ok = 0
        start = time.monotonic()
        try:
            async with asyncio.timeout(3):
                async with self.engine.connect() as conn:
                    await conn.execute(text('SELECT 1'))
                    payments = (await conn.execute(text("SELECT status, count(*) FROM payments WHERE status IN ('pending','refund_pending') GROUP BY status"))).all()
                    recent = (await conn.execute(text("SELECT status, count(*) FROM payments WHERE created_at >= now() - interval '24 hours' GROUP BY status"))).all()
                    notices = (await conn.execute(text("SELECT status, count(*) FROM premium_compensation_notices WHERE status IN ('pending','sending') GROUP BY status"))).all()
            for metric, rows, states in (
                ('charlotte_payments_outstanding', payments, ('pending', 'refund_pending')),
                ('charlotte_payments_created_last_24h', recent, ('pending', 'completed', 'refund_pending', 'refunded')),
                ('charlotte_compensation_notices', notices, ('pending', 'sending')),
            ):
                values = dict(rows)
                for state in states:
                    self.probes[metric, (('status', state),)] = values.get(state, 0)
            ok = 1
            self.probes['charlotte_db_probe_last_success_timestamp_seconds', ()] = time.time()
        except Exception:
            # Never present stale queue lengths as current or invent zeroes.
            for item in tuple(self.probes):
                if item[0] in ('charlotte_payments_outstanding', 'charlotte_payments_created_last_24h', 'charlotte_compensation_notices'):
                    del self.probes[item]
            logger.debug('Metrics database probe failed', exc_info=True)
        finally:
            self.probes[key] = ok
            metrics.observe('charlotte_db_probe_duration_seconds', time.monotonic() - start,
                            outcome='success' if self.probes[key] else 'error')

    async def _probe_loop(self):
        from storage.cache import redis_client as redis_module
        while True:
            await asyncio.gather(self._probe_redis('bot', redis_module.redis_client),
                                 self._probe_redis('media', redis_module.media_redis_client),
                                 self._probe_db())
            await asyncio.sleep(self.probe_interval)

    async def start(self, host, port):
        from aiohttp import web  # already installed and locked by aiogram

        async def scrape(_request):
            return web.Response(text=metrics.render(self.gauges()),
                                headers={'Content-Type': 'text/plain; version=0.0.4; charset=utf-8'})

        app = web.Application()
        app.router.add_get('/metrics', scrape)
        self.runner = web.AppRunner(app, access_log=None)
        try:
            await self.runner.setup()
            await web.TCPSite(self.runner, host, port).start()
            self.task = asyncio.create_task(self._probe_loop(), name='metrics-probes')
        except BaseException:
            await self.close()
            raise

    async def close(self):
        if self.task is not None:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
            self.task = None
        if self.runner is not None:
            await self.runner.cleanup()
            self.runner = None
