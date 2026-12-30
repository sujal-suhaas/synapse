"""Prepare approved local demo packages. Preserves archives and existing replays."""

import argparse
from pathlib import Path

from synapse.acquisition.adapters.replays import prepare
from synapse.core.jobs.domain import Fault
from synapse.core.resources import Profile, Refused, Reservations


def process_matches() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "packages", nargs="+", type=Path, help="Local DEM, ZIP or supported RAR5 files"
    )
    parser.add_argument(
        "--replays",
        type=Path,
        help="Existing csgo/replays folder on the project volume. Default is demos/inbox.",
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    book = Reservations(root, Profile.load(root / "configs/hardware/laptop.json"))
    failed = 0
    for index, path in enumerate(args.packages, 1):
        try:
            added, skipped = prepare(book, path, args.replays)
            print(f"[{index}/{len(args.packages)}] {added} copied, {skipped} duplicates")
        except (OSError, Fault, Refused) as error:
            reason = error.code if isinstance(error, Fault) else "file_or_storage_error"
            print(f"[{index}/{len(args.packages)}] Failed ({reason})")
            failed += 1
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        process_matches()
    except KeyboardInterrupt:
        raise SystemExit("Cancelled.") from None
