import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "scripts"))
try:
    import watch_ops as ops
except ImportError:
    ops = None

from watchclub.collectors import Collector
from watchclub.runner import collect_report


def public_report(generated_at="2026-12-03T10:00:00+00:00"):
    return {
        "schema_version": 1,
        "project": {"id": "themis", "name": "Themis"},
        "generated_at": generated_at,
        "agent": {
            "state": "watching", "mode": "observation-only", "summary": "Synthetic observation.",
            "last_reasoned_at": None, "next_check_minutes": 15,
        },
        "sources": [{
            "id": "themis-notes-state", "label": "Project state", "kind": "notes", "scope": "local",
            "state": "watching", "observed_at": generated_at,
            "facts": {
                "headings": ["Evidence registry"], "sha256": "a" * 64, "modified_at": generated_at,
                "historical_headings": [{"heading": "Evidence registry", "date": "2026-12-03"}],
                "progress_entries": [{"workstream": "Themis app", "status": "pending", "event_date": "2026-12-03"}],
            },
        }],
        "watches": {"health": {
            "state": "watching", "observed_at": generated_at, "summary": "Synthetic health check.", "source_ids": [],
        }},
        "findings": [],
        "activity": [],
        "reasoning": {"state": "idle", "provider": "codex-chatgpt", "last_run_at": None, "summary": "", "steps": []},
        "availability": {"local_observed_at": generated_at, "cloud_observed_at": None, "local_requires_laptop": True},
    }


class GitHubContents:
    def __init__(self, conflicts=0, content=None, conflict_content=None):
        self.content = content
        self.sha = "first"
        self.conflicts = conflicts
        self.conflict_content = conflict_content or json.dumps(public_report("2026-12-03T09:55:00Z")).encode()
        self.requests = []
        self.writes = 0

    def __call__(self, command, **kwargs):
        assert command[:2] == ["gh", "api"]
        assert "repos/vg15o2/bored-ape-watch-club/contents/data/local.json" in command
        method = command[command.index("--method") + 1]
        self.requests.append(method)
        if method == "GET":
            assert command[command.index("--raw-field") + 1] == "ref=main"
            if self.content is None:
                return subprocess.CompletedProcess(command, 1, "", "HTTP 404")
            body = {"sha": self.sha, "content": base64.b64encode(self.content).decode()}
            return subprocess.CompletedProcess(command, 0, json.dumps(body), "")
        payload = json.loads(kwargs["input"])
        if self.conflicts:
            self.conflicts -= 1
            self.content = self.conflict_content
            self.sha = "changed-by-another-run"
            return subprocess.CompletedProcess(command, 1, "", "HTTP 409")
        assert payload.get("sha") == (self.sha if self.content is not None else None)
        self.content = base64.b64decode(payload["content"])
        self.sha = "saved"
        self.writes += 1
        return subprocess.CompletedProcess(command, 0, '{"commit":{"sha":"saved"}}', "")


class OperationsTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(ops, "Operations helpers are not implemented yet")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name) / "project"
        self.project.mkdir()

    def make_site(self):
        for name in ["index.html", "styles.css", "app.js", "club-scene.js", "club-world.js"]:
            (self.project / name).write_text("public website")
        (self.project / "assets/images").mkdir(parents=True)
        (self.project / "assets/images/themis-cutout.png").write_bytes(b"public image")
        (self.project / "assets/fonts").mkdir()
        for name in ["club-display.woff2", "club-text.woff2", "montserrat-OFL.txt", "inter-OFL.txt"]:
            (self.project / "assets/fonts" / name).write_bytes(b"public font asset")
        (self.project / "assets/vendor/three").mkdir(parents=True)
        for name in ["three.module.js", "three.core.js", "OrbitControls.js", "LICENSE"]:
            (self.project / "assets/vendor/three" / name).write_bytes(b"public licensed library")
        (self.project / "data").mkdir()
        (self.project / "data/local.json").write_text(json.dumps(public_report()))

    def test_site_contains_only_explicit_public_assets(self):
        self.make_site()
        (self.project / ".env").write_text("PRIVATE_CREDENTIAL")
        (self.project / "data/raw-private.json").write_text('{"private":"PRIVATE_CREDENTIAL"}')
        output = ops.build_site(self.project)
        files = {str(p.relative_to(output)) for p in output.rglob("*") if p.is_file()}
        self.assertEqual(files, {"index.html", "styles.css", "app.js", "club-scene.js", "club-world.js", "assets/images/themis-cutout.png", "assets/fonts/club-display.woff2", "assets/fonts/club-text.woff2", "assets/fonts/montserrat-OFL.txt", "assets/fonts/inter-OFL.txt", "assets/vendor/three/three.module.js", "assets/vendor/three/three.core.js", "assets/vendor/three/OrbitControls.js", "assets/vendor/three/LICENSE", "data/local.json", ".nojekyll"})
        self.assertFalse(any(b"PRIVATE_CREDENTIAL" in p.read_bytes() for p in output.rglob("*") if p.is_file()))

    def test_symlink_cannot_smuggle_private_asset_into_site(self):
        self.make_site()
        asset = self.project / "assets/images/themis-cutout.png"
        asset.unlink()
        private = Path(self.temp.name) / "secret.txt"
        private.write_text("PRIVATE_CREDENTIAL")
        asset.symlink_to(private)
        with self.assertRaises(ValueError):
            ops.build_site(self.project)

    def test_private_content_is_rejected_before_publication(self):
        for private in ["/home/user/private/file.txt", "(/opt/private/file.txt)", "ghp_123456789012345678901234", "$12.34", "Invoice amount: 120 dollars", "sk-secretcredentials123456"]:
            report = public_report()
            report["agent"]["summary"] = private
            with self.subTest(private=private), self.assertRaises(ValueError):
                ops.encode_report(report)

    def test_nested_fields_and_malformed_values_are_rejected_before_transport(self):
        changes = [
            (("sources", 0, "facts", "note_body"), "synthetic unapproved note text"),
            (("sources", 0, "facts", "status_code"), 200),
            (("sources", 0, "facts", "historical_headings", 0, "note_body"), "synthetic note text"),
            (("sources", 0, "facts", "progress_entries", 0, "note_body"), "synthetic note text"),
            (("sources", 0, "facts", "progress_entries", 0, "status"), "arbitrary text"),
            (("sources", 0, "facts", "historical_headings", 0, "date"), "2026-02-30"),
            (("sources", 0, "facts", "headings"), ["Unregistered synthetic heading"]),
            (("sources", 0, "facts", "sha256"), "not a digest"),
            (("agent", "next_check_minutes"), True),
            (("watches", "health", "state"), "unknown"),
            (("reasoning", "steps"), [{"tool": "inspect", "source_id": "themis-notes-state", "reason": "synthetic", "extra": ""}]),
            (("availability", "local_observed_at"), "2026-12-03T10:00:00"),
            (("activity",), [{"id": "synthetic-1", "at": "2026-12-03T10:00:00Z",
                              "kind": "finding-opened", "message": {"text": "synthetic text"}}]),
            (("schema_version",), True),
        ]
        for path, value in changes:
            report = public_report()
            parent = report
            for key in path[:-1]:
                parent = parent[key]
            parent[path[-1]] = value
            remote = GitHubContents()
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    ops.publish_report(report, run=remote)
                self.assertEqual(remote.requests, [])

    def test_invalid_report_is_not_packaged(self):
        self.make_site()
        (self.project / "data/local.json").write_text('{"not":"a watch report"}')
        with self.assertRaises(ValueError):
            ops.build_site(self.project)

    def test_collector_outage_and_failed_inspection_remain_publishable(self):
        root = self.project / "synthetic-monitored"
        notes = root / "themis-engineering"
        notes.mkdir(parents=True)
        state = notes / "STATE.md"
        state.write_text("# Evidence registry\n")
        runtime = self.project / "runtime"
        collector = Collector(root)
        first = datetime(2026, 12, 3, 10, tzinfo=timezone.utc)
        second = first.replace(minute=15)

        def model(payload):
            if payload["followup"]:
                raise ValueError("synthetic unavailable model")
            return {
                "phase": "inspect", "reviewed_source_ids": [], "findings": [],
                "inspections": [{"source_id": "themis-notes-state", "reason": "check-missing-evidence"}],
            }

        with patch.object(collector, "_probe", return_value=("healthy", {"status_code": 200, "latency_ms": 5})):
            collect_report("local", root, runtime, now=first, collector=collector)
        state.unlink()
        with patch.object(collector, "_probe", side_effect=TimeoutError):
            report = collect_report("local", root, runtime, now=second, collector=collector, analyze=True, model=model)

        encoded = json.loads(ops.encode_report(report))
        self.assertEqual(encoded, report)
        sources = {item["id"]: item for item in encoded["sources"]}
        self.assertEqual(sources["themis-notes-readme"]["facts"], {"collection_error": "missing"})
        self.assertEqual(sources["themis-notes-state"]["observed_at"], "2026-12-03T10:00:00Z")
        self.assertEqual(sources["themis-notes-state"]["state"], "stale")
        self.assertEqual(sources["themis-notes-state"]["facts"]["headings"], ["Evidence registry"])
        self.assertEqual(sources["themis-health"]["facts"], {
            "collection_error": "timeout", "status_code": 200, "latency_ms": 5,
        })
        self.assertEqual(encoded["reasoning"]["state"], "unavailable")
        self.assertEqual(encoded["reasoning"]["steps"][0]["source_id"], "themis-notes-state")

    def test_publisher_saves_only_public_report_and_is_idempotent(self):
        remote = GitHubContents()
        self.assertTrue(ops.publish_report(public_report(), run=remote))
        self.assertFalse(ops.publish_report(public_report(), run=remote))
        self.assertEqual(json.loads(remote.content)["project"]["id"], "themis")
        self.assertEqual(remote.writes, 1)

    def test_publisher_recovers_after_concurrent_commit(self):
        remote = GitHubContents(conflicts=1)
        self.assertTrue(ops.publish_report(public_report(), run=remote))
        self.assertEqual(json.loads(remote.content)["schema_version"], 1)
        self.assertEqual(remote.writes, 1)

    def test_publisher_stops_after_bounded_conflicts(self):
        with self.assertRaises(RuntimeError):
            ops.publish_report(public_report(), run=GitHubContents(conflicts=99))

    def test_delayed_publication_preserves_newer_remote_report(self):
        newer = json.dumps(public_report("2026-12-03T10:01:00Z")).encode()
        remote = GitHubContents(content=newer)
        self.assertFalse(ops.publish_report(public_report(), run=remote))
        self.assertEqual(remote.requests, ["GET"])
        self.assertEqual(remote.content, newer)

    def test_retry_reads_timestamp_again_and_preserves_newer_remote_report(self):
        newer = json.dumps(public_report("2026-12-03T10:00:00.5Z")).encode()
        remote = GitHubContents(conflicts=1, conflict_content=newer)
        self.assertFalse(ops.publish_report(public_report(), run=remote))
        self.assertEqual(remote.requests, ["GET", "PUT", "GET"])
        self.assertEqual(remote.content, newer)

    def test_malformed_remote_generation_time_blocks_writes(self):
        current = json.dumps(public_report("2026-12-03T10:00:00-01:00")).encode()
        remote = GitHubContents(content=current)
        with self.assertRaises(RuntimeError):
            ops.publish_report(public_report(), run=remote)
        self.assertEqual(remote.requests, ["GET"])

    def test_service_installation_writes_only_two_named_user_units(self):
        unit_dir = Path(self.temp.name) / "units"
        paths = ops.install_units(self.project, Path("/monitored/sources"), Path("/private/runtime"), unit_dir)
        self.assertEqual({p.name for p in paths}, {"bored-ape-watch-club.service", "bored-ape-watch-club.timer"})
        self.assertEqual({p.name for p in unit_dir.iterdir()}, {"bored-ape-watch-club.service", "bored-ape-watch-club.timer"})
        service = (unit_dir / "bored-ape-watch-club.service").read_text()
        self.assertIn(str(self.project / "scripts/run-local.py"), service)
        self.assertIn("/monitored/sources", service)
        self.assertIn("/private/runtime", service)
        self.assertNotIn("sudo", service)

    @unittest.skipUnless(shutil.which("systemd-analyze"), "systemd-analyze is unavailable")
    def test_systemd_can_load_rendered_service_and_timer(self):
        paths = ops.install_units(self.project / "space dir", "/monitored/sources", "/private/runtime",
                                  Path(self.temp.name) / "temp units")
        check = subprocess.run(["systemd-analyze", "--user", "verify", *paths], capture_output=True, text=True,
                               env={**os.environ, "XDG_RUNTIME_DIR": self.temp.name})
        self.assertEqual(check.returncode, 0, check.stderr)

    def run_workflow_step(self, name, env):
        workflow = (PROJECT / ".github/workflows/watch-and-pages.yml").read_text()
        match = re.search(rf"^      - name: {re.escape(name)}\n        run: \|\n((?: {{10}}.*\n)+)", workflow, re.M)
        self.assertIsNotNone(match, f"Missing workflow step {name}")
        return subprocess.run(["bash", "-e", "-c", textwrap.dedent(match[1])], cwd=self.project,
                              env={**os.environ, **env}, capture_output=True, text=True)

    def test_actions_confines_push_schedule_and_dispatch_to_personal_main(self):
        workflow = (PROJECT / ".github/workflows/watch-and-pages.yml").read_text()
        self.assertIn("  watch-and-deploy:\n    if: ${{ github.repository == 'vg15o2/bored-ape-watch-club' && github.ref == 'refs/heads/main' }}", workflow)
        self.assertRegex(workflow, r"uses: actions/checkout@[^\n]+\n        with:\n          ref: refs/heads/main\n")
        repository = "vg15o2/bored-ape-watch-club"
        for event, repo, ref, allowed in [
            ("push", repository, "refs/heads/main", True),
            ("schedule", repository, "refs/heads/main", True),
            ("workflow_dispatch", repository, "refs/heads/main", True),
            ("workflow_dispatch", repository, "refs/heads/release", False),
            ("workflow_dispatch", repository, "refs/heads/Main", False),
            ("workflow_dispatch", repository, "refs/tags/main", False),
            ("schedule", "example/bored-ape-watch-club", "refs/heads/main", False),
        ]:
            with self.subTest(event=event, repo=repo, ref=ref):
                check = self.run_workflow_step("Verify personal main context", {
                    "GITHUB_EVENT_NAME": event, "GITHUB_REPOSITORY": repo, "GITHUB_REF": ref,
                })
                self.assertEqual(check.returncode == 0, allowed)

    def make_actions_workspace(self):
        self.make_site()
        sources = self.project / "scripts"
        sources.mkdir()
        for name in ("build-site.py", "watch_ops.py"):
            shutil.copyfile(PROJECT / "scripts" / name, sources / name)
        shutil.copytree(PROJECT / "watchclub", self.project / "watchclub", ignore=shutil.ignore_patterns("__pycache__"))
        (self.project / "next-local.json").write_text(json.dumps(public_report("2026-12-03T11:00:00Z")))
        binaries = Path(self.temp.name) / "bin"
        binaries.mkdir()
        git = binaries / "git"
        git.write_text("""#!/bin/sh
set -e
printf '%s\n' "$1" >> git-operations
case "$1" in
  add) cp data/cloud.json staged-cloud.json ;;
  diff) exit 1 ;;
  pull) cp next-local.json data/local.json ;;
  rev-parse) printf '%s\n' "$2" ;;
esac
""")
        git.chmod(0o755)
        return {"PATH": str(binaries) + os.pathsep + os.environ["PATH"]}

    def test_actions_rejects_invalid_cloud_report_before_staging(self):
        env = self.make_actions_workspace()
        invalid = public_report()
        invalid["sources"][0]["facts"]["note_body"] = "synthetic unapproved text"
        (self.project / "data/cloud.json").write_text(json.dumps(invalid))
        step = self.run_workflow_step("Keep the public report for the next observation", env)
        self.assertNotEqual(step.returncode, 0)
        self.assertFalse((self.project / "staged-cloud.json").exists())
        self.assertFalse((self.project / "git-operations").exists())

    def test_actions_stages_validated_bytes_and_rebuilds_after_rebase(self):
        env = self.make_actions_workspace()
        (self.project / "data/cloud.json").write_text(json.dumps(public_report()))
        step = self.run_workflow_step("Keep the public report for the next observation", env)
        self.assertEqual(step.returncode, 0, step.stderr)
        artifact = self.project / "_site" / "data"
        self.assertTrue((artifact / "local.json").is_file(), "Missing site rebuilt from rebased reports")
        self.assertEqual((artifact / "local.json").read_bytes(), ops.encode_report(public_report("2026-12-03T11:00:00Z")))
        self.assertEqual((self.project / "staged-cloud.json").read_bytes(), (artifact / "cloud.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
