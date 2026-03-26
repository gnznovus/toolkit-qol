"""Unified file helpers for small scripts and utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any, List, Optional, Union

from qol.helpers.path import abspath
from qol.plugin.extension import exthandler

PathValue = Union[str, Path]
FileResult = Optional[Union[str, dict, list, bool, List[str]]]

DIRECTORY_MODES = {"ls"}
META_MODES = {"exists", "path"}
WRITE_MODES = {"w", "w+", "a", "a+"}
READ_MODES = {"r", "r+"}
SUPPORTED_MODES = DIRECTORY_MODES | META_MODES | WRITE_MODES | READ_MODES

def files(
    base_dir: PathValue,
    filename: Optional[PathValue] = None,
    mode: str = "r",
    content: Optional[Any] = None,
    encoding: str = "utf-8",
    ensure_exists: bool = True
) -> FileResult:
    """
    Unified file/directory utility function with multi-mode capabilities.

    Args:
        base_dir: Base directory for the file or folder.
        filename: File name (optional for dir ops).
        mode: 'r', 'w', 'a', 'r+', 'w+', 'ls', 'exists', 'path'.
        content: Content to write (if applicable).
        encoding: File encoding.
        ensure_exists: Raise if file not found on read. When ``False``, missing
            read targets return ``None``.

    Returns:
        Depending on mode:
            - file content (r)
            - None (write/append)
            - list of filenames (ls)
            - bool (exists)
            - absolute path (path)
    """
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"Unsupported mode '{mode}'")

    abs_base_dir = Path(abspath(base_dir, create_dir=False))
    abs_path = abs_base_dir / Path(filename) if filename is not None else abs_base_dir

    if mode == "ls":
        if not abs_base_dir.is_dir():
            raise NotADirectoryError(f"Directory not found: {abs_base_dir}")
        return sorted(entry.name for entry in abs_base_dir.iterdir())

    if mode == "exists":
        return abs_path.exists()

    if mode == "path":
        return str(abs_path)

    if mode in READ_MODES and not abs_path.is_file():
        if ensure_exists:
            raise FileNotFoundError(f"File not found: {abs_path}")
        return None

    if mode in WRITE_MODES:
        abs_base_dir.mkdir(parents=True, exist_ok=True)

    return exthandler(mode, str(abs_path), content=content, encoding=encoding)
