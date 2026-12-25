"""Repository page endpoint (F1 L4)."""

from datetime import datetime

from config.cdn import REPOSITORY_SECONDS, cache_on_cdn
from django.utils import timezone
from github_client import GitHubClient
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from repositories.ai_fetch import ai_is_stale, refresh_ai_quietly
from repositories.fetch import RepoNotFound, get_or_fetch
from repositories.health_fetch import health_is_stale, refresh_health
from repositories.models import Repository
from repositories.refresh_limit import (
    client_ip,
    client_key,
    limit_message,
    needs_refresh,
    take_refresh,
)
from repositories.serializers import serialize_detail


class RepositoryDetailView(APIView):
    authentication_classes: list[type] = []
    permission_classes = [AllowAny]

    def get(self, request: Request, owner: str, name: str) -> Response:
        # A web request can't sleep: rate limits and GitHub's 202 "calculating" return at once.
        client = GitHubClient(clock=timezone.now, wait_for_rate_limit=False, stats_retry_waits=())
        now = timezone.now()
        stored = Repository.objects.filter(full_name__iexact=f"{owner}/{name}").first()
        if needs_refresh(stored, now):
            wait = take_refresh(client_key(client_ip(request)), now)
            if wait is not None:
                return over_limit(stored, wait, now)
        try:
            repo = get_or_fetch(client, owner, name, now, cached=stored)
        except RepoNotFound as error:
            return Response({"detail": str(error)}, status=status.HTTP_404_NOT_FOUND)
        if health_is_stale(repo, now):
            refresh_health(client, repo, now)
        if ai_is_stale(repo, now):
            refresh_ai_quietly(client, repo, now)
        return cache_on_cdn(Response(serialize_detail(repo, now)), REPOSITORY_SECONDS)


def over_limit(stored: Repository | None, wait: int, now: datetime) -> Response:
    """Serve what we have; only a repository we've never fetched gets the 429."""
    if stored is not None:
        return Response(serialize_detail(stored, now))
    response = Response({"detail": limit_message(wait)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
    response["Retry-After"] = str(wait)
    return response
