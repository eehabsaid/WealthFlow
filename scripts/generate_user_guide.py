#!/usr/bin/env python3
"""WealthFlow User Guide Generator (entry point).

The implementation lives in the generate_user_guide_lib package; this thin
wrapper keeps the original CLI: `python scripts/generate_user_guide.py`.
"""

from generate_user_guide_lib.main import main

if __name__ == "__main__":
    main()
