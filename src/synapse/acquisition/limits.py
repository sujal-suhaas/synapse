"""Conservative local intake profile for the single-machine pilot."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    directory_entries: int = 512
    depth: int = 4
    files: int = 32
    members: int = 128
    central_bytes: int = 512 * 1024
    archive_bytes: int = 2 * 1024**3
    member_bytes: int = 1536 * 1024**2
    batch_bytes: int = 4 * 1024**3
    ratio: int = 100
    chunk: int = 1024 * 1024
    selection_seconds: int = 600
    scan_seconds: int = 5
    preview_seconds: int = 45
    item_seconds: int = 180


LIMITS = Limits()
