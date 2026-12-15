<!-- Imported by CLAUDE.md. Edit here; keep it short: it loads into every session. -->

## Coding conventions

- Type hints on all functions; `mypy` clean.
- Use `@dataclass(frozen=True)` for value objects (e.g. `RepoRef(owner, name)`).
- Names: modules `snake_case`, classes `PascalCase`, constants `UPPER_SNAKE`.
- Raise specific exceptions (`InvalidRepoInput`, `RepoNotFound`, `RateLimited`). Never use bare `except:`.
- User-facing messages must match the wording in the spec exactly (e.g. "Compare up to 3 repositories at a time").
- Timestamps are timezone-aware UTC (`django.utils.timezone.now()`).
- Keep functions small. If a function needs a comment explaining what it does, split it.

**Frontend (from `docs/design.md`):**
- Components use CSS tokens from `tokens.css` only. Never use raw hex values.
- Status always shows icon + word + colour. Never rely on colour alone.
- Use sentence case, no exclamation marks, and never apologise in errors. Button labels are verbs that name the result ("Check", "Compare 3").
- Every interactive element is at least 44×44px, has a visible 3px focus ring, and respects `prefers-reduced-motion`.
- Fixed strings from design.md §12 must appear verbatim.
