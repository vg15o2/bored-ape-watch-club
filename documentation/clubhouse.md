# Navigable 3D clubhouse

The user replaced the static portrait landing page with a real browser-rendered
club. The approved navigation is a dollhouse: orbit, zoom, and select a room.
The earlier portrait mockup is historical and is not this surface's layout target.

## Explore

Drag the scene to rotate. Scroll or pinch to zoom. Click office geometry or a room
label to move the camera into that room. The HTML office directory works with a
keyboard too. Home restores the overview, plus/minus buttons zoom, and Pause
stops ambient animation. On the focused canvas, arrow keys rotate, +/− zoom,
Home/Escape restore the club, and Enter visits Themis.

Themis occupies one furnished office. Two rooms are explicitly under construction,
with no project or agent assigned. They are capacity for future projects, not
fabricated monitoring sources. Visiting Themis reveals its real reports below the
scene without scrolling away from the office. Open Themis reports moves focus to
findings. Existing timestamps, stale/unavailable states, evidence, and activity remain.

## Rendering and assets

Three.js 0.187.0 and OrbitControls are pinned and self-hosted under
`assets/vendor/three/` with their MIT license. Source is the official `three` npm
package; only OrbitControls' bare `three` import is changed to its local module.
No CDN, analytics, or third-party runtime connection is required.

- `club-world.js` builds the original architectural miniature and ape from 3D
  geometry. Shared geometry and instanced static batches control draw calls.
  Its `tick` drives blinking, head movement, typing, and the office fan.
- `club-scene.js` owns WebGL, light/shadow composition, orbit and room picking,
  camera transitions, responsive framing, labels, pause, and resource disposal.
- `app.js` merges actual public reports and sends the bounded aggregate watch state
  to the scene. The monitor/status light follows that state. Ambient character
  animation is decorative; typing does not claim an investigation is running.
- HTML/CSS supplies readable navigation and evidence. The static build copies a
  fixed allowlist, including the renderer, world, and four vendor/license files.
  Runtime records and private Themis material remain excluded.

Reduced motion stops ambient animation and removes camera tweening. A hidden page
or cached-page exit suspends rendering; return resumes one loop. WebGL failure or
context loss presents an explicit fallback while HTML reports and office selection
remain usable. Retry rebuilds and disposes the old scene.

## Verification

`npm test` includes world geometry/room picking, animation pause/state and disposal,
plus existing report freshness/merge/lifecycle tests. Python packaging tests include
the self-hosted modules in the expected allowlist and still reject private material.

For an isolated Chrome debug instance and local static server:

```bash
python3 scripts/build-site.py
python3 -m http.server 4183 --bind 127.0.0.1 --directory _site
python3 tests/browser_club.py --cdp-port 9233 --url http://127.0.0.1:4183/
```

The browser test checks real WebGL at 1440px desktop and 390px mobile, all room
transitions, orbit, zoom, pause, reduced motion, evidence filters/focus, lifecycle,
status propagation, context loss, usable HTML fallback, and retry. Captures and
machine results stay in ignored `.impeccable/review/`. `--no-capture` verifies new
behavior without another visual inspection pass.
