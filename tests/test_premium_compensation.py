"""Dependency-light tests for campaign validation and idempotent grant control flow."""
import datetime as dt
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import AsyncMock, Mock


# Isolate the SQL module from the application's eagerly initialized DB/Redis package.
spec = importlib.util.spec_from_file_location("compensation_sql", Path(__file__).resolve().parents[1] / "storage/db/premium_compensation.py")
comp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comp)


class CompensationTests(unittest.IsolatedAsyncioTestCase):
    def test_calendar_window_and_plain_text(self):
        params = comp.campaign_params('active', dt.datetime(2026, 12, 10, 12, tzinfo=dt.timezone.utc))
        self.assertEqual(params['cutoff'], dt.date(2026, 11, 11))
        self.assertIsNone(params['now'].tzinfo)
        self.assertEqual(comp.notification_text('<3 & thanks'), 'Charlotte Premium: +7 days\n\n<3 & thanks')
        with self.assertRaises(ValueError):
            comp.campaign_params('everyone')

    async def test_replay_does_not_update_users(self):
        session = AsyncMock()
        session.execute.return_value = Mock(scalar_one_or_none=Mock(return_value=None))
        self.assertIsNone(await comp.grant_compensation(session, 'a'*32, 99, 'active', 'Sorry'))
        self.assertEqual(session.execute.await_count, 1)
        session.commit.assert_not_awaited()

    async def test_grant_creates_outbox_before_caller_commit(self):
        session = AsyncMock()
        session.execute.side_effect = [Mock(scalar_one_or_none=Mock(return_value='a'*32)),
                                       Mock(scalar_one=Mock(return_value=4)), Mock()]
        self.assertEqual(await comp.grant_compensation(session, 'a'*32, 99, 'active', 'Sorry'), 4)
        statement = str(session.execute.await_args_list[1].args[0])
        self.assertIn('UPDATE users', statement)
        self.assertIn('INSERT INTO premium_compensation_notices', statement)
        self.assertIn('u.is_lifetime_premium IS FALSE', statement)
        session.commit.assert_not_awaited()

    async def test_invalid_note_never_executes_sql(self):
        session = AsyncMock()
        for note in (' ', 'x'*1501):
            with self.assertRaises(ValueError):
                await comp.grant_compensation(session, 'a'*32, 99, 'active', note)
        session.execute.assert_not_awaited()
