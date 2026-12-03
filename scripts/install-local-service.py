import argparse
from pathlib import Path
import subprocess
from watch_ops import install_units

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Install this user's read-only Themis watcher")
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, default=Path.home() / ".local/state/bored-ape-watch-club")
    parser.add_argument("--enable", action="store_true")
    args = parser.parse_args()
    for path in install_units(Path(__file__).resolve().parents[1], args.root, args.runtime):
        print("Installed", path.name)
    if args.enable:
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "--user", "enable", "--now", "bored-ape-watch-club.timer"], check=True)
