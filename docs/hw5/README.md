# HW5: Custom skill + MCP integration

| Deliverable | Where |
|---|---|
| **Custom skill** `/deploy` (current v2.3; named `/ship` in runs 1–4) | [`.claude/skills/deploy/SKILL.md`](../../.claude/skills/deploy/SKILL.md) |
| v1, v2 and v2.1 versions | [`.claude/skills/deploy/versions/`](../../.claude/skills/deploy/versions/) |
| What changed between versions, and why | [`.claude/skills/deploy/CHANGELOG.md`](../../.claude/skills/deploy/CHANGELOG.md) |
| Real task 1 with v1: ship the MCP setup | [`logs/ship-v1-task1.md`](logs/ship-v1-task1.md) |
| Real task 2 with v2: fix the daily AI-scan crash (plus run 3 with v2.1: ship these docs) | [`logs/ship-v2-task2.md`](logs/ship-v2-task2.md) |
| **MCP configuration** (Playwright, project scope) | [`.mcp.json`](../../.mcp.json) |
| MCP setup and what it enables | [`mcp-setup.md`](mcp-setup.md) |
| MCP demo: README controls tested in a browser | [`logs/mcp-demo.md`](logs/mcp-demo.md), [`logs/mcp-shots/`](logs/mcp-shots/) |
| **Retrospective** | [`retrospective.md`](retrospective.md) |

## Commits

| Commit | What |
|---|---|
| `8dd019b` | `/ship` v1 |
| `70c832a` | Playwright MCP added with `claude mcp add`, shipped with v1 |
| `cbe47f3` | `/ship` v2, written from the v1 run |
| `9f6c474` → `090ef10` | `[red]` → `[green]` fix for the AI-scan crash, shipped with v2 |
| `83075a3` | v2.1, MCP demo, retrospective, shipped with v2.1 |
| `d0bab43` | v2.2 (count only deploy statuses newer than the push), shipped with v2.2 (run 4) |
| this commit | v2.3: renamed `/ship` → `/deploy` after Claude Code 2.1.337 added a built-in `/ship` |

## Screenshots to add

The logs above are full transcripts. Claude produced them in a cloud workspace where Claude Code itself isn't signed in, so the interactive screenshots come from a local terminal:

1. `claude mcp list` and `/mcp` showing `playwright` connected.
2. `/deploy` listed in the slash-command menu.
3. One `/deploy` run ending with its four-line report.
4. The prompt at the end of `logs/mcp-demo.md`, run against the live site.

Save them in `docs/hw5/screenshots/`.
