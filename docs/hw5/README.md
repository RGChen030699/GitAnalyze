# HW5: Custom skill + MCP integration

The skill and the MCP server work together: **`/check-live`** is a slash command that uses the **Playwright MCP server** to smoke-test the production site in a real browser and report each check as PASS, WARN or FAIL.

| Deliverable | Where |
|---|---|
| **Custom skill** `/check-live` (v2.1) | [`.claude/skills/check-live/SKILL.md`](../../.claude/skills/check-live/SKILL.md) |
| v1 and v2 | [`.claude/skills/check-live/versions/`](../../.claude/skills/check-live/versions/) |
| What changed in each version, and why | [`.claude/skills/check-live/CHANGELOG.md`](../../.claude/skills/check-live/CHANGELOG.md) |
| Real task 1: v1 smoke-tests production | [`logs/check-live-v1-run1.md`](logs/check-live-v1-run1.md) |
| Real task 2: v2 confirms a production fix | [`logs/check-live-v2-run2.md`](logs/check-live-v2-run2.md) |
| Run 3: v2 in Claude Code on a laptop (led to v2.1) | [`logs/check-live-v2-run3.md`](logs/check-live-v2-run3.md), [`screenshots/`](screenshots/) |
| Run 4: v2.1 in Claude Code (rerun rule and fresh refs working) | [`logs/check-live-v2.1-run4.md`](logs/check-live-v2.1-run4.md) |
| **MCP configuration** (Playwright, project scope) | [`.mcp.json`](../../.mcp.json) |
| MCP setup and what it enables | [`mcp-setup.md`](mcp-setup.md) |
| MCP demo: README controls tested in a browser | [`logs/mcp-demo.md`](logs/mcp-demo.md), [`logs/mcp-shots/`](logs/mcp-shots/) |
| Exact MCP calls behind the runs | [`logs/mcp_run.py`](logs/mcp_run.py), [`logs/check-live-plan-v1.json`](logs/check-live-plan-v1.json), [`logs/check-live-plan-v2.json`](logs/check-live-plan-v2.json) |
| **Retrospective** | [`retrospective.md`](retrospective.md) · PDF with the deliverable links: [`HW5-Retrospective-GitAnalyze.pdf`](HW5-Retrospective-GitAnalyze.pdf) |

## What the two runs found

| | v1 (run 1) | v2 (run 2) |
|---|---|---|
| Verdict | "Passed", but wrong | **WARN**, with the cause measured |
| Pages checked | Before they loaded | After the data arrived |
| Console | Missed a favicon 404 | 0 errors on both pages, so the fix is confirmed |
| README rules | Never tested | 5 measurements, all match |
| Load time | Not measured | Home page: 5.2 s to first rows (16 requests in a row) |

## Commits

| Commit | What |
|---|---|
| `70c832a` | Playwright MCP added with `claude mcp add --scope project` |
| `77da518` | `/check-live` v1 |
| `440ed62` → `b65a3f0` | `[red]` → `[green]` favicon fix, found by run 1 |
| `b9a06cb` | `/check-live` v2, written from run 1 |
| `3aa9069` | Run 2 log, retrospective |
| this commit | v2.1 from run 3: fresh refs after each click, report errored tool calls |

## Screenshots (Claude Code 2.1.337 on a laptop)

| What it shows | Screenshot |
|---|---|
| On first start in the repo, Claude Code finds `playwright` in `.mcp.json` and asks for approval | [`mcp-approval-prompt.png`](screenshots/mcp-approval-prompt.png) |
| `/mcp`: `playwright` connected under **Project MCPs** (`/Users/rgchen/GitAnalyze/.mcp.json`), 25 tools | [`mcp-playwright-connected.png`](screenshots/mcp-playwright-connected.png) |
| `/check-live` in the slash-command menu, with its description from the skill's metadata | [`check-live-in-slash-menu.png`](screenshots/check-live-in-slash-menu.png) |
| A full `/check-live` run (run 3) and its PASS/WARN/FAIL table | [`check-live-run3-summary.png`](screenshots/check-live-run3-summary.png) |
| The failed tool call in run 3 that led to v2.1 | [`check-live-run3-stale-ref-error.png`](screenshots/check-live-run3-stale-ref-error.png) |
| A v2.1 run: a FAIL rerun once and reported as WARN with both numbers; 0 failed tool calls | [`check-live-run4-v2.1-report.png`](screenshots/check-live-run4-v2.1-report.png) |
| The Chrome window the MCP server drove, caught on "Loading…" | [`check-live-run4-browser-driven-by-mcp.png`](screenshots/check-live-run4-browser-driven-by-mcp.png) |

The other logs are full transcripts. Claude produced them in a cloud workspace and drove the browser from a Vercel Sandbox, because that workspace's network blocks `vercel.app`.
