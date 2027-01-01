"""Authenticate before dispatch and reject ambiguous inputs before model parsing."""

from __future__ import annotations

import asyncio
import json
import math
import re
import secrets
from typing import Any

from fastapi import Request
from starlette.datastructures import Headers, MutableHeaders
from starlette.requests import HTTPConnection
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from synapse.core.jobs.domain import Fault, Object, uid

from .session import Sessions

PREFIX = "/api/v1"
MAX_BODY = 256 * 1024

MESSAGES = {
    "client_unavailable": "Build the local console first. See the command center walkthrough.",
    "session_required": "Pair this browser with the local launcher.",
    "pairing_expired": "Request a new code from the local launcher.",
    "pairing_refused": "Check the code in the launcher and try again.",
    "invalid_host": "Use the exact local address shown by the launcher.",
    "invalid_origin": "Open the console directly from its local address.",
    "invalid_csrf": "Refresh your local session before retrying.",
    "invalid_body": "Send one valid JSON object without repeated keys.",
    "body_too_large": "Keep the request under 256 KiB.",
    "stale_revision": "This item changed. Refresh it before choosing an action.",
    "key_conflict": "Use a different key for a different command.",
    "cursor_expired": "Reload a current snapshot.",
    "storage_pressure": "Check storage and outstanding reservations.",
    "queue_full": "Wait for a queued job to start, then try again.",
    "job_not_found": "Refresh the list and select an available job.",
    "busy": "The service is busy. Retry with the same command key.",
    "recovery_required": "Review the interrupted worker before restarting the service.",
    "revision_required": "Include the current revision in If-Match.",
    "invalid_key": "Supply a unique Idempotency-Key for this command.",
    "unsupported_operation": "This operation is unavailable in the current phase.",
    "verifying_demos": "Startup verification is still pending. Retry after the demo checks finish.",
    "training_runtime": "Set up the locked CPU tensor environment first.",
    "training_capacity": "Check the disk reserve, saved versions and 64-run limit.",
    "training_permission": "Check the selected pilot and current training permissions.",
    "training_power": "Connect external power and check memory headroom.",
    "checkpoint_unavailable": "Checkpoint or run binding changed. Check files, code and dataset. Duplicate to start a fresh run.",
    "worker_busy": "Wait for the active worker before starting another run.",
    "action_unavailable": "Refresh the job and review the available actions.",
    "invalid_parameter": "Check the request fields and values.",
    "invalid_settings": "Review the preference values and allowed ranges.",
}


def problem(error: Fault) -> JSONResponse:
    data: Object = {
        "type": "urn:synapse:problem:" + error.code.replace("_", "-"),
        "title": error.code.replace("_", " ").capitalize(),
        "status": error.status,
        "code": error.code,
        "detail": MESSAGES.get(error.code, "Review the current state and try again."),
        "request_id": uid(),
        "retryable": error.status in (429, 503),
    }
    if error.revision is not None:
        data["current_revision"] = error.revision
    return JSONResponse(data, status_code=error.status, media_type="application/problem+json")


def unique(pairs: list[tuple[str, Any]]) -> Object:
    result: Object = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def finite(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError
    return value


def parse(data: bytes) -> Object:
    try:
        result = json.loads(
            data.decode("utf8"), object_pairs_hook=unique, parse_constant=finite, parse_float=finite
        )
        if not isinstance(result, dict):
            raise ValueError
        return result
    except (ValueError, TypeError, RecursionError, UnicodeError):
        raise Fault("invalid_body", 400) from None


def single(headers: Headers, key: str) -> str:
    values = headers.getlist(key)
    if len(values) > 1:
        raise Fault("ambiguous_header", 400)
    return values[0] if values else ""


def key(request: Request) -> str:
    return single(request.headers, "idempotency-key")


def revision(request: Request) -> int:
    value = single(request.headers, "if-match")
    match = re.fullmatch(r'"r([1-9][0-9]{0,15})"', value)
    if not match:
        raise Fault("revision_required", 428)
    return int(match[1])


class Guard:
    def __init__(self, app: ASGIApp, sessions: Sessions):
        self.app = app
        self.sessions = sessions

    def authorize(self, scope: Scope) -> None:
        connection = HTTPConnection(scope)
        headers = connection.headers
        websocket = scope["type"] == "websocket"
        writing = scope.get("method", "GET") not in ("GET", "HEAD")
        if single(headers, "host") != self.sessions.host:
            raise Fault("invalid_host", 403)
        origin = single(headers, "origin")
        if ((origin or writing or websocket) and origin != self.sessions.origin) or (
            single(headers, "sec-fetch-site") not in ("", "same-origin", "none")
        ):
            raise Fault("invalid_origin", 403)
        path = scope["path"]
        if not path.startswith("/api") and not websocket:
            if writing:
                raise Fault("unsupported_operation", 405)
            return
        if path != PREFIX + "/pair" or scope.get("method") != "POST":
            cookie = single(headers, "cookie")
            if sum(x.strip().startswith(self.sessions.name + "=") for x in cookie.split(";")) > 1:
                raise Fault("session_required", 401)
            session = self.sessions.lookup(connection.cookies.get(self.sessions.name))
            scope.setdefault("state", {})["owner"] = session
            if writing:
                token = single(headers, "x-synapse-csrf")
                if not token.isascii() or not secrets.compare_digest(session.csrf, token):
                    raise Fault("invalid_csrf", 403)
        if any(len(connection.query_params.getlist(k)) > 1 for k in connection.query_params):
            raise Fault("invalid_parameter", 422)
        if writing:
            if connection.query_params:
                raise Fault("invalid_parameter", 422)
            if scope["method"] not in ("POST", "PATCH"):
                raise Fault("unsupported_operation", 405)
            if single(headers, "content-type").split(";")[0].strip().lower() != "application/json":
                raise Fault("invalid_body", 415)
            size = single(headers, "content-length")
            if size and (not size.isdecimal() or len(size) > 8 or int(size) > MAX_BODY):
                raise Fault("body_too_large", 413)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return

        async def outgoing(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["Cache-Control"] = "no-store"
                headers["Referrer-Policy"] = "no-referrer"
                headers["X-Content-Type-Options"] = "nosniff"
                headers["X-Frame-Options"] = "DENY"
                headers["Cross-Origin-Resource-Policy"] = "same-origin"
                headers["Content-Security-Policy"] = (
                    "default-src 'self'; connect-src 'self' ws://"
                    + self.sessions.host
                    + "; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                    "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
                )
            await send(message)

        handler: Receive
        try:
            self.authorize(scope)
            if scope.get("method") in ("POST", "PATCH"):
                chunks = bytearray()
                async with asyncio.timeout(5):
                    while True:
                        chunk = await receive()
                        if chunk["type"] == "http.disconnect":
                            return
                        chunks.extend(chunk.get("body", b""))
                        if len(chunks) > MAX_BODY:
                            raise Fault("body_too_large", 413)
                        if not chunk.get("more_body"):
                            break
                parse(bytes(chunks))
                sent = False

                async def replay() -> Message:
                    nonlocal sent
                    if sent:
                        return await receive()
                    sent = True
                    return {"type": "http.request", "body": bytes(chunks), "more_body": False}

                handler = replay
            else:
                handler = receive
        except (Fault, TimeoutError) as error:
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
                return
            await problem(error if isinstance(error, Fault) else Fault("timeout", 408))(
                scope, receive, outgoing
            )
            return
        await self.app(scope, handler, outgoing)
