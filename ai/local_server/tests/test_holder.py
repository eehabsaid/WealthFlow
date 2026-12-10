"""Idle unload: the model is freed only when idle for the limit, never when the limit is 0."""

import sys
import types

from ai.local_server.config import ServerConfig
from ai.local_server.holder import ModelHolder


def holder_with_model(idle):
    sys.modules.setdefault("torch", types.SimpleNamespace(cuda=types.SimpleNamespace(empty_cache=lambda: None)))
    holder = ModelHolder(ServerConfig(model_dir="/m", idle_unload_s=idle))
    holder._model, holder._tokenizer = object(), object()
    return holder


def test_not_unloaded_before_the_idle_time():
    holder = holder_with_model(900)
    assert holder.unload_if_idle() is False and holder.loaded


def test_unloaded_after_the_idle_time():
    holder = holder_with_model(1)
    holder._last_used -= 5
    assert holder.unload_if_idle() is True and not holder.loaded


def test_zero_means_never_unload():
    holder = holder_with_model(0)
    holder._last_used -= 10**6
    assert holder.unload_if_idle() is False and holder.loaded


def test_unload_when_nothing_is_loaded_is_a_no_op():
    holder = ModelHolder(ServerConfig(model_dir="/m"))
    assert holder.unload() is False
