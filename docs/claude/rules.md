<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Do's

- **Explore before changing code:** use Glob/Grep/Read to find existing patterns and reuse them.
- **Plan before non-trivial work:** use Plan mode, and save the plan to `docs/plans/<feature>.md`.
- Cite requirement IDs in code comments only where the reason isn't obvious (`# F0 C10: stargazers endpoint is forbidden`).
- Show "N/A" for missing data, never `0`.
- Ask when a spec is ambiguous instead of guessing; specs mark guesses with `[ASSUMPTION]`.

## Don'ts

- **Don't** call `GET /repos/{owner}/{repo}/stargazers`, and don't add a client method for it (F0 C10).
- **Don't** scrape github.com HTML. Don't use GH Archive, BigQuery, ClickHouse, or OSS Insight data.
- **Don't** commit secrets. `GITHUB_TOKEN` comes from the environment; `.env` is git-ignored.
- **Don't** compute a "quality score" or verdict for AI skills. Show trust signals only (PRD §6).
- **Don't** add 5- or 10-year ranking windows, or claim to measure usage/downloads.
- **Don't** add dependencies without saying why.
- **Don't** edit migrations that are already committed; create new ones instead.
