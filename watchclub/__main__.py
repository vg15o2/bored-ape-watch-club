"""Command line entry point for the Themis watcher."""

import argparse
from pathlib import Path
import sqlite3

from .collectors import DEFAULT_ROOT
from .runner import DEFAULT_RUNTIME, collect_report


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m watchclub")
    commands = parser.add_subparsers(dest="command", required=True)
    collect = commands.add_parser("collect", help="write a bounded Themis report")
    collect.add_argument("--scope", required=True, choices=("local", "cloud"))
    collect.add_argument("--output", required=True, type=Path)
    collect.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    collect.add_argument("--runtime", type=Path, default=DEFAULT_RUNTIME)
    collect.add_argument("--analyze", action="store_true", help="investigate meaningful local changes")
    collect.add_argument("--force-analysis", action="store_true", help="request analysis within the local daily limit")
    args = parser.parse_args(argv)
    try:
        collect_report(
            args.scope, args.root, args.runtime, analyze=args.analyze,
            force_analysis=args.force_analysis, output=args.output,
        )
    except RuntimeError as error:
        parser.exit(1, f"watchclub: {error}\n")
    except (OSError, sqlite3.Error):
        parser.exit(1, "watchclub: could not read or write the watcher runtime or report\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
