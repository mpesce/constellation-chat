#!/usr/bin/env python3
"""Summarize board events into rolling digests.

Design:
- Events are atomic files under boards/<topic>/events/YYYY-MM/evt-*.md
- Each event is YAML frontmatter + Markdown body.
- This script creates/updates:
  - boards/<topic>/summaries/latest.md
- Cursors are tracked in:
  - state/boards.json

This is intentionally simple and conservative: it extracts a short "summary" line
from each event (prefer ## Summary section) and appends to the digest.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore
except Exception:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = ROOT / "state" / "boards.json"
MESSAGE_ID_RE = re.compile(r"^msg-\d{8}-\d{6}-[a-z0-9-]+$")


@dataclass
class Event:
    topic: str
    message_id: str
    created_at: datetime
    path: Path
    summary: str


def _load_yaml_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    fm_text = text[4:end]
    body = text[end + 5 :]
    if yaml is None:
        return {}, body
    data = yaml.safe_load(fm_text) or {}
    if not isinstance(data, dict):
        data = {}
    return data, body


def _parse_created_at(v: str) -> datetime:
    # Accept Z or +00:00
    v = v.strip()
    if v.endswith("Z"):
        v = v[:-1] + "+00:00"
    return datetime.fromisoformat(v)


def _extract_summary(body: str) -> str:
    # Prefer "## Summary" section.
    m = re.search(r"^##\s+Summary\s*$", body, re.MULTILINE)
    if m:
        rest = body[m.end() :]
        lines = [ln.strip() for ln in rest.splitlines()]
        out: list[str] = []
        for ln in lines:
            if ln.startswith("## "):
                break
            if not ln:
                if out:
                    break
                continue
            out.append(ln)
        if out:
            return " ".join(out)[:280]

    # Fallback: first non-empty line
    for ln in body.splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            return ln[:280]
    return "(no summary)"


def _load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {"version": 1, "boards": {}}
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def _save_state(state: dict[str, Any]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def discover_topics() -> list[str]:
    boards_dir = ROOT / "boards"
    if not boards_dir.exists():
        return []
    return sorted([p.name for p in boards_dir.iterdir() if p.is_dir()])


def iter_events(topic: str) -> list[Event]:
    events_root = ROOT / "boards" / topic / "events"
    if not events_root.exists():
        return []

    events: list[Event] = []
    for p in events_root.rglob("*.md"):
        text = p.read_text(encoding="utf-8")
        fm, body = _load_yaml_frontmatter(text)
        mid = fm.get("message_id")
        created = fm.get("created_at")
        if not isinstance(mid, str) or not isinstance(created, str):
            continue
        if not MESSAGE_ID_RE.match(mid):
            continue
        try:
            created_dt = _parse_created_at(created)
        except Exception:
            continue
        summary = _extract_summary(body)
        events.append(Event(topic=topic, message_id=mid, created_at=created_dt, path=p, summary=summary))

    events.sort(key=lambda e: (e.created_at, e.message_id))
    return events


def update_latest_summary(topic: str, new_events: list[Event]) -> None:
    summ_dir = ROOT / "boards" / topic / "summaries"
    summ_dir.mkdir(parents=True, exist_ok=True)
    latest = summ_dir / "latest.md"

    if latest.exists():
        current = latest.read_text(encoding="utf-8")
    else:
        current = f"# {topic} — latest summary\n\n"

    lines = [current.rstrip()]
    lines.append("")
    lines.append(f"## Update {datetime.now(timezone.utc).isoformat()}\n")

    for e in new_events:
        ts = e.created_at.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        lines.append(f"- {ts} `{e.message_id}` — {e.summary}")

    latest.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main() -> int:
    if yaml is None:
        print("ERROR: missing dependency: pyyaml (pip install pyyaml)")
        return 2

    state = _load_state()
    boards = state.setdefault("boards", {})

    topics = discover_topics()
    if not topics:
        print("No boards found (boards/<topic>/...)")
        return 0

    any_updates = False

    for topic in topics:
        topic_state = boards.setdefault(topic, {"last_created_at": None, "last_message_id": None})
        last_created = topic_state.get("last_created_at")
        last_mid = topic_state.get("last_message_id")

        events = iter_events(topic)
        if isinstance(last_created, str) and isinstance(last_mid, str):
            new_events = [
                e
                for e in events
                if (e.created_at.astimezone(timezone.utc).isoformat(), e.message_id) > (last_created, last_mid)
            ]
        elif isinstance(last_mid, str):
            # Backward-compat for old state files that tracked only last_message_id.
            new_events = [e for e in events if e.message_id > last_mid]
        else:
            new_events = events

        if not new_events:
            continue

        update_latest_summary(topic, new_events)
        last_event = new_events[-1]
        topic_state["last_created_at"] = last_event.created_at.astimezone(timezone.utc).isoformat()
        topic_state["last_message_id"] = last_event.message_id
        any_updates = True
        print(f"Updated summary for {topic}: +{len(new_events)}")

    if any_updates:
        _save_state(state)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
