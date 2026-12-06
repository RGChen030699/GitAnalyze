# /ship v1, task 1: ship the Playwright MCP setup

> The skill was named `/ship` during these runs. It was renamed `/deploy` in v2.3 because Claude Code 2.1.337 added a built-in `/ship` (see the [changelog](../../../.claude/skills/deploy/CHANGELOG.md)).

**Date:** 2026-12-06 · **Skill:** [`versions/v1.md`](../../../.claude/skills/deploy/versions/v1.md) (commit `8dd019b`) · **Change shipped:** `.mcp.json` and `docs/hw5/mcp-setup.md` (commit `70c832a`)

Claude ran v1 step by step on a real change, in a cloud workspace, and kept every command and its output. Notes marked **Finding** became v2 changes (see [`CHANGELOG.md`](../../../.claude/skills/deploy/CHANGELOG.md)).

## The change

```text
$ claude mcp add --scope project playwright -- npx @playwright/mcp@latest
Added stdio MCP server playwright with command: npx @playwright/mcp@latest to project config
File modified: /home/claude/gitanalyze/.mcp.json
```

Claude then wrote `docs/hw5/mcp-setup.md`.

## Step 1: see what changed

```text
$ git status --short
?? .mcp.json
?? docs/hw5/
[exit 0]

$ git diff --stat
[exit 0]
```

**Finding 1.** `git diff --stat` printed nothing, because both files were new and untracked. A reviewer reading only the diff would think nothing had changed. `git status` caught the files.

## Step 2: run the tests

```text
$ python -m pytest -q 2>&1 | tail -6
ERROR: usage: python -m pytest [options] [file_or_dir] [file_or_dir] [...]
python -m pytest: error: unrecognized arguments: --ds=config.test_settings
  inifile: /home/claude/gitanalyze/pytest.ini
  rootdir: /home/claude/gitanalyze
[exit 0]
```

**Finding 2.** The suite didn't run at all: this workspace has no Django or pytest-django, and v1 doesn't say what to do when the tests can't run.

**Finding 3.** The shell reported `exit 0`, because the exit code was the `tail` at the end of the pipe, not pytest's. A quick read of the exit code would have counted this as a pass.

## Step 3: quality checks

```text
$ ruff check . 2>&1 | tail -3
All checks passed!
$ ruff format --check . 2>&1 | tail -3
117 files already formatted
$ mypy backend 2>&1 | tail -3
Success: no issues found in 86 source files
```

**Finding 4.** v1 never runs the frontend tests (`node --test frontend/tests/*.js`), even though about half of the recent commits change the frontend. Claude ran them anyway: `# pass 40`, `# fail 0`.

**Finding 5.** v1 doesn't check for missing migrations. CLAUDE.md says committed migrations must not be edited, and Vercel doesn't run `migrate`, so a model change without a migration breaks production.

## Step 2 again: improvised full run in a Vercel Sandbox

Since v1 says nothing here, Claude pushed the work to a branch (`hw5-mcp-setup`) and ran the suite in a clean Vercel Sandbox cloned from it. The first attempt hit Finding 3 again: `makemigrations` failed because of the wrong folder, but the pipe still printed `MIGR_EXIT=0`. The rerun used `set -o pipefail`:

```text
70c832a chore(hw5): add Playwright MCP server (project scope) and setup doc
519 passed in 5.69s
PYTEST_EXIT=0
All checks passed!
117 files already formatted
Success: no issues found in 86 source files
No changes detected
MIGR_EXIT=0
```

## Steps 4–6: commit, merge, push

```text
$ git switch main && git fetch origin && git status -sb
## main...origin/main [ahead 1]
$ git merge --ff-only hw5-mcp-setup
$ git push origin main
70c832a chore(hw5): add Playwright MCP server (project scope) and setup doc
```

**Finding 6.** `main` was already one commit ahead of `origin/main` (the v1 skill commit, `8dd019b`), and v1 pushed it along without showing it. Here that was intended, but this is how an earlier session pushed a `[red]` commit to production by accident.

## Step 7: report

At the moment v1 would have reported "shipped" (18:16:12 UTC):

```text
$ gh api repos/RGChen030699/GitAnalyze/commits/70c832a/status --jq '.state, (.statuses[] | "\(.context): \(.state)")'
pending
Vercel – gitanalyze-backend: pending
Vercel – gitanalyze-frontend: pending
```

21 seconds later (18:16:33 UTC):

```text
success
Vercel – gitanalyze-frontend: success Deployment has completed
Vercel – gitanalyze-backend: success Deployment has completed
```

**Finding 7.** v1 reports success before the deploy exists. That's the same gap behind several "I don't see it" moments earlier in the project, when a change had been pushed but wasn't live yet.

## Outcome

The change shipped correctly, but only because Claude went beyond v1 at four points: running the tests elsewhere, running the frontend tests, checking migrations, and waiting for the deploy. v2 writes each of those down.
