import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from watchclub.__main__ import main
from watchclub.analyst import Codex
from watchclub.collectors import Collector, REVIEWED_PROGRESS_HEADINGS
from watchclub.runner import collect_report, write_report


START = datetime(2026, 12, 3, 10, tzinfo=timezone.utc)
GIT_IDS = ("themis", "themis-corpus-repair", "themis-apex", "themis-forge")
HTTP_IDS = {"themis-homepage", "themis-health", "themis-ready"}
PRIVATE = "PRIVATE_BODY_DO_NOT_PUBLISH"


def by_id(items):
    return {item["id"]: item for item in items}


def legacy_report(evidence="themis-health"):
    return {
        "phase": "report",
        "inspections": [],
        "summary": "The public health endpoint responded.",
        "findings": [{
            "key": "endpoint-check",
            "category": "health",
            "severity": "info",
            "title": "Health endpoint responded",
            "detail": "The public health endpoint returned HTTP 200.",
            "evidence": [evidence],
            "next_action": "Review the next scheduled check.",
        }],
    }


def inspect(*ids):
    return {
        "phase": "inspect",
        "inspections": [{"source_id": source_id, "reason": "confirm-status"} for source_id in ids],
        "reviewed_source_ids": [],
        "findings": [],
    }


def report(source_id="themis-health", code="endpoint-responding", action=""):
    findings = [{"source_id": source_id, "code": code, "next_action": action}] if code else []
    return {
        "phase": "report", "inspections": [],
        "reviewed_source_ids": [source_id], "findings": findings,
    }


