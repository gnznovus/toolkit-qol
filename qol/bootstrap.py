"""Project bootstrap helpers for the `qol` CLI."""

from __future__ import annotations

import subprocess
from pathlib import Path

DEFAULT_DIRS = ("src", "storage", "utility")
DEFAULT_FILES = {
    ".env": "# Environment variables for this project\n",
    "config.py": '"""Project configuration."""\n\nDEBUG = True\n',
    "main.py": (
        '"""Project entrypoint."""\n\n'
        "def main() -> None:\n"
        '    print("Hello from this project.")\n\n'
        'if __name__ == "__main__":\n'
        "    main()\n"
    ),
    "README.md": (
        "# {project_name}\n\n"
        "Short project description.\n\n"
        "## Run\n\n"
        "```bash\n"
        "python main.py\n"
        "```\n"
    ),
    "requirements.txt": "",
}
OPTIONAL_DIRS = {"tests": ("tests",)}
OPTIONAL_FILES = {
    "env_example": {
        ".env.example": "# Copy to .env and fill in project-specific values\n",
    }
}


class BootstrapError(RuntimeError):
    """Raised when project bootstrap cannot proceed safely."""


def _ensure_target_directory(target_dir: Path) -> None:
    if target_dir.exists():
        if not target_dir.is_dir():
            raise BootstrapError(f"Target exists and is not a directory: {target_dir}")
        if any(target_dir.iterdir()):
            raise BootstrapError(f"Target directory is not empty: {target_dir}")
        return

    target_dir.mkdir(parents=True, exist_ok=False)


def _write_default_files(
    target_dir: Path,
    project_name: str,
    *,
    include_tests: bool = False,
    include_env_example: bool = False,
) -> list[str]:
    created: list[str] = []

    for directory_name in DEFAULT_DIRS:
        (target_dir / directory_name).mkdir()
        created.append(f"{directory_name}/")

    if include_tests:
        for directory_name in OPTIONAL_DIRS["tests"]:
            (target_dir / directory_name).mkdir()
            created.append(f"{directory_name}/")

    for filename, template in DEFAULT_FILES.items():
        path = target_dir / filename
        path.write_text(template.format(project_name=project_name), encoding="utf-8")
        created.append(filename)

    if include_env_example:
        for filename, template in OPTIONAL_FILES["env_example"].items():
            path = target_dir / filename
            path.write_text(template.format(project_name=project_name), encoding="utf-8")
            created.append(filename)

    return created


def _initialize_git(target_dir: Path) -> None:
    try:
        subprocess.run(
            ["git", "init"],
            cwd=target_dir,
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise BootstrapError("git is not available on PATH") from exc
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.strip() if exc.stderr else str(exc)
        raise BootstrapError(f"git init failed: {stderr}") from exc


def bootstrap_project(
    target: str | Path,
    *,
    initialize_git: bool = False,
    include_tests: bool = False,
    include_env_example: bool = False,
) -> tuple[Path, list[str]]:
    """
    Create a minimal project scaffold in ``target``.

    Returns:
        The resolved project directory and a list of created paths.
    """
    target_dir = Path(target).resolve()
    project_name = target_dir.name

    _ensure_target_directory(target_dir)
    created = _write_default_files(
        target_dir,
        project_name,
        include_tests=include_tests,
        include_env_example=include_env_example,
    )

    if initialize_git:
        _initialize_git(target_dir)
        created.append(".git/")

    return target_dir, created
