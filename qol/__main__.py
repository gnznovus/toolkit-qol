"""Allow `python -m qol` execution."""

from qol.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
