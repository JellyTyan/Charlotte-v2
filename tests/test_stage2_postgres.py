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
        from storage.db.models import Base, Users, Chats, BotSetting, PremiumCompensationCampaign, PremiumCompensationNotice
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
            await conn.run_sync(lambda sync: Base.metadata.create_all(sync, tables=[Users.__table__, Chats.__table__, BotSetting.__table__,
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
