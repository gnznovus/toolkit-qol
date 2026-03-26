"""Maintainer utility for refreshing internal convenience imports.

This script is intentionally limited:
- it updates lower-risk package `__init__.py` files for helper subpackages
- it can regenerate `core.py` convenience imports
- it does not rewrite the top-level `qol/__init__.py` public API
"""

from __future__ import annotations

import ast
from pathlib import Path

from qol.files import files
from qol.helpers.path import abspath

SUBPACKAGE_PATHS = [
    abspath("helpers"),
    abspath("plugin"),
]

ROOT_EXCLUDED_FILES = {
    "__init__.py",
    "__main__.py",
    "bootstrap.py",
    "cli.py",
    "core.py",
    "package_updater.py",
    "update.py",
    "version.py",
}


def get_module_names(directory: str | Path, *, excluded_files: set[str] | None = None) -> list[str]:
    excluded = excluded_files or set()
    return [
        filename[:-3]
        for filename in files(directory, mode="ls")
        if filename.endswith(".py") and filename not in excluded
    ]


def get_public_names(filepath: str | Path) -> list[str]:
    path = Path(filepath)
    node = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return [
        item.name
        for item in node.body
        if isinstance(item, (ast.FunctionDef, ast.ClassDef)) and not item.name.startswith("_")
    ]


def build_init_content(modules: list[str]) -> str:
    lines = [f"from . import {module}" for module in modules]
    lines.append("")
    lines.append(f"__all__ = [{', '.join(repr(module) for module in modules)}]")
    lines.append("")
    return "\n".join(lines)


def build_core_content(root_path: str | Path) -> str:
    root_dir = Path(root_path)
    lines: list[str] = ['"""Convenience imports for scripts that want a flat `qol.core` surface."""', ""]
    all_names: list[str] = []

    root_modules = get_module_names(root_dir, excluded_files=ROOT_EXCLUDED_FILES)
    for module in root_modules:
        filepath = files(root_dir, f"{module}.py", mode="path")
        public_names = get_public_names(filepath)
        if public_names:
            lines.append(f"from qol.{module} import {', '.join(public_names)}")
            all_names.extend(public_names)

    helpers_path = files(root_dir, "helpers", mode="path")
    if files(helpers_path, mode="exists"):
        helper_modules = get_module_names(helpers_path, excluded_files={"__init__.py"})
        for module in helper_modules:
            filepath = files(helpers_path, f"{module}.py", mode="path")
            public_names = get_public_names(filepath)
            if public_names:
                lines.append(f"from qol.helpers.{module} import {', '.join(public_names)}")
                all_names.extend(public_names)

    lines.append("")
    lines.append(f"__all__ = [{', '.join(repr(name) for name in all_names)}]")
    lines.append("")
    return "\n".join(lines)


def package_updater() -> None:
    print("[update] Refreshing package convenience surfaces...")

    for path in SUBPACKAGE_PATHS:
        if not files(path, mode="exists"):
            print(f"[skip] Directory not found: {path}")
            continue

        modules = get_module_names(path, excluded_files={"__init__.py"})
        if not modules:
            print(f"[skip] No modules found in {path}")
            continue

        init_content = build_init_content(modules)
        files(path, "__init__.py", mode="w", content=init_content)
        print(f"[ok] Updated {path}/__init__.py with modules: {', '.join(modules)}")

    root_path = Path(abspath())
    core_content = build_core_content(root_path)
    files(root_path, "core.py", mode="w", content=core_content)
    print(f"[ok] Updated {root_path}/core.py with convenience imports")


if __name__ == "__main__":
    package_updater()
    print("[done] Package update complete.")
