"""Path helpers for the public `qol` API."""

from __future__ import annotations

import inspect
from pathlib import Path
from typing import Optional, Union

PathLike = Union[str, Path]


def _caller_directory() -> Path:
    """Resolve the first external caller directory, falling back to cwd."""
    current_file = Path(__file__).resolve()
    for frame_info in inspect.stack()[1:]:
        frame_path = Path(frame_info.filename).resolve()
        if frame_path != current_file:
            return frame_path.parent
    return Path.cwd()


def abspath(path: Optional[PathLike] = None, create_dir: bool = False) -> str:
    """
    Resolve a path relative to the caller's file location.

    Args:
        path: Relative or absolute path. If omitted, returns the caller directory.
        create_dir: When ``True``, create the resolved directory path.

    Returns:
        The resolved absolute path as a string.
    """
    base_dir = _caller_directory()
    resolved = base_dir if path is None else (Path(path) if Path(path).is_absolute() else base_dir / Path(path))
    resolved = resolved.resolve()

    if create_dir:
        resolved.mkdir(parents=True, exist_ok=True)

    return str(resolved)
