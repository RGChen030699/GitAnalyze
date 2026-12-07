#!/usr/bin/env bash
# /check-api v2 probe. The user runs this with `!bash .claude/skills/check-api/probe.sh <base>`;
# Claude never runs it (`Bash(curl:*)` is denied in .claude/settings.json, on purpose).
#
# Read-only: GET only, no request headers added, no token, no environment variables printed.
# Every request is one literal line below. Nothing from the command line reaches a URL
# except the base, and the base must be one of the two allowed values.
set -u

BASE="${1:-}"
case "$BASE" in
  http://127.0.0.1:8000 | https://gitanalyze-eta.vercel.app) ;;
  *)
    echo "REFUSED: base must be http://127.0.0.1:8000 or https://gitanalyze-eta.vercel.app" >&2
    exit 2
    ;;
esac

MAX_REPO_REQUESTS=10
repo_requests=0
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

get() {
  local path="$1"
  case "$path" in
    /api/repos/*)
      repo_requests=$((repo_requests + 1))
      if [ "$repo_requests" -gt "$MAX_REPO_REQUESTS" ]; then
        echo "STOPPED: more than $MAX_REPO_REQUESTS requests to /api/repos/" >&2
        exit 3
      fi
      ;;
  esac
  echo "===== REQUEST"
  echo "GET $path"
  # -q must come first: it skips ~/.curlrc, so no config file can add a header or a token.
  curl -q -s -g --proto '=http,https' --max-time 30 -o "$TMP/body" \
    -w 'status=%{http_code} type=%{content_type} time=%{time_total}s bytes=%{size_download}\n' \
    "$BASE$path"
  echo "--- body (first 400 bytes)"
  head -c 400 "$TMP/body" 2>/dev/null
  echo
}

# Prints facts about the last body; it sends no request.
repo_summary() {
  echo "--- summary of the body above (computed locally, not a request)"
  if ! command -v jq >/dev/null 2>&1; then
    echo "jq not found"
    return
  fi
  if ! jq -e 'type == "object" and has("provenance")' "$TMP/body" >/dev/null 2>&1; then
    echo "not a JSON object with provenance"
    return
  fi
  jq -r '"provenance entries: \(.provenance | length)"' "$TMP/body"
  jq -r '"value with provenance missing source or fetched_at: " + ([.provenance | to_entries[]
    | select(.value != null and (.value.source == null or .value.fetched_at == null))
    | .key] | join(", "))' "$TMP/body"
  jq -r '. as $r | "null value with non-null provenance: " + ([.provenance | to_entries[]
    | select($r[.key] == null and .value != null) | .key] | join(", "))' "$TMP/body"
  jq -r '. as $r | "0 value with null provenance: " + ([.provenance | to_entries[]
    | select($r[.key] == 0 and .value == null) | .key] | join(", "))' "$TMP/body"
}

echo "BASE $BASE"

# Rankings 1: connectivity. Status 000 means nothing answered.
get "/api/rankings"
if [ "$(head -c 1 "$TMP/body" 2>/dev/null | wc -c)" -eq 0 ]; then
  echo "STOPPED: no response from $BASE (is runserver running?)"
  exit 1
fi

# Rankings 2-10: one valid value for each param (backend/rankings/params.py).
get "/api/rankings?sort=gained"
get "/api/rankings?window=30d"
get "/api/rankings?period=daily"
get "/api/rankings?trending=1"
get "/api/rankings?lang=Python"
get "/api/rankings?status=Active"
get "/api/rankings?archived=0"
get "/api/rankings?limit=10"
get "/api/rankings?page=2"

# Rankings 11-19: one invalid value for each param, plus page=0 and page=abc.
get "/api/rankings?sort=bogus"
get "/api/rankings?window=bogus"
get "/api/rankings?period=bogus"
get "/api/rankings?trending=bogus"
get "/api/rankings?status=bogus"
get "/api/rankings?archived=bogus"
get "/api/rankings?limit=3"
get "/api/rankings?page=0"
get "/api/rankings?page=abc"

# Repos 1-4 (cap 10): known repo twice (second should come from the cache), unknown, malformed.
get "/api/repos/octocat/Hello-World"
repo_summary
get "/api/repos/octocat/Hello-World"
get "/api/repos/octocat/this-repo-does-not-exist-check-api"
get "/api/repos/only-owner"

echo "===== DONE"
echo "requests: rankings 19, repos $repo_requests"
