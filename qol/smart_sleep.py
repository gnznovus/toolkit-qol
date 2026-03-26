"""Sleep helpers for randomized wait intervals."""

from __future__ import annotations

import random
import time


def smart_sleep(min_seconds: float, max_seconds: float) -> float:
    """Sleep for a random time between ``min_seconds`` and ``max_seconds``."""
    if min_seconds < 0 or max_seconds < 0:
        raise ValueError("sleep values must be non-negative")
    if min_seconds > max_seconds:
        raise ValueError("min_seconds should not be greater than max_seconds")
    wait_time = random.uniform(min_seconds, max_seconds)
    time.sleep(wait_time)
    return wait_time
