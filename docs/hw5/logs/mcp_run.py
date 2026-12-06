"""Play a /check-live plan against the Playwright MCP server over stdio and log every call.

Usage: python mcp_run.py <plan.json> <out.json>
A plan is {"command": [server argv], "steps": [...]}. A step is a tool call
({"tool", "args", "note"}) or a click by accessible name ({"click", "role", "note"}),
which takes a fresh snapshot, finds the element's ref and clicks it.
"""

import json
import re
import subprocess
import sys
from typing import Any


class Session:
    def __init__(self, command: list[str]) -> None:
        self.proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        self.next_id = 0
        self.calls: list[dict[str, Any]] = []

    def send(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self.next_id += 1
        self._write(
            {"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params or {}}
        )
        while True:
            assert self.proc.stdout is not None
            line = self.proc.stdout.readline()
            if not line:
                raise SystemExit("MCP server closed the connection")
            message = json.loads(line)
            if message.get("id") == self.next_id:
                return message

    def notify(self, method: str) -> None:
        self._write({"jsonrpc": "2.0", "method": method})

    def call(self, tool: str, args: dict[str, Any], note: str) -> str:
        response = self.send("tools/call", {"name": tool, "arguments": args})
        if "error" in response:
            text = "ERROR: " + json.dumps(response["error"])
        else:
            parts = response["result"].get("content", [])
            text = "\n".join(part.get("text", "") for part in parts if part.get("type") == "text")
            if response["result"].get("isError"):
                text = "TOOL ERROR: " + text
        self.calls.append({"tool": tool, "args": args, "note": note, "result": text})
        return text

    def _write(self, message: dict[str, Any]) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()


def find_ref(snapshot: str, role: str, label: str) -> str | None:
    pattern = re.escape(role) + ' "' + re.escape(label) + r'"[^\n]*\[ref=(e\d+)\]'
    match = re.search(pattern, snapshot)
    return match.group(1) if match else None


def run(plan: dict[str, Any], out: str) -> None:
    session = Session(plan["command"])
    init = session.send(
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "check-live", "version": "1"},
        },
    )
    session.notify("notifications/initialized")
    tools = [tool["name"] for tool in session.send("tools/list")["result"]["tools"]]
    for step in plan["steps"]:
        note = step.get("note", "")
        if "click" in step:
            role = step.get("role", "button")
            snapshot = session.call("browser_snapshot", {}, f"find {role} {step['click']}")
            ref = find_ref(snapshot, role, step["click"])
            if ref is None:
                missing = f"no {role} named {step['click']!r} in the snapshot"
                session.calls.append(
                    {"tool": "(client)", "args": {}, "note": note, "result": missing}
                )
                if step.get("required", True):
                    break
                continue
            session.call("browser_click", {"element": f"{step['click']} {role}", "ref": ref}, note)
        else:
            session.call(step["tool"], step.get("args", {}), note)
    session.proc.terminate()
    with open(out, "w") as handle:
        report = {"server": init["result"]["serverInfo"], "tools": tools, "calls": session.calls}
        json.dump(report, handle, indent=1)


if __name__ == "__main__":
    with open(sys.argv[1]) as plan_file:
        run(json.load(plan_file), sys.argv[2])
