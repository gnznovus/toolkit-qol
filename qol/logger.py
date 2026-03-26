"""Logging helpers with predictable stream and file configuration."""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Optional, Union

# === Global Config ===
LEVEL = logging.INFO         # Default overall minimum logging level
STREAM_LEVEL = logging.INFO  # Console logging level
FILE_LEVEL = logging.DEBUG   # File logging level


def _to_level(level: Union[str, int, bool, None], fallback: int) -> int:
    if level is None:
        return fallback
    if isinstance(level, bool):
        return logging.INFO if level else logging.CRITICAL + 10
    if isinstance(level, str):
        return getattr(logging, level.upper(), fallback)
    return int(level)


def _clear_handlers(logger: logging.Logger) -> None:
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

def get_logger(
    name: str,
    level: Optional[Union[str, int, bool]] = None,
    *,
    enable_file: bool = True,
    stream: bool = True,
    stream_level: Optional[Union[str, int]] = None,
    file_level: Optional[Union[str, int]] = None,
    log_dir: Optional[Union[str, os.PathLike[str]]] = None,
    fmt: Optional[str] = '[%(asctime)s] %(levelname)s - %(message)s',
    datefmt: Optional[str] = '%Y-%m-%d %H:%M:%S',
    propagate: bool = False
) -> logging.Logger:
    """
    Creates a logger that logs to console and optionally to a file named logs/<name>.log,
    supporting global config overrides and per-handler levels.

    Args:
        name (str): Logger name and log filename base.
        level (str | int | bool | None): Overall logging level or toggle. Uses global LEVEL if None.
        enable_file (bool): Enable file logging.
        stream (bool): Enable console logging.
        stream_level (str | int | None): Console handler level, uses global STREAM_LEVEL if None.
        file_level (str | int | None): File handler level, uses global FILE_LEVEL if None.
        fmt (str): Log format.
        datefmt (str): Date format.
        propagate (bool): Logger propagation.

    Returns:
        logging.Logger
    """

    lvl = _to_level(level, LEVEL)
    s_level = _to_level(stream_level, STREAM_LEVEL)
    f_level = _to_level(file_level, FILE_LEVEL)

    logger = logging.getLogger(name)
    logger.setLevel(min(lvl, s_level, f_level))
    logger.propagate = propagate
    _clear_handlers(logger)

    formatter = logging.Formatter(fmt=fmt, datefmt=datefmt)

    if stream:
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(s_level)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    if enable_file and lvl <= logging.CRITICAL:
        logs_path = Path(log_dir) if log_dir is not None else Path.cwd() / "logs"
        logs_path.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(logs_path / f"{name}.log", encoding="utf-8")
        file_handler.setLevel(f_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
