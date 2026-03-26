# `qol`

`qol` is a lightweight Python utility toolkit extracted from repeated friction in small automation and script-heavy projects. It is intentionally narrow and opinionated.

## Overview

```mermaid
flowchart TD
    A[User or Script] --> B[qol CLI]
    A --> C[qol Python API]
    B --> D[Project Bootstrap]
    C --> E[Files / Logger / Retry / Sleep / Helpers]
    D --> F[Starter Project Layout]
```

## Layout

```text
repo/
  qol/
  tests/
  setup.py
  LICENSE
```

## Install

From the repository root:

```bash
pip install -e .
```

## CLI

```bash
qol --help
qol --version
qol init my_project
qol init my_project --tests --env-example
```

## Test

```bash
python -m unittest discover -s tests -v
```

## License

This repository uses a custom non-commercial attribution license. See [LICENSE](LICENSE).

## Notes

- This repo is intentionally focused on `qol`, not a monorepo of unrelated helpers.
- Generated build artifacts, logs, and local scratch files should stay out of version control.
