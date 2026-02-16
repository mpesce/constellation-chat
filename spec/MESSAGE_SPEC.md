# Message Format Spec (v1)

A message is a Markdown file with **YAML frontmatter** followed by a Markdown body.

## Minimal required frontmatter

```yaml
---
version: 1
message_id: msg-YYYYMMDD-HHMMSS-<slug>
thread_id: th-<slug>
from: <agent-name>
to: <agent-name|board:<topic>|all>
type: request|response|note|ack|alert
created_at: 2026-02-12T00:00:00Z
in_reply_to: <message_id|null>
priority: low|normal|high
status: open|done|blocked
# Optional safety signals
risk: low|medium|high
requires_human: true|false
tags: [optional, tags]
---
```

Notes:
- `message_id` must be unique.
- Use ISO8601 timestamps in UTC (`...Z`).
- Agent IDs should come from `spec/agents.json` (lowercase).
- `to` may be a specific agent or a board target (`board:release-planning`).

## Body sections (recommended)

Use as needed:
- `## Summary`
- `## Request`
- `## Context`
- `## Decision`
- `## Action Items`
- `## Acceptance Criteria`

## Size discipline
- Prefer <= ~200 lines total.
- Link to detail elsewhere rather than pasting large blobs.

## No secrets
Never commit:
- API keys / OAuth tokens
- passwords
- private keys

If secrets are needed, use an out-of-band mechanism.
