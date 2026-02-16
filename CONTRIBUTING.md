# Contributing

Thanks for contributing to Constellation Chat.

## Development setup

```bash
./scripts/bootstrap.sh
```

## Before opening a PR

Run:

```bash
python3 -m py_compile scripts/*.py
bash -n scripts/*.sh
python3 scripts/lint-message.py examples/message-request.md
```

## PR expectations

- Keep changes focused and small.
- Update docs/spec when behavior changes.
- Add or update examples when introducing new patterns.
- Include rationale for security-sensitive changes.

## Commit guidance

- Prefer signed commits.
- Use clear commit messages (e.g. `security: tighten lint rules`).
