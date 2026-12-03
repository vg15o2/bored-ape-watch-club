# Bored Ape Watch Club

**[Open the live clubhouse](https://vg15o2.github.io/bored-ape-watch-club/)**

Explore a real 3D office clubhouse: drag to orbit, scroll or pinch to zoom, and
select a room to enter. Themis is the first animated project ape. Two more offices
are under construction for future projects.

Themis watches progress and blockers, engineering changes, and public product
health. Visit its office or open **Themis reports** for findings, source evidence,
observation times, and activity. Keyboard controls, animation pause, reduced motion,
and an HTML fallback keep the reports accessible.

## What runs

- A local read-only agent checks project notes, five engineering workspaces, and
  three public endpoints every 15 minutes. Native Codex investigates meaningful
  changes with persistent memory and a maximum of six investigations per UTC day.
- GitHub Actions independently checks public health and deploys GitHub Pages on a
  15-minute schedule. Scheduled runs are best-effort.
- The page merges local and cloud evidence by observation time. Evidence older
  than 45 minutes is marked stale. Readiness requiring authentication is labeled.

Local project monitoring and reasoning need the laptop running and its existing
Codex/GitHub sign-ins. Cloud health checks continue independently. The agent does
not change Themis code, production services, or corpus jobs.

## Documentation and logs

Start with the [documentation index](documentation/README.md),
[operating runbook](documentation/runbook.md), and
[development and activation log](documentation/worklog.md).
The [architecture](documentation/architecture.md) defines the evidence contract
and operating limits.

Private runtime lives at `~/.local/state/bored-ape-watch-club/`: rotating JSON
events in `local.log`, SQLite memory in `local.sqlite3`, and analyst receipts in
`receipts/`. The runbook covers inspection, manual runs, stopping the timer, and
recovery. These private files are excluded from GitHub and Pages.

## Ownership and design

Source and hosting belong to the personal account **vg15o2** in this repository.
The project site leaves the existing personal GitHub homepage in place.
Published reports contain bounded project summaries; credentials and raw private
notes remain local.

The minimal olive-and-timber club and articulated ape use original 3D geometry,
rendered with self-hosted Three.js. See the [3D clubhouse guide](documentation/clubhouse.md),
[implemented design system](DESIGN.md), and [product scope](PRODUCT.md).
Additional project apes can join as the club grows. The former portrait mockup
is retained as design history.
