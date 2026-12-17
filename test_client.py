#!/usr/bin/env python3
"""
Minimal MCP stdio client used to smoke-test monitors-mcp-server.

Usage:
    APIFY_TOKEN=<your token> python3 test_client.py [tool_name] [json_arguments]

Defaults: tool get_google_play_reviews with {"appId": "com.instagram.android", "maxReviews": 5}.
Prints a summary; the full transcript is written to test-log.txt next to this file.
The token is read from the environment only and is never printed or logged.
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "test-log.txt")


def main():
    tool = sys.argv[1] if len(sys.argv) > 1 else "get_google_play_reviews"
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {
        "appId": "com.instagram.android", "maxReviews": 5
    }
    env = dict(os.environ)
    if not env.get("APIFY_TOKEN"):
        print("ERROR: APIFY_TOKEN not set in environment — the live tools/call test needs it.")
        return 2

    proc = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "server.py")],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        text=True, env=env, bufsize=1,
    )
    log_lines = []

    def send(obj):
        line = json.dumps(obj)
        log_lines.append(">>> " + line)
        proc.stdin.write(line + "\n")
        proc.stdin.flush()

    def recv():
        line = proc.stdout.readline()
        log_lines.append("<<< " + line.strip())
        return json.loads(line)

    send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "monitors-test-client", "version": "1.0.0"},
    }})
    init = recv()
    print("initialize ->", init["result"]["serverInfo"], "| protocol:", init["result"]["protocolVersion"])

    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    listing = recv()
    tools = listing["result"]["tools"]
    print(f"tools/list -> {len(tools)} tools:")
    for t in tools:
        print("  -", t["name"])

    send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
          "params": {"name": tool, "arguments": args}})
    resp = recv()
    result = resp.get("result", {})
    text = result.get("content", [{}])[0].get("text", "")
    print(f"tools/call {tool} -> isError={result.get('isError')}")
    try:
        payload = json.loads(text)
        print(f"  actor: {payload.get('actor')} | rowCount: {payload.get('rowCount')}")
        for item in (payload.get("items") or [])[:2]:
            print("  sample row:", json.dumps(item, ensure_ascii=False)[:300])
    except Exception:
        print("  raw text (first 500 chars):", text[:500])

    proc.stdin.close()
    proc.terminate()
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")
    print("full transcript saved to", LOG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
