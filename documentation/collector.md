# Themis collector and analyst

Run from the repository root with Python 3.10+ and Git on Linux.

```sh
python3 -m watchclub collect --scope local --output .runtime/local.json
python3 -m watchclub collect --scope local --output .runtime/local.json --analyze
python3 -m watchclub collect --scope cloud --output .runtime/cloud.json
```

The default local root is `/home/vaishnavi/mikeross`. Set `--root PATH` to
use another parent directory with the same registered layout. Set
`--runtime PATH` to move the default `.runtime/watchclub` directory. Keep a
stable runtime directory across scheduled runs so memory and investigation
limits persist. The CLI holds the scope lock through atomic report replacement.

## Public evidence

Local scope reads the engineering notes and the five registered sources.
Cloud scope checks the three public endpoints only. The endpoint IDs are
the same in both reports, so the site can compare their observation times.

| Sources | Public facts |
| --- | --- |
| `themis-notes-readme`, `themis-notes-state`, `themis-notes-decisions`, `themis-notes-experiments` | Approved headings, dated historical headings, SHA-256 source hash, file modification time |
| `themis`, `themis-corpus-repair`, `themis-apex`, `themis-forge` | Approved branch label, HEAD, commit time and worktree status count |
| `themis-corpus-repair-work` | Counts of regular files and directories |
| `themis-homepage`, `themis-health`, `themis-ready` | Public URL, response status and latency |

Notes use a per-file heading allowlist. New headings require review before
they can appear publicly. `historical_headings` pairs reviewed headings with
their own validated dates, independently of the note file's modification time.
The project state source also exposes up to six `progress_entries`. Each gives
the newest recognized bold update for a reviewed workstream, its status code, and
its recorded calendar date. Reviewed variants use exact SHA-256 lookup keys,
and Markdown fenced examples are skipped. The analyst presents these entries
as dated project notes. Current serving status requires independent evidence.
Git exposes a short allowlist of conventional branch labels and uses `withheld`
for other names. Git collection suppresses optional writes and limits each command
to five seconds and 4 MiB of output. Notes are capped
at 1 MiB each. The artifact walk examines up to 500,000 entries and skips
symlinks. Public HTTP requests use five-second socket timeouts. They read response
headers with a zero-byte body budget and disallow redirects.

HTTP 401 records an authentication requirement. The probes establish public
endpoint availability. Authenticated research, corpus quality and serving
activation require separate evidence. A source failure retains its previous
observation time and marks that observation stale with a generic error code.
Each source is refreshed independently and timestamped when its collection
finishes. Watches and scope availability use the resulting observation times.
The site uses a 45-minute freshness window.

## Investigation and memory

Use `--analyze` for local investigations after meaningful public evidence
changes. Use `--force-analysis` to request another attempt with the same
observations. Failed attempts retry unchanged outstanding evidence after a
30-minute cooldown. The runtime permits up to six investigations per UTC day,
including failed and interrupted attempts. A forced attempt bypasses the cooldown.

The native Codex CLI uses its existing local ChatGPT sign-in and can apply its
trusted global user instructions. Credential storage stays in the native account
home. The watcher sends an observation payload containing only approved public
facts. The analyst uses an empty working directory, ephemeral mode, a read-only
sandbox, and disabled shell, unified execution, application, browser, computer,
image and web-search tools. Project instruction loading is capped at zero bytes.
A bounded login-status check requires ChatGPT sign-in before each model call.
Collector input is capped at 24 KiB and the structured response at 16 KiB.

Each investigation can read at most three fixed source IDs in one follow-up
round. A model call has a 90-second timeout and an investigation has at most
two calls. The analyst selects reviewed classifications, source IDs, inspection
reasons, and optional actions from a closed schema. The collector checks the
underlying facts and renders templates for the version-1 public report. An
informational finding can leave its action empty.

A successful investigation that covers the current observations sets the agent
mode to `observation-and-analysis`. Otherwise it uses `observation-only`.
Codex findings include `evidence_state` to distinguish current findings from
historical conclusions. A successful report resolves an older finding only when
it reviews fresh evidence that disconfirms the finding. Failed or incomplete
analysis keeps prior findings with their last supported times.

The runtime holds `local.sqlite3` and `cloud.sqlite3` for scope-specific source
snapshots, finding history and investigation receipts. When upgrading from the
initial collector, a migration clears legacy model conclusions from public memory
and sanitizes stored branch labels while preserving rule history and daily
reservations. Native model responses are kept under `receipts/` with owner-only
permissions. Runtime files remain
local to the collector. The publisher consumes the report paths only.

`local.log` and `cloud.log` are UTC JSON-lines logs. Each file rotates at 2 MiB
with three backups. Records contain the event kind, result status, duration and
source IDs. Report history exposes the 30 most recent findings and activity
entries. Unchanged observations refresh their timestamps without duplicating
finding activity. Latency, source hashes and modification times do not trigger
analysis by themselves.
