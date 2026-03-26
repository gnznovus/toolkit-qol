"""CLI entrypoint for `qol`."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from qol.bootstrap import BootstrapError, bootstrap_project
from qol.version import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qol",
        description="Small quality-of-life utilities for Python automation scripts.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command")

    init_parser = subparsers.add_parser(
        "init",
        help="Create a minimal project scaffold.",
        description="Create a minimal project scaffold using the default `qol` layout.",
    )
    init_parser.add_argument("project_name", help="Directory name for the new project")
    init_parser.add_argument("--git", action="store_true", help="Run `git init` after creating the scaffold")
    init_parser.add_argument("--tests", action="store_true", help="Add a `tests/` directory")
    init_parser.add_argument("--env-example", action="store_true", help="Add a `.env.example` file")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "init":
        try:
            target_dir, created = bootstrap_project(
                args.project_name,
                initialize_git=args.git,
                include_tests=args.tests,
                include_env_example=args.env_example,
            )
        except BootstrapError as exc:
            parser.exit(status=1, message=f"error: {exc}\n")

        print(f"Created project scaffold in {target_dir}")
        for item in created:
            print(f" - {item}")
        return 0

    parser.exit(status=1, message=f"error: unknown command {args.command!r}\n")
    return 1
