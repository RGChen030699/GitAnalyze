"""Delete refresh-limit counters whose hourly window has ended (run daily by refresh-rankings.yml)."""

from typing import Any

from django.core.management.base import BaseCommand
from django.utils import timezone

from repositories.refresh_limit import prune_expired


class Command(BaseCommand):
    help = "Delete refresh-limit counters whose hourly window has ended."

    def handle(self, *args: Any, **options: Any) -> None:
        deleted = prune_expired(timezone.now())
        self.stdout.write(f"Deleted {deleted} expired refresh counters.")
