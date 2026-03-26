"""Retry decorator with exponential backoff support."""

from __future__ import annotations

import logging
import random
import time
from functools import wraps
from typing import Callable, Optional, Tuple, Type, TypeVar, Union

F = TypeVar("F", bound=Callable)

def retry(
    retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    jitter: float = 0.1,
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = Exception,
    logger: Optional[logging.Logger] = None,
):
    """
    Retry decorator with exponential backoff and jitter.
    
    Args:
        retries: Number of attempts before giving up.
        delay: Initial delay between retries in seconds.
        backoff: Multiplier for delay growth after each retry.
        jitter: Random +/- seconds added to delay to avoid thundering herd.
        exceptions: Exception(s) to catch and retry on.
        logger: Custom logger instance to log retry attempts.
    """
    if retries < 1:
        raise ValueError("retries must be at least 1")
    if delay < 0:
        raise ValueError("delay must be >= 0")
    if backoff < 1:
        raise ValueError("backoff must be >= 1")
    if jitter < 0:
        raise ValueError("jitter must be >= 0")

    logger = logger or logging.getLogger(__name__)

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            for attempt in range(1, retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == retries:
                        logger.error(f"Retry {attempt}/{retries} failed with {e!r}. Max retries reached, raising.")
                        raise
                    logger.warning(f"Retry {attempt}/{retries} failed with {e!r}. Retrying in {current_delay:.2f}s...")
                    sleep_time = current_delay + random.uniform(-jitter, jitter)
                    time.sleep(max(0.0, sleep_time))
                    current_delay *= backoff
        return wrapper  # type: ignore[return-value]
    return decorator
