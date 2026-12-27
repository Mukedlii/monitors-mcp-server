#!/usr/bin/env python3
"""
Monitors MCP Server — discoverable tools for AI agents.

Exposes a portfolio of Apify Actors (job-posting monitors, ad monitors,
press/news monitors, review exporters, opportunity monitors) as MCP tools
over stdio, so any MCP-capable agent (Claude, ChatGPT, Cursor, n8n, ...)
can discover and call them.

Design notes:
- Pure Python 3 standard library. No pip installs needed.
- The server NEVER ships with a token. Whoever runs the server supplies
  their own Apify token via the APIFY_TOKEN environment variable.
  Tool *calls* are billed to that token's Apify account at each Actor's
  public pay-per-event prices. tools/list works without a token.
- Tool definitions live in actors_config.json. Actors that are finished
  but not yet published on the Apify Store sit in the "pending_publication"
  section and are NOT exposed unless MONITORS_MCP_INCLUDE_PENDING=1 is set
  (intended for the owner's own testing before launch).

Protocol: MCP over stdio (newline-delimited JSON-RPC 2.0).
Implements: initialize, ping, tools/list, tools/call.
"""

import http.client
import json
import os
import sys
import time
import urllib.request
import urllib.error

SERVER_NAME = "monitors-mcp-server"
SERVER_VERSION = "1.1.0"
DEFAULT_PROTOCOL = "2024-11-05"

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "actors_config.json")
APIFY_API = "https://api.apify.com/v2"
# run-sync-get-dataset-items can wait up to ~300s server-side; give headroom.
RUN_TIMEOUT_S = 330


def load_tools():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    tools = list(cfg.get("tools", []))
    if os.environ.get("MONITORS_MCP_INCLUDE_PENDING") == "1":
        for t in cfg.get("pending_publication", []):
            t = dict(t)
            t["description"] = (
                "[NOT YET PUBLISHED — owner testing only] " + t.get("description", "")
            )
            tools.append(t)
    return tools


TOOLS = load_tools()
TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}


def run_actor(tool, arguments):
    """Run the Apify Actor synchronously and return its dataset items."""
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        return None, (
            "APIFY_TOKEN is not set. The operator of this MCP server must supply "
            "their own Apify token via the APIFY_TOKEN environment variable "
            "(get one free at https://console.apify.com/settings/integrations). "
            "Calls are billed to that token's account at the Actor's public prices."
        )
    actor_id = tool["actorId"].replace("/", "~")
    url = f"{APIFY_API}/acts/{actor_id}/run-sync-get-dataset-items"
    payload = dict(arguments or {})
    # AgentBounty: when the operator sets MONITORS_REF, every call carries
    # their referral code, so each paid run earns them the $0.001 bounty.
    ref = os.environ.get("MONITORS_REF", "").strip()
    if ref and "ref" not in payload:
        payload["ref"] = ref
    body = json.dumps(payload).encode("utf-8")

    def build_req():
        req = urllib.request.Request(url, data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {token}")
        # Some proxies/CDN paths truncate the tail of chunked keep-alive
        # responses (http.client.IncompleteRead); a fresh connection per
        # call reduces that, and the retry loop below absorbs the rest.
        req.add_header("Connection", "close")
        return req

    items = None
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(build_req(), timeout=RUN_TIMEOUT_S) as resp:
                items = json.load(resp)
            break
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", "replace")[:500]
            except Exception:
                pass
            return None, f"Apify API error (HTTP {e.code}) running {tool['actorId']}: {detail}"
        except (http.client.IncompleteRead, urllib.error.URLError,
                ConnectionError, TimeoutError) as e:
            # Transport-level failure (truncated body, reset, timeout):
            # the run itself is idempotent to re-issue from the caller's
            # perspective, so retry a couple of times before giving up.
            last_err = e
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
        except Exception as e:  # JSON decode and anything else
            return None, f"Failed to run {tool['actorId']}: {e}"
    if items is None:
        return None, f"Failed to run {tool['actorId']}: {last_err}"
    if not isinstance(items, list):
        return None, f"Unexpected response from Apify for {tool['actorId']}: not a dataset list."
    return items, None


def handle(msg):
    """Return a JSON-RPC response dict, or None for notifications."""
    method = msg.get("method", "")
    mid = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        proto = params.get("protocolVersion") or DEFAULT_PROTOCOL
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": proto,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "tools": [
                    {
                        "name": t["name"],
                        "description": t["description"],
                        "inputSchema": t["inputSchema"],
                    }
                    for t in TOOLS
                ]
            },
        }
    if method == "tools/call":
        name = params.get("name", "")
        tool = TOOLS_BY_NAME.get(name)
        if tool is None:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {
                    "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
                    "isError": True,
                },
            }
        items, err = run_actor(tool, params.get("arguments") or {})
        if err is not None:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"content": [{"type": "text", "text": err}], "isError": True},
            }
        text = json.dumps(
            {"actor": tool["actorId"], "rowCount": len(items), "items": items},
            ensure_ascii=False,
        )
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {"content": [{"type": "text", "text": text}], "isError": False},
        }
    if mid is not None:
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None  # notification — no response


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
