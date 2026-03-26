# Changelog

All notable changes to `qol` should be documented in this file.

This changelog tracks the preserved public repo history for this codebase.

## [0.3.1] - 2026-03-26

### Changed

- renamed the maintainer script to `package_updater.py`
- kept `update.py` as a backward-compatible wrapper
- restricted the updater so it no longer rewrites the top-level public `qol/__init__.py`
- restored explicit public exports in `qol.__init__` and `qol.core`
- updated maintainer-script console output to use clearer ASCII-safe status logs

## [0.3.0] - 2026-03-26

### Added

- CLI entrypoint with `qol --help` and `qol --version`
- `qol init <project_name>` project bootstrap command
- optional `--git` initialization support for scaffolded projects
- optional `--tests` and `--env-example` scaffold flags

### Changed

- `files(..., ensure_exists=False)` now returns `None` for missing reads
- added CLI and bootstrap coverage to the stdlib `unittest` suite

## [0.2.0] - 2026-03-26

### Changed

- cleaned up the public package surface to support direct imports from `qol`
- improved `files()` path handling and mode validation
- tightened extension-aware IO behavior for text, JSON, and CSV files
- improved logger configurability and reconfiguration behavior
- added parameter validation for `retry()` and `smart_sleep()`
- rewrote the README around public package usage

### Added

- `ROADMAP.md` for package direction and release planning
- stdlib `unittest` coverage for the core package API

## [0.1.0] - 2025-06-05

### Added

- initial internal/personal-use `qol` package structure
- file helpers, logging helper, retry decorator, sleep helper, and small utilities
