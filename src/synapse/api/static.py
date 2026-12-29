"""Serve only the compiler's reviewed asset names and the SPA entry point."""

from __future__ import annotations

import re
from pathlib import Path

from fastapi import FastAPI, Response

from synapse.core.jobs.domain import Fault
from synapse.core.resources import Refused
from synapse.storage.files import directory, inspect_file


def mount_client(app: FastAPI, root: Path) -> None:
    def static(route: str) -> Response:
        if route.startswith("api/") or route == "api":
            raise Fault("unsupported_operation", 404)
        try:
            base = directory(root, "frontend", "dist", create=False)
            if route == "mark.svg":
                path = base / route
                kind = "image/svg+xml"
            elif match := re.fullmatch(r"assets/([a-zA-Z0-9_-]{1,120}\.(css|js))", route):
                path = directory(base, "assets", create=False) / match[1]
                kind = "text/css" if match[2] == "css" else "text/javascript"
            elif re.fullmatch(r"[a-z0-9-]{0,48}", route):
                path = base / "index.html"
                kind = "text/html"
            else:
                raise Fault("unsupported_operation", 404)
            inspect_file(path, limit=4 * 1024**2)
            return Response(path.read_bytes(), media_type=kind)
        except (Refused, OSError):
            raise Fault("client_unavailable", 503) from None

    @app.get("/", include_in_schema=False)
    def index() -> Response:
        return static("")

    @app.get("/assets/{asset}", include_in_schema=False)
    def asset(asset: str) -> Response:
        return static("assets/" + asset)

    # Never let a client fallback change the status for unknown API operations.
    app.add_api_route("/{route}", static, methods=["GET"], include_in_schema=False)
