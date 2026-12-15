"""Compatibility and transaction regression checks for the Stage 4.1 extraction."""
import datetime
import inspect
import unittest
from unittest.mock import AsyncMock, Mock

from sqlalchemy.dialects import postgresql

from test_stage1 import cache, crud, crud_statistics, db_models, repository_modules


class RepositoryCompatibilityTests(unittest.TestCase):
    def test_domain_functions_are_reexported_without_wrappers(self):
        for domain, repository in repository_modules.items():
            for name, value in vars(repository).items():
                if inspect.isfunction(value) and value.__module__ == repository.__name__:
                    legacy = crud_statistics if name in {'log_event', 'get_user_stats', 'get_service_stats'} else crud
                    with self.subTest(domain=domain, name=name):
                        self.assertIs(getattr(legacy, name), value)

    def test_search_constants_remain_compatible(self):
        music = repository_modules['music']
        saves = repository_modules['saves']
        for name in ('MUSIC_DOC', 'MUSIC_PLATFORMS', 'MUSIC_FUZZY_THRESHOLD'):
            self.assertIs(getattr(crud, name), getattr(music, name))
        for name in ('SAVES_DOC', 'FUZZY_WORD_THRESHOLD'):
            self.assertIs(getattr(crud, name), getattr(saves, name))
        self.assertIs(music._query_forms, saves._query_forms)
        self.assertIs(music._word_starts, saves._word_starts)
        self.assertEqual(str(music.MUSIC_DOC), "left(trim(coalesce(data->>'author', '')) || ' ' || coalesce(data->>'title', ''), 100)")
        self.assertEqual(str(saves.SAVES_DOC), "left(label || ' ' || coalesce(title, '') || ' ' || coalesce(caption, ''), 300)")


class RepositoryOperationTests(unittest.IsolatedAsyncioTestCase):
    async def test_premium_grant_keeps_row_lock_and_caller_transaction(self):
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        user = db_models.Users(user_id=42, premium_ends=now + datetime.timedelta(days=30),
                               settings_json={'profile': {'language': 'en'}}, stars_donated=100)
        session = AsyncMock()
        result = Mock()
        result.scalar_one_or_none.return_value = user
        session.execute.return_value = result
        cache.cache_delete.reset_mock()
        await crud.grant_sponsorship(session, 42, 7, stars_donated=0)
        statements = [call.args[0].compile(dialect=postgresql.dialect()) for call in session.execute.await_args_list]
        self.assertEqual(len(statements), 2)
        self.assertIn('FOR UPDATE', str(statements[0]))
        self.assertIn(user.premium_ends + datetime.timedelta(days=7), statements[1].params.values())
        self.assertIn({'profile': {'language': 'en'}, 'premium_expired_notified': False}, statements[1].params.values())
        cache.cache_delete.assert_awaited_once_with('user:42')
        session.commit.assert_not_awaited()

    async def test_media_delete_keeps_legacy_commit(self):
        session = AsyncMock()
        result = Mock()
        result.scalar_one_or_none.return_value = 17
        session.execute.return_value = result
        self.assertTrue(await crud.delete_media_cache(session, 'yt:42'))
        sql = str(session.execute.await_args.args[0].compile(dialect=postgresql.dialect()))
        self.assertIn('DELETE FROM', sql)
        self.assertIn('RETURNING', sql)
        session.commit.assert_awaited_once()

    async def test_music_search_keeps_fuzzy_fallback(self):
        session = AsyncMock()
        result = Mock()
        result.scalars.return_value.all.return_value = []
        session.execute.return_value = result
        self.assertEqual(await crud.search_cached_music(session, 'arctic monkys'), [])
        statements = [str(call.args[0].compile(dialect=postgresql.dialect())) for call in session.execute.await_args_list]
        self.assertEqual(len(statements), 3)
        self.assertIn('~*', statements[0])
        self.assertIn('set_config', statements[1])
        self.assertIn('<<%', statements[2])
        self.assertIn('strict_word_similarity', statements[2])
        session.commit.assert_not_awaited()

    async def test_legacy_statistics_adds_event_without_committing(self):
        session = AsyncMock()
        session.add = Mock()
        event = await crud_statistics.log_event(session, 'youtube', 42, 'download')
        self.assertEqual((event.user_id, event.status, event.service_name), (42, 'success', 'youtube'))
        session.add.assert_called_once_with(event)
        session.commit.assert_not_awaited()

    async def test_moderation_is_conditional_and_can_share_transaction(self):
        session = AsyncMock()
        result = Mock()
        result.scalar_one_or_none.return_value = None
        session.execute.return_value = result
        self.assertIsNone(await crud.moderate_public_save(session, 7, approve=False, commit=False))
        sql = str(session.execute.await_args.args[0].compile(dialect=postgresql.dialect()))
        self.assertIn('UPDATE user_saves', sql)
        self.assertIn('user_saves.is_public IS true', sql)
        self.assertIn('user_saves.is_approved IS false', sql)
        self.assertIn('RETURNING', sql)
        session.commit.assert_not_awaited()
        await crud.moderate_public_save(session, 7, approve=True)
        session.commit.assert_awaited_once()
