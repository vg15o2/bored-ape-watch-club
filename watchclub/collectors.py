"""Read only the registered Themis sources and documented public endpoints."""

import hashlib
import http.client
import os
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ
import re
import stat
import subprocess
import time
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


DEFAULT_ROOT = Path("/home/vaishnavi/mikeross")
PUBLIC_ORIGIN = "https://themis.apexflo.ai"
NOTE_LIMIT = 1024 * 1024
TREE_ENTRY_LIMIT = 500_000
HEADINGS_PER_NOTE = 6
PROGRESS_WORKSTREAM_LIMIT = 6

NOTES = {
    "themis-notes-readme": ("Monitor guide", "README.md", {
        "Themis engineering monitor", "Five registered source locations",
    }),
    "themis-notes-state": ("Project state", "STATE.md", {
        "Project state and dependency-aware roadmap", "Dependency order and next priority",
        "Evidence registry",
    }),
    "themis-notes-decisions": ("Project decisions", "DECISIONS.md", {
        "Append-only decisions and open questions",
        "Finish Bombay through reviewed full-source native resolution and exact final reconciliation",
    }),
    "themis-notes-experiments": ("Project experiments", "EXPERIMENTS.md", {
        "Experiment and evaluation index",
        "Complete Bombay inventory, native provenance and independently restored final checkpoint",
        "Actual full TS/AP live publication verified",
        "Karnataka final-two repair, source limitation and complete canonical reconciliation",
        "Karnataka pilot execution and full CPU kickoff",
        "Karnataka grouped refills: continuity verified, net speedup unproven",
    }),
}
REPOSITORIES = {
    "themis": "Themis lineage",
    "themis-corpus-repair": "Themis corpus operators",
    "themis-corpus-repair-work": "Themis staged artifact workspace",
    "themis-apex": "Themis Apex application snapshot",
    "themis-forge": "Themis Forge evaluation",
}
STAGING_ID = "themis-corpus-repair-work"
ENDPOINTS = {
    "themis-homepage": ("Public homepage", "/"),
    "themis-health": ("Public health endpoint", "/api/v2/health"),
    "themis-ready": ("Readiness endpoint", "/api/v2/ready"),
}
CATEGORY_SOURCES = {
    "progress": tuple(NOTES),
    "engineering": tuple(REPOSITORIES),
    "health": tuple(ENDPOINTS),
}
NOTICE_STATES = {"stale", "unavailable"}
PUBLIC_BRANCHES = {"main", "master", "develop", "dev", "trunk", "staging", "release"}
DATED_SUFFIX = re.compile(r"(.+?) \((\d{1,2} [A-Za-z]+ \d{4})(?: IST)?\)$")
NOTE_PREFIX = re.compile(r"^(?:D|Q|X)-\d+\s+—\s+(?:(\d{4}-\d{2}-\d{2})\s+—\s+)?")

WORKSTREAMS = {
    name.lower(): name for name in (
        "Bombay summaries", "Bombay semantic", "Karnataka semantic",
        "Supreme Court", "Telangana", "Andhra Pradesh", "Themis app",
    )
}
PROGRESS_STATUSES = {"complete", "running", "staged", "pending", "verified", "recorded"}
# Digests of lowercased claims before the date separator.
REVIEWED_PROGRESS_HEADINGS = {
    "e35bdd47148d97ed647df13ea75345022f77e676263e06f109bb681b67fdfc3d": (
        ("Bombay semantic", "running"),
    ),
    "2fee6e036ccf86f2d7067fe81361f41b8d490955e4880a9ed61a70c6d15c1f86": (
        ("Bombay semantic", "staged"),
        ("Karnataka semantic", "running"),
    ),
    "d8f1396385ae05370326c569e97f82cb8ed08897031a5367beb7e3ebc1ec6327": (
        ("Karnataka semantic", "running"),
    ),
    "066a43073b937ff5e918b9feb620b9a38de3872e336958a10b32a736f1baa256": (
        ("Telangana", "verified"),
        ("Andhra Pradesh", "verified"),
    ),
}
NOTE_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
NOTE_DAY = (
    r"\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December)"
)
NOTE_CLOCK = r"(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?"
PROGRESS_STAMP = re.compile(
    rf"(?P<date>{NOTE_DAY} \d{{4}})(?:,\s*(?P<clock>{NOTE_CLOCK}))?"
    rf"(?: (?P<zone>IST|UTC))?"
    rf"(?: \((?:{NOTE_DAY}(?: \d{{4}})?(?:,\s*{NOTE_CLOCK})?|{NOTE_CLOCK}) (?:IST|UTC)\))?\.?",
    re.IGNORECASE,
)
INDIA_TIME = timezone(timedelta(hours=5, minutes=30))


