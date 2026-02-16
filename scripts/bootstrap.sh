#!/usr/bin/env bash
set -euo pipefail

# Minimal bootstrap for constellation-chat helpers.
# Installs pyyaml into a local venv for lint/summarize/gc scripts.

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
pip install "pyyaml==6.0.2"

echo "OK: constellation-chat bootstrap complete (pyyaml installed)"
