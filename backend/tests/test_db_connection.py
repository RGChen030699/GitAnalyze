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
