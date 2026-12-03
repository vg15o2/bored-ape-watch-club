"""Public report publication, static packaging, and user-service installation."""
import base64
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from watchclub.public_report import utc_time, valid_report

REPOSITORY = "vg15o2/bored-ape-watch-club"
REPORT_PATH = "data/local.json"
PRIVATE = re.compile(r"(?:/home/|/Users/|[A-Z]:\\\\|(?<![A-Za-z0-9:/])/(?:[\w.-]+/)+[\w.-]+|gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]+|\bsk-[A-Za-z0-9-]{12,}|AKIA[A-Z0-9]{12,}|\$\s*\d|\b\d+(?:,\d{3})*(?:\.\d+)?\s*(?:USD|dollars?)\b)", re.IGNORECASE)


def encode_report(report):
    if not valid_report(report):
        raise ValueError("Invalid version-1 public report")
    encoded = (json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    if len(encoded) > 512_000 or PRIVATE.search(encoded.decode()):
        raise ValueError("Public report exceeds its boundary")
    return encoded


def build_site(project):
    project = Path(project).resolve()
    paths = ["index.html", "styles.css", "app.js", "club-scene.js", "club-world.js", "assets/images/themis-cutout.png",
             "assets/fonts/club-display.woff2", "assets/fonts/club-text.woff2",
             "assets/fonts/montserrat-OFL.txt", "assets/fonts/inter-OFL.txt",
             "assets/vendor/three/three.module.js", "assets/vendor/three/three.core.js",
             "assets/vendor/three/OrbitControls.js", "assets/vendor/three/LICENSE"]
    reports = [p for p in ("data/local.json", "data/cloud.json") if (project / p).is_file()]
    if not reports:
        raise ValueError("No public observation report is available")
    contents = {}
    for relative in paths + reports:
        source = project / relative
        if not source.is_file() or source.is_symlink() or not source.resolve().is_relative_to(project):
            raise ValueError("Unsafe or missing public asset: " + relative)
        contents[relative] = encode_report(json.loads(source.read_text())) if relative in reports else source.read_bytes()
    destination = project / "_site"
    if destination.is_symlink():
        raise ValueError("Unsafe build directory")
    if destination.exists():
        shutil.rmtree(destination)
    for relative, content in contents.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    (destination / ".nojekyll").write_text("")
    return destination


def publish_report(report, run=subprocess.run):
    content = encode_report(report)
    generated_at = utc_time(report["generated_at"])
    endpoint = f"repos/{REPOSITORY}/contents/{REPORT_PATH}"
    for _ in range(3):
        result = run(["gh", "api", endpoint, "--method", "GET", "--raw-field", "ref=main"],
                     text=True, capture_output=True, timeout=30)
        sha = None
        if result.returncode == 0:
            try:
                current = json.loads(result.stdout)
                current_content = base64.b64decode("".join(current["content"].split()), validate=True)
                current_at = utc_time(json.loads(current_content)["generated_at"])
                sha = current["sha"]
            except (AttributeError, KeyError, TypeError, ValueError):
                raise RuntimeError("GitHub report has no readable UTC generation time or revision") from None
            if current_at > generated_at or current_content == content:
                return False
            if not isinstance(sha, str) or not sha:
                raise RuntimeError("GitHub report has no readable revision")
        elif "404" not in result.stderr:
            raise RuntimeError("GitHub report read failed; check local gh authentication")
        payload = {"message": "watch: publish Themis observations", "content": base64.b64encode(content).decode(), "branch": "main"}
        if sha:
            payload["sha"] = sha
        saved = run(["gh", "api", endpoint, "--method", "PUT", "--input", "-"], input=json.dumps(payload), text=True, capture_output=True, timeout=30)
        if saved.returncode == 0:
            return True
        if "409" not in saved.stderr and "422" not in saved.stderr:
            raise RuntimeError("GitHub report write failed; check repository access")
    raise RuntimeError("Concurrent report update did not settle after three attempts")


def systemd_arg(value):
    value = str(value)
    if any(c in value for c in "\n\r\x00"):
        raise ValueError("Invalid service argument")
    return json.dumps(value.replace("%", "%%"))


def install_units(project, local_root, runtime, unit_dir=None):
    project, local_root, runtime = (Path(p).resolve() for p in (project, local_root, runtime))
    unit_dir = Path(unit_dir) if unit_dir is not None else Path.home() / ".config/systemd/user"
    unit_dir.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, project / "scripts/run-local.py", "--root", local_root, "--runtime", runtime, "--publish"]
    path = str(Path.home() / ".local/bin") + ":/usr/local/bin:/usr/bin:/bin"
    service = "\n".join([
        "[Unit]", "Description=Themis project agent — Bored Ape Watch Club", "After=network-online.target", "",
        "[Service]", "Type=oneshot",
        "ExecStart=" + " ".join(systemd_arg(arg) for arg in command),
        "Environment=" + systemd_arg("PATH=" + path), "UMask=0077", "TimeoutStartSec=330", "",
    ])
    timer = "\n".join([
        "[Unit]", "Description=Check Themis every 15 minutes", "", "[Timer]",
        "OnCalendar=*-*-* *:00,15,30,45:00", "RandomizedDelaySec=30", "Persistent=true",
        "Unit=bored-ape-watch-club.service", "", "[Install]", "WantedBy=timers.target", "",
    ])
    paths = []
    for name, body in [("bored-ape-watch-club.service", service), ("bored-ape-watch-club.timer", timer)]:
        target = unit_dir / name
        if target.is_symlink():
            raise ValueError("Refusing to replace a linked user unit")
        target.write_text(body)
        paths.append(target)
    return paths
