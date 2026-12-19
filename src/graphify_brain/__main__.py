"""Module entry point for `python -m graphify_brain`."""

from __future__ import annotations

import sys

from graphify_brain.cli import main

if __name__ == "__main__":
    sys.exit(main())
