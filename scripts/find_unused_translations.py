import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EN_FILE = PROJECT_ROOT / "static" / "i18n" / "en.json"
OUTPUT_FILE = PROJECT_ROOT / "unused_keys.json"

SEARCH_FOLDERS = [PROJECT_ROOT / "core", PROJECT_ROOT / "static"]
EXCLUDED_DIRS = {"venv", "node_modules", ".git"}
SOURCE_EXTENSIONS = {".py", ".js", ".html"}


def load_corpus():
    """Read every source file once; return one text blob per extension."""
    parts = {ext: [] for ext in SOURCE_EXTENSIONS}
    count = 0
    for folder in SEARCH_FOLDERS:
        for path in folder.rglob("*"):
            if not path.is_file():
                continue
            ext = path.suffix.lower()
            if ext not in SOURCE_EXTENSIONS:
                continue
            rel_parts = path.relative_to(PROJECT_ROOT).parts
            if any(p in EXCLUDED_DIRS for p in rel_parts):
                continue
            try:
                parts[ext].append(path.read_text(encoding="utf-8", errors="ignore"))
                count += 1
            except OSError:
                continue
    return {ext: "\n".join(texts) for ext, texts in parts.items()}, count


def main():
    translations = json.loads(EN_FILE.read_text(encoding="utf-8"))
    if not isinstance(translations, dict):
        raise ValueError("en.json must contain a flat JSON object.")

    corpus, file_count = load_corpus()
    keys = list(translations.keys())

    print(f"Translation keys: {len(keys)}")
    print(f"Source files scanned: {file_count}")
    print("-" * 50)

    unused = {}
    html_only = 0

    for i, key in enumerate(keys, start=1):
        in_code = key in corpus[".py"] or key in corpus[".js"]
        in_html = key in corpus[".html"]

        if in_code:
            status = "USED"
        elif in_html:
            status = "USED (html only)"
            html_only += 1
        else:
            status = "UNUSED"
            unused[key] = translations[key]

        print(f"[{i}/{len(keys)}] {key}: {status}")

    OUTPUT_FILE.write_text(
        json.dumps(unused, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("-" * 50)
    print(f"Total keys:           {len(keys)}")
    print(f"Unused keys:          {len(unused)}")
    print(f"Used keys:            {len(keys) - len(unused)}")
    print(f"Found ONLY in .html:  {html_only}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()