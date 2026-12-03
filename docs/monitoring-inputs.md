# Themis watch inputs

## Progress and blockers

Use the established local engineering monitor's project state, append-only
decisions, experiments, and receipts. Publish bounded status summaries with dates
and source identifiers. Local evidence depends on the local collector being online;
its timestamp must stay visible if collection stops. Do not publish raw chat,
financial records, source documents, or model traces.

## Engineering

Retain all five source identities: Themis lineage, corpus operators, staged artifact
workspace, Themis-apex application snapshot, and independent Forge evaluation.
Separate working-tree changes from commits, local commits from remote branches, and
both from serving releases. A private GitHub repository requires independently
configured read access for a cloud runner; access in this Codex session does not
establish Actions access.

The first read-only inventory completed at 06:51 UTC on 3 December 2026. All five
source locations exist. Several source worktrees contain pre-existing changes.
The artifact workspace changed since the recorded baseline. Historical release
records have freshness warnings. These are investigation prompts, not assertions
that the application is broken.

## Live product health

Documented public target: https://themis.apexflo.ai/ . A bounded unauthenticated
HTTP probe during this design session observed:

| Target | Observed HTTP response | Meaning |
| --- | --- | --- |
| Application homepage | 200 | Public page responded |
| /api/v2/health | 200 | Public health endpoint responded |
| /api/v2/ready | 401 | Authentication required; authenticated readiness unverified |

This was a one-time probe, not recurring monitoring. HTTP availability does not
certify authenticated research, corpus freshness/completeness, search relevance,
background job success, or legal accuracy.

## Publishing contract

The source of truth for each observation stays explicit. The static page receives
only public reports and image/code assets. Secrets belong to an independently
configured collector, never the browser bundle or JSON report. Each specialist
check can fail independently; a retained old value must become stale rather than
silently appearing current. Agent state comes from actual task state.
