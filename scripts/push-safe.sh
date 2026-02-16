#!/usr/bin/env bash
set -euo pipefail

# Safe push helper: pull --rebase, commit (if needed), push, retry once.

MSG=${1:-"comm: update"}

git pull --rebase

if [[ -n "$(git status --porcelain)" ]]; then
  git add inbox boards state spec scripts README.md .gitignore
  if [[ -n "$(git status --porcelain)" ]]; then
    git commit -m "$MSG"
  fi
fi

if git push; then
  exit 0
fi

# retry
sleep 1
git pull --rebase

git push
