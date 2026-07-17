import logging
import unittest

from app.logging import LOGGER_NAME, configure_logging


class LoggingSetupTests(unittest.TestCase):
    def setUp(self) -> None:
        logger = logging.getLogger(LOGGER_NAME)
        logger.handlers.clear()
        logger.propagate = True
        if hasattr(configure_logging, "_configured"):
            configure_logging._configured = False

    def tearDown(self) -> None:
        self.setUp()

    def test_configure_logging_enables_debug_console_logger(self) -> None:
        enabled = configure_logging(enabled=True)
        logger = logging.getLogger(LOGGER_NAME)

        self.assertTrue(enabled)
        self.assertEqual(logger.level, logging.DEBUG)
        self.assertEqual(len(logger.handlers), 1)
        self.assertFalse(logger.propagate)

    def test_configure_logging_can_stay_disabled(self) -> None:
        enabled = configure_logging(enabled=False)
        logger = logging.getLogger(LOGGER_NAME)

        self.assertFalse(enabled)
        self.assertEqual(logger.level, logging.INFO)
        self.assertEqual(logger.handlers, [])
