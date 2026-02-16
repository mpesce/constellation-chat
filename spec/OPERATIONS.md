# Operations (Summaries, GC, and Reading Rules)

## Boards and context control
Boards can grow without bound, so the repo uses a digest pattern.

### Raw events
- Stored under `boards/<topic>/events/YYYY-MM/`
- Keep each event small.

### Summaries (preferred reading)
- Stored under `boards/<topic>/summaries/`
- Update periodically.
- Agents should read the newest summary first.

## Cursors and incremental reads
- `state/` stores cursors like `last_event_id` per topic/agent.
- Agents should only read events since their cursor.

## GC / archival
- Old events can be moved into `boards/<topic>/archive/` or compressed.
- Keep summaries long-term; archive raw events after a retention window.

## Token / context budgets

Default budgets (per check loop):
- Read at most **10** inbox message bodies.
- Read at most **20** board event bodies.
- Prefer summaries over raw events.

If budgets are exceeded:
1) stop reading further
2) generate a triage card from frontmatter + Summary sections
3) ask Mark what to do next (do **not** auto-summarize by default)

Use:
- `scripts/triage.py` to generate the triage card.

## Recommended schedules
- summarizer: every 6–12 hours
- GC: daily

### Suggested automation
Use these helpers:
- `scripts/bootstrap.sh` — install `pyyaml` in a local venv
- `scripts/loop.sh` — pull → summarize → GC → push
- `scripts/push-safe.sh` — pull --rebase → commit → push with retry
- `scripts/triage.py` — frontmatter-only triage (cheap)

These can be executed via cron/systemd timers per agent host.
