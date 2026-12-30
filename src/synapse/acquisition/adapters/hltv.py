"""Download one approved package. No crawling, cookies, extraction or catalog writes."""

import hashlib
import json
import os
import re
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from http.client import HTTPResponse, HTTPSConnection
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from uuid import uuid4

from synapse.acquisition.header import MAGIC
from synapse.acquisition.limits import LIMITS
from synapse.core.resources import Request, Reservations
from synapse.storage.files import directory, inspect_file, write_new

AGENT = "SynapseDownloader"
HOSTS = {"hltv.org", "www.hltv.org", "demos.hltv.org", "static.hltv.org", "demo.hltv.org"}
MAX_RULES = 512 * 1024


class Blocked(ValueError):
    """An operator-safe failure with no remote content or links."""


@dataclass(frozen=True)
class Receipt:
    package: str
    sha256: str
    size: int


def target(url: str) -> tuple[str, str]:
    if not url.isascii() or len(url) > 4096 or re.search(r"[\x00-\x20\x7f\\#]", url):
        raise Blocked("Invalid link.")
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in HOSTS:
        raise Blocked("Use an approved HTTPS file host.")
    path = parsed.path
    if not re.fullmatch(r"/(?:download/demo/[0-9]+|[A-Za-z0-9_./-]+\.(?:dem|zip|rar))", path):
        raise Blocked(
            "Provide one direct DEM, ZIP or RAR link. Results and match pages are unsupported."
        )
    if any(part in ("", ".", "..") for part in path[1:].split("/")):
        raise Blocked("Invalid file path.")
    return parsed.netloc, path + ("?" + parsed.query if parsed.query else "")


def allowed(rules: str, path: str) -> bool:
    """Conservative union of matching disallows. Allow lines never cancel a block."""
    applies = False
    grouped = False
    known = False
    for line in rules.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise Blocked("Unrecognized robots file.")
        key = key.lower().strip()
        value = value.strip()
        if key == "user-agent":
            known = True
            if not grouped:
                applies = False
            grouped = True
            if value == "*" or (value and value.lower() in AGENT.lower()):
                applies = True
        else:
            grouped = False
            if not applies or key != "disallow" or not value:
                continue
            # Treat wildcard suffixes conservatively. Never evaluate provider regexes.
            prefix = unquote(value.partition("*")[0].removesuffix("$"))
            if unquote(path).startswith(prefix):
                return False
    return known


@contextmanager
def response(host: str, path: str) -> Iterator[HTTPResponse]:
    conn = HTTPSConnection(host, timeout=15)
    try:
        conn.request(
            "GET", path, headers={"User-Agent": f"{AGENT}/1.0", "Accept-Encoding": "identity"}
        )
        with conn.getresponse() as reply:
            yield reply
    finally:
        conn.close()


def check_policy(host: str, path: str) -> None:
    with response(host, "/robots.txt") as reply:
        if (
            reply.status != 200
            or reply.headers.get_content_type() != "text/plain"
            or reply.getheader("Content-Encoding", "identity") != "identity"
            or reply.getheader("Content-Range") is not None
        ):
            raise Blocked("Cannot verify the host's robots policy.")
        data = reply.read(MAX_RULES + 1)
        length = reply.getheader("Content-Length")
        if (length is not None and length != str(len(data))) or len(data) > MAX_RULES:
            raise Blocked("Incomplete or oversized robots policy.")
        if not allowed(data.decode("utf-8-sig"), path):
            raise Blocked("Host policy disallows this path. Ask for an approved delivery link.")


def _check_time(deadline: float) -> None:
    if time.monotonic() >= deadline:
        raise Blocked("Transfer time limit reached.")


@contextmanager
def package(url: str, deadline: float) -> Iterator[HTTPResponse]:
    for _ in range(4):
        host, path = target(url)
        _check_time(deadline)
        check_policy(host, path)
        _check_time(deadline)
        with response(host, path) as reply:
            if reply.status in (301, 302, 303, 307, 308):
                location = reply.getheader("Location")
                if not location:
                    raise Blocked("Missing redirect target.")
                url = urljoin(url, location)
                continue
            if reply.status != 200 or reply.getheader("Content-Range") is not None:
                raise Blocked(f"Download refused (HTTP {reply.status}).")
            if reply.getheader("Content-Encoding", "identity") != "identity" or reply.getheader(
                "Transfer-Encoding"
            ):
                raise Blocked("Expected a plain fixed-size package.")
            yield reply
            return
    raise Blocked("Too many redirects.")


def _extension(head: bytes) -> str:
    for magic, suffix in (
        (MAGIC, "dem"),
        (b"PK\x03\x04", "zip"),
        (b"Rar!\x1a\x07\x00", "rar"),
        (b"Rar!\x1a\x07\x01\x00", "rar"),
    ):
        if head.startswith(magic):
            return suffix
    raise Blocked("Expected DEM, ZIP or RAR bytes. No file saved.")


def _save(
    reply: HTTPResponse, folder: Path, size: int, deadline: float, reference: str, url: str
) -> Receipt:
    part = folder / "transfer.part"
    digest = hashlib.sha256()
    remaining = size
    try:
        with part.open("xb") as stream:
            while remaining:
                _check_time(deadline)
                data = reply.read1(min(LIMITS.chunk, remaining))
                if not data:
                    raise Blocked("Incomplete transfer.")
                stream.write(data)
                digest.update(data)
                remaining -= len(data)
            stream.flush()
            os.fsync(stream.fileno())
        _check_time(deadline)
        if inspect_file(part) != size:
            raise Blocked("File length changed.")
        with part.open("rb") as check:
            ext = _extension(check.read(8))
            if ext == "dem" and size > LIMITS.member_bytes:
                raise Blocked("Demo exceeds intake size.")
            check.seek(0)
            if hashlib.file_digest(check, "sha256").digest() != digest.digest():
                raise Blocked("File integrity check failed.")
        final = folder / ("package." + ext)
        record = {
            "sha256": digest.hexdigest(),
            "bytes": size,
            "evidence": reference,
            "source_sha256": hashlib.sha256(url.encode("ascii")).hexdigest(),
            "utc": datetime.now(UTC).isoformat(),
            "provider": "hltv",
            "purpose": "download",
        }
        write_new(folder / "receipt.json", json.dumps(record, sort_keys=True).encode("ascii"))
        if sys.platform == "win32":
            part.rename(final)
        else:
            os.link(part, final)
        return Receipt(final.name, digest.hexdigest(), size)
    finally:
        part.unlink(missing_ok=True)


def download(book: Reservations, url: str, reference: str) -> Receipt:
    if not re.fullmatch("[0-9a-f]{32}", reference):
        raise Blocked("Missing private written permission reference.")
    deadline = time.monotonic() + LIMITS.item_seconds
    with package(url, deadline) as reply:
        length = reply.getheader("Content-Length") or ""
        if (
            not re.fullmatch("[1-9][0-9]{0,9}", length)
            or not 16 <= int(length) <= LIMITS.archive_bytes
        ):
            raise Blocked("Missing, ambiguous or excessive package size.")
        size = int(length)
        token, _ = book.reserve(Request("demos", size + 4096), exclusive=True)
        try:
            base = directory(book.root, "demos", "packages")
            folder = base / uuid4().hex
            folder.mkdir()
            try:
                result = _save(reply, folder, size, deadline, reference, url)
                return Receipt(f"{folder.name}/{result.package}", result.sha256, result.size)
            except BaseException:
                if not any(folder.glob("package.*")):
                    (folder / "receipt.json").unlink(missing_ok=True)
                    folder.rmdir()
                raise
        finally:
            book.release(token)
