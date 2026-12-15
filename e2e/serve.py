"""Local stand-in for the frontend's Vercel config, for the end-to-end test.

Serves frontend/ with the same rewrites as frontend/vercel.json, and forwards /api/* to the Django
server, so the browser test runs the real pages against the real API. Standard library only.

Usage: python e2e/serve.py [port] [backend_url]
"""

import re
import sys
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
REWRITES = [
    (re.compile(r"^/repo/[^/]+/[^/]+/?$"), "/repo.html"),
    (re.compile(r"^/compare/?$"), "/compare.html"),
    (re.compile(r"^/about(/[^/]+)?/?$"), "/about.html"),
]


def rewrite(path: str) -> str:
    bare = path.split("?", 1)[0]
    for pattern, target in REWRITES:
        if pattern.match(bare):
            return target
    return path


def make_handler(backend: str) -> type[SimpleHTTPRequestHandler]:
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args: object, **kwargs: object) -> None:
            super().__init__(*args, directory=str(FRONTEND), **kwargs)  # type: ignore[arg-type]

        def do_GET(self) -> None:
            if self.path.startswith("/api/"):
                self._proxy()
                return
            self.path = rewrite(self.path)
            super().do_GET()

        def _proxy(self) -> None:
            try:
                with urllib.request.urlopen(backend + self.path, timeout=30) as upstream:
                    content_type = upstream.headers.get("Content-Type")
                    self._relay(upstream.status, content_type, upstream.read())
            except urllib.error.HTTPError as error:
                self._relay(error.code, error.headers.get("Content-Type"), error.read())

        def _relay(self, status: int, content_type: str | None, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type or "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            pass  # keep CI logs readable

    return Handler


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    backend = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8000").rstrip("/")
    ThreadingHTTPServer(("127.0.0.1", port), make_handler(backend)).serve_forever()


if __name__ == "__main__":
    main()