class TestWatcher(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name, "sources")
        self.root.mkdir()
        self.runtime = Path(self.directory.name, "runtime")
        self.responses = {"/": 200, "/api/v2/health": 200, "/api/v2/ready": 401}
        self.paths = []
        self.on_request = lambda: None
        fixture = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                fixture.paths.append(self.path)
                fixture.on_request()
                status = fixture.responses.get(self.path, 200)
                if status == "timeout":
                    time.sleep(0.3)
                    return
                self.send_response(status)
                if status == 302:
                    self.send_header("Location", "/private")
                self.end_headers()
                try:
                    self.wfile.write(PRIVATE.encode())
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def log_message(self, *_args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.collector = Collector(self.root, origin=f"http://127.0.0.1:{self.server.server_port}", timeout=0.1)

    def run_watch(self, *, scope="cloud", minutes=0, model=None, force=False, analyze=False):
        return collect_report(
            scope, self.root, self.runtime, analyze=analyze or model is not None,
            force_analysis=force, now=START + timedelta(minutes=minutes),
            collector=self.collector, model=model,
        )

    def test_public_probes_classify_200_and_401_without_reading_body(self):
        data = self.run_watch()
        sources = by_id(data["sources"])
        self.assertEqual(set(sources), HTTP_IDS)
        self.assertEqual(sources["themis-homepage"]["state"], "healthy")
        self.assertEqual(sources["themis-health"]["facts"]["status_code"], 200)
        self.assertEqual(sources["themis-ready"]["state"], "auth-required")
        self.assertEqual(sources["themis-ready"]["facts"]["status_code"], 401)
        self.assertEqual(data["watches"]["health"]["state"], "watching")
        self.assertEqual(data["findings"], [])
        self.assertNotIn(PRIVATE, json.dumps(data))
        self.assertEqual(set(self.paths), set(self.responses))
        self.assertEqual(data["schema_version"], 1)
        self.assertIsNone(data["availability"]["local_observed_at"])

    def test_5xx_finding_deduplicates_and_resolves_after_recovery(self):
        self.responses["/api/v2/health"] = 503
        first = self.run_watch()
        second = self.run_watch(minutes=15)
        self.assertEqual(first["watches"]["health"]["state"], "attention")
        finding = first["findings"][0]
        self.assertEqual(finding["evidence"], ["themis-health"])
        self.assertEqual(finding["status"], "open")
        self.assertEqual(second["activity"], first["activity"])
        self.assertEqual(second["findings"][0]["first_seen_at"], finding["first_seen_at"])
        self.assertGreater(second["findings"][0]["last_seen_at"], finding["last_seen_at"])
        self.responses["/api/v2/health"] = 200
        recovered = self.run_watch(minutes=30)
        self.assertEqual(recovered["findings"][0]["id"], finding["id"])
        self.assertEqual(recovered["findings"][0]["status"], "resolved")
        self.assertGreater(len(recovered["activity"]), len(first["activity"]))
        self.assertEqual(self.run_watch(minutes=45)["activity"], recovered["activity"])

    def test_timeout_retains_the_old_observation_and_refreshes_other_sources(self):
        first = by_id(self.run_watch()["sources"])
        self.responses["/api/v2/health"] = "timeout"
        updated = self.run_watch(minutes=15)
        sources = by_id(updated["sources"])
        health = sources["themis-health"]
        self.assertEqual(health["state"], "stale")
        self.assertEqual(health["facts"]["status_code"], 200)
        self.assertEqual(health["facts"]["collection_error"], "timeout")
        self.assertEqual(health["observed_at"], first["themis-health"]["observed_at"])
        self.assertGreater(sources["themis-homepage"]["observed_at"], first["themis-homepage"]["observed_at"])
        self.assertEqual(updated["watches"]["health"]["state"], "attention")

    def test_redirect_is_recorded_without_following_it(self):
        self.responses["/api/v2/health"] = 302
        data = self.run_watch()
        self.assertEqual(by_id(data["sources"])["themis-health"]["facts"]["status_code"], 302)
        self.assertNotIn("/private", self.paths)

    def test_missing_local_evidence_remains_visible_as_unavailable(self):
        data = self.run_watch(scope="local")
        self.assertEqual(data["watches"]["progress"]["state"], "unavailable")
        self.assertEqual(data["watches"]["engineering"]["state"], "unavailable")
        sources = by_id(data["sources"])
        self.assertEqual(sources["themis-forge"]["state"], "unavailable")
        self.assertNotIn(str(self.root), json.dumps(data))

    def test_local_repositories_and_staging_keep_five_distinct_identities(self):
        for name in GIT_IDS:
            repo = self.root / name
            repo.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
            (repo / "tracked").write_text(PRIVATE)
            subprocess.run(["git", "-C", str(repo), "add", "tracked"], check=True)
            subprocess.run([
                "git", "-C", str(repo), "-c", "user.name=Fixture Private Person",
                "-c", "user.email=fixture@example.test", "commit", "-qm", PRIVATE,
            ], check=True)
            (repo / "tracked").write_text("changed")
            (repo / "untracked-secret").write_text(PRIVATE)
        staging = self.root / "themis-corpus-repair-work"
        (staging / "private-path").mkdir(parents=True)
        (staging / "private-path" / "receipt").write_text(PRIVATE)
        (staging / "other").write_text(PRIVATE)
        data = self.run_watch(scope="local")
        sources = by_id(data["sources"])
        self.assertEqual(set(data["watches"]["engineering"]["source_ids"]), set(GIT_IDS) | {staging.name})
        for name in GIT_IDS:
            self.assertEqual(sources[name]["facts"]["branch"], "main")
            self.assertRegex(sources[name]["facts"]["head"], r"^[0-9a-f]{40}$")
            self.assertEqual(sources[name]["facts"]["status_count"], 2)
        self.assertEqual(sources[staging.name]["facts"]["file_count"], 2)
        self.assertEqual(sources[staging.name]["facts"]["directory_count"], 1)
        for private in (PRIVATE, "untracked-secret", "Fixture Private Person", "fixture@example.test", "private-path"):
            self.assertNotIn(private, json.dumps(data))

    def test_notes_share_safe_headings_and_metadata_but_never_private_text(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        (notes / "STATE.md").write_text(
            "# Project state and dependency-aware roadmap\n"
            f"{PRIVATE}\n"
            "## Dependency order and next priority\n"
            "## Approved spending budget $100\n"
            "## Secret token sk-test-private\n"
            "## [Dependency order and next priority](https://example.test/private)\n"
        )
        data = self.run_watch(scope="local")
        state = by_id(data["sources"])["themis-notes-state"]
        self.assertIn("Dependency order and next priority", state["facts"]["headings"])
        self.assertRegex(state["facts"]["sha256"], r"^[0-9a-f]{64}$")
        self.assertIn("modified_at", state["facts"])
        for private in (PRIVATE, "$100", "sk-test-private", "example.test"):
            self.assertNotIn(private, json.dumps(data))

    def test_missing_note_retains_stale_receipt_with_original_timestamp(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        receipt = notes / "STATE.md"
        receipt.write_text("# Project state and dependency-aware roadmap\n")
        first = by_id(self.run_watch(scope="local")["sources"])["themis-notes-state"]
        receipt.unlink()
        later = by_id(self.run_watch(scope="local", minutes=60)["sources"])["themis-notes-state"]
        self.assertEqual(later["state"], "stale")
        self.assertEqual(later["observed_at"], first["observed_at"])
        self.assertEqual(later["facts"]["modified_at"], first["facts"]["modified_at"])

    def test_analysis_runs_on_changes_and_has_a_six_investigation_utc_limit(self):
        calls = []
        def model(payload):
            calls.append(payload)
            return report()

        first = self.run_watch(scope="local", model=model)
        self.assertEqual(first["reasoning"]["state"], "ready")
        unchanged = self.run_watch(scope="local", model=model, minutes=15)
        self.assertEqual(unchanged["reasoning"]["last_run_at"], first["reasoning"]["last_run_at"])
        self.assertEqual(len(calls), 1)
        for attempt in range(5):
            data = self.run_watch(scope="local", minutes=30 + attempt * 15, model=model, force=True)
            self.assertEqual(data["reasoning"]["state"], "ready")
        limited = self.run_watch(scope="local", minutes=120, model=model, force=True)
        self.assertEqual(limited["reasoning"]["state"], "limited")
        self.assertEqual(len(calls), 6)
        tomorrow = self.run_watch(scope="local", minutes=24 * 60, model=model, force=True)
        self.assertEqual(tomorrow["reasoning"]["state"], "ready")
        self.assertEqual(len(calls), 7)

    def test_followup_inspects_a_known_source_and_uses_two_model_calls(self):
        calls = []
        def model(payload):
            calls.append(payload)
            return inspect("themis-health") if len(calls) == 1 else report()

        data = self.run_watch(scope="local", model=model)
        self.assertEqual(len(calls), 2)
        self.assertEqual(self.paths.count("/api/v2/health"), 2)
        self.assertEqual([item["id"] for item in calls[1]["inspections"]], ["themis-health"])
        self.assertEqual(data["reasoning"]["steps"][0]["source_id"], "themis-health")
        self.assertEqual(data["findings"][0]["origin"], "codex")
        self.assertNotIn(str(self.root), json.dumps(calls))
        self.assertNotIn(PRIVATE, json.dumps(calls))

    def test_bad_inspection_and_evidence_are_rejected_without_tool_access(self):
        cases = (
            inspect("../../private"),
            inspect("themis-unknown"),
            inspect("themis-health", "themis-ready", "themis-homepage", "themis-forge"),
            report("themis-unknown"),
            report(code="endpoint-error"),
            report(action="read /opt/nonpublic or spend 650 dollars"),
            dict(inspect("themis-health"), inspections=[{"source_id": "themis-health", "reason": "Read /opt/private"}]),
        )
        for index, response in enumerate(cases):
            with self.subTest(response=index):
                count = len(self.paths)
                data = self.run_watch(scope="local", minutes=index * 24 * 60, model=lambda _: response, force=True)
                self.assertEqual(len(self.paths) - count, 3)
                self.assertEqual(data["reasoning"]["state"], "unavailable")
                self.assertEqual(data["findings"], [])
                self.assertEqual(data["reasoning"]["steps"], [])

    def test_second_inspect_phase_fails_without_a_third_model_call(self):
        calls = []
        def model(payload):
            calls.append(payload)
            return inspect("themis-health")

        data = self.run_watch(scope="local", model=model)
        self.assertEqual(len(calls), 2)
        self.assertEqual(data["reasoning"]["state"], "unavailable")
        self.assertEqual(data["findings"], [])
        self.assertEqual(data["reasoning"]["steps"][0]["source_id"], "themis-health")

    def test_model_failure_does_not_publish_old_reasoning_as_current(self):
        first = self.run_watch(scope="local", model=lambda _: report())
        self.assertEqual(first["reasoning"]["state"], "ready")
        self.responses["/api/v2/health"] = 500

        def fail(_payload):
            raise TimeoutError(PRIVATE)

        failed = self.run_watch(scope="local", minutes=15, model=fail)
        self.assertEqual(failed["reasoning"]["state"], "unavailable")
        self.assertEqual(failed["agent"]["last_reasoned_at"], first["reasoning"]["last_run_at"])
        self.assertEqual(len([item for item in failed["findings"] if item["origin"] == "codex"]), 1)
        self.assertNotIn(PRIVATE, json.dumps(failed))
        self.assertNotIn(first["reasoning"]["summary"], failed["reasoning"]["summary"])
        self.assertEqual(self.run_watch(scope="local", minutes=30)["reasoning"]["state"], "unavailable")

    def test_changed_private_note_body_refreshes_metadata_without_reanalysis(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        state = notes / "STATE.md"
        state.write_text("# Project state and dependency-aware roadmap\n")
        first = self.run_watch(scope="local", model=lambda _: report())
        state.write_text("# Project state and dependency-aware roadmap\n" + PRIVATE)

        def unexpected(_payload):
            self.fail("private paragraph changes should not trigger analysis")

        updated = self.run_watch(scope="local", minutes=15, model=unexpected)
        before = by_id(first["sources"])["themis-notes-state"]["facts"]["sha256"]
        after = by_id(updated["sources"])["themis-notes-state"]["facts"]["sha256"]
        self.assertNotEqual(before, after)
        self.assertEqual(updated["reasoning"], first["reasoning"])
        self.assertNotIn(PRIVATE, json.dumps(updated))

    def test_cli_writes_reports_and_runtime_files_with_no_model_in_cloud_scope(self):
        output = self.runtime / "reports" / "cloud.json"
        with patch("watchclub.runner.Collector", return_value=self.collector):
            code = main([
                "collect", "--scope", "cloud", "--root", str(self.root),
                "--runtime", str(self.runtime), "--output", str(output), "--force-analysis",
            ])
        self.assertEqual(code, 0)
        self.assertEqual(set(by_id(json.loads(output.read_text())["sources"])), HTTP_IDS)
        self.assertTrue((self.runtime / "cloud.sqlite3").exists())
        self.assertTrue((self.runtime / "cloud.log").exists())
        self.assertFalse((self.runtime / "receipts").exists())

    def test_production_model_adapter_uses_stdin_and_private_receipts_with_fixture_cli(self):
        fake = Path(self.directory.name, "fixture-codex")
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "args = sys.argv[1:]\n"
            "if args == ['login', 'status']:\n"
            "    print('Logged in using ChatGPT', file=sys.stderr)\n"
            "    raise SystemExit(0)\n"
            "assert args[:7] == ['exec', '--ignore-user-config', '--ephemeral', '--skip-git-repo-check', '--sandbox', 'read-only', '--output-schema']\n"
            "assert args[-1] == '-' and args[-3] == '--output-last-message'\n"
            "assert 'GH_TOKEN' not in os.environ and 'OPENAI_API_KEY' not in os.environ\n"
            "assert pathlib.Path(args[7]).is_file()\n"
            "assert pathlib.Path.cwd().parent == pathlib.Path('/tmp')\n"
            "assert not list(pathlib.Path.cwd().iterdir())\n"
            "assert 'project_doc_max_bytes=0' in args and 'features.view_image=false' in args\n"
            "assert 'features.browser_use=false' in args and 'features.computer_use=false' in args\n"
            "assert 'features.shell_tool=false' in args and 'features.unified_exec=false' in args\n"
            "assert 'features.apps=false' in args and 'web_search=\"disabled\"' in args\n"
            "stdin = sys.stdin.read()\n"
            "assert 'themis-health' in stdin and 'PRIVATE_BODY_DO_NOT_PUBLISH' not in stdin\n"
            f"pathlib.Path(args[-2]).write_text({json.dumps(json.dumps(report()))})\n"
            f"print({PRIVATE!r})\n"
        )
        fake.chmod(0o700)
        with patch.dict(os.environ, {"GH_TOKEN": "fixture-token", "OPENAI_API_KEY": "fixture-key"}):
            data = self.run_watch(scope="local", model=Codex(self.runtime / "receipts", executable=str(fake)))
        self.assertEqual(data["reasoning"]["state"], "ready")
        self.assertNotIn(PRIVATE, json.dumps(data))
        log = self.runtime / "local.log"
        self.assertNotIn(PRIVATE, log.read_text())
        receipts = list((self.runtime / "receipts").rglob("response.json"))
        self.assertEqual(len(receipts), 1)
        self.assertEqual(receipts[0].stat().st_mode & 0o777, 0o600)
        self.assertEqual(receipts[0].parent.stat().st_mode & 0o777, 0o700)
        self.assertEqual(receipts[0].parent.parent.stat().st_mode & 0o777, 0o700)

    def test_native_api_key_login_does_not_launch_analysis(self):
        marker = Path(self.directory.name, "exec-invoked")
        fake = Path(self.directory.name, "fixture-codex")
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import pathlib, sys\n"
            "if sys.argv[1:] == ['login', 'status']:\n"
            "    print('Logged in using an API key', file=sys.stderr)\n"
            "    raise SystemExit(0)\n"
            f"pathlib.Path({str(marker)!r}).touch()\n"
            "raise SystemExit(1)\n"
        )
        fake.chmod(0o700)
        data = self.run_watch(scope="local", model=Codex(self.runtime / "receipts", executable=str(fake)))
        self.assertFalse(marker.exists())
        self.assertEqual(data["reasoning"]["state"], "unavailable")
        self.assertEqual(data["findings"], [])

    def test_model_prose_cannot_reach_the_report_or_persist_across_runs(self):
        reply = legacy_report()
        reply["summary"] = "An invoice amount was 650 dollars."
        reply["findings"][0]["detail"] = "Read the private file (/opt/customer-label)."
        first = self.run_watch(scope="local", model=lambda _: reply)
        later = self.run_watch(scope="local", minutes=15)
        for data in (first, later):
            self.assertNotIn("650 dollars", json.dumps(data))
            self.assertNotIn("/opt/customer-label", json.dumps(data))
            self.assertFalse([item for item in data["findings"] if item["origin"] == "codex"])

    def test_legacy_runtime_prose_cannot_be_republished(self):
        self.run_watch(scope="local")
        with sqlite3.connect(self.runtime / "local.sqlite3") as db:
            db.execute("PRAGMA user_version = 0")
            db.execute("INSERT INTO findings VALUES (?, ?)", ("codex-private", json.dumps({
                "id": "codex-private", "origin": "codex", "title": PRIVATE,
            })))
            db.execute("INSERT INTO activity(at, kind, message) VALUES (?, ?, ?)",
                       ("2026-12-03T09:00:00Z", "finding-opened", PRIVATE))
            db.execute("INSERT INTO sources VALUES (?, ?)", ("themis", json.dumps({
                "id": "themis", "kind": "git", "state": "watching", "scope": "local",
                "label": "Themis lineage", "observed_at": "2026-12-03T09:00:00Z",
                "facts": {"branch": PRIVATE, "head": "f" * 40, "status_count": 0},
            })))
            db.execute("INSERT INTO investigations(at, fingerprint, result) VALUES (?, ?, ?)",
                       ("2026-12-03T09:00:00Z", "legacy", json.dumps({
                           "state": "ready", "steps": [], "summary": PRIVATE,
                       })))
        data = self.run_watch(scope="local", minutes=15)
        self.assertNotIn(PRIVATE, json.dumps(data))
        source = by_id(data["sources"])["themis"]
        self.assertEqual(source["observed_at"], "2026-12-03T09:00:00Z")
        self.assertEqual(source["facts"]["head"], "f" * 40)
        self.assertEqual(source["facts"]["branch"], "withheld")
        self.assertIsNone(data["agent"]["last_reasoned_at"])

    def test_arbitrary_branch_name_is_withheld(self):
        repo = self.root / "themis"
        subprocess.run(["git", "init", "-q", "-b", "client-alpha-invoice-650-dollars", str(repo)], check=True)
        subprocess.run([
            "git", "-C", str(repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
            "commit", "--allow-empty", "-qm", "test",
        ], check=True)
        data = self.run_watch(scope="local")
        self.assertEqual(by_id(data["sources"])["themis"]["facts"]["branch"], "withheld")
        self.assertNotIn("client-alpha-invoice", json.dumps(data))

    def test_failed_analysis_retries_unchanged_evidence_after_cooldown(self):
        calls = []
        def model(_payload):
            calls.append("attempt")
            if len(calls) == 1:
                raise TimeoutError
            return report()

        self.assertEqual(self.run_watch(scope="local", model=model)["reasoning"]["state"], "unavailable")
        self.assertEqual(self.run_watch(scope="local", minutes=15, model=model)["reasoning"]["state"], "unavailable")
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.run_watch(scope="local", minutes=30, model=model)["reasoning"]["state"], "ready")
        self.assertEqual(len(calls), 2)

    def test_success_resolves_only_a_reviewed_disconfirmed_finding(self):
        def issue(data):
            return next(item for item in data["findings"] if item["origin"] == "codex")

        self.responses["/api/v2/health"] = 503
        first = self.run_watch(scope="local", model=lambda _: report(code="endpoint-error"))
        original = issue(first)
        self.assertEqual(original["status"], "open")
        self.assertEqual(original["evidence_state"], "current")
        omitted = self.run_watch(scope="local", minutes=15, model=lambda _: report(code=None), force=True)
        self.assertEqual(issue(omitted)["status"], "open")
        self.responses["/api/v2/health"] = "timeout"
        stale = self.run_watch(scope="local", minutes=30, model=lambda _: report(code=None))
        self.assertEqual(issue(stale)["status"], "open")
        self.assertEqual(issue(stale)["last_seen_at"], original["last_seen_at"])
        self.responses["/api/v2/health"] = 200
        other_only = self.run_watch(
            scope="local", minutes=45, model=lambda _: report("themis-homepage", code=None),
        )
        self.assertEqual(issue(other_only)["status"], "open")
        self.assertEqual(issue(other_only)["evidence_state"], "historical")
        self.assertEqual(issue(other_only)["last_seen_at"], original["last_seen_at"])

        def fail(_payload):
            raise TimeoutError

        failed = self.run_watch(scope="local", minutes=60, model=fail, force=True)
        self.assertEqual(issue(failed)["status"], "open")
        self.assertEqual(issue(failed)["evidence_state"], "historical")
        resolved = self.run_watch(
            scope="local", minutes=75, model=lambda _: report(code=None), force=True,
        )
        self.assertEqual(issue(resolved)["id"], original["id"])
        self.assertEqual(issue(resolved)["status"], "resolved")

    def test_historical_note_statement_keeps_date_when_file_changes(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        path = notes / "EXPERIMENTS.md"
        heading = "Actual full TS/AP live publication verified"
        path.write_text(f"## X-103 — {heading} (2 December 2026)\n")
        first = by_id(self.run_watch(scope="local")["sources"])["themis-notes-experiments"]["facts"]
        with path.open("a") as file:
            file.write("## X-120 — New unrelated entry (3 December 2026)\n")
        newer = by_id(self.run_watch(scope="local", minutes=15)["sources"])["themis-notes-experiments"]["facts"]
        self.assertNotEqual(first["sha256"], newer["sha256"])
        self.assertEqual(first["historical_headings"], [{"heading": heading, "date": "2026-12-02"}])
        self.assertEqual(newer["historical_headings"], first["historical_headings"])

    def test_bold_state_updates_expose_only_latest_reviewed_progress(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        (notes / "STATE.md").write_text(
            "# Project state and dependency-aware roadmap\n"
            "**Bombay summaries RUNNING — 7 November 2026, 12:00 IST (06:30 UTC).** Older update.\n"
            f"**Bombay summaries COMPLETE — 7 November 2026, 13:00 IST (07:30 UTC).** {PRIVATE}\n"
            "**Karnataka semantic RUNNING — 6 November 2026,21:00 UTC (7 November IST).**\n"
            "**Telangana VERIFIED — 6 November 2026, 09:00 UTC.**\n"
            "**Andhra Pradesh VERIFIED — 6 November 2026, 09:00 UTC.**\n"
            "**Bombay summaries PENDING — 8 November 2026, 13:00 IST, $650.**\n"
            "**Bombay summaries VERIFIED — 31 February 2026.**\n"
            "**An unknown workstream COMPLETE — 9 November 2026.**\n"
            "**Bombay summaries COMPLETE for client-alpha — 10 November 2026.**\n"
            "```md\n**Bombay summaries PENDING — 11 November 2026.**\n```\n"
        )
        data = self.run_watch(scope="local")
        state = by_id(data["sources"])["themis-notes-state"]
        entries = {entry["workstream"]: entry for entry in state["facts"]["progress_entries"]}
        self.assertEqual(entries, {
            "Bombay summaries": {"workstream": "Bombay summaries", "status": "complete", "event_date": "2026-11-07"},
            "Karnataka semantic": {"workstream": "Karnataka semantic", "status": "running", "event_date": "2026-11-06"},
            "Telangana": {"workstream": "Telangana", "status": "verified", "event_date": "2026-11-06"},
            "Andhra Pradesh": {"workstream": "Andhra Pradesh", "status": "verified", "event_date": "2026-11-06"},
        })
        public = json.dumps(data)
        for private in (PRIVATE, "$650", "client-alpha", "unknown workstream"):
            self.assertNotIn(private, public)

    def test_reviewed_progress_headings_match_by_digest_without_exposing_text(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        heading = "Synthetic review milestone for the fixture team"
        digest = hashlib.sha256(heading.lower().encode()).hexdigest()
        (notes / "STATE.md").write_text(
            f"**{heading} — 7 November 2026.** {PRIVATE}\n"
            f"**{heading} extra — 8 November 2026.**\n"
        )
        with patch.dict(REVIEWED_PROGRESS_HEADINGS, {digest: (("Supreme Court", "verified"),)}, clear=True):
            data = self.run_watch(scope="local")
        state = by_id(data["sources"])["themis-notes-state"]
        self.assertEqual(state["facts"]["progress_entries"], [
            {"workstream": "Supreme Court", "status": "verified", "event_date": "2026-11-07"},
        ])
        public = json.dumps(data)
        for private in (heading, PRIVATE, digest):
            self.assertNotIn(private, public)
        self.assertTrue(REVIEWED_PROGRESS_HEADINGS)
        for key in REVIEWED_PROGRESS_HEADINGS:
            self.assertRegex(key, r"^[0-9a-f]{64}$")

    def test_progress_ignores_indented_and_nested_markdown_fences(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        for fenced in (
            "  ```md\n**Themis app COMPLETE — 9 November 2026.**\n   ```",
            "  ````md\n```\n**Themis app COMPLETE — 9 November 2026.**\n  ````",
            "~~~md\n```\n~~~ trailing code\n**Themis app COMPLETE — 9 November 2026.**\n  ~~~~",
        ):
            with self.subTest(fenced=fenced):
                (notes / "STATE.md").write_text(
                    fenced + "\n**Themis app STAGED — 7 November 2026.**\n"
                )
                data = self.run_watch(scope="local")
                state = by_id(data["sources"])["themis-notes-state"]
                self.assertEqual(state["facts"]["progress_entries"], [
                    {"workstream": "Themis app", "status": "staged", "event_date": "2026-11-07"},
                ])

    def test_bold_state_updates_have_a_bounded_workstream_count(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        updates = [
            "Bombay summaries", "Bombay semantic", "Karnataka semantic", "Supreme Court",
            "Telangana", "Andhra Pradesh", "Themis app",
        ]
        (notes / "STATE.md").write_text("".join(
            f"**{workstream} RECORDED — {day} December 2026.**\n"
            for day, workstream in enumerate(updates, 1)
        ))
        state = by_id(self.run_watch(scope="local")["sources"])["themis-notes-state"]
        self.assertEqual(
            [entry["workstream"] for entry in state["facts"]["progress_entries"]],
            list(reversed(updates[1:])),
        )

    def test_analyst_reports_recorded_workstream_status_from_bold_state_updates(self):
        notes = self.root / "themis-engineering"
        notes.mkdir()
        (notes / "STATE.md").write_text(
            "**Bombay summaries COMPLETE — 7 November 2026, 13:00 IST (07:30 UTC).**\n"
            f"{PRIVATE}\n"
        )

        def model(payload):
            self.assertNotIn(PRIVATE, json.dumps(payload))
            return report(source_id="themis-notes-state", code="dated-note-evidence")

        data = self.run_watch(scope="local", model=model)
        self.assertEqual(data["reasoning"]["state"], "ready")
        finding = next(item for item in data["findings"] if item["origin"] == "codex")
        self.assertEqual(finding["evidence"], ["themis-notes-state"])
        self.assertIn("notes record Bombay summaries as complete on 2026-11-07", finding["detail"])
        self.assertIn("serving status requires independent evidence", finding["detail"])

    def test_sources_and_health_watch_use_acquisition_times(self):
        seconds = 0

        def advance_clock():
            nonlocal seconds
            seconds += 1

        self.on_request = advance_clock
        data = collect_report(
            "cloud", self.root, self.runtime, clock=lambda: START + timedelta(seconds=seconds),
            collector=self.collector,
        )
        sources = by_id(data["sources"])
        homepage = sources["themis-homepage"]["observed_at"]
        health = sources["themis-health"]["observed_at"]
        ready = sources["themis-ready"]["observed_at"]
        self.assertEqual(homepage, "2026-12-03T10:00:01Z")
        self.assertEqual(health, "2026-12-03T10:00:02Z")
        self.assertEqual(ready, "2026-12-03T10:00:03Z")
        self.assertEqual(data["watches"]["health"]["observed_at"], ready)
        self.assertEqual(data["availability"]["cloud_observed_at"], ready)
        self.assertGreaterEqual(data["generated_at"], ready)

    def test_informational_action_may_be_empty_and_mode_reports_analysis(self):
        data = self.run_watch(scope="local", model=lambda _: report(action=""))
        self.assertEqual(data["reasoning"]["state"], "ready")
        self.assertEqual(data["agent"]["mode"], "observation-and-analysis")
        self.assertEqual(data["findings"][0]["severity"], "info")
        self.assertEqual(data["findings"][0]["next_action"], "")
        self.assertEqual(self.run_watch()["agent"]["mode"], "observation-only")

    def test_cli_output_remains_inside_the_scope_lock(self):
        output = self.runtime / "cloud.json"
        def replace_locked(path, report):
            with self.assertRaisesRegex(RuntimeError, "another collection"):
                self.run_watch()
            write_report(path, report)

        with (
            patch("watchclub.runner.Collector", return_value=self.collector),
            patch("watchclub.runner.write_report", side_effect=replace_locked),
            patch("watchclub.__main__.write_report", side_effect=replace_locked, create=True),
        ):
            self.assertEqual(main([
                "collect", "--scope", "cloud", "--runtime", str(self.runtime), "--output", str(output),
            ]), 0)
        self.assertTrue(output.is_file())

    def test_rotating_log_is_json_lines_and_keeps_three_backups(self):
        self.run_watch()
        log = self.runtime / "cloud.log"
        older = json.dumps({"kind": "fixture", "padding": "x" * 1000}) + "\n"
        for run in range(1, 5):
            with log.open("a") as stream:
                stream.write(older * 2100)
            self.run_watch(minutes=run * 15)
        self.assertEqual({path.name for path in self.runtime.glob("cloud.log*")},
                         {"cloud.log", "cloud.log.1", "cloud.log.2", "cloud.log.3"})
        self.assertLess(log.stat().st_size, 2 * 1024 * 1024)
        self.assertNotIn(PRIVATE, log.read_text())
        for line in log.read_text().splitlines():
            self.assertIn("at", json.loads(line))


if __name__ == "__main__":
    unittest.main()
