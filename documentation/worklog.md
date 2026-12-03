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

## 2026-12-03 — First live release and recurring monitoring

- Final operations review found and fixed an invalid systemd working directory,
  unapproved nested report fields, cloud validation after publication, missing
  personal-repository/main guards, and delayed report overwrite. Regressions were
  observed failing, then all 49 Python and 10 JavaScript tests passed. Temporary
  rendered units passed real systemd validation; a shallow Git simulation verified
  concurrent local updates survive the cloud report rebase and build.
- Squashed the reviewed implementation onto personal `main` as `f802057` and pushed
  only that branch. Re-ran the full suites and static build on the integrated tree.
  No feature history was published. Source Themis repositories remained read-only.
- Preserved SQLite memory, four investigation reservations, logs, and four private
  receipt files into `~/.local/state/bored-ape-watch-club/` before activation.
  Directories are private (0700), files private (0600); no credentials were moved.
- Installed `bored-ape-watch-club.service` and `.timer` from the stable main checkout.
  The timer is enabled and active. Its first invoked cycle returned `Result=success`
  and exit 0, collected twelve sources, and completed native reasoning at 11:57 UTC.
  GitHub Contents API readback matched the canonical local report byte for byte
  (`generated_at: 2026-12-03T11:57:38Z`).
- [Initial GitHub Actions deployment](https://github.com/vg15o2/bored-ape-watch-club/actions/runs/47100854816)
  succeeded. The workflow's cloud schedule is registered at minutes 07/22/37/52;
  local checks are scheduled at 00/15/30/45 with up to 30 seconds of jitter.
- Verified the public page, scripts, stylesheet, transparent portrait, both fonts,
  and local/cloud JSON returned HTTP 200. Public reports contained twelve local
  and three cloud sources. Opened the live site in the user's browser.
- Ran `python3 tests/browser_smoke.py --cdp-port 9228 --url https://vg15o2.github.io/bored-ape-watch-club/`
  against a fresh isolated Chrome target. Desktop 1440px and mobile 390px passed:
  live watch loading, portrait/fonts, no horizontal overflow, details/filter/focus,
  reduced motion, literal provider text, unsafe URL rejection, and restored polling.
- Documentation now leads with the live site and records operating commands and
  log paths. Local collection/reasoning still require the laptop and sign-ins;
  cloud HTTP checks run independently. UI/UX remains open to ongoing iteration.

## 2026-12-03 — Navigable 3D clubhouse upgrade

- User rejected the static landing experience and requested a minimal BAYC-inspired
  office club with genuine 3D navigation, an animated ape per project, and future
  rooms under construction. They selected dollhouse orbit/zoom/room navigation.
  This supersedes the former portrait comp and uses a code-led runtime surface.
- Added an original procedural three-room club with a furnished Themis office,
  articulated ape, construction scaffolding/barriers, warm timber and olive palette.
  Self-hosted pinned Three.js 0.187.0 and its MIT license; no external runtime CDN.
- Integrated orbit, zoom, room camera moves, keyboard/touch controls, pause,
  reduced motion and lifecycle handling. Themis retains real findings and source
  evidence; the construction rooms do not invent active projects or agents.
- Initial real WebGL desktop/mobile inspection verified navigation and evidence.
  One correction batch fixed paused-clock accounting, close-office text contrast,
  mobile label overlap/empty space, and report-state indicator/fallback behavior.
- Existing watcher service, schedules, runtime memory and Themis sources are outside
  this UI change. Final review, documentation and deployed verification follow.
- Final gesture review reproduced pinch-release and out-and-back false picks with
  trusted Chrome touch input. The correction tracks every pointer and rejects the
  entire gesture once it moves or becomes multi-touch. A direct canvas tap enters
  Themis, a pinch zooms without selecting, and an out-and-back drag rotates without
  selecting. Mobile instructions now say Pinch to zoom. Final review: ship.
- Final source verification: 49 Python and 14 Node tests passed, plus real WebGL
  desktop/mobile behavior, trusted touch regression, context-loss fallback/retry,
  and lifecycle checks. Source whitespace checks exclude untouched upstream vendor
  formatting. Both design artifacts describe the implemented 3D world and 15 type roles.
- User accepts this as a first spatial prototype and has a higher premium visual
  bar for a later pass. Current priority shifts to agent monitoring/reasoning/project
  workflows after this deployment; further 3D polish is explicitly deferred.

## 2026-12-03 — Pages artifact discovery and rerun recovery

- The first 3D run passed all tests/build/upload, then Pages discovered zero artifacts
  immediately after upload. A later API read found the uploaded artifact. A failed-job
  rerun uploaded another copy and Pages then rejected two identically named artifacts.
- Split build/upload and deployment into dependent jobs, with a bounded discovery
  settling delay. Artifact names include run and attempt; deployment consumes the
  completed build job's exact output, including when only deployment is retried.
- References: [artifact discovery issue](https://github.com/actions/deploy-pages/issues/451)
  and [GitHub's build/deploy dependency guidance](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages#linking-separate-build-and-deploy-jobs).
