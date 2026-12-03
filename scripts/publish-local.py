import argparse
import json
from pathlib import Path
from watch_ops import publish_report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Publish the public Themis report to the personal Watch Club repository")
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    changed = publish_report(json.loads(args.report.read_text()))
    print("Public report published" if changed else "Public report unchanged")
