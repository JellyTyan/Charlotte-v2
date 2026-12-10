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
        from storage.db.models import Base, Users, Chats, BotSetting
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
            await conn.run_sync(lambda sync: Base.metadata.create_all(sync, tables=[Users.__table__, Chats.__table__, BotSetting.__table__]))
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
