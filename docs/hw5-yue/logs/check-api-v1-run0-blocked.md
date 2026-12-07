# /check-api v1, run 0: blocked by permissions

**Date:** 2026-12-06 · **Branch:** hw5-yue · **Base URL:** `http://127.0.0.1:8000` (argument was empty, so the default was used)

**Result:** 0 requests sent (rankings 0, repos 0). No verdict table.

## What finished

| Step | Command | Outcome |
|---|---|---|
| Read valid params | `cat backend/rankings/params.py` | OK. sort: stars, gained, pushed, trending · window: 7d, 30d, 1y · period: daily, weekly, monthly · trending/archived: 0, 1 · limit: 10, 25, 50, 100 · page: positive integer, at most 7 digits |
| Read F1 wording | `grep … docs/prd/F1-repository-lookup.md` | OK. "We couldn't find a public repository at owner/name" (F1 line 28) |
| Status values and routes | `grep` on `backend/health/services.py` and `backend/config/urls.py` | OK. Status values are Active, Slowing, Quiet, Archived. Routes are `api/rankings` and `api/repos/<owner>/<name>` |
| Temp folder | `mktemp -d` | OK. `/var/folders/75/rfj7__8554755tt58n11n3nm0000gn/T/tmp.jq6bY0Fqe5` |

## What was denied

**Attempt 1: compound script (denied).** The run tried to send every rankings request in one Bash call:

```bash
B=http://127.0.0.1:8000; DIR=$(mktemp -d); echo "$DIR" > …/scratchpad/dir.txt
i=0
req(){ i=$((i+1)); printf '%s|%s|' "$i" "$1"; curl -s -o "$DIR/$i.json" -w '%{http_code} %{content_type} %{time_total}' "$B$1"; echo; }
req "/api/rankings" || exit 1
if [ ! -s "$DIR/1.json" ]; then echo CONNECT_FAIL; exit 1; fi
for q in sort=stars sort=gained … page=2 lang=Python; do req "/api/rankings?$q"; done
for q in sort=bogus window=bogus period=bogus trending=bogus status=bogus archived=bogus limit=7 page=0 page=abc; do req "/api/rankings?$q"; done
for n in $(seq 1 $i); do … jq … ; done
jq -r '.results[0].full_name' "$DIR/1.json"
```

**Attempt 2: single curl (denied).** After the script was denied, the run tried one plain request:

```bash
curl -s -o /var/folders/75/rfj7__8554755tt58n11n3nm0000gn/T/tmp.jq6bY0Fqe5/1.json \
  -w '%{http_code} %{content_type} %{time_total}\n' "http://127.0.0.1:8000/api/rankings"
```

The run then stopped instead of retrying. It asked the user to allow `curl` to `127.0.0.1:8000` (or add `Bash(curl -s:*)` to `.claude/settings.local.json`) and to start the server with `python backend/manage.py runserver`.

## Problems with v1

1. **The skill doesn't say how to issue requests.** It gives a single `curl` template but no rule like "one request per Bash call, with literal URLs". So the run built a compound script (variables, `mktemp`, a shell function, loops, `jq` post-processing) that the permission check couldn't approve, and 0 requests were sent. Note that the single plain `curl` that followed was denied too. Fixing the request style alone may not be enough: the skill should also name the permission it needs (for example `Bash(curl -s:*)`) so it can be allowed before the run.
