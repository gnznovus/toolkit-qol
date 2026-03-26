# `qol` Roadmap

This roadmap keeps `qol` intentionally small.

The goal is not to turn it into a large framework. The goal is to make it a clean, reliable toolkit for repeated automation-script boilerplate and low-friction utility work.

## Direction

`qol` should stay:

- small
- opinionated
- predictable
- useful for script-heavy projects

`qol` should not become:

- a general-purpose framework
- a template marketplace
- a replacement for mature libraries
- a dumping ground for unrelated helpers

## Completed

The following milestones are already in place:

- `v0.3.0` public baseline
- `v0.4.0` reliability hardening
- `v0.5.0` CLI foundation
- first-pass `v0.6.0` bootstrap command

## v0.3.0: Public Baseline

Focus: make the package feel finished enough for public use.

Goals:

- add `LICENSE`
- add repo-level `.gitignore`
- add `CHANGELOG.md`
- add a short scope / non-goals section in the README
- remove generated artifacts from the published repo
  - `build/`
  - `__pycache__/`
  - `qol.egg-info/`
- keep the package API stable and clearly documented

Status:

- complete

Verification:

- `python -m unittest discover -s tests -v`
- manual install check with `pip install -e .`

## v0.4.0: Reliability Hardening

Focus: cover behavior boundaries before adding features.

Missing tests to add:

- `files()` invalid mode handling
- `files()` missing file behavior with `ensure_exists=False`
- JSON append rejection
- invalid CSV payload rejection
- `retry()` invalid argument validation
- `smart_sleep()` negative input validation
- logger reconfiguration behavior
- same logger name reused with different settings

Possible small code refinements:

- improve error messages for invalid content types
- make logger configuration behavior explicit in docs

Status:

- complete for the current helper surface

## v0.5.0: CLI Foundation

Focus: turn `qol` into a usable command, not just an importable package.

Goals:

- add a lightweight CLI entrypoint
- support `qol --help`
- support version output
- keep command surface minimal

Status:

- complete

Proposed commands:

- `qol --help`
- `qol --version`
- `qol init <project_name>`

Non-goals:

- no interactive wizard
- no multiple framework presets
- no heavy config system

## v0.6.0: Project Bootstrap Command

Focus: automate the repeated starter layout used in personal modular projects.

Base generated structure:

```text
<project_name>/
  src/
  storage/
  utility/
  .env
  config.py
  main.py
  README.md
  requirements.txt
```

Optional flags to consider later:

- `--git` to run `git init`
- `--tests` to add `tests/`
- `--env-example` to add `.env.example`
- `--no-storage` for lighter projects

Constraints:

- one opinionated template only
- no framework-specific scaffolds
- generated files should be minimal, editable, and boring

Current status:

- implemented with `qol init <project_name>`
- supports `--git`
- supports `--tests`
- supports `--env-example`

## v0.7.0: Small Utility Expansion

Only add new helpers if they clearly match the current philosophy.

Possible candidates:

- small env loader helper
- simple timer / duration decorator
- tiny filesystem helpers that do not hide too much
- script-oriented logging presets

Reject if the feature:

- belongs better in a dedicated library
- needs many configuration knobs
- introduces template or plugin maintenance overhead

## v1.0.0: Stable Small Toolkit

Criteria for `1.0`:

- stable core API
- documented scope and non-goals
- CLI works for the minimal bootstrap use case
- tests cover normal and failure paths for core helpers
- repo is clean enough that someone can install and understand it quickly

## Decision Rule

Before adding anything new, ask:

1. Does this remove repeated friction from small automation projects?
2. Can it stay obvious without hiding too much behavior?
3. Is it still aligned with a small toolkit instead of a framework?

If the answer is not clearly yes, it probably does not belong in `qol`.
