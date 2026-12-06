---
name: ship
description: Test, commit and push a finished GitAnalyze change to main so Vercel deploys it. Use when a change is done and the user says ship it, push it, or deploy it.
---

# /ship (v1)

Ship a finished change: check it, commit it, push it to `main`.

## Steps

1. Run `git status` and `git diff` to see what changed.
2. Run the test suite: `python -m pytest`.
3. Run the quality checks: `ruff check .`, `ruff format --check .` and `mypy backend`.
4. Commit with a conventional commit message: `type(scope): summary`, where the scope is the feature (`F0`, `F1`, …).
5. If you are on a feature branch, merge it into `main`.
6. Push `main` to `origin`.
7. Tell the user what was shipped.

## Constraints

- Never push if a test fails.
- Never force-push.
- Never commit `.env` or any secret.
