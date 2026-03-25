"""
Logging configuration for KnowledgeHub AI.
Uses loguru for structured logging with JSON output support.
"""

import sys
from typing import Optional

from loguru import logger

from config.settings import settings


def setup_logging(log_level: Optional[str] = None, log_format: Optional[str] = None) -> None:
    """
    Configure logging for the application.

    Args:
        log_level: Override log level from settings
        log_format: Override log format from settings
    """
    # Remove default handler
    logger.remove()

    level = log_level or settings.LOG_LEVEL
    fmt = log_format or settings.LOG_FORMAT

    if fmt == "json":
        # JSON format for production
        logger.add(
            sys.stdout,
            level=level,
            format="{message}",
            serialize=True,
            enqueue=True,
        )
    else:
        # Human-readable format for development
        logger.add(
            sys.stdout,
            level=level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                   "<level>{level: <8}</level> | "
                   "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                   "<level>{message}</level>",
            colorize=True,
            enqueue=True,
        )

    # Add file logging for errors
    logger.add(
        "logs/error.log",
        level="ERROR",
        rotation="10 MB",
        retention="30 days",
        compression="gz",
        enqueue=True,
    )

    # Add file logging for all levels
    logger.add(
        "logs/app.log",
        level="DEBUG",
        rotation="50 MB",
        retention="7 days",
        compression="gz",
        enqueue=True,
    )


def get_logger(name: str):
    """
    Get a logger instance with the given name.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Logger instance
    """
    return logger.bind(name=name)
