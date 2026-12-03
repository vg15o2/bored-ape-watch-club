# Development work log

## 2026-12-03 — Real investigation and frontend integration

- Native Codex readiness succeeded through the existing ChatGPT sign-in. First
  real collection observed 4 project notes, 5 engineering sources and 3 HTTP targets.
- The first actual response exposed empty optional informational actions being
  rejected. Corrected validation and public rendering now use finite classifications
  and controller templates. A subsequent real investigation completed with six
  evidence-linked findings; private receipts and JSON event logs were saved.
- Review corrected failed-attempt recovery, model finding lifecycle, dated evidence,
  source acquisition timestamps and output publication ordering. Backend re-review
  at 6c2e3e2 passed; later actual-note reader regressions are separately reviewed.
- Real STATE.md uses bold dated updates. The reader now reports bounded dated
  workstream entries, including notes recording Bombay summaries complete. It
  explicitly separates those records from current serving evidence.
- Full covering verification: 40 Python tests and 10 Node tests passed. Actual
  Chrome desktop/mobile checks passed: reports/images/fonts, no horizontal overflow,
  inline details and filters, focus return and reduced motion. Follow-up checks
  confirmed literal provider HTML text and polling after cached-page restoration.
- Personal project GitHub Pages was configured for workflow publication. Public
  deployment and installed local timer activation remain pending release review.
- Runtime logs currently verified at the ignored integration runtime; installation
  uses the persistent location documented in the runbook. No production job, corpus,
  provider budget, organisation repository or existing personal homepage changed.

## 2026-12-03 — Implementation started

- Accepted visual baseline: `06-clean-cutout.png`; transparent ape PNG verified.
- Personal public repository exists; source branch is clean at `08bfa43`.
- Whole-project read-only check at 10:38 UTC: all five source locations exist;
  historical freshness warnings remain; pre-existing Git states unchanged from
  the earlier inventory. Artifact workspace now contains 267,541 files.
- Current project notes report Bombay summaries complete; this is canonical
  publication evidence and does not establish serving or semantic rollout.
- Octopus static readiness found Codex and Claude installed/configured. Codex login
  independently reports ChatGPT authentication. No provider generation has yet run
  for the new watcher.
- Next: implement persistent observations, bounded Codex investigation, then the
  live frontend and recurring deployment. Record test and deployment receipts here.

## 2026-12-03 — Persistent watcher implemented

- Added local and cloud collection, scope-specific SQLite memory and rotating logs.
  The local report preserves the five registered engineering identities alongside
  note metadata and public HTTP probes.
- Added bounded native Codex investigations with private response receipts and a
  fixed source map. Fixture verification exercised its CLI adapter with a temporary
  executable.
- RED: `python3 -m unittest discover -s tests -p 'test_watchclub.py' -v` exited 1
  before implementation because the `watchclub` package did not yet exist.
- Isolation regression: `PYTHONPATH=.:tests python3 -m unittest -v test_watchclub.TestWatcher.test_production_model_adapter_uses_stdin_and_private_receipts_with_fixture_cli`
  failed with the working directory nested under the runtime. It passed after the
  adapter moved the working directory outside the repository and home.
- Authentication regression: `PYTHONPATH=.:tests python3 -m unittest -v test_watchclub.TestWatcher.test_native_api_key_login_does_not_launch_analysis`
  failed when an API-key fixture could launch the analyst. It passed after the
  adapter began requiring native ChatGPT sign-in before model calls.
- GREEN: `python3 -m unittest discover -s tests -p 'test_watchclub.py' -v` passed 18
  tests against temporary Git repositories, local HTTP fixtures and simulated
  reasoning. The authenticated runtime check is tracked with the deployment work.

## 2026-12-03 — Watcher review fixes

- The analyst now selects evidence-backed classification, inspection and action
  codes. The collector renders reviewed public templates and migrates legacy
  model prose out of publishable memory. Arbitrary Git branch names are withheld.
- Failed attempts retry after 30 minutes within the daily cap. A successful
  investigation can resolve an earlier finding using reviewed fresh evidence
  that disconfirms it. Unconfirmed conclusions display historical evidence state.
- Dated note statements retain their dates. Source timestamps record completed
  acquisition, and the CLI holds its scope lock through output replacement.
- RED: nine review regressions failed against the earlier collector. GREEN:
  `python3 -m unittest discover -s tests -p 'test_watchclub.py' -v` passed all 27
  fixture tests. Controller verification of native reasoning and live endpoint
  behavior remains separate.

## 2026-12-03 — Dated progress from project state

- The project state collector now recognizes approved leading-bold updates and
  emits the newest bounded workstream statuses with their recorded dates.
  The existing note classification renders specific recorded progress.
- Three regressions failed before the change and passed afterward. A read-only
  check of the local project state source returned five reviewed entries,
  including Bombay summaries marked complete on 2026-12-03.

## 2026-12-03 — Project state review fixes

- Exact private heading variants now use SHA-256 lookup keys. The public
  registry and fixtures use reviewed output labels and synthetic sample text.
- The collector skips indented Markdown fences and requires a matching
  delimiter character and length before it resumes reading headings.
  Two focused regressions failed before the fixes and passed afterward.
- A read-only source check preserved all five reviewed project-state entries.
  A scan found none of the private variants in the tracked source files.

## 2026-12-03 — Integrated local release verification

- Ran the full Python suite (40 passing tests) and JavaScript suite (10 passing
  tests). Static allowlist packaging validated both real public reports.
- Actual local collection observed twelve sources; cloud collection observed
  three endpoints. Homepage and health returned 200. Readiness returned 401,
  recorded as authentication required, without claiming authenticated readiness.
- Actual native ChatGPT-authenticated Codex analysis completed and produced
  evidence-linked findings. Private execution receipts and structured logs remain
  outside tracked source. Dated project statements are distinct from live serving.
- Chrome checks at desktop 1440px and mobile 390px verified report loading,
  transparent portrait/fonts, no horizontal overflow, details/filter/focus,
  reduced motion, literal provider text, URL filtering, and cached-page restore.
- GitHub Pages workflow hosting is configured on the personal project repository.
  Public deployment and recurring local service activation remain the next gates.
