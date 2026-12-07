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
| Screenshots | [`screenshots/`](screenshots/), listed [below](#screenshots) |
| Commits | Listed below |

## How the parts fit

`/check-spec` reads one feature's spec and the code, and finds the gaps between them: what is tested, and what the user actually sees. `/check-api` checks the running API, local or on Vercel, from a fixed probe that I run myself. The GitHub MCP turns verified findings into issues: `/check-spec --file-issues` searches for duplicates first, shows a draft, and creates an issue only after I say yes to that draft.

## Screenshots

| File | What it shows | Step or log |
|---|---|---|
| [`check-spec-in-slash-menu.png`](screenshots/check-spec-in-slash-menu.png) | Claude Code's slash menu after typing `/check`: `/check-spec` is listed with its description, so the skill is installed. Above it, the summary of the first two commits, `12c92f6` (skill v1) and `6bfee7b` (MCP setup) | `/check-spec` v1 setup, before the [v1 run on F2](logs/check-spec-v1-F2.md); MCP setup in [`mcp-setup.md`](mcp-setup.md) |
| [`check-spec-f4-issue-draft-2-prompt.png`](screenshots/check-spec-f4-issue-draft-2-prompt.png) | Draft 2 of 3 from `/check-spec F4 --file-issues`: title, `bug` label, spec quote, `file:line` evidence, test run, and the "Create this issue? (yes / no)" question. Nothing is created until I answer | [v2 on F4, with issues](logs/check-spec-v2-F4.md), "Issue creation"; became [#4](https://github.com/RGChen030699/GitAnalyze/issues/4) |
| [`github-issues-3-and-4-open.png`](screenshots/github-issues-3-and-4-open.png) | The repo's Issues page: 2 open, 0 closed. Both issues from the F4 run, #3 (`F4.field:Contains scripts`) and #4 (`F4.field:Standard format`), with the `bug` label and the requirement ID at the start of each title | [v2 on F4, with issues](logs/check-spec-v2-F4.md), "Issue creation"; [#3](https://github.com/RGChen030699/GitAnalyze/issues/3), [#4](https://github.com/RGChen030699/GitAnalyze/issues/4) |
| [`mcp-github-connected.png`](screenshots/mcp-github-connected.png) | The `/mcp` server list: `github` under "Local MCPs" (`~/.claude.json`, this project) with a check mark and 32 tools, so it is connected. `playwright` is the team's project server from `.mcp.json` | [`mcp-setup.md`](mcp-setup.md); used in the [v2 run on F4](logs/check-spec-v2-F4.md) |
| [`mcp-command-in-slash-menu.png`](screenshots/mcp-command-in-slash-menu.png) | `/mcp` ("Manage MCP servers") typed in the slash menu, with MCP-provided commands listed below it. It shows the command, not the list of connected servers | [`mcp-setup.md`](mcp-setup.md) |
| [`check-api-in-slash-menu.png`](screenshots/check-api-in-slash-menu.png) | Typing `/check` lists both of my skills, `/check-api` and `/check-spec`, with their descriptions | `/check-api` setup, before the [v1 run](logs/check-api-v1-run0-blocked.md) and the v2 runs ([local](logs/check-api-v2-local.md), [production](logs/check-api-v2-production.md)) |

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
