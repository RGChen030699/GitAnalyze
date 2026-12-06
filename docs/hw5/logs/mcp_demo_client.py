"""Minimal MCP client behind logs/mcp-demo.md: JSON-RPC over stdio to @playwright/mcp.

Usage: python mcp_demo_client.py <out.json> <screenshot-dir>
Expects the frontend on localhost:8769 and Chrome at /usr/bin/google-chrome.
"""

import json
import re
import subprocess
import sys
from typing import Any

URL = "http://localhost:8769/repo.html?repo=anthropics/skills"
STATE = (
    "() => ({ shownPx: document.getElementById('readmeWrap').offsetHeight,"
    " note: document.getElementById('readmeNote').textContent,"
    " arrowHidden: document.getElementById('readmeEnd').hidden })"
)
README_LINE = re.compile(r"Load more|Load all|Show less|Close all|Showing|Go to the end")
STEPS = [
    ("Load more", "Load more"),
    ("Load more", "Load more again"),
    ("Show less", "Show less"),
    ("Load all", "Load all"),
    ("Show less", "Show less after Load all"),
    ("Show less", "Show less again"),
]


class Client:
    def __init__(self, shots: str) -> None:
        command = [
            "playwright-mcp",
            "--headless",
            "--isolated",
            "--executable-path",
            "/usr/bin/google-chrome",
            "--viewport-size",
            "1280,800",
            "--output-dir",
            shots,
        ]
        self.proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        self.next_id = 0
        self.log: list[dict[str, Any]] = []

    def send(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params or {}}
        self._write(message)
        while True:
            response = json.loads(self._read())
            if response.get("id") == self.next_id:
                return response

    def notify(self, method: str) -> None:
        self._write({"jsonrpc": "2.0", "method": method})

    def call(self, tool: str, args: dict[str, Any], note: str = "") -> str:
        result = self.send("tools/call", {"name": tool, "arguments": args})["result"]
        text = "\n".join(part.get("text", "") for part in result["content"])
        if tool == "browser_snapshot":
            text = "\n".join(line for line in text.splitlines() if README_LINE.search(line))
        self.log.append({"tool": tool, "args": args, "result": text[:1500], "note": note})
        return text

    def state(self, note: str) -> dict[str, Any]:
        text = self.call("browser_evaluate", {"function": STATE}, note)
        match = re.search(r'\{[^{}]*"shownPx"[^{}]*\}', text)
        return json.loads(match.group(0)) if match else {}

    def _write(self, message: dict[str, Any]) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def _read(self) -> str:
        assert self.proc.stdout is not None
        line = self.proc.stdout.readline()
        if not line:
            raise SystemExit("MCP server closed the connection")
        return line


def button_ref(snapshot: str, label: str) -> str:
    pattern = 'button "' + re.escape(label) + r'"[^\n]*\[ref=(e\d+)\]'
    match = re.search(pattern, snapshot)
    if not match:
        raise SystemExit(f"No {label} button in the snapshot")
    return match.group(1)


def main(out: str, shots: str) -> None:
    client = Client(shots)
    init = client.send(
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "hw5-demo", "version": "1"},
        },
    )
    client.notify("notifications/initialized")
    tools = [tool["name"] for tool in client.send("tools/list")["result"]["tools"]]

    client.call("browser_navigate", {"url": URL}, "open a report page")
    client.call("browser_wait_for", {"text": "Showing about"}, "wait for the README")
    client.call("browser_snapshot", {}, "find the README buttons")
    results = [("Page opens", client.state("first view"))]
    for label, note in STEPS:
        snapshot = client.call("browser_snapshot", {}, f"find {label}")
        ref = button_ref(snapshot, label)
        client.call("browser_click", {"element": f"README {label} button", "ref": ref}, note)
        results.append((note, client.state(f"after {note}")))
    screenshot = {"filename": f"{shots}/readme-after-show-less.png", "fullPage": False}
    client.call("browser_take_screenshot", screenshot, "evidence")
    client.call("browser_console_messages", {}, "JavaScript errors")
    client.call("browser_close", {})
    client.proc.terminate()

    report = {
        "server": init["result"]["serverInfo"],
        "tools": tools,
        "results": results,
        "calls": client.log,
    }
    with open(out, "w") as handle:
        json.dump(report, handle, indent=1)
    for note, state in results:
        print(f"{note:28} {state}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
