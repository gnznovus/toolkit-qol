"""CSV-oriented helpers for simple row and column slicing."""

from __future__ import annotations

from typing import Any, Iterable, List, Optional

def csv_slicer(
    data: List[List[Any]],
    rows: Optional[Iterable[int]] = None,
    cols: Optional[Iterable[int]] = None
) -> List[List[Any]]:
    """
    Slice a 2D list (e.g. CSV data) using 0-based rows and 1-based columns.

    Parameters:
        data: List of lists (e.g. CSV rows)
        rows: Optional list of row indices (0-based)
        cols: Optional list of column indices (1-based)

    Returns:
        Sliced 2D list.
    """
    if rows is not None:
        data = [data[i] for i in rows if 0 <= i < len(data)]

    if cols is not None:
        normalized_cols = [c - 1 for c in cols if c > 0]
        data = [[row[i] for i in normalized_cols if 0 <= i < len(row)] for row in data]

    return data
