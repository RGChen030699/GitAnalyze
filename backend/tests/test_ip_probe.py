"""Temporary (lookup-limit groundwork): echo the caller's own IP headers, to learn which one holds
the visitor's address when the dashboard proxies /api through Vercel. Removed with the limit."""

from django.test import Client


def test_PROBE_echoes_the_callers_ip_headers(client: Client) -> None:
    response = client.get("/api/_ip", HTTP_X_REAL_IP="203.0.113.9")

    assert response.status_code == 200
    assert response.json()["x-real-ip"] == "203.0.113.9"
