# Themis Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement task-by-task.

**Goal:** Run one evidence-linked Themis agent with persistent memory, logs, a live
GitHub Pages page, and recurring local/cloud observations.

**Architecture:** Three bounded collectors feed persistent memory and a Codex
investigation loop. Local/cloud JSON reports merge in a static frontend. Sources
remain read-only; observations keep working when reasoning is unavailable.

**Tech Stack:** Python 3 standard library, authenticated native Codex/gh CLI, static
HTML/CSS/JavaScript, GitHub Actions/Pages, user-level systemd timer.

**Spec:** `documentation/architecture.md`, `PRODUCT.md`, `DESIGN.md` and
`docs/superpowers/specs/2026-12-03-watch-club-design.md`.

## Global Constraints

- All new GitHub operations target personal repository `vg15o2/bored-ape-watch-club`.
- Publish only bounded approved status summaries; no raw private notes, financial
  data, traces, absolute local paths, credentials, or auth material in public reports.
- Preserve all five Themis source identities and separate staged, local, remote,
  historical, and live evidence. Source repositories and jobs are read-only.
- Report contract is exactly `documentation/architecture.md`, version 1.
- Use the accepted `06-clean-cutout.png` composition and transparent ape asset.
- No paid API-provider fallback or credential export. Native Codex uses local sign-in.
- Runtime logs are JSON lines with UTC timestamps, 2 MiB rotation, 3 backups.
- Each watch keeps its own observed time; freshness cutoff is 45 minutes.
- Collection every 15 minutes; reasoning only on meaningful changes, maximum 6
  investigations/day, 2 calls/investigation, 90 seconds/call, 3 known inspections.
- Keep documentation and work log current, with real verification results.

## Task 1: Persistent watcher and bounded analyst

**Files:** Create `watchclub/__init__.py`, `watchclub/collectors.py`,
`watchclub/memory.py`, `watchclub/analyst.py`, `watchclub/runner.py`,
`watchclub/__main__.py`, `watchclub/analyst.schema.json`, `tests/test_watchclub.py`.
Create `documentation/collector.md` and update `documentation/worklog.md`.

**Consumes:** Public report contract above, existing local monitor at
`/home/vaishnavi/mikeross/themis-engineering`, registered sources beneath its parent.
**Produces:** CLI `python3 -m watchclub collect --scope local|cloud --output PATH`
with optional `--root PATH --runtime PATH --analyze --force-analysis`; JSON report
to output, SQLite memory and rotating log under the runtime directory.

- [ ] Write behavioral tests for HTTP 200/401/5xx/timeout, missing local sources,
  note-heading redaction, no private body leakage, five distinct identities,
  unchanged-result deduplication, resolved health finding, log rotation, daily
  reasoning limit, invalid/unknown inspection ID, model failure and stale receipts.
- [ ] Observe the new-feature tests fail; use controlled temporary directories and
  local HTTP server fixtures, never real production or paid model calls in tests.
- [ ] Implement bounded collectors. Notes expose selected nonfinancial headings,
  their source hashes and modification times, not raw paragraph bodies. Git exposes
  branch/HEAD/status count and bounded commit metadata, never file contents. The
  staging workspace exposes metadata counts only. Public probes allow only the
  documented homepage, `/api/v2/health`, and `/api/v2/ready`; 401 is auth-required,
  not healthy or a service outage. Set timeouts and response-byte limits.
- [ ] Implement SQLite memory and structured logger. Semantic fingerprints omit
  latency/timestamp noise; unchanged runs do not create duplicate finding activity.
  Preserve prior independent observations on source failure and mark them stale/error.
- [ ] Implement Codex analyst. `codex exec --ignore-user-config --ephemeral
  --skip-git-repo-check --sandbox read-only --output-schema SCHEMA
  --output-last-message FILE -` receives only public observations via stdin.
  Valid phases are inspect/report; inspect IDs resolve through a fixed source map.
  Allow one bounded follow-up round and validate evidence references/field lengths.
  Failed reasoning cannot create findings or claim completion. Retain runtime
  receipts privately and log only status, duration, and source IDs.
- [ ] Expose the CLI, run the covering suite, self-review, commit only Task 1 files,
  and write exact verification commands/results into the task report and work log.

## Task 2: Functional page in the approved visual direction

**Files:** Create `index.html`, `styles.css`, `app.js`, `tests/report.test.mjs`.
Use `assets/images/themis-cutout.png`. Update documentation work log.

**Consumes:** `data/local.json` and `data/cloud.json` report-contract version 1.
**Produces:** Buildless static page with three watch states, finding details,
source evidence and activity. Relative URLs must work under the repository subpath.

- [ ] Write meaningful report-merge tests proving a new cloud health report cannot
  refresh old local progress, missing sources are distinct from no findings,
  timestamps expire after 45 minutes, and provider content stays text-only.
- [ ] Implement semantic, keyboard-accessible page matching the approved composition:
  small masthead, large Themis title, three watch rows, transparent ape, Open Themis,
  quiet activity region. Details use an accessible dialog with category selection;
  no repeated illustrated scenes or dashboard clutter. No fabricated counts/statuses.
- [ ] Load reports independently, preserve retained stale data on fetch errors,
  merge each watch/source by observed time, display timestamps and reasoning scope,
  refresh without claiming a collector ran. Respect reduced motion and mobile.
- [ ] Run node behavioral tests and browser interaction/desktop/mobile checks;
  record screenshots and results. Commit only Task 2 files and write task report.

## Task 3: Recurring operations, publication, and documentation

**Files:** Create `scripts/publish-local.py`, `scripts/install-local-service.py`,
`scripts/build-site.py`, `.github/workflows/watch-and-pages.yml`, initial `data/`,
and `documentation/runbook.md`. Update README and documentation work log.

**Consumes:** Collector CLI and static page from Tasks 1/2, existing personal gh auth.
**Produces:** Verified local timer, GitHub Actions schedule, bounded static artifact,
and public project-site deployment at the user's personal github.io domain.

- [ ] Test source packaging excludes runtime/notes/secrets, publisher compare-and-swap
  conflicts are bounded, and installation confines writes to this user's service.
- [ ] Build only HTML/CSS/JS, required image assets and public data into `_site`.
  Cloud workflow collects every 15 minutes, persists its report, then deploys Pages
  with contents-write/pages-write/id-token-write permissions scoped to this repo.
- [ ] Local publisher updates only `data/local.json` via GitHub Contents API using
  existing gh auth. Never copy broad PAT or ChatGPT auth into repository secrets.
- [ ] Install named user service/timer for local collection+analysis+publication,
  with concurrency lock, bounded timeout, explicit executable paths, and logs.
- [ ] Run an actual local collection, actual bounded Codex investigation, publish
  report, verify remote readback and schedule registration, deploy and verify site.
- [ ] Document where each part runs, source freshness, model limits, log locations,
  start/stop/manual run, failure recovery, actual verification, and laptop limitations.
  Complete code/design reviews, apply material findings, then commit/push final state.
