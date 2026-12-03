# Bored Ape Watch Club: Themis pilot

## Confirmed outcome

Build a live, public clubhouse with one original ape representing the Themis project
agent. It watches all three areas: progress/blockers, engineering, and live product
health. Later releases add other projects and named organisation-member avatars.
All new repositories and settings belong to personal GitHub account vg15o2. Publish
through GitHub Pages, using a new project repository rather than replacing the
existing personal homepage. The user requested visual mockups before implementation.

## Monitoring boundaries

Adapt the supplied architecture into an orchestrated read-only watcher with three
specialist checks, a findings log, source access boundaries, and retained observations.
Each finding records its category, source, observed time, evidence status, and next
useful action. A source failure is visible; an old observation cannot establish current
health. A task animation cannot claim that an LLM or investigation ran when it did not.

Local source truth comes from the established Themis engineering monitor and its five
registered locations. Preserve their separation and distinguish staged outputs from
serving releases. The monitor, source repositories, and production jobs are read-only
inputs to this new project. Initial checks do not restart services, repair corpora,
deploy application changes, alter existing provider budgets, or configure paid API
generation. Native Codex may investigate bounded public observations through the
existing local ChatGPT sign-in, within the documented daily limit.

## GitHub Pages architecture

The page uses static HTML, CSS, JavaScript, original image assets, and small public
JSON reports. GitHub Actions collects cloud-accessible observations on a reasonable
schedule and publishes the page. A separately identified local collector may supply
sanitized local-source observations while the laptop is online. Its last successful
collection time stays visible when offline.

Credentials remain in GitHub Actions secrets or existing local authentication; they
never enter page code, public JSON, screenshots, URLs, or Git history. The user approved
public status summaries. That approval does not call for publishing raw private
documents, chat conversations, model traces, financial records, or credential material.

The first live health scope is public HTTP availability at the documented application
and health endpoints. It does not certify search relevance, corpus completeness,
authenticated workflows, or legal accuracy. Those need separate, named checks.

## Current evidence

The read-only whole-project inventory ran on 3 December 2026 at 06:51 UTC. All five
registered locations exist. Themis-apex is clean at 941ebaca2a85; other source worktrees
have pre-existing changes. The artifact workspace contains 267,253 files. Its metadata
fingerprint changed relative to the monitor baseline. Several historical release and
evaluation records require refreshed evidence before supporting current-state claims.

A one-time public HTTP probe during this design session returned 200 for the
application homepage, 200 for /api/v2/health, and 401 for /api/v2/ready. The last
response means authentication is required; authenticated readiness is unverified.
No recurring monitoring or deployment is established by these observations.

The personal vg15o2/themis repository is private. Remote prod-p last records a September
commit, whereas the local Themis-apex snapshot has November commits. Engineering
reports must label local and remote observations separately rather than treating the
remote branch as the complete current project. Old workflow successes are historical.

## Reviewable first artifact

Present three desktop compositions within one illustrated clubhouse identity. Each
shows the Themis ape, the three watch areas, an evidence/mission log, and access to
agent details. Mockups are design previews; status text is not a claim of deployed
monitoring. Record the user's chosen composition before implementing the page.

## Verification for implementation

Verify collector behavior for stale/missing evidence, HTTP failures, distinct source
identities, and unchanged observations. Verify that only bounded public summaries
enter the deployment artifact. Exercise the selected page on desktop/mobile and with
reduced motion. Verify Actions and the actual github.io deployment independently;
a local build does not prove recurring monitoring or publication.
