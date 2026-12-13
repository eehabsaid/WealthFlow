#!/usr/bin/env python3
"""Thin entry point — the real code lives in scripts/run_full_e2e_lib/."""

import sys

from run_full_e2e_lib import main

if __name__ == "__main__":
    sys.exit(main())
