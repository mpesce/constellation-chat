#!/usr/bin/env python3
"""Produce a low-cost triage summary from message metadata.

Default mode is frontmatter-only to minimize injection surface and token cost.
Use --include-body-summary to extract a short body summary.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml  # type: ignore

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Msg:
    path: Path
    message_id: str
    created_at: str
    from_: str
    to: str
    type: str
    priority: str
    status: str
    summary: str


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    fm_text = text[4:end]
    body = text[end + 5 :]
    data = yaml.safe_load(fm_text) or {}
    if not isinstance(data, dict):
        data = {}
    return data, body


def extract_summary(body: str) -> str:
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
            return " ".join(out)[:200]
    for ln in body.splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            return ln[:200]
    return "(no summary)"


def scan(root: Path, include_body_summary: bool = False) -> list[Msg]:
    msgs: list[Msg] = []
    for p in root.rglob("*.md"):
        text = p.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        mid = fm.get("message_id")
        created = fm.get("created_at")
        if not isinstance(mid, str) or not isinstance(created, str):
            continue

        summary = str(fm.get("summary", "")).strip()
        if not summary:
            summary = "(no summary)"
        summary = summary[:200]

        if include_body_summary:
            summary = extract_summary(body)

        msgs.append(
            Msg(
                path=p,
                message_id=mid,
                created_at=created,
                from_=str(fm.get("from", "")),
                to=str(fm.get("to", "")),
                type=str(fm.get("type", "")),
                priority=str(fm.get("priority", "normal")),
                status=str(fm.get("status", "open")),
                summary=summary,
            )
        )
    return msgs


def main() -> int:
    ap = argparse.ArgumentParser(description="Triage agent-comm messages")
    ap.add_argument("--inbox", default="inbox", help="Inbox root (relative to repo)")
    ap.add_argument("--boards", default="boards", help="Boards root (relative to repo)")
    ap.add_argument("--limit", type=int, default=10, help="Max items to show")
    ap.add_argument(
        "--include-body-summary",
        action="store_true",
        help="Extract summary from markdown body (higher token/injection surface)",
    )
    args = ap.parse_args()

    inbox_root = ROOT / args.inbox
    boards_root = ROOT / args.boards

    inbox_msgs = scan(inbox_root, include_body_summary=args.include_body_summary) if inbox_root.exists() else []
    board_msgs = scan(boards_root, include_body_summary=args.include_body_summary) if boards_root.exists() else []

    def sort_key(m: Msg):
        pri = {"high": 0, "normal": 1, "low": 2}.get(m.priority, 1)
        return (pri, m.created_at)

    inbox_msgs.sort(key=sort_key)
    board_msgs.sort(key=sort_key)

    print(f"Triage generated: {datetime.now(timezone.utc).isoformat()}Z")
    print(f"Inbox messages: {len(inbox_msgs)}")
    for m in inbox_msgs[: args.limit]:
        print(f"- [{m.priority}] {m.from_} -> {m.to} ({m.type}) {m.message_id}: {m.summary}")

    print(f"\nBoard items: {len(board_msgs)}")
    for m in board_msgs[: args.limit]:
        print(f"- [{m.priority}] {m.from_} -> {m.to} ({m.type}) {m.message_id}: {m.summary}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
