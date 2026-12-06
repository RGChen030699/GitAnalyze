# HW5 Retrospective: the /deploy skill and Playwright MCP

GitAnalyze team · December 2026

We built one custom skill, `/deploy` (first called `/ship`), and connected one MCP server, Playwright. Both came from the same observation about this project: most of our wasted time wasn't writing code, but the minutes after it, when we checked that the code was really tested, really pushed, really deployed and really behaved the way we wanted in a browser.

## How the custom skill changed our workflow

Before the skill, every change ended with the same informal sequence: run the tests, commit, merge, push, check the site. We usually did it in one prompt ("push it") and trusted the agent to remember the details. Our git history shows where that broke down:

- A chained command pushed a local `main` whose newest commit was a `[red]` test commit. It reached production and had to be fast-forwarded within a minute.
- An edit to the AI model fields silently didn't apply after ruff reformatted the line, and the commit was still labelled `[green]` (fixed in `ea08423`).
- Several "I don't see it" reports were a deploy that hadn't finished or a stale browser cache, and we spent time debugging code that was fine.

Writing v1 felt like enough: it listed the obvious steps and three constraints. Running it on a real change (adding the MCP config) showed how much it left to judgment. It never ran the 40 frontend tests or checked for missing migrations. It had no answer when the test suite couldn't start (the cloud workspace has no Django). It reported "shipped" while both Vercel deploys were still `pending`. The worst finding was that a failed pytest showed `exit 0` because the output was piped through `tail`, a mistake that's easy to miss and looks like a pass.

v2 turned each finding into a rule. The skill now lists every unpushed commit and new file before anything else, checks that each edit actually landed, runs six checks with `pipefail`, judges each by its summary line, refuses to push a `[red]` tip, and waits for **both** Vercel deploys before saying anything is live. Running v2 on a second real task, a production bug, showed the rules working. A missing Node summary line was treated as "not verified" instead of a pass, which uncovered a Node 22/24 output difference. A combined GitHub status reading `success` was ignored because production was still deploying. Both findings became v2.1. On a third run, v2.1 itself was fooled: we had pushed the branch first so the checks could run in a sandbox, and Vercel's finished preview build of that commit looked exactly like a finished production deploy. v2.2 counts only statuses newer than the push. Each version of the skill only showed its gaps when it ran on real work. One last surprise came from the tool itself: a newer Claude Code release added a built-in `/ship` and refused to load ours, so v2.3 renamed it `/deploy`.

What became easier:

- **"Push it" is now one command with a predictable ending.** We get the same four-line report each time: what shipped, which checks ran and where, the deploy state, and what we still have to do (a `migrate` command or a hard refresh).
- **Handing off.** Either of us can ship the other's branch without knowing the history, because the skill lists everything that's about to go out.
- **Trusting "it's live".** Since v2 waits on Vercel's commit statuses, "shipped" now means deployed, not just pushed.

## What MCP made possible

GitAnalyze is a dashboard, and many of its recent bugs could only be seen in a browser: a dropdown opening over its box, a README step that was uneven after Load all, a floating arrow that appeared too early. Before Playwright MCP, checking these meant one of us clicking through the page and reporting back, often several rounds per change.

With the MCP server, Claude can open the page, find buttons in the accessibility tree by role and name, click them, read element heights and text, take screenshots and read the console. In our demo it checked every README rule from the last sprint in 25 tool calls: a 225px first view, exactly 560px per step in both directions, and the right buttons and arrow at each stage. It also found something no unit test would have: the site ships no favicon, so every visit logs a 404.

The accessibility snapshot turned out to be the most useful part. Because Claude reads the page as roles and names ("button 'Show less'"), the check doubles as an accessibility check, and a test can't pass by clicking an unlabelled element.

During the same work, a read-only look at our GitHub Actions turned up a bug no one had noticed for nine days. The daily job had been crashing on a null character in one repository's skill description, so AI scans had stopped updating. We fixed it test-first and shipped it with the skill's v2. The lesson: an agent that can see the outside world (CI, deploys, browsers) finds problems that an agent limited to the repo cannot.

The setup also has limits. Our cloud workspace can't reach the live site, so the demo used the frontend served locally with recorded data. The same prompt works against production from a laptop.

## What we would build next

1. **A `PreToolUse` hook on `git push`** that runs `/deploy`'s checks automatically and blocks the push on failure. The skill depends on the agent following it, while a hook enforces it, which matters most for the `[red]`-tip rule.
2. **Wiring Playwright into `/deploy`.** After the deploy is confirmed, run a short smoke test against the live URL (open a report, click Load more, check the console). That would replace the hard-refresh reminder with real evidence.
3. **A `deploy-verifier` subagent** with only `gh` and Playwright access, so the work is checked by an agent that didn't write it.
4. **A `/tweak-ui` skill** for small visual changes: measure first, show the before and after numbers, wait for approval, then change and check in light and dark mode. About fifteen rounds on the README controls showed we need this.
5. **A read-only Neon MCP** for data questions ("which repos haven't been scanned in a week?"), limited to read-only roles so its write tools can't touch production.

Follow-ups from this homework: add a favicon, and make `refresh_ai` catch database errors for each repository, so one bad record can never stop the whole job again.
