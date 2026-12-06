# /deploy changelog (named /ship until v2.3)

`SKILL.md` is the current version (v2.3). Earlier versions are kept in `versions/`: [`v1.md`](versions/v1.md), [`v2.md`](versions/v2.md) and [`v2.1.md`](versions/v2.1.md).

## v2.3 (2026-12-06)

| # | Change | Why (evidence) |
|---|---|---|
| 1 | Renamed `/ship` → `/deploy` (folder, `name`, headings) | On a teammate's machine, Claude Code 2.1.337 refused to load the skill: "⚠ Not loaded: your /ship. Rename it or set CLAUDE_CODE_DISABLE_SHIP=1". It now has a built-in `/ship`. Turning the built-in off (`skillOverrides`) would mean every user changes their settings, so the project skill takes an unclaimed name instead. The steps themselves are unchanged. |

## v2.2 (2026-12-06)

Found while shipping the HW5 docs with v2.1 ([`docs/hw5/logs/ship-v2-task2.md`](../../../docs/hw5/logs/ship-v2-task2.md#run-3-v21-ships-the-hw5-docs)).

| # | Change | Why (evidence) |
|---|---|---|
| 1 | Record the push time and count only Vercel statuses newer than it | The commit was first pushed to `hw5-docs` for the sandbox run, so Vercel built a preview of it. Right after `git push origin main` (18:25:58), v2.1 read the preview's `success` statuses from 18:25:22 and called it live. Production only went `pending` at 18:26:01 and finished at 18:26:15. |

## v2.1 (2026-12-06)

Two fixes found while running v2 on task 2 ([`docs/hw5/logs/ship-v2-task2.md`](../../../docs/hw5/logs/ship-v2-task2.md)).

| # | Change | Why (evidence) |
|---|---|---|
| 1 | A missing summary line counts as "not verified"; match `pass`/`fail` without the `#` prefix | The sandbox's Node 24 prints `ℹ pass 40`, so a `grep '^# '` filter printed nothing. v2's summary-line rule caught it, but the instruction itself only showed the Node 22 form. |
| 2 | Ignore the combined commit `.state`; wait for both Vercel contexts | At 18:20:07 the combined state was `success` while production hadn't started. Rechecking the status history later showed those were the finished **preview** builds from the branch push (fixed properly in v2.2). |

## v2 (2026-12-06)

Written after running v1 on a real change ([`docs/hw5/logs/ship-v1-task1.md`](../../../docs/hw5/logs/ship-v1-task1.md)) and reviewing the slips earlier in this project. Each change is listed with what prompted it.

| # | Change in v2 | Why (evidence) |
|---|---|---|
| 1 | Step 1 adds `git status`, `git fetch` and `git log origin/main..HEAD`, and stages files by name | v1 run, finding 1: `git diff --stat` showed nothing for two new files. Finding 6: `main` was already one commit ahead, and v1 pushed it without listing it. |
| 2 | New step 2: check that each planned edit is in `git diff HEAD` | Commit `ea08423`: a model edit didn't apply after ruff reformatted the line, and the commit was still labelled `[green]`. |
| 3 | Check that the environment can run the tests (`import django, pytest_django`). If not, run in a clean venv or a sandbox, or stop | v1 run, finding 2: pytest couldn't start in the cloud workspace, and v1 had no instruction for that. |
| 4 | `set -o pipefail` and judging checks by their summary line | v1 run, finding 3: a failed pytest and a failed `makemigrations` both showed exit code 0 through `\| tail`. |
| 5 | Frontend tests added, with the working glob `frontend/tests/*.js` | v1 run, finding 4: v1 skipped the 40 frontend tests. `node --test frontend/tests/` (a bare directory) runs none of the 40 tests on Node 22 and reports a single failure, found during the README work. |
| 6 | `makemigrations --check --dry-run` added | v1 run, finding 5. Vercel never runs `migrate`, so a missing migration only shows up as a production error. |
| 7 | Never push when the newest commit is `[red]`. Merge with `--ff-only` only | Earlier in the project, a chained command pushed a local `main` whose newest commit was `[red]`, and it had to be fast-forwarded within a minute. |
| 8 | New step 6: wait for both Vercel commit statuses before saying it's live | v1 run, finding 7: at "shipped" both deploys were `pending`. Several "I don't see it" reports in the project came from looking before the deploy finished. |
| 9 | New step 7: hand the user the `migrate` command and a hard-refresh reminder | Migrations 0002–0005 had to be run by the user against Neon, and stale browser caches caused false "not working" reports. |
| 10 | Fixed report format, including where the checks ran | v1's "tell the user what was shipped" let a summary skip the deploy state and which checks never ran. |
| 11 | Metadata: a fuller `description` (when to use it, and that it stops on failure) and `argument-hint` | Helps Claude pick the skill on "push it" or "make it live", and lets `/ship <summary>` pass the commit summary. |

## v1 (2026-12-06)

First draft ([`versions/v1.md`](versions/v1.md)): status and diff, pytest, ruff and mypy, commit, merge, push, report. Three constraints: no red push, no force-push, no secrets.
