"""Loads the model on first use, keeps it for later requests and frees the graphics card memory after an idle time."""

from __future__ import annotations

import gc
import logging
import threading
import time
from contextlib import contextmanager

from ai.local_server.config import ServerConfig

logger = logging.getLogger(__name__)


class ModelHolder:
    def __init__(self, cfg: ServerConfig) -> None:
        self.cfg = cfg
        self._lock = threading.RLock()
        self._model = None
        self._tokenizer = None
        self._last_used = time.monotonic()

    @property
    def loaded(self) -> bool:
        return self._model is not None

    def _load(self) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        kwargs: dict = {"device_map": "auto", "torch_dtype": torch.bfloat16}
        if self.cfg.load_in_4bit:
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16)
        logger.warning("loading %s (4-bit: %s)", self.cfg.model_dir, self.cfg.load_in_4bit)
        tokenizer = AutoTokenizer.from_pretrained(self.cfg.model_dir)
        model = AutoModelForCausalLM.from_pretrained(self.cfg.model_dir, **kwargs)
        if self.cfg.adapter_dir:
            from peft import PeftModel

            model = PeftModel.from_pretrained(model, self.cfg.adapter_dir)
        model.eval()
        self._model, self._tokenizer = model, tokenizer

    @contextmanager
    def session(self):
        """Holds the lock while a request uses the model, so an idle unload can never happen in the middle of an answer."""
        with self._lock:
            if self._model is None:
                self._load()
            self._last_used = time.monotonic()
            try:
                yield self._model, self._tokenizer
            finally:
                self._last_used = time.monotonic()

    def unload(self) -> bool:
        with self._lock:
            if self._model is None:
                return False
            self._model = self._tokenizer = None
            gc.collect()
            import torch

            torch.cuda.empty_cache()
            logger.warning("model unloaded (idle)")
            return True

    def unload_if_idle(self) -> bool:
        limit = self.cfg.idle_unload_s
        if limit <= 0 or time.monotonic() - self._last_used < limit:
            return False
        return self.unload()
