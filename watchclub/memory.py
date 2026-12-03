"""Persist independent observations, finding history, and reasoning receipts."""

from contextlib import contextmanager
import fcntl
import hashlib
import json
import logging
from logging.handlers import RotatingFileHandler
import os
import sqlite3

from .collectors import ENDPOINTS, public_branch


LOG_BYTES = 2 * 1024 * 1024
REPORT_HISTORY = 30
DAILY_INVESTIGATIONS = 6


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)


def fingerprint(sources):
    semantic = []
    for source in sources:
        facts = {
            key: value for key, value in source["facts"].items()
            if key not in {"latency_ms", "sha256", "modified_at", "committed_at"}
        }
        semantic.append((source["id"], source["state"], facts))
    return hashlib.sha256(encode(semantic).encode()).hexdigest()


def private_file(path):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(fd, 0o600)
    finally:
        os.close(fd)


@contextmanager
def run_lock(runtime, scope):
    runtime.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = runtime / f"{scope}.lock"
    private_file(path)
    with path.open("r+") as file:
        try:
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("another collection is running for this scope") from None
        yield


class RuntimeLog:
    def __init__(self, runtime, scope):
        self.path = runtime / f"{scope}.log"
        private_file(self.path)
        self.handler = RotatingFileHandler(self.path, maxBytes=LOG_BYTES, backupCount=3, encoding="utf-8")
        self.logger = logging.Logger("watchclub")
        self.logger.addHandler(self.handler)

    def event(self, at, kind, status, duration_ms, source_ids):
        self.logger.info(encode({
            "at": at, "kind": kind, "status": status,
            "duration_ms": duration_ms, "source_ids": list(source_ids),
        }))
        # The standard rotating handler uses the process umask on new files.
        if self.path.stat().st_mode & 0o077:
            private_file(self.path)

    def close(self):
        self.handler.close()


@contextmanager
def open_memory(path):
    private_file(path)
    connection = sqlite3.connect(path)
    try:
        yield Memory(connection)
    finally:
        connection.close()


