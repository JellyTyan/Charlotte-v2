import json
import logging
import unittest

from core.logger import JSONFormatter, setup_logger


class TestLogger(unittest.TestCase):
    def setUp(self):
        self.formatter = JSONFormatter()

    def test_json_formatter_basic(self):
        record = logging.LogRecord(
            name="test_logger",
            level=logging.INFO,
            pathname=__file__,
            lineno=10,
            msg="Hello, world!",
            args=(),
            exc_info=None,
        )
        formatted = self.formatter.format(record)
        data = json.loads(formatted)

        self.assertEqual(data["level"], "INFO")
        self.assertEqual(data["logger"], "test_logger")
        self.assertEqual(data["msg"], "Hello, world!")
        self.assertIn("time", data)
        self.assertTrue(data["time"].endswith("Z"))

    def test_json_formatter_extra_fields(self):
        record = logging.LogRecord(
            name="test_logger",
            level=logging.WARNING,
            pathname=__file__,
            lineno=25,
            msg="User action occurred",
            args=(),
            exc_info=None,
        )
        record.user_id = 987654
        record.provider = "youtube"

        formatted = self.formatter.format(record)
        data = json.loads(formatted)

        self.assertEqual(data["user_id"], 987654)
        self.assertEqual(data["provider"], "youtube")

    def test_json_formatter_exception(self):
        try:
            raise ValueError("Test error message")
        except ValueError:
            import sys

            exc_info = sys.exc_info()

        record = logging.LogRecord(
            name="test_logger",
            level=logging.ERROR,
            pathname=__file__,
            lineno=45,
            msg="Failure encountered",
            args=(),
            exc_info=exc_info,
        )
        formatted = self.formatter.format(record)
        data = json.loads(formatted)

        self.assertEqual(data["level"], "ERROR")
        self.assertIn("exception", data)
        self.assertIn("ValueError: Test error message", data["exception"])

    def test_setup_logger(self):
        logger = setup_logger()
        self.assertIsNotNone(logger)
        root = logging.getLogger()
        self.assertEqual(len(root.handlers), 2)


if __name__ == "__main__":
    unittest.main()