def timestamp(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def public_branch(branch):
    if branch is None or branch == "HEAD":
        return None
    return branch if branch in PUBLIC_BRANCHES else "withheld"


def progress_update(line):
    if not line.startswith("**"):
        return None
    heading, closing, _ = line[2:].partition("**")
    claim, separator, stamp = heading.partition(" — ")
    if not closing or not separator:
        return None
    claim = claim.lower()
    digest = hashlib.sha256(claim.encode()).hexdigest()
    progress = REVIEWED_PROGRESS_HEADINGS.get(digest)
    if progress is None:
        stream, _, status = claim.rpartition(" ")
        if stream not in WORKSTREAMS or status not in PROGRESS_STATUSES:
            return None
        progress = ((WORKSTREAMS[stream], status),)
    dated = PROGRESS_STAMP.fullmatch(stamp)
    if dated is None or (dated["clock"] and not dated["zone"]):
        return None
    try:
        event = datetime.strptime(dated["date"], "%d %B %Y")
    except ValueError:
        return None
    if dated["clock"]:
        clock = [int(part) for part in dated["clock"].split(":")]
        event = event.replace(hour=clock[0], minute=clock[1], second=clock[2] if len(clock) == 3 else 0)
    zone = timezone.utc if (dated["zone"] or "").upper() == "UTC" else INDIA_TIME
    return event.replace(tzinfo=zone), progress


def note_facts(path, approved_headings, *, include_progress=False):
    # NOFOLLOW and NONBLOCK keep this a regular local metadata source even if replaced.
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as file:
        metadata = os.fstat(file.fileno())
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > NOTE_LIMIT:
            raise ValueError("invalid note size or type")
        data = file.read(NOTE_LIMIT + 1)
        final_metadata = os.fstat(file.fileno())
        if len(data) > NOTE_LIMIT or final_metadata.st_mtime_ns != metadata.st_mtime_ns:
            raise ValueError("note changed during read")
    headings = []
    historical = []
    newest_progress = {}
    fence = None
    for line in data.decode("utf-8", errors="replace").splitlines():
        delimiter = NOTE_FENCE.fullmatch(line)
        if fence is not None:
            if delimiter and delimiter[1].startswith(fence) and not delimiter[2].strip(" \t"):
                fence = None
            continue
        if delimiter and (delimiter[1][0] == "~" or "`" not in delimiter[2]):
            fence = delimiter[1]
            continue
        update = progress_update(line) if include_progress else None
        if update:
            event, progress = update
            for workstream, status in progress:
                previous = newest_progress.get(workstream)
                if previous is None or event > previous[0]:
                    newest_progress[workstream] = (event, status)
        match = re.fullmatch(r"#{1,6} +(.+?) *#* *", line)
        if not match:
            continue
        title = match[1]
        observed_date = None
        prefix = NOTE_PREFIX.match(title)
        if prefix:
            title = title[prefix.end():]
            if prefix[1]:
                try:
                    observed_date = datetime.strptime(prefix[1], "%Y-%m-%d").date()
                except ValueError:
                    continue
        suffix = DATED_SUFFIX.fullmatch(title)
        if suffix:
            title = suffix[1]
            try:
                suffix_date = datetime.strptime(suffix[2], "%d %B %Y").date()
            except ValueError:
                continue
            if observed_date is not None and observed_date != suffix_date:
                continue
            observed_date = suffix_date
        if title in approved_headings:
            if title not in headings:
                headings.append(title)
            if observed_date is not None:
                entry = {"heading": title, "date": observed_date.isoformat()}
                if entry not in historical:
                    historical.append(entry)
    facts = {
        "headings": headings[-HEADINGS_PER_NOTE:],
        "historical_headings": historical[-HEADINGS_PER_NOTE:],
        "sha256": hashlib.sha256(data).hexdigest(),
        "modified_at": timestamp(datetime.fromtimestamp(metadata.st_mtime, timezone.utc)),
    }
    if include_progress:
        newest = sorted(newest_progress.items(), key=lambda item: item[1][0], reverse=True)
        facts["progress_entries"] = [
            {"workstream": workstream, "status": status, "event_date": event.date().isoformat()}
            for workstream, (event, status) in newest[:PROGRESS_WORKSTREAM_LIMIT]
        ]
    return facts


def git_facts(repo):
    if repo.is_symlink() or not (repo / ".git").exists():
        raise FileNotFoundError
    # Restrict Git's environment and suppress optional locking and filesystem monitors.
    environment = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT") if key in os.environ}
    environment.update(GIT_OPTIONAL_LOCKS="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    command = ["git", "-C", str(repo), "-c", "core.fsmonitor=false"]

    def git(*args):
        # Stream to a bounded pipe so a pathological status cannot fill memory or disk.
        with subprocess.Popen(
            [*command, *args], env=environment, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ) as process:
            os.set_blocking(process.stdout.fileno(), False)
            with DefaultSelector() as selector:
                selector.register(process.stdout, EVENT_READ)
                deadline = time.monotonic() + 5
                data = bytearray()
                try:
                    while len(data) <= 4 * 1024 * 1024:
                        remaining = deadline - time.monotonic()
                        if remaining <= 0 or not selector.select(remaining):
                            raise TimeoutError
                        chunk = os.read(process.stdout.fileno(), 65536)
                        if not chunk:
                            if process.wait(timeout=max(0, deadline - time.monotonic())):
                                raise ValueError("Git command failed")
                            return bytes(data)
                        data.extend(chunk)
                    raise ValueError("Git observation exceeds limit")
                finally:
                    if process.poll() is None:
                        process.kill()

    branch = git("rev-parse", "--abbrev-ref", "HEAD").decode("ascii", errors="replace").strip()
    head, committed_at = git("log", "-1", "--format=%H %ct").decode("ascii").split()
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", head):
        raise ValueError("invalid Git object ID")
    marks = git(
        "status", "--porcelain=v1", "-z", "--untracked-files=all",
        "--ignore-submodules=all", "--no-renames",
    )
    return {
        "branch": public_branch(branch), "head": head, "status_count": marks.count(b"\0"),
        "committed_at": timestamp(datetime.fromtimestamp(int(committed_at), timezone.utc)),
    }


def staging_facts(path):
    if path.is_symlink() or not path.is_dir():
        raise FileNotFoundError
    files = directories = visited = 0
    pending = [path]
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                visited += 1
                if visited > TREE_ENTRY_LIMIT:
                    raise ValueError("staging tree exceeds entry limit")
                if entry.is_dir(follow_symlinks=False):
                    directories += 1
                    pending.append(entry.path)
                elif entry.is_file(follow_symlinks=False):
                    files += 1
    return {"file_count": files, "directory_count": directories}


class Collector:
    def __init__(self, root, *, origin=PUBLIC_ORIGIN, timeout=5):
        self.root = Path(root)
        self.origin = origin.rstrip("/")
        self.timeout = timeout
        self.http = build_opener(ProxyHandler({}), NoRedirect())

    def ids(self, scope):
        return (*NOTES, *REPOSITORIES, *ENDPOINTS) if scope == "local" else tuple(ENDPOINTS)

    def observe(self, source_id, scope):
        endpoint = source_id in ENDPOINTS
        if source_id not in self.ids(scope):
            raise ValueError("unknown source")
        item = {"id": source_id, "scope": scope}
        try:
            if endpoint:
                label, route = ENDPOINTS[source_id]
                item.update(label=label, kind="http", url=self.origin + route)
                item["state"], item["facts"] = self._probe(item["url"])
            elif source_id in NOTES:
                label, filename, headings = NOTES[source_id]
                item.update(label=label, kind="notes")
                monitor = self.root / "themis-engineering"
                if monitor.is_symlink():
                    raise FileNotFoundError
                item.update(state="watching", facts=note_facts(
                    monitor / filename, headings, include_progress=source_id == "themis-notes-state",
                ))
            elif source_id == STAGING_ID:
                item.update(label=REPOSITORIES[source_id], kind="staging")
                item.update(state="watching", facts=staging_facts(self.root / source_id))
            else:
                item.update(label=REPOSITORIES[source_id], kind="git")
                item.update(state="watching", facts=git_facts(self.root / source_id))
            return item
        except FileNotFoundError:
            error = "missing"
        except (TimeoutError, subprocess.TimeoutExpired):
            error = "timeout"
        except (OSError, ValueError, OverflowError, http.client.HTTPException):
            error = "collection-failed"
        item.update(state="unavailable", facts={"collection_error": error})
        return item

    def _probe(self, url):
        started = time.monotonic()
        try:
            request = Request(url, headers={"User-Agent": "ThemisWatch/1.0"})
            with self.http.open(request, timeout=self.timeout) as reply:
                status = reply.status
        except HTTPError as reply:
            with reply:
                status = reply.code
        except URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise TimeoutError from None
            raise OSError from None
        # Only status and latency are needed. The response-body byte budget is zero.
        state = "healthy" if 200 <= status < 300 else "auth-required" if status == 401 else "attention"
        return state, {"status_code": status, "latency_ms": round((time.monotonic() - started) * 1000)}
