"""Small stdio MCP surface for the existing native Planner's session bookkeeping."""

import json
import sys

from .common import CheckError, parse_json
from .discovery import OPERATIONS, execute

VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
TOOL = {
    "name": "intentbond_discovery",
    "description": (
        "Record/resume requirement discovery or generate a review-only patch. "
        "Use the discover-requirements skill for payloads. Never writes repository source "
        "or grants approval. Read recap for the current revision before each mutation."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "operation": {"type": "string", "enum": list(OPERATIONS)},
            "data": {
                "type": "object",
                "properties": {
                    "session_id": {"type": "string"},
                    "event_id": {"type": "string"},
                    "revision": {"type": "integer", "minimum": 0},
                },
                "required": ["session_id"],
                "additionalProperties": True,
            },
        },
        "required": ["operation", "data"],
        "additionalProperties": False,
    },
}


# [impl->req~ib-discovery-interface~1]
def respond(repo, directory, request):
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        return {
            "jsonrpc": "2.0",
            "id": None,
            "error": {"code": -32600, "message": "Invalid request"},
        }
    if "id" not in request:
        return None
    reply = {"jsonrpc": "2.0", "id": request["id"]}
    method = request.get("method")
    params = request.get("params", {})
    try:
        if method == "initialize":
            requested = params.get("protocolVersion")
            result = {
                "protocolVersion": requested if requested in VERSIONS else VERSIONS[0],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "intentbond-discovery", "version": "1"},
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": [TOOL]}
        elif method == "tools/call":
            if params.get("name") != TOOL["name"]:
                return {**reply, "error": {"code": -32602, "message": "Unknown tool"}}
            args = params["arguments"]
            try:
                value = execute(repo, directory, args["operation"], args["data"])
                result = {
                    "content": [{"type": "text", "text": json.dumps(value)}],
                    "structuredContent": value,
                }
            except (CheckError, OSError, ValueError, KeyError, TypeError) as exc:
                result = {"isError": True, "content": [{"type": "text", "text": str(exc)}]}
        else:
            return {**reply, "error": {"code": -32601, "message": "Method not found"}}
    except (KeyError, TypeError, AttributeError) as exc:
        return {**reply, "error": {"code": -32602, "message": f"Invalid params: {exc}"}}
    return {**reply, "result": result}


def serve(repo, directory, incoming=None, outgoing=None):
    incoming = incoming or sys.stdin
    outgoing = outgoing or sys.stdout
    for line in incoming:
        try:
            request = parse_json(line)
            response = respond(repo, directory, request)
        except (ValueError, CheckError):
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Invalid JSON"},
            }
        if response is not None:
            outgoing.write(json.dumps(response) + "\n")
            outgoing.flush()
