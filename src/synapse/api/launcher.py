"""A single foreground loopback process. Pairing material never enters a URL."""

from __future__ import annotations

import logging
import socket
import sys
from pathlib import Path
from threading import Thread

import uvicorn
from fastapi import FastAPI

from synapse.core.jobs.domain import Fault
from synapse.core.resources import Refused
from synapse.storage.catalog import Catalog

from .service import build
from .session import Sessions


def server_for(app: FastAPI, port: int) -> uvicorn.Server:
    return uvicorn.Server(
        uvicorn.Config(
            app,
            host="127.0.0.1",
            port=port,
            ws="websockets-sansio",
            ws_max_size=1024,
            ws_max_queue=4,
            ws_per_message_deflate=False,
            proxy_headers=False,
            log_config=None,
            log_level=logging.CRITICAL,
            access_log=False,
            server_header=False,
            limit_concurrency=48,
            timeout_keep_alive=5,
            timeout_graceful_shutdown=7,
            h11_max_incomplete_event_size=16384,
            lifespan="on",
        )
    )


def console(sessions: Sessions, server: uvicorn.Server) -> None:
    while True:
        print(
            f"\nSYNAPSE  {sessions.origin}\nPairing code  {sessions.issue()}  (one use, five minutes)"
        )
        print("Press Enter for a new code, or type q and press Enter to close.", flush=True)
        line = sys.stdin.readline()
        if not line:
            return
        if line.strip().lower() == "q":
            server.should_exit = True
            return


def launch(root: Path, port: int) -> int:
    if not 1024 <= port <= 65535 or not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Run in an interactive terminal with a port from 1024 to 65535.", file=sys.stderr)
        return 2
    try:
        book = Catalog(root)
        sessions = Sessions(port)
        app = build(book, sessions)
        server = server_for(app, port)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", port))
            display = Thread(target=console, args=(sessions, server), daemon=True)
            display.start()
            server.run(sockets=[sock])
        if not server.started:
            print(
                "Startup refused. Check the catalog, available space and other instances.",
                file=sys.stderr,
            )
            return 2
        return 0
    except (Fault, Refused, OSError):
        print("Check the checkout, project volume and local port.", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 0
