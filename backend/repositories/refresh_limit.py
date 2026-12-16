"""Refresh limit: each IP address gets REFRESH_LIMIT full refreshes per REFRESH_WINDOW.

A full refresh is a lookup that sends the backend to GitHub (new or stale repository, or stale
health or AI panel). It spends the shared GitHub token's hourly budget, so one visitor can't be
allowed to drain it (OWASP A06). Opening an up-to-date repository costs nothing and isn't counted.
"""

import ipaddress
import logging
import math
from datetime import datetime, timedelta

from django.conf import settings
from django.db import OperationalError, ProgrammingError, transaction
from django.http import HttpRequest
from django.utils.crypto import salted_hmac

from repositories.ai_fetch import ai_is_stale
from repositories.fetch import CACHE_TTL
from repositories.health_fetch import health_is_stale
from repositories.models import RefreshCounter, Repository

REFRESH_LIMIT = 50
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


def limit_subject(ip: str) -> str:
    """What the limit counts: an IPv4 address, or an IPv6 /64 (one visitor usually holds a whole
    /64 and could rotate through it). Values that aren't IP addresses all share one subject."""
    try:
        address = ipaddress.ip_address(ip.strip())
    except ValueError:
        return "invalid"
    if address.version == 6:
        return str(ipaddress.ip_network(f"{address}/64", strict=False))
    return str(address)


def client_key(ip: str) -> str:
    """Keyed hash, so the table never holds a raw IP address."""
    return salted_hmac(
        "gitanalyze.refresh_limit", limit_subject(ip), algorithm="sha256"
    ).hexdigest()


def take_refresh(key: str, now: datetime) -> int | None:
    """Count a full refresh and return None, or return the seconds to wait when over the limit."""
    try:
        with transaction.atomic():
            RefreshCounter.objects.get_or_create(
                client=key, defaults={"window_start": now, "count": 0}
            )
            row = RefreshCounter.objects.select_for_update().get(client=key)
            if now - row.window_start >= REFRESH_WINDOW:
                row.window_start, row.count = now, 0
            if row.count >= REFRESH_LIMIT:
                return max(1, math.ceil((row.window_start + REFRESH_WINDOW - now).total_seconds()))
            row.count += 1
            row.save(update_fields=["window_start", "count"])
    except (ProgrammingError, OperationalError) as error:
        if RefreshCounter._meta.db_table not in str(error):
            raise
        # Fail open only when the table is missing (migration not yet run), so lookups keep working.
        logger.warning("Refresh limit skipped: %s table is missing", RefreshCounter._meta.db_table)
    return None


def prune_expired(now: datetime) -> int:
    """Delete counters whose window has ended (run by the daily job). Returns how many."""
    deleted, _ = RefreshCounter.objects.filter(window_start__lt=now - REFRESH_WINDOW).delete()
    return deleted


def limit_message(wait_seconds: int) -> str:
    minutes = max(1, math.ceil(wait_seconds / 60))
    unit = "minute" if minutes == 1 else "minutes"
    return (
        f"Refresh limit reached: {REFRESH_LIMIT} full refreshes per hour. "
        f"Try again in {minutes} {unit}."
    )
