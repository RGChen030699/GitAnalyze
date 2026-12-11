"""Database helpers for long-running management commands."""

import time

from django.db import connection


def ensure_usable_connection() -> None:
    """Close a connection the database server dropped, so the next query opens a new one."""
    if connection.connection is not None and not connection.is_usable():
        connection.close()


def sleep_then_reconnect(seconds: float) -> None:
    """The client's sleep for the daily job: a long wait can leave the connection dropped."""
    time.sleep(seconds)
    ensure_usable_connection()
