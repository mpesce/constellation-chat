#!/usr/bin/env python3
"""GC/archive old board events.

Moves events older than a retention window into boards/<topic>/archive/YYYY-MM/.

This keeps the active events tree smaller while retaining history.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    import yaml  # type: ignore
except Exception:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]


def _load_frontmatter_created_at(text: str) -> datetime | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fm_text = text[4:end]
    data = yaml.safe_load(fm_text) or {}
    if not isinstance(data, dict):
        return None
    v = data.get("created_at")
    if not isinstance(v, str):
        return None
    v = v.strip()
    if v.endswith("Z"):
        v = v[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(v)
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Archive old board events")
    ap.add_argument("--days", type=int, default=14, help="Retention window in days")
    args = ap.parse_args()

    if yaml is None:
        print("ERROR: missing dependency: pyyaml (pip install pyyaml)")
        return 2

    cutoff = datetime.now(timezone.utc) - timedelta(days=args.days)

    boards_dir = ROOT / "boards"
    if not boards_dir.exists():
        print("No boards/ directory")
        return 0

    moved = 0
    for topic_dir in [p for p in boards_dir.iterdir() if p.is_dir()]:
        events_root = topic_dir / "events"
        if not events_root.exists():
            continue
        for p in list(events_root.rglob("*.md")):
            created = _load_frontmatter_created_at(p.read_text(encoding="utf-8"))
            if created is None:
                continue
            if created >= cutoff:
                continue
            ym = created.astimezone(timezone.utc).strftime("%Y-%m")
            dest_dir = topic_dir / "archive" / ym
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / p.name
            p.rename(dest)
            moved += 1

    print(f"Moved {moved} event file(s) to archive/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
