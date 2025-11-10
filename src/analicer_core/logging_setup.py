"""Centralized logging configuration for Analicer modules."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable, Optional

# Configuración de rutas
# __file__ = .../scrapymony/src/analicer_core/logging_setup.py
# parents[0] = analicer_core, parents[1] = src, parents[2] = scrapymony (project root)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOGS_DIR = PROJECT_ROOT / "logs"
LOGS_DIR.mkdir(exist_ok=True)

DEFAULT_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def configure_logging(name: Optional[str] = None, handlers: Optional[Iterable[logging.Handler]] = None,
                      level: int = logging.INFO) -> logging.Logger:
    """Configure logging for scripts ensuring file + console outputs.

    Parameters
    ----------
    name:
        Logger name. When omitted, returns root logger.
    handlers:
        Custom handlers to attach. If omitted, a console and file handler are created.
    level:
        Logging level. Defaults to INFO.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if handlers is None:
        logfile = LOG_DIR / "analicer_bot.log"
        file_handler = logging.FileHandler(logfile, encoding="utf-8")
        stream_handler = logging.StreamHandler()
        handlers = (file_handler, stream_handler)

    # Avoid duplicate handlers when configure_logging is called multiple times
    logger.handlers.clear()

    formatter = logging.Formatter(DEFAULT_FORMAT)
    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
