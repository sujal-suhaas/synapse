"""Emit a deterministic, offline wire contract without starting the live application."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from synapse.api.launcher import build
from synapse.api.models import Events, Subscribe
from synapse.api.session import Sessions
from synapse.storage.catalog import Catalog


def protocol() -> str:
    app = build(Catalog(Path.cwd()), Sessions(8765))
    schema = app.openapi()
    schema["components"]["securitySchemes"] = {
        "localOwner": {
            "type": "apiKey",
            "in": "cookie",
            "name": "synapse_8765",
            "description": "HttpOnly local session. The cookie suffix follows the selected port.",
        }
    }
    schema["security"] = [{"localOwner": []}]
    schema["paths"]["/api/v1/pair"]["post"]["security"] = []
    for path, methods in schema["paths"].items():
        for method, operation in methods.items():
            if method not in ("patch", "post") or path.endswith("/pair"):
                continue
            headers = ["X-Synapse-CSRF"]
            if not path.endswith("/sign-out"):
                headers.append("Idempotency-Key")
            if method == "patch" or path.endswith(
                ("/commands", "/reviews", "/imports", "/imports/preview")
            ):
                headers.append("If-Match")
            operation.setdefault("parameters", []).extend(
                {"in": "header", "name": name, "required": True, "schema": {"type": "string"}}
                for name in headers
            )
    schema["x-synapse-websocket"] = {
        "path": "/api/v1/events",
        "subscribe": Subscribe.model_json_schema(),
        "message": Events.model_json_schema(),
        "discriminator": {"type": "events"},
        "close_codes": {"4401": "session_required", "4410": "cursor_expired", "1013": "retry"},
    }
    return json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = Path("docs/api/v1.json")
    value = protocol()
    if args.write:
        path.write_text(value, encoding="utf-8", newline="\n")
    elif path.read_text(encoding="utf-8") != value:
        raise SystemExit("API mismatch. Review the change before regenerating docs/api/v1.json.")
    print("Verified local HTTP and WebSocket schemas.")
