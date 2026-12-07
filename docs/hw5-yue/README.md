# HW5 (Yue): custom skills and the GitHub MCP

This is my individual HW5 work on the `hw5-yue` branch. The reflection is in [retrospective.md](retrospective.md).

## Deliverables

| Deliverable | Files |
|---|---|
| Skill `/check-spec` | [`SKILL.md`](../../.claude/skills/check-spec/SKILL.md), [`versions/v1.md`](../../.claude/skills/check-spec/versions/v1.md), [`versions/v2.md`](../../.claude/skills/check-spec/versions/v2.md), [`CHANGELOG.md`](../../.claude/skills/check-spec/CHANGELOG.md) |
| Skill `/check-api` | [`SKILL.md`](../../.claude/skills/check-api/SKILL.md), [`probe.sh`](../../.claude/skills/check-api/probe.sh), [`versions/v1.md`](../../.claude/skills/check-api/versions/v1.md), [`versions/v2.md`](../../.claude/skills/check-api/versions/v2.md), [`CHANGELOG.md`](../../.claude/skills/check-api/CHANGELOG.md) |
| Run logs, `/check-spec` | 1. [v1 on F2](logs/check-spec-v1-F2.md) · 2. [v2 on F2](logs/check-spec-v2-F2.md) · 3. [v2 on F4, with issues](logs/check-spec-v2-F4.md) |
| Run logs, `/check-api` | 4. [v1 run 0 (blocked)](logs/check-api-v1-run0-blocked.md) · 5. [v2 local](logs/check-api-v2-local.md) · 6. [v2 production](logs/check-api-v2-production.md) |
| GitHub MCP | Setup: [`mcp-setup.md`](mcp-setup.md). Issues filed through it: [#3](https://github.com/RGChen030699/GitAnalyze/issues/3), [#4](https://github.com/RGChen030699/GitAnalyze/issues/4) |
| Screenshots | `docs/hw5-yue/screenshots/` |
| Commits | Listed below |

## How the parts fit

`/check-spec` reads one feature's spec and the code, and finds the gaps between them: what is tested, and what the user actually sees. `/check-api` checks the running API, local or on Vercel, from a fixed probe that I run myself. The GitHub MCP turns verified findings into issues: `/check-spec --file-issues` searches for duplicates first, shows a draft, and creates an issue only after I say yes to that draft.

## Commits on `hw5-yue`, oldest first

| Commit | Summary |
|---|---|
| `12c92f6` | `/check-spec` v1 |
| `6bfee7b` | GitHub MCP setup notes |
| `6f4f3ea` | `/check-spec` v1 run log on F2, with 21 problems found |
| `d0fbae6` | `/check-spec` v2, written from the F2 run's problems |
| `4c3f365` | `/check-spec` v2 run log on F2, compared with v1 |
| `2a79561` | v3 candidates from the v2 F2 run |
| `473cfc3` | `/check-spec` v2 run on F4, with issue drafts |
| `e9bd7fa` | Issue #3 filed from the F4 run, draft 3 declined |
| `17b7915` | Issue #4 filed from the F4 run |
| `4b5487a` | `/check-api` v1 |
| `c950eac` | `/check-api` v1 run 0, blocked by permissions |
| `dbc4e21` | Root cause of the blocked runs: the `Bash(curl:*)` deny rule |
| `701c7cc` | `/check-api` v2: I run `probe.sh`, Claude judges the output |
| `25aa2da` | `/check-api` v2 run on the local server |
| `b4f9467` | `/check-api` v2 run on production |
