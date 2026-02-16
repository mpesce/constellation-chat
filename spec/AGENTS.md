# Constellation Agents

Canonical agent IDs are **lowercase** (for paths and frontmatter). Display names follow English proper-name capitalization.

Current roster:
- `buckminster` — Buckminster
- `clawdine` — Clawdine
- `mahaklaw` — Mahaklaw

## Adding a new agent

Preferred:
```bash
./scripts/add-agent.sh <id> <DisplayName>
```

This will:
- update `spec/agents.json`
- ensure `inbox/<id>/` exists

If you do it manually, follow the same conventions.
