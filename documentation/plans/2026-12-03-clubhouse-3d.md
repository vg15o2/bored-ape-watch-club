# Navigable 3D Clubhouse Implementation Plan

> Use superpowers:subagent-driven-development for isolated implementation and review.

Goal: replace the static portrait landing page with a minimal, genuine navigable 3D ape office clubhouse. The user approved dollhouse navigation: drag to orbit, zoom, click a room to enter. This approval supersedes the former portrait mockup. Use a code-led real-time scene, not a flat image or CSS illusion.

Architecture: self-host pinned Three.js modules; a procedural world module builds the club and animated ape; a scene controller handles orbit, picking, room transitions, lifecycle and reduced motion. Existing app.js remains the public evidence UI and report merger. No watcher/source/credential changes. Personal vg15o2 GitHub Pages only.

## Direction contract

Minimal BAYC-inspired club culture, original art: dark olive ambient background, warm cream typography, walnut timber and muted green offices, warm light and soft shadows. Large actual 3D cutaway building is the focal artifact. Themis furnished and occupied by an original animated ape. Two unnamed future project rooms visibly under construction; do not invent real projects or live agents. Scene labels and an equivalent HTML room navigator. Existing findings, timestamps, stale/error states, sources and activity stay readable.

User pinned the club metaphor, minimal styling, actual 3D, office rooms and dollhouse controls. Impeccable seed b9c13ae3 acknowledged; its free-form alternative worlds cannot override these explicit constraints. Raise from cutaway-world discipline: architecture and room labels must honestly match navigation. Raise from theatrical lighting: one coherent lighting composition, not scattered effects. Runtime rendering replaces static comp approval for this surface.

## Task 1 — Procedural club world

Files: create club-world.js. Consume self-hosted THREE passed as argument. Export buildClub(THREE), returning group, rooms, tick(timeSeconds,{motion}), setStatus(state), dispose(). Rooms: array of {id,label,center:Vector3,camera:Vector3,hitObjects:Object3D[]}. IDs themis, project-two, project-three. Group front faces +Z; total footprint around16x11. Overview camera around18,15,22 toward0,1,0. Original smooth stylized ape has articulated head/arms/eyelids for idle, blinking and typing. Construction rooms have scaffold/timber/crates/barriers with sparse props. Geometry/materials/textures disposed by dispose(). No DOM/network/animation loop. Independently inspect geometry bounds/room IDs with Node and test mesh motion/state behavior.

## Task 2 — Scene and evidence integration

Files: club-scene.js, index.html, styles.css, app.js; vendor modules/license; scripts/watch_ops.py and tests/test_ops.py build allowlist. Use OrbitControls with pan disabled, bounded zoom/polar angle and touch gestures; picking ignores drags; room navigation smoothly changes camera/target and synchronizes HTML room state. Reset, zoom, animation-pause controls. Reduced motion stops idle animation and camera tween. Visibility/BFCache pause/resume; resize and context-loss fallback. Dynamic import with usable HTML controls if WebGL fails. Existing merge/polling behavior preserved. Themis scene click opens the existing evidence section; report updates dispatch safe state to scene. Future rooms explain construction without fake monitoring. CSP same-origin only; scene labels positioned without inline styles if feasible, otherwise scoped allowed style attributes documented. No third-party runtime requests.

## Task 3 — Verify, document, ship

Behavior tests for room navigation/scene lifetime and existing report semantics. Full Python/Node suites, static allowlist build. Real Chrome WebGL desktop/mobile screenshots plus orbit/zoom/room transitions, reduced motion, pause, source/report failure and keyboard fallback checks. One batched self-inspection and bounded correction. Fresh Impeccable finish reviewer, scoped correction if needed, documenter updates DESIGN.md and design.json. Update documentation/worklog.md and clubhouse guide. Publish reviewed feature onto personal main, verify GitHub Actions deployment and live scene. Existing timer/runtime stay active and untouched.
