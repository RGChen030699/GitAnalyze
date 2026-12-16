# CLAUDE.md — GitAnalyze

GitAnalyze shows real GitHub data about open-source repositories and AI skills: whether each one is alive, maintained, and trustworthy. Users can look up repos, compare them side by side, and browse rankings. Every number is shown with its source and the time it was fetched.

## Product context

It's for developers checking two or three candidate libraries, tools or AI skills before adopting one, and for leads who must justify that choice to a team. The full product requirements (personas, jobs, priorities, build order, non-goals) are in `docs/prd/PRD.md`. It is deliberately not imported, to keep every session's context small: read it for product questions. The non-goals that affect code are in the Don'ts below.

Feature specs are in `docs/prd/F*.md`. **Read the spec for a feature before planning or coding it.** These files are deliberately not imported here; load only the one you need.

| Feature | Spec |
|---|---|
| F0 GitHub client, DB schema, daily job | `docs/prd/F0-github-data-foundation.md` |
| F1 Repository lookup (paste/search) | `docs/prd/F1-repository-lookup.md` |
| F2 Health summary | `docs/prd/F2-health-summary.md` |
| F3 Star history | `docs/prd/F3-star-history.md` |
| F4 AI capabilities & trust signals | `docs/prd/F4-ai-capabilities.md` |
| F5 Compare & export | `docs/prd/F5-compare-and-export.md` |
| F6 Metric provenance | `docs/prd/F6-metric-provenance.md` |
| F7 Top repositories | `docs/prd/F7-top-repositories.md` |
| F8 Stars-gained ranking | `docs/prd/F8-stars-gained-ranking.md` |
| F9 Issue & PR trends | `docs/prd/F9-issue-pr-trends.md` |

Requirement IDs (e.g. `L1`, `C5`) and acceptance criteria in those files are the source of truth. Reference them in tests, plans, and commit messages.

Other reference docs, also not imported. Read them only when the task needs them:

| Doc | Read when |
|---|---|
| `docs/prd/PRD.md` | Product questions: who it's for, priorities, build order, non-goals |
| `docs/design.md` | Any frontend/UI work: tokens, components, screens, states, copy, accessibility |
| `docs/research/mom-test-transcripts.md` | Product questions: why a feature exists or who it's for. Don't load it for coding tasks |

## Project rules

The rules are split into modules so each stays short and easy to review. All of them load into
every session:

@docs/claude/commands.md
@docs/claude/architecture.md
@docs/claude/conventions.md
@docs/claude/testing.md
@docs/claude/git.md
@docs/claude/rules.md
@docs/claude/security.md

## Context management

- Run `/clear` between unrelated features or tasks.
- Run `/compact` during long sessions, with a focus such as `/compact keep F1 test list and current failing test`.
- Use `claude --continue` to resume the last session after a break; use `claude --resume` to pick an older one.
- Load only the F-spec you're working on; don't read every spec "just in case."
