# HW5 Retrospective: the /check-live skill and Playwright MCP

GitAnalyze team · December 2026

We built one custom skill, `/check-live`, on top of one MCP server, Playwright. The skill smoke-tests the production site the way a visitor sees it: home rankings, a report page, the README controls, console errors, failed requests and load time. It ends with a PASS/WARN/FAIL table. We chose it because GitAnalyze is a dashboard, and most of its recent bugs only showed up in a browser.

## How the custom skill changed our workflow

Before `/check-live`, "does it work on the live site?" meant one of us opening the page, clicking around and reporting back. During the README work that took about fifteen rounds: a dropdown opening over its own box, a Show less that undid the wrong amount, a floating arrow that appeared too early. Each round depended on someone noticing, and on their window size.

Our first draft (v1) looked reasonable, but running it against production showed it was worse than no check: it reported a pass that wasn't true.

- **It checked before the data arrived.** Its "rows" were the header and a loading row, and the report was still loading, so the README check never ran.
- **It read the console on the wrong page**, so it missed a favicon 404 that happened on every visit.
- **It had no window size and no thresholds**, so the 197px it measured couldn't be judged against anything.

v2 turned each failure into a rule:

- **Wait for data, not time.** It polls until the loading states are gone, with caps.
- **Read the console on each page.**
- **Fix the window at 1280×800**, so the expected values are exact: a 225px first view and ±560px steps.
- **Give every check a PASS, WARN and FAIL threshold**, including load-time budgets, rerun a failing check once, and never fix during a check.

The second run showed the difference. We fixed the favicon test-first, and v2 confirmed it on production: 0 console errors on both pages. All five README measurements matched the rules to the pixel. It also returned a WARN we hadn't asked about: the home page takes **5.2 seconds** to show its first rows, because it downloads about 1,600 ranked repositories in 16 requests one after another.

A third run, in Claude Code on a laptop, matched those numbers to the pixel, but one Playwright call had failed: Claude reused an element reference after a click re-rendered the controls. It recovered, but the report never mentioned the failure. v2.1 requires a fresh snapshot after every click and lists every errored call. A fourth run with v2.1 had 26 calls and none failed, and it showed the rerun rule working: an 8.4 s FAIL was rerun once, came in at 6.1 s (WARN), and both numbers were reported.

What became easier:

- **"Is it live and working?" is now one command with a definite answer**, not "it looks fine to me".
- **UI rules no longer depend on someone's window.** The README rules are now numbers the skill checks.
- **Regressions show up as numbers.** The slow load is a tracked value with a budget, not a vague feeling.

## What MCP made possible

Without Playwright MCP, Claude could only read our code and our tests. Unit tests run in Node or Django, never in a browser, so they couldn't see a missing favicon, a slow page or a loading state. With the MCP server, Claude can open the real site, find buttons in the accessibility tree by role and name, click them, read element sizes and text, list network requests and read the console.

Two things stood out:

1. **The accessibility snapshot is the most useful tool.** Claude finds "button 'Show less'" by its accessible name, so every check doubles as a basic accessibility check, and a test can't pass by clicking an unlabelled element.
2. **Network and timing data turn a smoke test into a diagnosis.** v2 didn't just say "slow"; `browser_network_requests` showed sixteen `page=N` calls in sequence, which points straight at the fix (load page 1 first, or fetch in parallel).

There were limits. `browser_wait_for` has no timeout setting, so v2 waits with a capped `browser_evaluate` loop. Our cloud workspace blocks `vercel.app`, so the early runs drove the browser from a Vercel Sandbox. On a laptop, `claude mcp add` and one approval are enough.

## What we would build next

1. **A `PostToolUse` hook on `git push`** that tells Claude to run `/check-live` once the new deploy is live, so production is checked after every push.
2. **A baseline file** of each run's numbers, so a slow drift from 2 s to 5 s gets caught on the way, not only when it crosses a threshold.
3. **More pages.** Compare and the About page aren't covered yet, and a 390×844 phone pass would catch layout bugs the desktop size can't.
4. **A read-only `site-auditor` subagent** with only the Playwright tools, so checks run apart from the agent that wrote the change.
5. **Fix the WARN.** Render the first page of rankings as soon as it arrives and load the rest in the background, then use `/check-live` to prove the time to rows drops under 3 seconds.
