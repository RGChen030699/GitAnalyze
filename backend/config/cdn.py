"""Let Vercel's CDN serve repeat requests, so the database isn't asked each time (#62 E2)."""

from rest_framework.response import Response

RANKINGS_SECONDS = 3600  # rankings change once a day
REPOSITORY_SECONDS = 600


def cache_on_cdn(response: Response, seconds: int) -> Response:
    """Cache a successful response on the CDN only; browsers still ask the CDN each time.

    A stale copy may be served for one more cache period while the CDN fetches a new one.
    """
    if response.status_code == 200:
        response["Cache-Control"] = (
            f"public, max-age=0, s-maxage={seconds}, stale-while-revalidate={seconds}"
        )
    return response
