#!/usr/bin/env python3
"""Start or reset the local claims workspace."""
import argparse
from pathlib import Path
import sys

from app.model import initialize
from app.server import ClaimsServer
from app import settlement, settlement_2026b

VERSION = "0.1.0"


def main():
    parser = argparse.ArgumentParser(description="Run the Harbor Fern claims workspace.")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", type=Path, help="Path to a separate SQLite lab database")
    parser.add_argument("--profile", choices=("baseline", "challenge"), default="baseline")
    parser.add_argument("--reset", action="store_true", help="Clear the selected claims database and exit")
    args = parser.parse_args()

    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    if args.reset and args.db is None:
        parser.error("--reset requires the explicit path in --db")

    root = Path(__file__).resolve().parent
    db = (args.db or root / ".lab" / f"claims-{args.profile}.sqlite3").resolve()
    try:
        initialize(db, args.reset)
        if args.reset:
            print(f"Lab data reset at {db}", flush=True)
            return 0
        rules = settlement_2026b if args.profile == "challenge" else settlement
        with ClaimsServer(("127.0.0.1", args.port), db, rules) as server:
            print(f"Harbor Fern Claims {VERSION} · http://127.0.0.1:{server.server_port}", flush=True)
            print(f"Data · {db}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError) as error:
        print(f"Could not start the lab: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
