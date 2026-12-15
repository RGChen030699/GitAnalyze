## Definition of Done

A change is done only when every box applies (or is marked N/A with a reason in the PR):

**Requirements and tests**
- [ ] Every acceptance criterion it touches has a test named after its requirement ID, written red first.
- [ ] `python -m pytest --cov --cov-fail-under=95`, `node --test frontend/tests/*.js`, `ruff check .`, `ruff format --check .` and `mypy backend` pass locally.
- [ ] User-visible flows still pass the end-to-end test (`e2e/`), or the E2E test was updated with the change.

**Security**
- [ ] No secrets in code, commits, logs or the frontend; new settings come from environment variables.
- [ ] Outside data (GitHub responses, READMEs, feeds, URL input) is validated, escaped or sanitized before use.
- [ ] New outbound requests go through `github_client/` to an allowed host only.
- [ ] New dependencies have a stated reason, and `pip-audit` passes.
- [ ] The change was checked against `docs/security/owasp-checklist.md`; for auth, settings, parsing or new dependencies, the `security-reviewer` agent was run and its findings were fixed or noted in the PR.

**Shipping**
- [ ] One logical change per commit, conventional message, `[red]`/`[green]`/`[refactor]` tags.
- [ ] Opened as a pull request with what, why, how it was verified, and an AI disclosure; CI (`ci.yml`, `security.yml`) is green.
- [ ] After merge, the production deploy succeeded and the change was checked on the live site.
