"""Server settings file: required key, defaults, unknown keys refused."""

import json

import pytest

from ai.local_server.config import load


def write(tmp_path, data):
    path = tmp_path / "server.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def test_defaults_apply_when_only_model_dir_is_given(tmp_path):
    cfg = load(write(tmp_path, {"model_dir": "/m"}))
    assert (cfg.host, cfg.port, cfg.load_in_4bit, cfg.adapter_dir, cfg.api_key) == ("127.0.0.1", 8000, True, "", "")


def test_missing_model_dir_is_reported(tmp_path):
    with pytest.raises(ValueError, match="model_dir"):
        load(write(tmp_path, {"port": 9}))


def test_unknown_key_is_refused(tmp_path):
    with pytest.raises(ValueError, match="unknown key"):
        load(write(tmp_path, {"model_dir": "/m", "portt": 1}))
