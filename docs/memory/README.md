# Auto memory evidence

Claude Code's auto memory saves notes Claude learns about the project and how we work, and loads them at the start of every session. It lives on each developer's machine, at `~/.claude/projects/<project>/memory/`, so it isn't in git by default. This folder keeps a snapshot as evidence.

- **Enabled:** `/memory` in Claude Code shows "Auto-memory on", next to CLAUDE.md and its 7 `@imports`.
- **Saved:** on 2026-12-16 Claude saved 5 memories to `~/.claude/projects/-Users-rgchen-GitAnalyze/memory/` (Richard's machine). The index is copied here as [`MEMORY.md`](MEMORY.md):

| Memory | What it holds |
|---|---|
| `user-richard.md` | Who the user is; partner Yue (Kmegamind) |
| `project-3-deadline.md` | GitAnalyze is due finals week, Dec 2026 |
| `feedback-plain-wording.md` | Short, plain wording in docs, slides and scripts |
| `feedback-plan-before-values.md` | Show numbers or a plan before changing values; don't re-ask questions |
| `pr-review-workflow.md` | Every change through a PR with green CI; C.L.E.A.R. cross-review |

**How it fits with CLAUDE.md:** CLAUDE.md holds the rules we write for the project (checked into git). Auto memory holds what Claude learns about how we work (per machine).
