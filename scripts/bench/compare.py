"""Run with the development Python from the project root. Read local traces only."""

import argparse
import json
from pathlib import Path

from synapse.monitoring.review import review
from synapse.monitoring.telemetry import Halt

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", nargs=2, required=True, metavar=("FIRST", "SECOND"))
    parser.add_argument("--cuda", nargs=2, required=True, metavar=("FIRST", "SECOND"))
    parser.add_argument("--sustained", help="optional GPU stability run ID")
    args = parser.parse_args()
    try:
        result = review(Path.cwd(), args.cpu + args.cuda, args.sustained)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (Halt, OSError, ValueError, KeyError, TypeError, ArithmeticError):
        parser.exit(
            2, "Incomplete, inconsistent or mismatched evidence. Check the local run IDs.\n"
        )
