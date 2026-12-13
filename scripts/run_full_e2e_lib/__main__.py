from __future__ import annotations

import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from e2e_process_utils import install_signal_handlers  # noqa: E402

from .runner import main  # noqa: E402

if __name__ == "__main__":
    install_signal_handlers()
    sys.exit(main())
