# `qol`

`qol` is a lightweight Python utility package for the repetitive plumbing that shows up in small automation scripts:

- simple file IO with JSON, CSV, and text support
- predictable logger setup
- retry with backoff
- randomized sleep helpers
- small CSV and path utilities

It is intentionally small. The goal is not to replace `pathlib`, `logging`, or full workflow frameworks. The goal is to remove boilerplate in personal tools and internal automation without hiding too much behavior.

## Overview

```mermaid
flowchart TD
    A[User] --> B[qol CLI]
    A --> C[qol API Imports]
    B --> D[qol init]
    D --> E[src/]
    D --> F[storage/]
    D --> G[utility/]
    D --> H[config.py / main.py / README.md]
    C --> I[files]
    C --> J[get_logger]
    C --> K[retry]
    C --> L[smart_sleep]
    C --> M[helpers]
```

## Install

From the repository root:

```bash
pip install -e .
```

Then use the CLI:

```bash
qol --help
```

## Public API

```python
from qol import abspath, csv_slicer, files, get_logger, retry, smart_sleep
```

If you prefer the older flat import style:

```python
from qol import core as q
```

## CLI

Available commands:

```bash
qol --help
qol --version
qol init my_project
qol init my_project --git
qol init my_project --tests --env-example
```

`qol init` creates this starter layout:

```text
my_project/
  src/
  storage/
  utility/
  .env
  config.py
  main.py
  README.md
  requirements.txt
```

Safety rules:

- the target directory is created if it does not exist
- an existing empty directory is allowed
- an existing non-empty directory is rejected
- existing files are not silently overwritten

Optional flags:

- `--git` runs `git init`
- `--tests` adds a `tests/` directory
- `--env-example` adds a `.env.example` file

## Quick Examples

### File IO

```python
from qol import files

base_dir = "data"

files(base_dir, "notes.txt", mode="w", content="hello")
text = files(base_dir, "notes.txt", mode="r")

files(base_dir, "payload.json", mode="w", content={"name": "qol"})
payload = files(base_dir, "payload.json", mode="r")

files(base_dir, "rows.csv", mode="w", content=[["name", "score"], ["alice", "10"]])
rows = files(base_dir, "rows.csv", mode="r")
```

Supported modes:

- `r`, `r+`
- `w`, `w+`
- `a`, `a+`
- `ls`
- `exists`
- `path`

Notes:

- JSON supports read and overwrite writes.
- CSV supports read, overwrite writes, and append.
- Text files support read, overwrite writes, and append.
- missing reads return `None` when `ensure_exists=False`

### Logging

```python
from qol import get_logger

log = get_logger("worker", stream=True, enable_file=True)
log.info("job started")
```

By default, file logs are written to `./logs/<name>.log`.

### Retry

```python
from qol import retry

@retry(retries=3, delay=1, backoff=2, jitter=0.1)
def flaky_call():
    ...
```

### Randomized Sleep

```python
from qol import smart_sleep

waited = smart_sleep(0.5, 1.5)
```

`smart_sleep()` returns the actual sleep duration, which makes testing easier.

### CSV Slicing

```python
from qol import csv_slicer

data = [
    ["name", "score", "city"],
    ["alice", "10", "bangkok"],
    ["bob", "8", "tokyo"],
]

result = csv_slicer(data, rows=[1, 2], cols=[1, 3])
```

Column indexes are 1-based by design to match spreadsheet-style thinking.

### Relative Paths

```python
from qol import abspath

output_dir = abspath("output", create_dir=True)
```

`abspath()` resolves relative to the caller file, not the current working directory.

## Package Structure

```text
qol/
  __init__.py
  core.py
  files.py
  logger.py
  retry.py
  smart_sleep.py
  helpers/
    csv.py
    path.py
  plugin/
    extension.py
```

## Development

Run tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

## License

`qol` is provided under a custom non-commercial attribution license. See [LICENSE](../LICENSE).

## Scope

`qol` is a convenience toolkit for small automation and utility scripts. It is intentionally opinionated and intentionally limited.

It is a good fit when you want:

- less boilerplate in small script-style projects
- a few predictable helpers reused across multiple tools
- lightweight abstractions that stay easy to understand

## Non-Goals

`qol` is not trying to be:

- a general-purpose Python framework
- a replacement for mature libraries like `pathlib` or `logging`
- a template marketplace or heavy scaffolding system
- a place to dump every helper function from unrelated projects

If a script grows to the point where these helpers start hiding too much behavior, that script should probably move toward explicit project modules instead of leaning harder on `qol`.
