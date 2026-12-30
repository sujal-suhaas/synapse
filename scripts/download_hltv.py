"""Check one HLTV link offline or explicitly request an authorized private download."""

import argparse
from getpass import getpass
from http.client import HTTPException
from pathlib import Path

from synapse.acquisition.adapters.hltv import Blocked, download, target
from synapse.core.jobs.domain import Fault
from synapse.core.resources import Profile, Refused, Reservations


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--url", help="Direct package link. Omit to paste privately at the prompt.")
    parser.add_argument(
        "--download",
        action="store_true",
        help="Confirm written permission for this specific automated download.",
    )
    parser.add_argument(
        "--evidence", help="Private 32-character lowercase hex reference to the written permission."
    )
    args = parser.parse_args()
    if args.download and not args.evidence:
        parser.error("--download requires --evidence")
    url = args.url or getpass("Approved direct package URL (hidden): ").strip()
    target(url)
    if not args.download:
        print("Link format accepted offline. No network access or permission check performed.")
        return
    root = Path(__file__).resolve().parents[1]
    book = Reservations(root, Profile.load(root / "configs/hardware/laptop.json"))
    result = download(book, url, args.evidence)
    print(f"Saved demos/packages/{result.package} ({result.size} bytes)")
    print(f"SHA-256 {result.sha256}")
    print("Private package only. Review before extraction or intake.")


if __name__ == "__main__":
    try:
        main()
    except Blocked as exc:
        raise SystemExit(str(exc)) from None
    except (KeyboardInterrupt, EOFError):
        raise SystemExit("Download cancelled.") from None
    except (HTTPException, OSError, ValueError, Fault, Refused):
        raise SystemExit("Download failed. Check the link, storage budget and network.") from None
