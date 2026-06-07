"""
Structured logging configuration for ReviewHub.
Uses loguru for structured JSON logging in production.
"""

import sys
import logging
from loguru import logger
from app.core.config import settings


class InterceptHandler(logging.Handler):
    """Intercept standard logging to loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = logging.currentframe(), 0
        while frame and (depth == 0 or frame.f_code.co_filename == logging.__file__):
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def setup_logging():
    """Configure application logging."""
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)

    logger.remove()

    if settings.ENVIRONMENT == "production":
        logger.add(
            sys.stdout,
            format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | {name}:{function}:{line} | {message}",
            level="INFO",
            serialize=True,
        )
    else:
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:<8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
            level="DEBUG",
            colorize=True,
        )

    if settings.ENVIRONMENT == "production":
        logger.add(
            "logs/error.log",
            rotation="10 MB",
            retention="30 days",
            level="ERROR",
            serialize=True,
        )
        logger.add(
            "logs/app.log",
            rotation="50 MB",
            retention="90 days",
            level="INFO",
            serialize=True,
        )
