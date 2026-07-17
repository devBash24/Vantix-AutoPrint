from __future__ import annotations

import logging
import sys


LOGGER_NAME = "vantix"


def is_dev_logging_enabled() -> bool:
    return not getattr(sys, "frozen", False)


def configure_logging(enabled: bool | None = None) -> bool:
    if enabled is None:
        enabled = is_dev_logging_enabled()

    logger = logging.getLogger(LOGGER_NAME)
    if not enabled:
        logger.setLevel(logging.INFO)
        return False

    if getattr(configure_logging, "_configured", False):
        return True

    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)s %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        )
    )

    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.propagate = False

    configure_logging._configured = True
    logger.debug("Development logging enabled.")
    return True
