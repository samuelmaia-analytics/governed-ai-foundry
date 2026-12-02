"""Loopback-only MCP Streamable HTTP pilot, using the local synthetic catalog."""

import json
import os
import re
from secrets import compare_digest
from time import monotonic

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from src.governance_rag_mcp import READ_SCOPE, TOOL_NAME, read_evidence, tool_definition

VERSIONS = ("2025-11-25", "2025-06-18")
MAX_REQUEST_BYTES = 4096


def rpc_error(request_id: str | int | None, code: int, message: str) -> JSONResponse:
    return JSONResponse({"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}})


def dispatch(message: object) -> Response:
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
        return rpc_error(None, -32600, "Invalid request")
    if "id" not in message:
        return Response(status_code=202)
    request_id = message["id"]
    if type(request_id) not in (str, int):
        return rpc_error(None, -32600, "Invalid request ID")
    method = message["method"]
    params = message.get("params", {})
    if not isinstance(params, dict):
        return rpc_error(request_id, -32602, "Invalid parameters")

    result: dict[str, object]
    if method == "initialize":
        version = params.get("protocolVersion")
        if not isinstance(version, str):
            return rpc_error(request_id, -32602, "Protocol version required")
        result = {
            "protocolVersion": version if version in VERSIONS else VERSIONS[0],
            "serverInfo": {"name": "governed-ai-foundry-local", "version": "1.0.0"},
            "capabilities": {"tools": {}},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        if params.get("cursor") is not None:
            return rpc_error(request_id, -32602, "Invalid cursor")
        result = {"tools": [tool_definition()]}
    elif method == "tools/call":
        if params.get("name") != TOOL_NAME:
            return rpc_error(request_id, -32602, "Unknown tool")
        try:
            evidence = read_evidence(params.get("arguments"), scopes=frozenset({READ_SCOPE}))
        except ValueError:
            return rpc_error(request_id, -32602, "Invalid evidence arguments")
        result = {
            "structuredContent": evidence,
            "content": [{"type": "text", "text": json.dumps(evidence, ensure_ascii=True)}],
        }
    else:
        return rpc_error(request_id, -32601, "Method not found")
    return JSONResponse({"jsonrpc": "2.0", "id": request_id, "result": result})


def create_app() -> FastAPI:
    token = os.environ.get("GAP_MCP_LOCAL_TOKEN", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        raise ValueError("A random local MCP token is required")
    ttl = int(os.environ.get("GAP_MCP_LOCAL_TTL_SECONDS", "900"))
    if not 1 <= ttl <= 3600:
        raise ValueError("Invalid local MCP token lifetime")
    expires_at = monotonic() + ttl
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False)

    @app.post("/mcp")
    async def mcp(request: Request) -> Response:
        # Local clients only. Reject browser origins, proxy hosts and DNS rebinding.
        if (
            not request.client or request.client.host not in {"127.0.0.1", "::1"}
            or not re.fullmatch(r"(?:127\.0\.0\.1|localhost)(?::[0-9]{1,5})?", request.headers.get("host", ""))
            or "origin" in request.headers
        ):
            return Response(status_code=403)
        scheme, _, credential = request.headers.get("authorization", "").partition(" ")
        if (
            monotonic() >= expires_at or scheme.lower() != "bearer"
            or not compare_digest(credential.encode("utf-8"), token.encode("ascii"))
        ):
            return Response(status_code=401, headers={"WWW-Authenticate": "Bearer"})
        if request.headers.get("mcp-protocol-version", VERSIONS[0]) not in VERSIONS:
            return Response(status_code=400)
        if request.headers.get("content-type", "").split(";", 1)[0].lower() != "application/json":
            return Response(status_code=415)
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > MAX_REQUEST_BYTES:
                return Response(status_code=413)
            body.extend(chunk)
        try:
            message = json.loads(body)
        except (ValueError, RecursionError):
            return rpc_error(None, -32700, "Invalid JSON")
        return dispatch(message)

    return app
