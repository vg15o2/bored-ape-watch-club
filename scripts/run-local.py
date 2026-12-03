"""One locked collection/investigation/publication cycle for the local timer."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from watch_ops import publish_report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    args.runtime.mkdir(parents=True, exist_ok=True)
    with (args.runtime / "cycle.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Another Themis collection is already running")
            return
        report = args.runtime / "local.json"
        command = [sys.executable, "-m", "watchclub", "collect", "--scope", "local", "--root", str(args.root), "--runtime", str(args.runtime), "--output", str(report), "--analyze"]
        subprocess.run(command, cwd=Path(__file__).resolve().parents[1], check=True, timeout=300)
        if args.publish:
            changed = publish_report(json.loads(report.read_text()))
            print("Themis public report published" if changed else "Themis public report unchanged")


if __name__ == "__main__":
    main()
