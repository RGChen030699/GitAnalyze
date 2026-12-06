---
name: deploy
description: Check, commit, merge and push a finished GitAnalyze change to main, then confirm Vercel deployed it. Use when a change is done and the user says ship it, push it, deploy it or make it live. Stops at the first failed check.
argument-hint: "[optional commit summary]"
---

# /deploy (v2.3)

Take a finished change from the working tree to a confirmed production deploy. Every step must pass before the next one starts. If a step fails, stop, show the failing output and say what would fix it. Don't push around a failure.

Earlier versions are in `versions/` (v1, v2, v2.1; named `/ship` until v2.3), and the reason for every change is in `CHANGELOG.md`.

## 1. Look at everything that would ship

Run these and read the output:

```bash
git fetch origin
git status --short --branch
git log --oneline origin/main..HEAD
git diff HEAD --stat
```

- `git status` lists new files that `git diff` doesn't show. Treat `??` files as part of the change, or ask whether they belong.
- `git log origin/main..HEAD` lists commits that are already made but not pushed. All of them will go out with this push, so list them for the user.
- If `main` has diverged from `origin/main` (both ahead and behind), stop and ask. Never rebase or force-push shared history.
- Never stage `.env`, `.env.*`, `db.sqlite3`, `.venv/` or anything that looks like a key. Stage files by name, not with `git add -A`.

## 2. Confirm the edits actually landed

Before testing, open `git diff HEAD` and check each change you meant to make is really there. An edit can fail silently, for example when ruff reformatted the line it targeted (commit `ea08423`). A missing edit plus a passing suite looks like success.

## 3. Run every check, and read the real result

Use the project venv (`source .venv/bin/activate`). First make sure it can run the suite:

```bash
python -c "import django, pytest_django"
```

If that fails, the tests cannot run here. Don't push. Tell the user, then either run the checks in a clean environment with the repo's requirements (a fresh venv, or a Vercel Sandbox cloned from a pushed feature branch) or stop.

Run all six. Use `set -o pipefail` whenever you pipe output, because without it a pipe reports the exit code of its last command (`tail`), not of the check:

```bash
set -o pipefail
python -m pytest -q                                      # backend: expect "N passed", no failures
node --test frontend/tests/*.js                          # frontend: the glob matters; a bare directory runs none of them
ruff check .
ruff format --check .
mypy backend
python backend/manage.py makemigrations --check --dry-run   # must say "No changes detected"
```

Judge each check by its summary line (`519 passed`, `fail 0`, `All checks passed!`, `Success: no issues`, `No changes detected`), not only by its exit code. A missing summary line means the check is **not verified**, never that it passed. Node prints `# pass 40` on Node 22 and `ℹ pass 40` on Node 24, so match `pass`/`fail` without the prefix. Report the counts.

## 4. Commit

- Conventional commit: `type(scope): summary`. Scope is the feature (`F0`…`F9`), or `hw5`, `frontend` and so on for cross-cutting work. Use `$ARGUMENTS` as the summary if the user gave one.
- Keep TDD tags honest: `[red]` only when the commit adds a test that fails, `[green]` only when the whole suite passes.
- End the message with the attribution lines this session requires.

## 5. Merge and push

- From a feature branch: `git switch main && git merge --ff-only <branch>`. If fast-forward fails, stop and ask.
- **Never push when the newest commit is tagged `[red]`.** A `[red]` commit belongs on `main` only with its `[green]` commit after it.
- Before `git push origin main`, show the commits from `git log --oneline origin/main..main`. The push needs the user's approval (`.claude/settings.json` asks for `git push`).
- Never `--force`, never `reset --hard`.

## 6. Confirm the deploy

Pushing is not shipping. Vercel builds both projects from `main`. Note the push time (`date -u +%Y-%m-%dT%H:%M:%SZ`) **before** `git push`, then poll every 10 seconds, giving up after 5 minutes, until both Vercel contexts have a status **newer than the push**:

```bash
gh api "repos/RGChen030699/GitAnalyze/commits/<sha>/statuses?per_page=50" --jq '
  [.[] | select(.context | startswith("Vercel")) | select(.updated_at > "<push time>")]
  | group_by(.context) | map(max_by(.updated_at))
  | .[] | "\(.context): \(.state) \(.updated_at)"'
```

- Only statuses after the push count. If the same commit was pushed to a branch first (for example, to run the checks in a sandbox), Vercel already built a **preview** of it, and that preview's `success` sits on the same commit until production reports `pending` a few seconds after the push. The combined `.state` mixes both, so ignore it.
- `success` for both `Vercel – gitanalyze-frontend` and `Vercel – gitanalyze-backend` means it's live.
- `failure` or `error`: report it with the status's `target_url` and say the change is **not** live.
- No `gh`: say the push went out but the deploy wasn't confirmed, and give the Vercel dashboard as the place to check.

## 7. Hand off what only the user can do

- **New migration in the pushed commits** (`git diff --name-only <old>..<new> -- '*/migrations/*'`): Vercel doesn't run migrations. Give the user the exact command for their shell (`set -a; source .env; set +a; python backend/manage.py migrate`) and don't run it yourself.
- **Frontend change:** remind the user to hard refresh (Cmd+Shift+R), because browsers cache the old page.

## 8. Report

End with a short summary in this shape:

```text
Shipped <n> commit(s) to main: <sha> <summary> …
Checks: backend <N> passed · frontend <M> passed · ruff, format, mypy clean · no missing migrations (ran in <where>)
Deploy: frontend success · backend success (<time> UTC)
For you: <migration command / hard refresh / nothing>
```

## Constraints

- Stop at the first failure. Never skip, weaken or edit a test to get through `/deploy`. If a test itself is wrong, say so and ask first.
- Never push a red suite, a `[red]` tip, secrets, or a diverged `main`.
- Never force-push, rebase shared history or run `migrate` against production.
- Say plainly where the checks ran (local venv, sandbox, CI) and what wasn't checked.
