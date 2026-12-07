# MCP setup: GitHub MCP server

**Author:** Yue (GitHub `Kmegamind`) · **Date:** 2026-12-06 · **Target repo:** [RGChen030699/GitAnalyze](https://github.com/RGChen030699/GitAnalyze) (owned by my teammate; I'm a collaborator)

## 1. Why the GitHub MCP server

I wanted Claude Code to read the shared repo's state (issues, labels, commits on `main`) as part of the normal workflow. The GitHub MCP server gives it typed tools for that, such as `list_issues`, `list_commits` and `get_label`. These return structured JSON from the GitHub API, so Claude doesn't need to shell out or parse web pages.

**Why not the teammate's Playwright server.** The repo already ships a Playwright MCP server in `.mcp.json` (`npx @playwright/mcp@latest`). It drives a real browser, and `/check-live` uses it to smoke-test the deployed site. It's the wrong tool for reading GitHub:

- The only way it could read issues or commits is by loading github.com pages and reading the rendered HTML. That counts as scraping github.com, which CLAUDE.md forbids ("Don't scrape github.com HTML").
- Page snapshots are large and unstructured, and they change whenever GitHub changes its UI. The API returns stable fields such as `sha`, `labels` and `state`.
- The browser would be logged out, or logged in as whoever owns the browser profile. The MCP server authenticates with a token I control and can scope.

So the two servers do different jobs. Playwright checks the live app, and GitHub MCP reads the repo.

## 2. The command

```bash
claude mcp add --transport http --scope local github \
  https://api.githubcopilot.com/mcp/ \
  --header "Authorization: Bearer <token>"
```

This uses GitHub's hosted remote MCP server over HTTP, so there is nothing to install locally. `claude mcp get github` confirms the result (I masked the token):

```
github:
  Scope: Local config (private to you in this project)
  Status: ✔ Connected
  Type: http
  URL: https://api.githubcopilot.com/mcp/
  Headers:
    Authorization: Bearer <token>
```

## 3. Why a classic token with `public_repo` scope

- **Fine-grained tokens can't reach this repo.** A fine-grained personal access token only covers repositories owned by the token's resource owner (my account, or an org that approves it). `RGChen030699/GitAnalyze` is a personal repo of another user, and being a collaborator on it doesn't make it selectable in a fine-grained token. Calls against it fail.
- **A classic token works for collaborators.** A classic PAT acts as me everywhere I have access, including repos where I'm a collaborator.
- **`public_repo` is the narrowest classic scope that fits.** The repo is public. `public_repo` covers public repositories only, while the full `repo` scope would also expose my private repos. I give the token no other scopes (no `workflow`, `admin:*`, `delete_repo`), and I give it an expiry date.
- The scope still allows writes, such as creating issues or pushing. It's up to me not to use them, and this setup only reads (see §6).

## 4. Why local scope

`claude mcp add` has three scopes:

| Scope | Stored in | Shared? |
|---|---|---|
| `local` (chosen) | `~/.claude.json`, under this project's path | No, only me in this project |
| `project` | `.mcp.json` in the repo | Yes, committed to git |
| `user` | `~/.claude.json`, global | No, but loaded in every project |

The token is stored inline in the `Authorization` header. With `project` scope it would land in `.mcp.json`, which is committed (the Playwright entry is there now), and that would leak the token to everyone with access to the public repo. CLAUDE.md says "Don't commit secrets". `local` keeps the token out of the repo. It also avoids `user` scope, which would load a GitHub-write-capable server into every unrelated project.

To check: `git status` shows no change to `.mcp.json`, and `grep -r "ghp_" .` finds nothing in the working tree.

## 5. Verifying with `/mcp`

1. Restart Claude Code in the repo (or start a new session).
2. Type `/mcp`. The list should show **github · connected** next to **playwright**. Select it to see its tools (`list_issues`, `list_commits`, `get_label`, …).
3. If it shows **failed**, run `claude mcp get github` in a shell. The usual causes are an expired token or a missing `Bearer ` prefix.
4. Smoke test: ask Claude to call `get_me`. It should return my login. In this session it returned `Kmegamind` (YUE LI), which confirms the token authenticates as me.

## 6. Tool calls made and their results

All calls ran on 2026-12-06 through the GitHub MCP server. Every call was read-only. Nothing was created or changed on GitHub.

### 6.1 `get_me`

```json
{}
```
→ login `Kmegamind`, name "YUE LI". The token authenticates.

### 6.2 Open issues: `list_issues`

```json
{"owner": "RGChen030699", "repo": "GitAnalyze", "state": "OPEN", "perPage": 50,
 "fields": ["number", "title", "labels", "assignees", "created_at"]}
```
→ `{"issues": [], "totalCount": 0}`. **There are no open issues.**

To rule out a filter mistake, I ran the same call with `"state": "CLOSED"` (`perPage: 100`). It also returned `totalCount: 0`. The repo has no issues in either state, because the team tracks work in docs and commits, not in issues.

### 6.3 Labels: `get_label` ×9

The server has no `list_labels` tool, only `get_label`, which needs a name. With no issues to collect label names from, I queried GitHub's nine default labels one at a time:

| Label | Color | Description |
|---|---|---|
| `bug` | `#d73a4a` | Something isn't working |
| `documentation` | `#0075ca` | Improvements or additions to documentation |
| `duplicate` | `#cfd3d7` | This issue or pull request already exists |
| `enhancement` | `#a2eeef` | New feature or request |
| `good first issue` | `#7057ff` | Good for newcomers |
| `help wanted` | `#008672` | Extra attention is needed |
| `invalid` | `#e4e669` | This doesn't seem right |
| `question` | `#d876e3` | Further information is requested |
| `wontfix` | `#ffffff` | This will not be worked on |

All nine defaults exist, unchanged. **Limitation:** custom labels can't be found by name-probing, so this table covers the defaults only. It isn't a guaranteed complete list.

### 6.4 Recent commits on `main`: `list_commits`

```json
{"owner": "RGChen030699", "repo": "GitAnalyze", "sha": "main", "perPage": 5,
 "fields": ["sha", "commit", "author"]}
```

| # | SHA | Time (UTC) | Message |
|---|---|---|---|
| 1 | `abbb453` | 2026-12-06 19:44:27 | docs(hw5): plain formatting for the retrospective PDF |
| 2 | `0b582eb` | 2026-12-06 19:42:02 | docs(hw5): tighten the retrospective to two pages; add it as a PDF with links to every deliverable |
| 3 | `d723992` | 2026-12-06 19:35:30 | docs(hw5): log /check-live v2.1 run 4 with screenshots (rerun rule, 0 failed calls) |
| 4 | `c006d85` | 2026-12-06 19:22:20 | docs(hw5): add the Claude Code screenshots (MCP approval, /mcp connected, /check-live in the menu) |
| 5 | `38a02dd` | 2026-12-06 19:10:58 | chore(hw5): /check-live v2.1 from run 3 (stale ref); log run 3 with screenshots |

All five were authored by Claude (co-authored via Claude Code sessions). They match the local `git log` on `hw5-yue`, so the remote `main` and my branch point to the same tip (`abbb453`).

### Tools deliberately not used

The same server also exposes write tools: `issue_write`, `create_branch`, `push_files`, `create_pull_request`, `add_issue_comment`, `fork_repository`. None of them were called. I approve each MCP tool call, and read-only tools are the only ones I'd allowlist for this server.
