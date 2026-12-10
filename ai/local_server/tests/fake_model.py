"""A tiny stand-in for the model and tokenizer, so the server logic runs without PyTorch or a graphics card."""

from contextlib import contextmanager

from ai.local_server.config import ServerConfig


class _Tensor:
    def __init__(self, ids):
        self.ids = ids
        self.shape = (len(ids),) if not isinstance(ids[0], list) else (len(ids), len(ids[0]))

    def to(self, _device):
        return self

    def __getitem__(self, i):
        return _Tensor(self.ids[i]) if isinstance(self.ids[i], list) else self.ids[i]


class _Seq(list):
    def __getitem__(self, item):
        got = super().__getitem__(item)
        return _Seq(got) if isinstance(item, slice) else got

    @property
    def shape(self):
        return (len(self),)


class FakeTokenizer:
    eos_token_id = 0

    def __init__(self):
        self.seen = None

    def apply_chat_template(self, messages, tools=None, **kwargs):
        self.seen = {"messages": messages, "tools": tools, **kwargs}
        return {"input_ids": _Tensor([[1] * (sum(len(str(m.get("content", ""))) for m in messages) or 1)])}

    def decode(self, ids, skip_special_tokens=False):
        return self.reply


class FakeModel:
    device = "cpu"

    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
        self.options = None

    def generate(self, **kwargs):
        self.options = {k: v for k, v in kwargs.items() if k != "input_ids"}
        return [_Seq(list(kwargs["input_ids"].ids[0]) + [7, 7, 7])]


class FakeHolder:
    def __init__(self, reply="hi", **cfg):
        self.cfg = ServerConfig(model_dir="/m", **cfg)
        self.tokenizer = FakeTokenizer()
        self.tokenizer.reply = reply
        self.model = FakeModel(self.tokenizer)
        self.loaded = True

    @contextmanager
    def session(self):
        yield self.model, self.tokenizer
