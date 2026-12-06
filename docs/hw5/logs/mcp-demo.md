# MCP demo: testing the README controls with Playwright MCP

**Date:** 2026-12-06 · **Server:** `@playwright/mcp` 0.0.68 (`"serverInfo": {"name": "Playwright", "version": "0.0.68"}`), configured in [`.mcp.json`](../../../.mcp.json) · **Setup:** [`../mcp-setup.md`](../mcp-setup.md)

## The task

The last sprint changed the README section of the report page several times: the first view became 28.125% of the window (225px on an 800px window), every Load more and Show less moves exactly 70% (560px), and a floating arrow appears only after the first Load more. Checking this used to mean clicking through it by hand. The task: **have Claude drive a real browser through the MCP server and check each rule, with evidence.**

## How it ran

Claude connected to the Playwright MCP server over stdio ([`mcp_demo_client.py`](mcp_demo_client.py)), the same transport Claude Code uses for `.mcp.json` servers, and called its tools. The page was the current frontend (commit `090ef10`) served locally with the recorded API responses for `anthropics/skills`, because this cloud workspace can't reach `gitanalyze-eta.vercel.app`. The window was 1280×800.

Handshake:

```text
→ initialize            ← serverInfo: Playwright 0.0.68
→ tools/list            ← 22 tools: browser_navigate, browser_snapshot, browser_click, browser_evaluate,
                          browser_take_screenshot, browser_console_messages, browser_wait_for, …
```

## Tool calls (25 in total; repeats shortened)

**1. `browser_navigate`** `{"url": "http://localhost:8769/repo.html?repo=anthropics/skills"}`

```text
- Page Title: anthropics/skills · GitAnalyze
- Console: 2 errors, 0 warnings
```

**2. `browser_wait_for`** `{"text": "Showing about"}` → `Waited for Showing about`

**3. `browser_snapshot`**: the accessibility tree. Claude finds the buttons by role and name, not by guessing from a picture:

```text
- button "Load more" [ref=e295]
- button "Load all" [ref=e298]
- generic [ref=e302]: Showing about 10% of the README
```

No Show less, Close all or arrow yet, which is correct for the first view.

**4. `browser_evaluate`** reads the state after each action:

```js
() => ({ shownPx: readmeWrap.offsetHeight, note: readmeNote.textContent, arrowHidden: readmeEnd.hidden })
```

```json
{ "shownPx": 225, "note": "Showing about 10% of the README", "arrowHidden": true }
```

**6. `browser_click`** `{"element": "README Load more button", "ref": "e295"}`

```js
await page.getByRole('button', { name: 'Load more' }).click();
```

**8. `browser_snapshot`** after the first Load more: the close buttons and the floating arrow have appeared:

```text
- button "Show less" [ref=e762]
- button "Close all" [ref=e765]
- button "Go to the end of the README so far" [ref=e768]
```

**17. `browser_snapshot`** after Load all: the load buttons are gone and only the closes remain:

```text
- generic [ref=e302]: Showing the whole README
- button "Show less" [ref=e762]
- button "Close all" [ref=e765]
```

**23. `browser_take_screenshot`** → [`mcp-shots/readme-after-show-less.png`](mcp-shots/readme-after-show-less.png)

**24. `browser_console_messages`**

```text
Total messages: 2 (Errors: 2, Warnings: 0)
[ERROR] Failed to load resource: net::ERR_TUNNEL_CONNECTION_FAILED @ https://fonts.googleapis.com/css2?…
[ERROR] Failed to load resource: the server responded with a status of 404 (File not found) @ http://localhost:8769/favicon.ico
```

## Results

| Action | README shown | Change | Note | Arrow |
|---|---|---|---|---|
| Page opens | 225px | | about 10% | hidden |
| Load more | 785px | +560 | about 35% | shown |
| Load more | 1345px | +560 | about 60% | shown |
| Show less | 785px | −560 | about 35% | hidden* |
| Load all | 2250px | | whole README | hidden* |
| Show less | 1690px | −560 | about 75% | hidden* |
| Show less | 1130px | −560 | about 50% | hidden* |

\* Show less and Load all scroll the bottom bar into view, and the floating arrow hides when the bottom is already on screen. That's the intended rule.

**Verdict:**
- The first view is 225px (28.125% of 800).
- Every step is exactly 560px (70%) in both directions, including Show less after Load all.
- The buttons appear and disappear as designed.
- There are no JavaScript errors from the app.

## What the console turned up

- The Google Fonts error comes from this workspace's network block, not the site.
- **The `favicon.ico` 404 is real.** The frontend ships no favicon and no `<link rel="icon">`, so every browser's request for one fails on the live site too. A small follow-up that no unit test would have found.

## Reproduce it in Claude Code

After the setup in [`../mcp-setup.md`](../mcp-setup.md), ask:

> Using the Playwright MCP, open https://gitanalyze-eta.vercel.app/repo/anthropics/skills at 1280×800. In the README section, click Load more twice, Show less once, then Load all and Show less twice. After each click, read the height of `#readmeWrap` and the text of `#readmeNote`. Check every step is 560px, take a screenshot, and list any console errors.
