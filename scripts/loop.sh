#!/usr/bin/env bash
set -euo pipefail

# Simple loop: pull, summarize, GC, push. Intended to run under cron/systemd.

cd "$(dirname "$0")/.."

./scripts/push-safe.sh "comm: pull" >/dev/null || true

# Activate venv if present
if [[ -f .venv/bin/activate ]]; then
  source .venv/bin/activate
fi

# NOTE: Loop does not auto-summarize for token arbitration.
# Summaries/GC run here are housekeeping, not a substitute for reading everything.
python3 ./scripts/summarize.py || true
python3 ./scripts/gc.py --days 14 || true

./scripts/push-safe.sh "comm: summarize/gc" || true
