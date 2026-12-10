"""Guide chapters for parts of WealthFlow that are not pages of the web app (so the screenshot capture never finds them), such as the standalone coding agent and the local model server.

The text lives in content/page_descriptions.json like every other page (key `dev-agent` and `dev-agent::<part>`); the chapter titles are locale keys (en/ar/fr/de).
They are technical chapters: the admin guide and the technical guide carry them, the user guide does not. A key missing from the content file means no chapter."""

from __future__ import annotations

from ai.doc_engine.models import DocNode

ROUTE = "dev-agent"
PARTS = (("settings", "docgen_sec_dev_agent_settings"), ("run", "docgen_sec_dev_agent_run"), ("training", "docgen_sec_dev_agent_training"))
TITLE = "docgen_sec_dev_agent"
LOCAL_ROUTE = "local-model"
LOCAL_TITLE = "docgen_sec_local_model"
CHAPTERS = ((ROUTE, TITLE, PARTS), (LOCAL_ROUTE, LOCAL_TITLE, ()))


def _node(key: str, title_key: str, nav: list[str], content: dict, route: str) -> DocNode | None:
    entry = content.get(key)
    if not entry:
        return None
    node = DocNode(key, title_key, entry.get("purpose", ""), nav, entry.get("steps", []), None, True)
    node.route = route
    return node


def extra_nodes(content: dict) -> list[DocNode]:
    nodes = []
    for route, title, parts in CHAPTERS:
        top = _node(route, title, [title], content, route)
        if top is None:
            continue
        for part, title_key in parts:
            child = _node(f"{route}::{part}", title_key, [title, title_key], content, route)
            if child is not None:
                top.children.append(child)
        nodes.append(top)
    return nodes
