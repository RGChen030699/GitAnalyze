# /ship v2, task 2: fix the daily AI-scan crash

> The skill was named `/ship` during these runs. It was renamed `/deploy` in v2.3 because Claude Code 2.1.337 added a built-in `/ship` (see the [changelog](../../../.claude/skills/deploy/CHANGELOG.md)).

**Date:** 2026-12-06 · **Skill:** [`SKILL.md`](../../../.claude/skills/deploy/SKILL.md) v2 (commit `cbe47f3`) · **Change shipped:** `9f6c474` [red] → `090ef10` [green]

## The bug

While setting up HW5, `gh run list` showed the daily **Refresh rankings** workflow failing every day since Nov 27. The failed step was **Scan AI capabilities**:

```text
django.db.utils.DataError: unsupported Unicode escape sequence
LINE 1: UPDATE "repository" SET "ai" =  E'{"has_ai": true, "partial"...
DETAIL:  \u0000 cannot be converted to text.
CONTEXT:  JSON data, line 1: ...g (PNG header on PHP), null byte (shell.php\u0000...
```

One repository has a skill whose description is a double-quoted YAML string containing `\0`. YAML decodes that to a real null character, and Postgres refuses a null character in a JSON column. `refresh_ai` only catches GitHub errors, and the repository was never marked as scanned, so the job crashed on the same repository every day. A raw null byte doesn't cause this: YAML rejects the header, and the skill is listed as a "possible skill" instead.

Claude reproduced it in a pure test (`test_F4_panel_drops_null_characters_postgres_cannot_store`), saw it fail on the assertion, committed it as `[red]`, then removed null characters from every string in the AI panel (`_without_nul` in `ai_capabilities/rules.py`).

## Step 1: everything that would ship

```text
$ git status --short --branch
## fix-ai-null-chars
 M backend/ai_capabilities/rules.py
$ git log --oneline origin/main..HEAD
9f6c474 test(F4): panel drops null characters Postgres cannot store [red]
cbe47f3 chore(hw5): /ship skill v2 from the v1 run; keep v1 and a changelog
```

The skill commit `cbe47f3` was already waiting locally and is listed up front this time (v1 pushed a commit like this without showing it).

## Step 2: the edit landed

`git diff HEAD -- backend/ai_capabilities/rules.py` shows `assemble` returning `_without_nul({...})` and the new helper, so the change is really in the file and wasn't lost to a reformatted line.

## Step 3: checks

```text
$ python -c 'import django, pytest_django'
ModuleNotFoundError: No module named 'django'
[exit 1]
```

The environment check failed in the cloud workspace, which v2 now expects. Following v2, Claude committed the fix on the feature branch, pushed the **branch** (not `main`) and ran every check in a clean Vercel Sandbox cloned from it:

```text
090ef10 fix(F4): drop null characters from the AI panel so Postgres can store it [green]
ENV_OK
520 passed in 4.17s
PYTEST_EXIT=0
All checks passed!
120 files already formatted
Success: no issues found in 86 source files
No changes detected
MIGR_EXIT=0
```

The frontend summary line was missing from that output. v2 says to judge each check by its summary line, so Claude treated a missing line as "not verified" rather than as a pass, and reran the check on its own:

```text
v24.23.0
ℹ tests 40
ℹ pass 40
ℹ fail 0
NODE_EXIT=0
```

The sandbox runs Node 24, whose default reporter prints `ℹ pass`, while Node 22 prints `# pass`. The `grep '^# '` filter matched nothing. This became v2.1, change 1.

## Steps 4–5: commit, merge, push

```text
$ git log -1 --format=%s
fix(F4): drop null characters from the AI panel so Postgres can store it [green]   ← newest commit is not [red]
$ git merge --ff-only fix-ai-null-chars
Updating cbe47f3..090ef10
Fast-forward
$ git log --oneline origin/main..main
090ef10 fix(F4): drop null characters from the AI panel so Postgres can store it [green]
9f6c474 test(F4): panel drops null characters Postgres cannot store [red]
cbe47f3 chore(hw5): /ship skill v2 from the v1 run; keep v1 and a changelog
$ git diff --name-only origin/main..main -- '*/migrations/*'
                                                   ← no migrations
$ git push origin main
   70c832a..090ef10  main -> main                  (18:20:05 UTC)
```

## Step 6: confirm the deploy

