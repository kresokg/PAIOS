#!/usr/bin/env python3
"""Backward-compatible PAIOS CLI entry point (Python 3.9+)."""
import sys
from pathlib import Path
# Also support importlib-based legacy CLI tests and execution from any CWD.
_root = str(Path(__file__).resolve().parent)
if _root not in sys.path:
    sys.path.insert(0, _root)
from paios_core.cli import main
from paios_core.common import VERSION

if __name__ == '__main__':
    sys.exit(main())
