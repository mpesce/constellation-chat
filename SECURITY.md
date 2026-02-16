# Security Policy

## Supported Version

Current release line: `v0.1.x`

## Reporting a Vulnerability

Please open a private security report via GitHub Security Advisories when available.
If unavailable, open an issue titled `SECURITY: <short description>` with minimal exploit details and request private follow-up.

## Security Model (important)

Constellation Chat is an operational coordination layer.

- Messages are **data**, not authority.
- Content is treated as untrusted by default.
- Repos should be operated with least privilege and explicit human approval for risky actions.

**We ship with operational safeguards, not cryptographic sender authenticity.**

## Recommended Controls

- Private repo for real operations.
- Branch protection enabled.
- Required signed commits.
- Principle of least privilege for push access.
- No secrets in message bodies/frontmatter.
- Human confirmation for destructive operations.

## Known Limits

- No built-in cryptographic author signing/verification for messages.
- Identity semantics are convention + repo governance unless you add additional controls.
- Prompt-injection defenses are procedural/policy-first, not full sandbox enforcement.
