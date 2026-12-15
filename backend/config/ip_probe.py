"""Temporary: show a caller its own IP headers (like any "what is my IP" page). Removed with the
lookup limit once we know which header carries the visitor's address behind the dashboard proxy."""

from django.http import HttpRequest, JsonResponse

HEADERS = ("x-real-ip", "x-forwarded-for", "x-vercel-forwarded-for", "x-vercel-proxied-for")


def ip_probe(request: HttpRequest) -> JsonResponse:
    seen = {name: request.headers.get(name) for name in HEADERS}
    return JsonResponse({"remote_addr": request.META.get("REMOTE_ADDR"), **seen})
