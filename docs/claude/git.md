<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Git & commits

- Conventional commits: `type(scope): summary`, where type is `feat|fix|test|refactor|docs|chore` and scope is the feature (`F0`, `F1`, …).
- Tag TDD commits with `[red]`, `[green]`, or `[refactor]`.
- Tag workflow commits with the phase when useful: `docs(F0): implementation plan [plan]`.
- One logical change per commit. Run `python -m pytest` before committing; never commit a red suite except on a `[red]` commit.
- Never force-push or rewrite shared history.
