"""Database helpers for long-running management commands."""

from django.db import connection


def ensure_usable_connection() -> None:
    """Close a connection the database server dropped, so the next query opens a new one."""
    if connection.connection is not None and not connection.is_usable():
        connection.close()
