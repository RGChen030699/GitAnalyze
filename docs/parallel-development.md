# Parallel development

How we ran more than one stream of work at the same time, with links to the evidence.

## Two people, same feature, same day

| When | Who | PR | What |
|---|---|---|---|
| Nov 23, 03:01 UTC | Yue | #1 | F1 parser, first acceptance criterion (L1) |
| Nov 23, 06:22 UTC | Richard | #2 | F1 parser, criteria 2–6, test first |

Each of us took separate acceptance criteria for the same parser, so the PRs touched different tests and merged cleanly.

## Two PRs from Yue opened together

Yue opened #32 (Stop hook that runs pytest) and #33 (AI PR review with claude-code-action) at the same minute, 2026-12-15 15:53 UTC. They change different files and were reviewed and merged on their own.

## Git worktrees

A worktree is a second checkout of the repo in its own folder, on its own branch. Claude can work in one while the main checkout stays clean.

| PRs | Worktree folder | Branch | What |
|---|---|---|---|
| #24 | separate worktree | `pin-actions-16` | Pinned GitHub Actions to commit SHAs (closed issue #16) |
| #50 | `../gitanalyze-wt-precommit` | `precommit-gitleaks` | gitleaks pre-commit hook |
| #51 | `../gitanalyze-wt-prtemplate` | `pr-template-ai-disclosure` | PR template with AI disclosure and C.L.E.A.R. checklist |

#50 and #51 were built at the same time in two worktrees. Both were open together (Dec 16), each ran full CI on its own, and both merged without conflicts. Each one followed red → green: the test commit came first in its own branch.

Commands used:

```bash
git worktree add ../gitanalyze-wt-precommit -b precommit-gitleaks
git worktree add ../gitanalyze-wt-prtemplate -b pr-template-ai-disclosure
git worktree list
git worktree remove ../gitanalyze-wt-precommit
```

## Why it worked

- Work was split by acceptance criterion or by file, so branches rarely overlapped.
- Every branch ran the same CI, so each one was checked alone before merging.
- Worktrees kept unfinished work out of the main checkout.
