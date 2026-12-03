# Runbook

## Where the watcher runs

- The local agent reads Themis notes and five registered source locations, checks
  public endpoints, and investigates meaningful changes through the existing
  ChatGPT-authenticated Codex CLI. It requires this laptop and valid local sign-ins.
- GitHub Actions independently checks public endpoints every 15 minutes and deploys
  the static page. GitHub schedules are best-effort rather than exact-time guarantees.
- GitHub Pages serves public summaries. Browser Refresh reads reports; it does not
  start a model or collector. Sources more than 45 minutes old are marked stale.

Live public site: https://vg15o2.github.io/bored-ape-watch-club/ . The local timer,
native investigation, report publication, and Pages deployment were activated and
verified on 2026-12-03. See the work log for the recorded results.

## Run once

From the project checkout:

```bash
python3 -m watchclub collect --scope local --root /home/vaishnavi/mikeross --runtime "$HOME/.local/state/bored-ape-watch-club" --output data/local.json --analyze
```

The observer is read-only. Native Codex requires ChatGPT login; an API-key login
does not authorize automatic paid fallback. Codex credentials remain in their
existing local store and are not copied to the repository or GitHub Actions.
Reasoning is limited to meaningful changes, 6 investigations per UTC day, at most
2 model calls per investigation and 90 seconds per call. Ordinary observation and
the public report continue if reasoning is unavailable.

## Start or stop recurring local monitoring

Install the user units from the final project checkout:

```bash
python3 scripts/install-local-service.py --root /home/vaishnavi/mikeross --enable
systemctl --user start bored-ape-watch-club.service
systemctl --user status bored-ape-watch-club.timer
```

Stop future scheduled runs:

```bash
systemctl --user disable --now bored-ape-watch-club.timer
```

The current oneshot, if already running, is separate. Inspect it before stopping:

```bash
systemctl --user status bored-ape-watch-club.service
```

## Logs and memory

Default installed runtime: `~/.local/state/bored-ape-watch-club/`.

- `local.log`: timestamped structured collection/analysis events, 2 MiB rotation,
  3 backups. It records source IDs and outcomes without raw prompts or credentials.
- `local.sqlite3`: persistent source/finding memory and daily reasoning accounting.
- `receipts/`: private analyst execution receipts.
- `local.json`: the bounded public report used by the publisher.
- `cycle.lock`: prevents overlapping local timer cycles.

Read recent runtime or service events:

```bash
tail -n 40 "$HOME/.local/state/bored-ape-watch-club/local.log"
journalctl --user -u bored-ape-watch-club.service -n 40 --no-pager
```

The GitHub Actions run log and the page's activity/evidence views complement these
local records. Public JSON is not a substitute for the private execution receipt.

## Publish and build

The local publisher uses existing `gh` authentication and updates only the public
`data/local.json` in the personal repository. It never stores the broad local token
as a GitHub Actions secret.

The publisher validates the closed version-1 report before sending any bytes and
preserves a newer remote observation when an older report is retried. The Actions
job runs only on this personal repository's `main`, validates before writing Git
history, and rebuilds after synchronizing any concurrent local report.

```bash
python3 scripts/publish-local.py "$HOME/.local/state/bored-ape-watch-club/local.json"
python3 scripts/build-site.py
```

Both publication paths validate the closed version-1 report schema. The local
publisher checks the generation time on personal `main` before each write attempt
and leaves a newer remote report in place. An unreadable remote generation time
stops publication for inspection.

The Actions job runs for the personal repository on `refs/heads/main`. It stages
the validated cloud report and rebuilds the site after rebasing onto current
`main` so the artifact includes intervening local observation updates.

The build includes an explicit allowlist: HTML/CSS/JS, the transparent ape, and
validated public reports. Runtime files, private notes, raw traces, source repos,
credentials, and the development reference ZIP are excluded.

## Interpreting failures

- A 401 on readiness means authentication is required. It does not prove outage or
  authenticated readiness. Public 200 checks prove only endpoint availability.
- A source-read failure retains the previous successful observation and records a
  failed attempt. Its original timestamp remains visible.
- A Codex sign-in/model failure leaves ordinary observations working and reports
  reasoning unavailable. It does not fabricate findings or successful investigations.
- A publication failure can leave the public page behind the local report. Check
  local logs, `gh auth status`, and the latest Actions run before retrying.
- A stale local report while cloud health is fresh can mean this laptop is offline.
  It does not imply that local project progress was recently checked.
