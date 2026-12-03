# Themis watch architecture

## Observe, investigate, remember, report

Themis is one project agent with three watches: progress/blockers, engineering, and
product health. A Python collector produces bounded observations. A Codex analyst
can request named follow-up inspections, then produces evidence-linked findings.
Persistent memory deduplicates findings and records changes. A small public JSON
report feeds the GitHub Pages frontend.

The analyst uses the existing local ChatGPT-authenticated Codex CLI. Trusted native
account/global instructions remain applicable, as requested by the user's standing
workflow; this is not a claim of a completely instruction-free model context.
Its observation payload contains only bounded public facts, actual model tools are
disabled, and the controller performs only named inspections. It does not copy
credentials, create an API billing dependency, or change Themis production jobs.
Observations continue if reasoning is unavailable.

## Data paths

- Local: read-only Themis engineering notes plus five registered source locations,
  bounded HTTP probes, SQLite memory, rotating structured logs, Codex investigations.
- Cloud: GitHub Actions every 15 minutes probes the public homepage, public health,
  and authenticated readiness boundary. It runs without the laptop.
- Publish: the local worker updates only `data/local.json` using existing local gh
  authentication. Actions writes `data/cloud.json` and deploys a bounded static site.
- Browser: merge the two reports by observation time per watch/source; never let a
  newer cloud report refresh an old local observation. Show stale/error states.

Local project collection and Codex reasoning require this laptop and its sign-ins.
Cloud HTTP checks remain independent. A successful HTTP response establishes only
that endpoint's availability, not corpus accuracy or end-to-end legal research.

## Public report contract, version 1

Each report has `schema_version: 1`, `project: {id: "themis", name: "Themis"}`,
`generated_at` (UTC ISO 8601), and the following fields:

```json
{
  "agent": {
    "state": "watching",
    "mode": "observation-only",
    "summary": "Bounded summary of actual work",
    "last_reasoned_at": null,
    "next_check_minutes": 15
  },
  "watches": {
    "progress": {"state": "watching", "observed_at": "UTC timestamp", "summary": "Public summary", "source_ids": []},
    "engineering": {"state": "watching", "observed_at": "UTC timestamp", "summary": "Public summary", "source_ids": []},
    "health": {"state": "watching", "observed_at": "UTC timestamp", "summary": "Public summary", "source_ids": []}
  },
  "sources": [],
  "findings": [],
  "activity": [],
  "reasoning": {"state": "idle", "provider": "codex-chatgpt", "last_run_at": null, "summary": "", "steps": []},
  "availability": {"local_observed_at": null, "cloud_observed_at": null, "local_requires_laptop": true}
}
```

Cloud reports may omit local watch keys. Source objects have `id`, `label`, `kind`,
`scope`, `observed_at`, `state`, bounded allowlisted `facts`, and an optional public
`url`. Watch states are `watching`, `attention`, `unavailable`, or `setup`; the browser
derives `stale` from each observation's time. Freshness cutoff is 45 minutes.

Findings have stable `id`, `category` (`progress`, `engineering`, `health`), `severity`
(`info`, `attention`, `critical`), `title`, `detail`, `evidence` (source IDs),
`next_action`, `first_seen_at`, `last_seen_at`, `status` (`open`, `resolved`), and
`origin` (`rule`, `codex`). Activity has `id`, `at`, `kind`, and `message`.

Reasoning states are `idle`, `ready`, `unavailable`, or `limited`. A recorded
investigation step has `tool: "inspect"`, `source_id`, and `reason`. The model selects
finite classification/action codes and source IDs. Public summary, finding and
inspection text comes from reviewed controller templates and validated facts;
arbitrary native model prose remains private in receipts. Sources and observations
remain separate evidence. An optional finding `evidence_state` labels current versus
historical conclusions; omission alone does not establish resolution.

## Operating limits

- Collections: every 15 minutes. At most one local run at a time.
- Reasoning: meaningful changes only, at most 6 investigations per UTC day, at most
  2 model calls per investigation, 90 seconds per model call.
- Follow-up inspections: at most 3 known source IDs; no arbitrary shell/URL targets.
- Model input is bounded public observations, not raw private files or prompts.
- Runtime log: JSON lines, 2 MiB per file, 3 rotated backups, no prompt/credential dump.
- Source repositories, application deployments, corpus jobs, and provider budgets
  are read-only inputs and remain untouched.