```text
18:20:07 success                                   ← combined state
pending
Vercel – gitanalyze-backend: success Deployment has completed
Vercel – gitanalyze-frontend: pending Vercel is deploying your app
```

The combined `state` briefly read `success` while the frontend was still deploying. v2 requires **both** Vercel statuses, so Claude kept polling each one:

```text
18:20:24 contexts/success: 2 1
18:20:34 contexts/success: 2 2
Vercel – gitanalyze-frontend: success Deployment has completed
Vercel – gitanalyze-backend: success Deployment has completed
```

This became v2.1, change 2: never use the combined state.

**Correction (found in run 3).** The status history shows what that first `success` really was:

```text
18:18:56  pending  frontend + backend   ← preview build of branch fix-ai-null-chars
18:19:10  success  frontend + backend   ← preview finished
18:20:05  git push origin main
18:20:08  pending  frontend + backend   ← production build starts
18:20:11  success  frontend             ← production
18:20:25  success  backend              ← production
```

The early `success` at 18:20:07 came from the **preview** of the same commit, built when the branch was pushed for the sandbox run. The final confirmation at 18:20:34 was production, so this change really was live, but only by timing.

## Steps 7–8: hand-off and report

```text
Shipped 3 commits to main: cbe47f3 /ship v2 · 9f6c474 [red] test · 090ef10 [green] fix
Checks: backend 520 passed · frontend 40 passed · ruff, format, mypy clean · no missing migrations (ran in a Vercel Sandbox from fix-ai-null-chars; Django isn't installed in the cloud workspace)
Deploy: frontend success · backend success (18:20:34 UTC)
For you: nothing to migrate, no frontend change. The workflow runs already queued today use the old commit,
so the first run with the fix is tomorrow's 09:00 UTC job; check that "Scan AI capabilities" passes.
```

## v1 vs v2 on these two tasks

| | v1 (task 1) | v2 (task 2) |
|---|---|---|
| New files and unpushed commits | Missed by `git diff`; an extra commit pushed unlisted | Both listed before anything ran |
| Tests can't run locally | No instruction; Claude improvised | Defined path: feature branch → sandbox |
| Exit codes through pipes | Twice reported a failure as `exit 0` | `pipefail`, plus summary lines; a missing summary was caught |
| Frontend tests and migrations | Not run | Run: 40 passed, "No changes detected" |
| Deploy | "Shipped" while both deploys were pending | Waited for both statuses; caught a misleading combined `success` |
| Hand-off | None | Migrations checked; told when the job will prove the fix |

## Run 3: v2.1 ships the HW5 docs

Claude shipped this folder, the MCP demo and v2.1 with v2.1 itself (commit `83075a3`). Checks in the sandbox: `520 passed`, `ℹ pass 40`, `ℹ fail 0` (the v2.1 Node fix matched Node 24 this time), ruff, format and mypy clean, `No changes detected`.

The deploy check failed in a new way. The first poll, at the second of the push (18:25:58), already showed both Vercel contexts as `success`, which is too fast for a build. The status history showed why:

```text
18:25:13  pending  ← preview of branch hw5-docs (pushed for the sandbox run)
18:25:24  success  ← preview finished
18:25:58  git push origin main; v2.1 reads "success": the preview's
18:26:01  pending  ← production starts
18:26:04  success  frontend (production, dpl_CoCNDdy7…)
18:26:15  success  backend (production)
```

The Vercel API confirmed two deployments of `83075a3`: a preview (`target: null`, branch `hw5-docs`) and production (`target: production`, branch `main`). Production did go live 17 seconds later, but v2.1 had no way to tell the two apart.

**v2.2** records the push time and counts only statuses newer than it. On this commit, that filter returns nothing for a poll before 18:26:01 and both production statuses afterwards.


## Run 4: v2.2 ships itself

Same setup as run 3: the branch `hw5-ship-v22` was pushed first so the sandbox could run the checks (`520 passed`, `ℹ pass 40`, `ℹ fail 0`, ruff, format and mypy clean, `No changes detected`), so a finished preview was already sitting on the commit. v2.2 recorded the push time and counted only newer statuses:

```text
pushed at 2026-12-06T18:28:01Z
18:28:03 newer-than-push contexts/success: 0 0   ← preview successes from 18:27:30/33 ignored
18:28:09 newer-than-push contexts/success: 2 0   ← production pending
18:28:19 newer-than-push contexts/success: 2 1
18:28:25 newer-than-push contexts/success: 2 2   ← production live
```
