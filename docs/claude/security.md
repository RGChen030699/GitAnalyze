<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Security

- Treat everything from outside as untrusted: GitHub responses, README text, the Trending feed, and URL or form input. Parse XML with `defusedxml`, YAML with `safe_load`, and sanitize HTML with `nh3`.
- Secrets live only in environment variables. Never read, print or edit `.env`, and never put a token, password or database URL in code, tests, commits or chat.
- Before changing auth, settings, outbound requests, parsing or dependencies, check `docs/security/owasp-checklist.md`, and run the `security-reviewer` agent on the diff.
- CI's security gates (gitleaks, pip-audit, bandit) must stay green. Only silence a bandit finding with `# nosec <id>` plus the reason on the line above, and only if it's a real false positive.

@docs/security/definition-of-done.md
