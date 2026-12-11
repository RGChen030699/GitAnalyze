"""F0 §3.4: the daily job reconnects when the database closed an idle connection."""

from typing import Any

import pytest
from repositories import db


class FakeConnection:
    def __init__(self, connected: bool, usable: bool) -> None:
        self.connection: Any = object() if connected else None
        self.usable = usable
        self.closed = False

    def is_usable(self) -> bool:
        return self.usable

    def close(self) -> None:
        self.closed = True


@pytest.mark.parametrize(
    ("connected", "usable", "closed"),
    [(True, False, True), (True, True, False), (False, False, False)],
    ids=["dead connection is closed", "live connection is kept", "no connection yet"],
)
def test_F0_job_closes_only_a_dead_connection(
    monkeypatch: pytest.MonkeyPatch, connected: bool, usable: bool, closed: bool
) -> None:
    fake = FakeConnection(connected, usable)
    monkeypatch.setattr(db, "connection", fake)

    db.ensure_usable_connection()

    assert fake.closed is closed


def test_F0_job_checks_the_connection_after_sleeping(monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []
    monkeypatch.setattr(db.time, "sleep", lambda seconds: events.append(f"sleep {seconds}"))
    monkeypatch.setattr(db, "ensure_usable_connection", lambda: events.append("check"))

    db.sleep_then_reconnect(61)

    assert events == ["sleep 61", "check"]
