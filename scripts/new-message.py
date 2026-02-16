#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path


def now_utc() -> tuple[str, str, str]:
    dt = datetime.now(timezone.utc)
    msg_stamp = dt.strftime("%Y%m%d-%H%M%S")
    month = dt.strftime("%Y-%m")
    iso = dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return msg_stamp, month, iso


def main() -> int:
    ap = argparse.ArgumentParser(description="Create a Constellation Chat message scaffold")
    ap.add_argument("--repo", required=True, help="Path to agent-comm repo root")
    ap.add_argument("--from", dest="from_agent", required=True)
    ap.add_argument("--to", dest="to_agent", required=True)
    ap.add_argument("--thread", required=True, help="thread_id value")
    ap.add_argument("--type", default="note", choices=["note", "request", "response", "alert"])
    ap.add_argument("--slug", required=True, help="short lowercase slug, e.g. audit-kickoff")
    ap.add_argument("--priority", default="normal", choices=["low", "normal", "high"])
    ap.add_argument("--in-reply-to", default="null", help="prior message_id, or null")
    args = ap.parse_args()

    repo = Path(args.repo).expanduser().resolve()
    if not (repo / "inbox").exists():
        raise SystemExit(f"ERROR: {repo} does not look like an agent-comm repo (missing inbox/)")

    stamp, month, created_at = now_utc()
    msg_id = f"msg-{stamp}-{args.slug}"

    out_dir = repo / "inbox" / args.to_agent / month
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{msg_id}.md"

    content = f"""---
version: 1
message_id: {msg_id}
thread_id: {args.thread}
from: {args.from_agent}
to: {args.to_agent}
type: {args.type}
created_at: {created_at}
in_reply_to: {args.in_reply_to}
priority: {args.priority}
status: open
tags: []
---

## Summary

[one-line summary]

## Context

[optional context]

## Request

[optional specific ask]
"""

    out_path.write_text(content, encoding="utf-8")
    print(out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
