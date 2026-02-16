#!/usr/bin/env python3
"""Minimal linter for message Markdown files with YAML frontmatter."""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except Exception:
    yaml = None

REQUIRED = [
    "version",
    "message_id",
    "thread_id",
    "from",
    "to",
    "type",
    "created_at",
]


def split_frontmatter(text: str) -> tuple[str | None, str]:
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    fm = text[4:end]
    body = text[end + 5 :]
    return fm, body


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: lint-message.py <file.md>")
        return 2

    p = Path(sys.argv[1])
    text = p.read_text(encoding="utf-8")
    fm_text, body = split_frontmatter(text)

    if fm_text is None:
        print("FAIL: missing YAML frontmatter")
        return 1

    if yaml is None:
        print("FAIL: missing dependency: pyyaml (pip install pyyaml)")
        return 1

    data = yaml.safe_load(fm_text) or {}
    if not isinstance(data, dict):
        print("FAIL: frontmatter must parse to a mapping")
        return 1

    errs: list[str] = []
    for k in REQUIRED:
        if k not in data:
            errs.append(f"missing field: {k}")

    mid = data.get("message_id")
    if isinstance(mid, str) and not re.match(r"^msg-\d{8}-\d{6}-[a-z0-9-]+$", mid):
        errs.append("message_id format should be msg-YYYYMMDD-HHMMSS-slug")

    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        print("FAIL")
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
