"""Start: python -m ai.local_server --config <settings.json>   (run inside WSL, in the training Python environment)."""

from __future__ import annotations

import argparse
import logging

from ai.local_server.api import serve
from ai.local_server.config import load
from ai.local_server.holder import ModelHolder


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ai.local_server", description="OpenAI-compatible local model server (PyTorch)")
    parser.add_argument("--config", required=True, help="path of the server settings JSON file")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load(args.config)
    logging.getLogger(__name__).warning("serving '%s' on http://%s:%s/v1", cfg.served_name, cfg.host, cfg.port)
    serve(ModelHolder(cfg))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
