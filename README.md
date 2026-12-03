# Bored Ape Watch Club

A living clubhouse for project agents. Themis takes the first watch across project
progress and blockers, engineering changes, and product health.

**Stage:** visual mockups and monitoring design. No website or recurring watcher is
deployed yet.

## Ownership and hosting

All new project code belongs to the personal GitHub account **vg15o2**. Intended
project-site URL: **https://vg15o2.github.io/bored-ape-watch-club/**. The existing
vg15o2.github.io homepage stays in place. Project status summaries may be public;
credentials and raw private material are excluded from the published artifact.

## First release

- One original Themis ape with a clear mission and evidence log.
- Three watch areas: progress/blockers, engineering, and product health.
- Source and observation time on every finding; unknown/stale states stay visible.
- Read-only monitoring, with no changes to Themis source or production jobs.
- A GitHub Pages frontend and separately scheduled collection.

## Design records

- [Product](PRODUCT.md)
- [Visual direction](DESIGN.md)
- [Themis pilot design](docs/superpowers/specs/2026-12-03-watch-club-design.md)
- [Monitoring inputs](docs/monitoring-inputs.md)

## Visual mockups

**Latest:** [Themis — cropped ape with no backdrop](.impeccable/mocks/06-clean-cutout.png).
The accepted sparse composition with the blue portrait background removed. The
ape sits directly on the black page. Its [transparent PNG](assets/images/themis-cutout.png)
and [exact edit prompt](.impeccable/mocks/06-clean-cutout.json) are saved in this repo.
The prior room-based revision was rejected as sloppy/cluttered.

Earlier comparison material:

1. [The clubhouse](.impeccable/mocks/01-clubhouse.png): immersive room with a mission ledger.
2. [The watch desk](.impeccable/mocks/02-watch-desk.png): prominent ape portrait beside the watch areas.
3. [The noticeboard](.impeccable/mocks/03-noticeboard.png): three evidence sheets and a member card.
4. [Classic color revision](.impeccable/mocks/04-clubhouse-classic.png): rejected room-based direction.
5. [Clean portrait direction](.impeccable/mocks/05-clean-portrait.png): accepted composition before backdrop removal.

These are built-in image-generation previews, not screenshots of a running service.
Dates and interface samples in the artwork are illustrative. The implementation
will use real observation times and semantic HTML controls. Exact generation prompts
are saved in each image's same-named JSON sidecar and embedded in the PNG metadata.

The user requested visual mockups before implementation. The chosen composition
will become the implementation target. The illustrations are original concept art;
they are not evidence that a monitoring task has run.