class Memory:
    def __init__(self, db):
        self.db = db
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS sources (
                id TEXT PRIMARY KEY, snapshot TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS findings (
                id TEXT PRIMARY KEY, snapshot TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS activity (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                at TEXT NOT NULL, kind TEXT NOT NULL, message TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS investigations (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                at TEXT NOT NULL, fingerprint TEXT NOT NULL, result TEXT NOT NULL
            );
        """)

        if self.db.execute("PRAGMA user_version").fetchone()[0] == 0:
            self._migrate_legacy_public_snapshots()

    def _migrate_legacy_public_snapshots(self):
        # Older runtimes allowed model prose. Keep reservations and known rule
        # history, but prevent old prose and branch names from being republished.
        rule_messages = tuple(f"{label} needs attention" for label, _ in ENDPOINTS.values())
        legacy_result = {"state": "unavailable", "summary": "Earlier investigation needs a new review.", "steps": []}
        with self.db:
            self.db.execute("DELETE FROM findings WHERE json_extract(snapshot, '$.origin') = 'codex'")
            self.db.execute("DELETE FROM activity WHERE message NOT IN (?, ?, ?)", rule_messages)
            self.db.execute("UPDATE investigations SET result = ?", (encode(legacy_result),))
            for identifier, raw in self.db.execute(
                "SELECT id, snapshot FROM sources WHERE json_extract(snapshot, '$.kind') = 'git'"
            ).fetchall():
                source = json.loads(raw)
                source["facts"]["branch"] = public_branch(source["facts"].get("branch"))
                self.db.execute("UPDATE sources SET snapshot = ? WHERE id = ?", (encode(source), identifier))
            self.db.execute("PRAGMA user_version = 1")

    def retain_sources(self, observations):
        sources = []
        with self.db:
            for current in observations:
                if current["state"] == "unavailable":
                    row = self.db.execute("SELECT snapshot FROM sources WHERE id = ?", (current["id"],)).fetchone()
                    if row:
                        previous = json.loads(row[0])
                        previous["state"] = "stale"
                        previous["facts"].update(current["facts"])
                        current = previous
                else:
                    self.db.execute(
                        "INSERT OR REPLACE INTO sources VALUES (?, ?)", (current["id"], encode(current)),
                    )
                sources.append(current)
        return sources

    def _get_finding(self, finding_id):
        row = self.db.execute("SELECT snapshot FROM findings WHERE id = ?", (finding_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def _save_finding(self, finding):
        self.db.execute("INSERT OR REPLACE INTO findings VALUES (?, ?)", (finding["id"], encode(finding)))

    def _activity(self, at, kind, message):
        self.db.execute("INSERT INTO activity(at, kind, message) VALUES (?, ?, ?)", (at, kind, message))

    def upsert_finding(self, finding, at):
        previous = self._get_finding(finding["id"])
        finding = {
            **finding, "first_seen_at": previous["first_seen_at"] if previous else at,
            "last_seen_at": at, "status": "open",
        }
        if not previous or previous["status"] == "resolved":
            self._activity(at, "finding-opened", finding["title"])
        elif any(
            previous[key] != value for key, value in finding.items()
            if key not in {"first_seen_at", "last_seen_at"}
        ):
            self._activity(at, "finding-updated", finding["title"])
        self._save_finding(finding)

    def resolve_finding(self, finding_id, at):
        previous = self._get_finding(finding_id)
        if previous and previous["status"] == "open":
            previous.update(status="resolved", last_seen_at=at)
            self._save_finding(previous)
            self._activity(at, "finding-resolved", previous["title"])

    def findings(self, current_findings):
        rows = self.db.execute("""
            SELECT snapshot FROM findings
            ORDER BY json_extract(snapshot, '$.last_seen_at') DESC, id
            LIMIT ?
        """, (REPORT_HISTORY,))
        findings = []
        for row in rows:
            finding = json.loads(row[0])
            if finding["origin"] == "codex":
                finding.pop("classification", None)
                finding["evidence_state"] = "current" if finding["id"] in current_findings else "historical"
            findings.append(finding)
        return findings

    def open_codex_findings(self):
        rows = self.db.execute("""
            SELECT snapshot FROM findings
            WHERE json_extract(snapshot, '$.origin') = 'codex'
            AND json_extract(snapshot, '$.status') = 'open'
            ORDER BY id
        """)
        return [json.loads(row[0]) for row in rows]

    def activity(self, scope):
        rows = self.db.execute(
            "SELECT seq, at, kind, message FROM activity ORDER BY seq DESC LIMIT ?", (REPORT_HISTORY,),
        )
        return [
            {"id": f"{scope}-finding-activity-{seq}", "at": at, "kind": kind, "message": message}
            for seq, at, kind, message in rows
        ]

    def latest_investigation(self, semantic=None, *, successful=False):
        conditions = []
        values = []
        if semantic is not None:
            conditions.append("fingerprint = ?")
            values.append(semantic)
        if successful:
            conditions.append("json_extract(result, '$.state') = 'ready'")
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        row = self.db.execute(
            "SELECT at, fingerprint, result FROM investigations" + where + " ORDER BY seq DESC LIMIT 1", values,
        ).fetchone()
        if row:
            at, recorded_semantic, result = row
            return {"at": at, "fingerprint": recorded_semantic, **json.loads(result)}
        return None

    def reserve_investigation(self, at, semantic):
        day = at[:10]
        counted = self.db.execute(
            "SELECT count(*) FROM investigations WHERE substr(at, 1, 10) = ?", (day,),
        ).fetchone()[0]
        if counted >= DAILY_INVESTIGATIONS:
            return None
        # Count an attempt before launching the CLI, including runs interrupted by restart.
        pending = {"state": "unavailable", "summary": "Investigation ended without a complete result.", "steps": []}
        with self.db:
            return self.db.execute(
                "INSERT INTO investigations(at, fingerprint, result) VALUES (?, ?, ?)",
                (at, semantic, encode(pending)),
            ).lastrowid

    def finish_investigation(self, receipt, semantic, result, findings, resolved, at):
        with self.db:
            for finding_id in resolved:
                self.resolve_finding(finding_id, at)
            for finding in findings:
                self.upsert_finding(finding, at)
            self.db.execute(
                "UPDATE investigations SET fingerprint = ?, result = ? WHERE seq = ?",
                (semantic, encode(result), receipt),
            )
