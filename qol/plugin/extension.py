"""Extension-aware file IO helpers used by :mod:`qol.files`."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable

READ_MODES = {"r", "r+"}
WRITE_MODES = {"w", "w+"}
APPEND_MODES = {"a", "a+"}
SUPPORTED_MODES = READ_MODES | WRITE_MODES | APPEND_MODES


def _validate_csv_content(content: Any) -> Iterable[Iterable[Any]]:
    if content is None or not isinstance(content, list) or not all(isinstance(row, (list, tuple)) for row in content):
        raise ValueError("CSV content must be a list of rows (lists or tuples)")
    return content


def exthandler(mode: str, abs_path: str, content: Any = None, encoding: str = "utf-8") -> Any:
    """
    Read or write content based on file extension.

    Supported extensions:
    - `.json`
    - `.csv`
    - plain text fallback for everything else
    """
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"Unsupported mode '{mode}'")

    path = Path(abs_path)
    ext = path.suffix.lower()

    if ext == ".json":
        if mode in READ_MODES:
            with path.open("r", encoding=encoding) as handle:
                return json.load(handle)
        if mode in WRITE_MODES:
            if not isinstance(content, (dict, list)):
                raise ValueError("JSON content must be a dict or list")
            with path.open("w", encoding=encoding) as handle:
                json.dump(content, handle, indent=2, ensure_ascii=False)
            return None
        raise ValueError("Append mode is not supported for JSON files")

    if ext == ".csv":
        if mode in READ_MODES:
            with path.open("r", encoding=encoding, newline="") as handle:
                return list(csv.reader(handle))
        csv_content = _validate_csv_content(content)
        file_mode = "a" if mode in APPEND_MODES else "w"
        with path.open(file_mode, encoding=encoding, newline="") as handle:
            writer = csv.writer(handle)
            writer.writerows(csv_content)
        return None

    if mode in READ_MODES:
        with path.open("r", encoding=encoding) as handle:
            return handle.read()

    if not isinstance(content, str):
        raise ValueError("Text content must be a string")

    file_mode = "a" if mode in APPEND_MODES else "w"
    with path.open(file_mode, encoding=encoding) as handle:
        handle.write(content)
    return None
