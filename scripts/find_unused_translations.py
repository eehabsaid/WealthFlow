"""Find en.json keys that appear nowhere in the app source.

Exact-string matching (no regex). Scans the whole repo for .py/.js/.html,
skipping venv, node_modules, .git, caches and the i18n locale folder.
Output: unused_keys.json with two groups:
  "unused"        - key string not found anywhere (review, then remove)
  "maybe_dynamic" - not found, but code builds keys from its prefix at
                    runtime (e.g. 'income_src_' + name). Keep by default.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN_FILE = ROOT / "static" / "i18n" / "en.json"
OUTPUT_FILE = ROOT / "unused_keys.json"

EXCLUDED_DIRS = {
    "venv", ".venv", "node_modules", ".git", "__pycache__",
    "staticfiles", "dist", "build",
}
EXCLUDED_PATHS = {
    ("static", "i18n"),  # the locale files themselves
}
EXCLUDED_FILES = {"find_unused_translations.py", "cleanup_unused_translations.py"}
SOURCE_EXTENSIONS = {".py", ".js", ".html"}

# Text that, directly after a quoted key prefix, means the key is built at runtime.
DYNAMIC_SUFFIXES = ("${", "{", "%s", "%(", "' +", '" +', "'+", '"+', "'.format", '".format')
MIN_PREFIX_LEN = 4


def is_excluded(path):
    rel = path.relative_to(ROOT).parts
    if any(p in EXCLUDED_DIRS for p in rel):
        return True
    if path.name in EXCLUDED_FILES or path.name.endswith(".min.js"):
        return True
    return any(rel[: len(ex)] == ex for ex in EXCLUDED_PATHS)


def load_corpus():
    chunks, count = [], 0
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        if is_excluded(path):
            continue
        try:
            chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
            count += 1
        except OSError:
            continue
    return "\n".join(chunks), count


def prefixes_of(key):
    """'income_src_bonus' -> ['income_src_', 'income_']. Longest first."""
    out = []
    for i in range(len(key) - 1, MIN_PREFIX_LEN - 1, -1):
        if key[i - 1] in "_.-" and i < len(key):
            out.append(key[:i])
    return out


def build_dynamic_prefix_set(missing_keys, corpus):
    cache = {}
    for key in missing_keys:
        for prefix in prefixes_of(key):
            if prefix not in cache:
                cache[prefix] = any(
                    q + prefix + s in corpus
                    for q in ("'", '"', "`")
                    for s in DYNAMIC_SUFFIXES
                )
    return {p for p, hit in cache.items() if hit}


def main():
    translations = json.loads(EN_FILE.read_text(encoding="utf-8"))
    if not isinstance(translations, dict):
        raise ValueError("en.json must contain a flat JSON object.")

    corpus, file_count = load_corpus()
    keys = list(translations)
    print(f"Translation keys: {len(keys)}")
    print(f"Source files scanned: {file_count}")
    print("-" * 50)

    missing = [k for k in keys if k not in corpus]

    dynamic = build_dynamic_prefix_set(missing, corpus)
    unused, maybe_dynamic = {}, {}
    for key in missing:
        if any(key.startswith(p) for p in dynamic):
            maybe_dynamic[key] = translations[key]
        else:
            unused[key] = translations[key]

    OUTPUT_FILE.write_text(
        json.dumps(
            {"unused": unused, "maybe_dynamic": maybe_dynamic},
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )

    print(f"Total keys:      {len(keys)}")
    print(f"Used:            {len(keys) - len(missing)}")
    print(f"Maybe dynamic:   {len(maybe_dynamic)}  (keep unless verified)")
    print(f"Unused:          {len(unused)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
