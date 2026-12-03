from pathlib import Path
from watch_ops import build_site

if __name__ == "__main__":
    destination = build_site(Path(__file__).resolve().parents[1])
    print("Public site built:", destination.name)
