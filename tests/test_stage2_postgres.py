"""Opt-in PostgreSQL integration tests, with a unique, disposable schema."""
import asyncio
import os
import unittest
import uuid


@unittest.skipUnless(os.getenv('CHARLOTTE_TEST_DATABASE_URL'), 'requires an isolated PostgreSQL test database')
class PostgreSQLConcurrencyTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from sqlalchemy import text
        from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
        from storage.db.models import Base, Users, Chats, BotSetting, MediaCache, PlaylistWatch, PremiumCompensationCampaign, PremiumCompensationNotice, Statistics
        url = os.environ['CHARLOTTE_TEST_DATABASE_URL']
        self.schema = 'charlotte_test_' + uuid.uuid4().hex
        self.admin = create_async_engine(url)
        self.addAsyncCleanup(self.admin.dispose)
        async with self.admin.begin() as conn:
            await conn.execute(text(f'CREATE SCHEMA {self.schema}'))
        self.addAsyncCleanup(self.drop_schema)
        self.engine = create_async_engine(url, connect_args={'server_settings': {'search_path': self.schema}})
        self.addAsyncCleanup(self.engine.dispose)
        async with self.engine.begin() as conn:
            await conn.run_sync(lambda sync: Base.metadata.create_all(sync, tables=[Users.__table__, Chats.__table__, BotSetting.__table__, MediaCache.__table__, Statistics.__table__, PlaylistWatch.__table__,
                                                                                  PremiumCompensationCampaign.__table__, PremiumCompensationNotice.__table__]))
        self.sessions = async_sessionmaker(self.engine, expire_on_commit=False)

    async def drop_schema(self):
        from sqlalchemy import text
        async with self.admin.begin() as conn:
            await conn.execute(text(f'DROP SCHEMA {self.schema} CASCADE'))

    async def test_parallel_create_user_and_rollback(self):
        from storage.db.crud import create_user, get_user
        async def create():
            async with self.sessions() as s:
                user, created = await create_user(s, 42)
                await s.commit()
                return user.id, created
        results = await asyncio.wait_for(asyncio.gather(*(create() for _ in range(8))), 20)
        self.assertEqual(len({r[0] for r in results}), 1)
        self.assertEqual(sum(r[1] for r in results), 1)
        async with self.sessions() as s:
            await create_user(s, 43)
            await s.rollback()
        async with self.sessions() as s:
            self.assertIsNone(await get_user(s, 43))

    async def test_channel_file_replaces_the_users_file(self):
        from models.media_cache import CacheItemMetadata, CacheMetadata, MediaCacheDTO
        from storage.db.crud import get_media_cache, replace_file_id, upsert_media_cache
        async with self.sessions() as s:
            await upsert_media_cache(s, MediaCacheDTO(
                cache_key='one', media_type='audio', platform='spotify', telegram_file_id='old',
                data=CacheMetadata(title='it\'s "old-fashioned" песня', full_cover='BQACcover')))
            await upsert_media_cache(s, MediaCacheDTO(
                cache_key='many', media_type='gallery', platform='twitter',
                data=CacheMetadata(items=[CacheItemMetadata(file_id='AgAC_-1'), CacheItemMetadata(raw_file_id='BQAC2')])))
            await replace_file_id(s, 'one', 'old', 'new')
            await replace_file_id(s, 'one', 'BQACcover', 'BQACcover2')
            await replace_file_id(s, 'many', 'AgAC_-1', 'AgAC9')
            one, many = await get_media_cache(s, 'one'), await get_media_cache(s, 'many')
        self.assertEqual((one.telegram_file_id, one.telegram_document_file_id, one.data.full_cover), ('new', None, 'BQACcover2'))
        self.assertEqual(one.data.title, 'it\'s "old-fashioned" песня')
        self.assertEqual([(i.file_id, i.raw_file_id) for i in many.data.items], [('AgAC9', None), (None, 'BQAC2')])

    async def test_playlist_watch(self):
        """The whole life of a followed playlist: button, new tracks, failures, many at once, a closed playlist."""
        import datetime
        from types import SimpleNamespace as NS
        from unittest.mock import AsyncMock, patch
        from aiogram.exceptions import TelegramForbiddenError
        from handlers import playlists as buttons
        from models.errors import BotError, ErrorCode
        from models.service_list import Services
        from storage.db.crud import get_user, purge_departed
        from storage.db.repositories.playlists import add_keys, add_watch, list_watches, take_offered
        from tasks import playlist_watch as pw
        from utils import playlist_follow

        def tracks(*ids):
            return [{'id': f'id{i}', 'isrc': f'ISRC{i}', 'artist': 'A', 'title': f'T{i}', 'url': f'u{i}'} for i in ids]

        def playlist(*ids):
            return {'type': 'playlist', 'id': 'P', 'title': 'Mix <1>', 'tracks': tracks(*ids)}

        redis, sent, texts, fail = {}, [], [], {}
        i18n = NS(get=lambda key, **kw: key + (str(kw) if kw else ''))

        async def cache_set(key, data, ttl):
            redis[key] = data

        async def cache_get(key):
            return redis.get(key)

        async def send_track(track, url, message, http, service, user_id):
            if error := fail.get(track['id']) or fail.get(message.chat.id):
                raise error
            sent.append((message.chat.id, track['id']))

        class Bot:
            async def __call__(self, method, **kw):
                texts.append((method.chat_id, method.text, [b.callback_data for r in method.reply_markup.inline_keyboard for b in r] if method.reply_markup else []))

        async def follow(user_id):
            async with self.sessions() as s:
                markup = await playlist_follow.follow_button(playlist(1, 2), 'https://x/P', Services.SPOTIFY, user_id, user_id, s, i18n)
                call = NS(data=markup.inline_keyboard[0][0].callback_data, from_user=NS(id=user_id), answer=AsyncMock(),
                          message=NS(edit_reply_markup=AsyncMock()))
                await buttons.follow(call, i18n, s)
                return call

        async def check(*ids, error=None):
            """Pretend that six hours have passed."""
            sent.clear(), texts.clear()
            async with self.sessions() as s:
                for user in (1, 2):
                    for watch in await list_watches(s, user):
                        watch.check_at = pw.utcnow() - datetime.timedelta(seconds=1)
                await s.commit()
            read = AsyncMock(side_effect=error, return_value=playlist(*ids))
            with patch.object(pw, 'read_metadata', read):
                result = await pw.check_next(Bot(), None, NS(get_translator_by_locale=lambda lang: i18n))
                self.assertFalse(await pw.check_next(Bot(), None, None))  # read once for everybody, not due again
            self.assertEqual(read.await_count, int(result))
            return sorted(sent)

        for target in (patch.object(playlist_follow, 'cache_set', cache_set), patch.object(buttons, 'cache_get', cache_get),
                       patch.object(pw, 'database_manager', NS(async_session=self.sessions)), patch.object(pw, 'send_track', send_track)):
            target.start()
            self.addCleanup(target.stop)

        call = await follow(1)
        self.assertEqual(call.answer.await_args.args[0], 'watch-on')
        await follow(2)
        self.assertEqual(await check(2, 1), [])  # another order, nothing new
        self.assertEqual(await check(1), [])  # an incomplete list
        moved = tracks(1)[0] | {'id': 'other'}  # the same recording under a new id
        self.assertEqual(pw.new_tracks([moved, *tracks(3, 3)], NS(seen=['id1', 'ISRC1'], offered=[])), tracks(3))
        self.assertEqual(await check(1, 2, 3), [(1, 'id3'), (2, 'id3')])
        self.assertIn('Mix &lt;1&gt;', texts[0][1])
        self.assertEqual(await check(1, 2, 3), [])

        # a temporary failure is repeated, a track that can't be had is named once
        fail['id4'] = BotError(code=ErrorCode.INTERNAL_ERROR)
        self.assertEqual(await check(1, 2, 3, 4), [])
        self.assertEqual(texts, [])
        fail['id4'] = BotError(code=ErrorCode.TRACK_NOT_FOUND)
        await check(1, 2, 3, 4)
        self.assertIn('skipped-track', texts[0][1])
        await check(1, 2, 3, 4)
        self.assertEqual(texts, [])

        # one blocked follower does not stop the other
        fail[1] = TelegramForbiddenError(method=NS(), message='blocked')
        self.assertEqual(await check(1, 5), [(2, 'id5')])
        async with self.sessions() as s:
            self.assertIsNotNone((await get_user(s, 1)).blocked_at)
        self.assertEqual(await check(1, 5, 6), [(2, 'id6')])

        # many at once: one offer, and its button works once
        many = range(10, 25)
        self.assertEqual(await check(1, *many), [])
        self.assertEqual([b.split(':')[0] for b in texts[0][2]], ['watch_all', 'watch_off'])
        await check(1, *many)
        self.assertEqual(texts, [])
        async with self.sessions() as s:
            [watch] = await list_watches(s, 2)
            self.assertEqual(await take_offered(s, watch.id, 1), set())  # someone else's button
            press = NS(data=f'watch_all:{watch.id}', from_user=NS(id=2), bot=Bot(), answer=AsyncMock(),
                       message=NS(message_id=7, edit_reply_markup=AsyncMock()))
            with patch.object(buttons, 'read_metadata', AsyncMock(side_effect=BotError(code=ErrorCode.INTERNAL_ERROR))), \
                    self.assertRaises(BotError):
                await buttons.download_offered(press, i18n, s, None)
            with patch.object(buttons, 'read_metadata', AsyncMock(return_value=playlist(1, 99, *many))), \
                    patch.object(buttons, 'dispatch_music', AsyncMock()) as dispatch:
                await buttons.download_offered(press, i18n, s, None)
                await buttons.download_offered(press, i18n, s, None)
            dispatch.assert_awaited_once()
            self.assertEqual(dispatch.await_args.args[0]['tracks'], tracks(*many))
            self.assertEqual(press.answer.await_args.args[0], 'watch-nothing')
            await add_keys(s, watch.id, offered=[k for i in many for k in (f'id{i}', f'ISRC{i}')])
            self.assertEqual(await take_offered(s, watch.id, 2), {k for i in many for k in (f'id{i}', f'ISRC{i}')})
            self.assertEqual(await take_offered(s, watch.id, 2), set())
            await s.commit()
        self.assertEqual(await check(1, *many), [])

        # an outage changes nothing, a deleted playlist is dropped after a day
        for _ in range(6):
            await check(error=BotError(code=ErrorCode.INTERNAL_ERROR))
        for _ in range(3):
            await check(error=BotError(code=ErrorCode.NOT_FOUND))
        self.assertEqual(texts, [])
        await check(error=BotError(code=ErrorCode.NOT_FOUND))
        self.assertIn('watch-gone', texts[0][1])
        async with self.sessions() as s:
            self.assertEqual(await list_watches(s, 2), [])

            # the limit holds for simultaneous presses too
            async def add(i):
                async with self.sessions() as own:
                    result = await add_watch(own, 3, 'Spotify', f'P{i}', 'u', 't', [], 3, pw.utcnow())
                    await own.commit()
                    return result
            added = await asyncio.gather(*(add(i) for i in range(8)))
            self.assertEqual(sum(bool(a) for a in added), 3)
            self.assertEqual(len(await list_watches(s, 3)), 3)

            self.assertEqual(len(await list_watches(s, 1)), 1)
            menu = NS(settings=NS(back=lambda: 'back'), get=i18n.get)
            [mine] = await list_watches(s, 1)
            with patch.object(buttons, 'safe_edit_text', AsyncMock()) as edit:
                await buttons.watch_list(NS(data=f'watch_del:{mine.id}', from_user=NS(id=2), answer=AsyncMock()), menu, s)
                self.assertEqual(len(await list_watches(s, 1)), 1)  # someone else's playlist stays
                for data, text in (('watch_list', "watch-list{'count': 1, 'limit': 3}"), (f'watch_del:{mine.id}', "watch-list-empty{'limit': 3}")):
                    await buttons.watch_list(NS(data=data, from_user=NS(id=1), answer=AsyncMock()), menu, s)
                    self.assertEqual(edit.await_args.args[1], text)
            await add_watch(s, 1, 'Spotify', 'P', 'u', 't', [], 3, pw.utcnow())
            (await get_user(s, 1)).blocked_at = pw.utcnow() - datetime.timedelta(days=31)
            await s.commit()
            await purge_departed(s)
            self.assertEqual(await list_watches(s, 1), [])

    async def test_music_refresh_queue(self):
        import datetime
        from unittest.mock import patch
        from models.media_cache import CacheMetadata, MediaCacheDTO
        from storage.db.crud import upsert_media_cache
        from tasks import music_refresh
        async def put(key, platform='spotify'):
            async with self.sessions() as s:
                await upsert_media_cache(s, MediaCacheDTO(cache_key=key, media_type='audio', platform=platform, telegram_file_id='id', data=CacheMetadata(title='T')))
        async def queue(**kwargs):
            work, cursor = [], None
            while found := await music_refresh._next(cursor, since, **kwargs):
                cursor, row, qualities = found
                work.append((row.cache_key, qualities))
            return work
        with patch.object(music_refresh.database_manager, 'async_session', self.sessions):
            for key, platform in (('A:default', 'spotify'), ('B:default', 'deezer'), ('B:lossless', 'deezer'), ('SC_1:default', 'soundcloud'),
                                  ('spotify:77:default', 'spotify'), ('V:default', 'youtube')):
                await put(key, platform)
            since = datetime.datetime.now(datetime.timezone.utc)
            await put('NEW:default')
            self.assertEqual(await queue(), [('NEW:default', ['lossless']), ('SC_1:default', ['default']), ('B:lossless', ['lossless']),
                                             ('B:default', ['default']), ('A:default', ['default', 'lossless'])])
            self.assertEqual(await queue(lossless=False), [('SC_1:default', ['default']), ('B:default', ['default']), ('A:default', ['default'])])
            for key in ('A:default', 'B:default', 'B:lossless', 'SC_1:default'):
                await music_refresh._mark(key)
            self.assertEqual(await queue(), [('NEW:default', ['lossless']), ('A:default', ['lossless'])])
            again = await queue(soundcloud_since=datetime.datetime.now(datetime.timezone.utc))
            self.assertEqual(again, [('NEW:default', ['lossless']), ('SC_1:default', ['default']), ('A:default', ['lossless'])])
            await music_refresh._mark('A:default', {'no_lossless': "it's \"gone\""}, refreshed=False)
            await put('NEW:lossless')
            self.assertEqual(await queue(), [])
            # downloaded only as FLAC: inline search needs the ordinary one
            await put('FLAC:lossless')
            self.assertEqual(await queue(), [('FLAC:lossless', ['default'])])
            self.assertEqual(await queue(lossless=False), [('FLAC:lossless', ['default'])])
            await music_refresh._mark('FLAC:lossless', {'no_default': 'gone'}, refreshed=False)
            self.assertEqual(await queue(), [])

    async def test_statistics_groups_add_up_and_respect_the_period(self):
        import datetime
        from sqlalchemy import delete, null
        from storage.db.models import Statistics, Users
        from storage.db.repositories.statistics import get_db_overview_stats, get_request_stats, get_top_services, get_user_counts
        now = datetime.datetime.now(datetime.timezone.utc)
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        day = datetime.timedelta(days=1)
        today = datetime.date.today()
        async with self.sessions() as s:
            s.add_all([
                Users(user_id=1, last_used=today, language_code='ru'),
                Users(user_id=2, last_used=today - 29 * day),
                Users(user_id=3, last_used=today - 30 * day),
                Users(user_id=4, last_used=null()),
                Users(user_id=5, last_used=today, language_code='en', blocked_at=now),  # active, then blocked
            ])
            s.add_all([Statistics(service_name='TikTok', user_id=uid, event_type='download', event_time=at, status=status)
                       for uid, at, status in (
                           (6, now - 91 * day, 'success'), (1, midnight, 'success'), (9, midnight - datetime.timedelta(microseconds=1), 'failed_download'),
                           (8, midnight - 6 * day, 'success'), (7, midnight - 29 * day, 'success'))])
            await s.commit()
            overview = await get_db_overview_stats(s)
            users = overview['users']
            self.assertEqual((users['active_month'], users['inactive'], users['blocked'], users['total']), (2, 2, 1, 5))
            self.assertEqual((users['active_today'], users['active_week']), (1, 1))
            self.assertEqual({tuple(row) for row in overview['languages']}, {('ru', 1), (None, 1)})
            self.assertEqual(await get_user_counts(s), {'today': 1, 'yesterday': 1, 'week': 3, 'month': 4})
            self.assertEqual(await get_request_stats(s), {
                'today': 1, 'week': 3, 'month': 4, 'failed': 1, 'previous': 0, 'all_time': 5})
            await s.execute(delete(Statistics).where(Statistics.user_id == 6))  # the cleanup
            requests = await get_request_stats(s)
            self.assertEqual((requests['previous'], requests['all_time']), (None, 5))
            self.assertEqual([tuple(row) for row in await get_top_services(s)], [('TikTok', 4)])

    async def test_settings_concurrent_writes_and_global_toggle(self):
        from sqlalchemy import select, update
        from storage.db.crud import (create_user, get_user_settings, update_user_settings,
                                     create_chat, get_chat_settings, update_chat_settings,
                                     get_global_settings, toggle_global_blocked_service)
        from storage.db.models import Users
        async with self.sessions() as s:
            await create_user(s, 42)
            await create_chat(s, -42, 42)
            await s.execute(update(Users).where(Users.user_id == 42).values(settings_json={'premium_expired_notified': False}))
            await s.commit()
        async def set_user(field, value):
            async with self.sessions() as s:
                settings = await get_user_settings(s, 42, for_update=True)
                await asyncio.sleep(.02)
                setattr(settings.profile, field, value)
                await update_user_settings(s, 42, settings)
                await s.commit()
        async def ban_in_chat(user):
            async with self.sessions() as s:
                settings = await get_chat_settings(s, -42, for_update=True)
                await asyncio.sleep(.02)
                settings.profile.banned_users.add(user)
                await update_chat_settings(s, -42, settings)
                await s.commit()
        async def toggle(service):
            async with self.sessions() as s:
                await toggle_global_blocked_service(s, service)
                await s.commit()
        await asyncio.wait_for(asyncio.gather(set_user('language', 'ru'), set_user('notifications', False),
                                              ban_in_chat(1), ban_in_chat(2), toggle('youtube'), toggle('spotify')), 20)
        async with self.sessions() as s:
            settings = await get_user_settings(s, 42)
            self.assertEqual(settings.profile.language, 'ru')
            self.assertFalse(settings.profile.notifications)
            raw = (await s.execute(select(Users.settings_json).where(Users.user_id == 42))).scalar_one()
            self.assertIs(raw['premium_expired_notified'], False)
            chat = await get_chat_settings(s, -42)
            self.assertEqual(chat.profile.banned_users, {1, 2})
            self.assertEqual(set((await get_global_settings(s))['blocked_services']), {'youtube', 'spotify'})


    async def test_group_becomes_supergroup(self):
        from storage.db.crud import get_chat, migrate_chat
        from storage.db.models import Chats
        for old, new, known in ((-1, -101, False), (-2, -102, True)):
            async with self.sessions() as s:
                s.add(Chats(chat_id=old, owner_id=42, settings_json={'profile': {'language': 'ru', 'banned_users': [1]}}))
                if known:
                    s.add(Chats(chat_id=new, owner_id=0, settings_json={'profile': {'language': 'uk'}}, bot_status='administrator'))
                await s.commit()
                for _ in range(2):  # Telegram may deliver the message twice
                    await migrate_chat(s, old, new)
                    await s.commit()
            async with self.sessions() as s:
                self.assertIsNone(await get_chat(s, old))
                chat = await get_chat(s, new)
                self.assertEqual(chat.owner_id, 42)
                self.assertEqual(chat.settings_json, {'profile': {'language': 'uk' if known else 'ru', 'banned_users': [1]}})
                self.assertEqual(chat.bot_status, 'administrator' if known else None)

    async def _compensation_fixture(self, date_column=False):
        import datetime as dt
        from sqlalchemy import text
        now = dt.datetime(2026, 12, 10, 12, 0)
        async with self.sessions() as s:
            if date_column:
                await s.execute(text("ALTER TABLE users ALTER COLUMN premium_ends TYPE date"))
            # User 1: free; 2: current paid; 3: lifetime; 4: old active premium;
            # 5: expired; 6: banned; 7: blocked; 8: inactive free; 9: cutoff;
            # 10: just outside window; 11: expiry today (DATE inclusive).
            await s.execute(text("""
                INSERT INTO users (user_id,is_banned,is_lifetime_premium,stars_donated,
                    premium_ends,last_used,settings_json,blocked_at)
                VALUES
                (1,false,false,0,NULL,'2026-12-10','{}',NULL),
                (2,false,false,175,'2026-12-25','2026-12-10','{"profile":{"language":"ru"},"premium_expired_notified": true}',NULL),
                (3,false,true,300,'2026-12-25','2026-12-10','{}',NULL),
                (4,false,false,100,'2026-12-25','2026-09-01','{}',NULL),
                (5,false,false,20,'2026-11-30','2026-12-10','{}',NULL),
                (6,true,false,0,NULL,'2026-12-10','{}',NULL),
                (7,false,false,0,NULL,'2026-12-10','{}',now()),
                (8,false,false,0,NULL,'2026-09-01','{}',NULL),
                (9,false,false,0,NULL,'2026-11-11','{}',NULL),
                (10,false,false,0,NULL,'2026-11-10','{}',NULL),
                (11,false,false,100,'2026-12-10','2026-09-01','{}',NULL)
            """))
            await s.commit()
        return now

    async def test_compensation_active_and_concurrent_replay(self):
        from sqlalchemy import text
        from storage.db.premium_compensation import grant_compensation, claim_notice, finish_notice
        now = await self._compensation_fixture()

        async def grant():
            async with self.sessions() as s:
                count = await grant_compensation(s, 'a'*32, 99, 'active', 'Sorry! — Charlotte', now=now)
                await s.commit()
                return count

        results = await asyncio.wait_for(asyncio.gather(grant(), grant()), 20)
        self.assertCountEqual(results, [4, None])
        async with self.sessions() as s:
            ids = (await s.execute(text("SELECT user_id FROM premium_compensation_notices ORDER BY user_id"))).scalars().all()
            self.assertEqual(ids, [1, 2, 5, 9])
            rows = {r.user_id: r for r in (await s.execute(text(
                "SELECT user_id, CAST(premium_ends AS text) AS ends, stars_donated, settings_json, is_lifetime_premium FROM users"
            ))).mappings()}
            self.assertEqual(rows[1].ends, '2026-12-17 12:00:00')
            self.assertEqual(rows[2].ends, '2027-01-01 00:00:00')
            self.assertEqual(rows[2].stars_donated, 175)
            self.assertEqual(rows[2].settings_json['profile']['language'], 'ru')
            self.assertFalse(rows[2].settings_json['premium_expired_notified'])
            self.assertTrue(rows[3].is_lifetime_premium)
            self.assertEqual(rows[3].ends, '2026-12-25 00:00:00')
            self.assertEqual(rows[5].ends, '2026-12-17 12:00:00')
            notice = await claim_notice(s)
            await s.commit()
            self.assertEqual(notice['user_id'], 1)
            self.assertTrue(notice['reachable'])
        # Crash / restart: expired lease is reclaimed, but stale worker cannot finalize it.
        async with self.sessions() as s:
            await s.execute(text("UPDATE premium_compensation_notices SET available_at=now()-INTERVAL '1 second' WHERE user_id=1"))
            await s.commit()
        async with self.sessions() as s:
            reclaimed = await claim_notice(s)
            self.assertEqual(reclaimed['user_id'], 1)
            self.assertEqual(reclaimed['attempts'], 2)
            await finish_notice(s, notice, 'failed')
            await finish_notice(s, reclaimed, 'sent')
            await s.commit()
            self.assertEqual((await s.execute(text("SELECT status FROM premium_compensation_notices WHERE user_id=1"))).scalar_one(), 'sent')

    async def test_compensation_premium_date_schema_and_rollback(self):
        from sqlalchemy import text
        from storage.db.premium_compensation import grant_compensation
        now = await self._compensation_fixture(date_column=True)
        async with self.sessions() as s:
            self.assertEqual(await grant_compensation(s, 'b'*32, 99, 'premium', 'Sorry', now=now), 3)
            await s.rollback()
        async with self.sessions() as s:
            self.assertEqual((await s.execute(text("SELECT count(*) FROM premium_compensation_campaigns"))).scalar_one(), 0)
            self.assertEqual(await grant_compensation(s, 'b'*32, 99, 'premium', 'Sorry', now=now), 3)
            await s.commit()
            ids = (await s.execute(text("SELECT user_id FROM premium_compensation_notices ORDER BY user_id"))).scalars().all()
            self.assertEqual(ids, [2, 4, 11])
            ends = dict((await s.execute(text("SELECT user_id, CAST(premium_ends AS text) FROM users"))).all())
            self.assertEqual(ends[2], '2027-01-01')
            self.assertEqual(ends[11], '2026-12-17')
            self.assertEqual(ends[3], '2026-12-25')
            self.assertIsNone(ends[1])
