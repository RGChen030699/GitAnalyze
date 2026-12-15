"""Refresh limit: each IP address gets REFRESH_LIMIT full refreshes per REFRESH_WINDOW.

A full refresh is a lookup that sends the backend to GitHub (new or stale repository, or stale
health or AI panel). It spends the shared GitHub token's hourly budget, so one visitor can't be
allowed to drain it (OWASP A06). Opening an up-to-date repository costs nothing and isn't counted.
"""

import hashlib
import hmac
import logging
import math
from datetime import datetime, timedelta

from django.conf import settings
from django.db import DatabaseError, transaction
from django.http import HttpRequest

from repositories.ai_fetch import ai_is_stale
from repositories.fetch import CACHE_TTL
from repositories.health_fetch import health_is_stale
from repositories.models import RefreshAttempt, Repository

REFRESH_LIMIT = 5
REFRESH_WINDOW = timedelta(hours=1)
logger = logging.getLogger(__name__)


def needs_refresh(repo: Repository | None, now: datetime) -> bool:
    if repo is None or now - repo.fetched_at >= CACHE_TTL:
        return True
    return health_is_stale(repo, now) or ai_is_stale(repo, now)


def client_ip(request: HttpRequest) -> str:
    # On Vercel, x-real-ip is the visitor's address, also through the dashboard's /api proxy, and
    # Vercel overwrites any value a client sends (measured with a temporary probe, PR #13).
    if settings.TRUST_X_REAL_IP and request.headers.get("x-real-ip"):
        return str(request.headers["x-real-ip"])
    return str(request.META.get("REMOTE_ADDR") or "unknown")


def client_key(ip: str) -> str:
    """Keyed hash, so the table never holds a raw IP address."""
    return hmac.new(settings.SECRET_KEY.encode(), ip.encode(), hashlib.sha256).hexdigest()


def take_refresh(key: str, now: datetime) -> int | None:
    """Record a refresh and return None, or return the seconds to wait when over the limit."""
    since = now - REFRESH_WINDOW
    try:
        with transaction.atomic():
            RefreshAttempt.objects.filter(at__lt=since).delete()
            recent = list(
                RefreshAttempt.objects.filter(client=key, at__gte=since)
                .order_by("at")
                .values_list("at", flat=True)
            )
            if len(recent) >= REFRESH_LIMIT:
                return max(1, math.ceil((recent[0] + REFRESH_WINDOW - now).total_seconds()))
            RefreshAttempt.objects.create(client=key, at=now)
    except DatabaseError:
        # Fail open: a missing table (migration not yet run) must not take lookups down.
        logger.warning("Refresh limit skipped: refresh_attempt table unavailable", exc_info=True)
    return None


def limit_message(wait_seconds: int) -> str:
    minutes = max(1, math.ceil(wait_seconds / 60))
    unit = "minute" if minutes == 1 else "minutes"
    return (
        f"Refresh limit reached: {REFRESH_LIMIT} full refreshes per hour. "
        f"Try again in {minutes} {unit}."
    )
