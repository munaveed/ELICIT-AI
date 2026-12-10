"""Lets you start the program with `python -m elicitai` (it just calls the command-line interface)."""
from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
