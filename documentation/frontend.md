# Frontend

The page is buildless HTML/CSS/JavaScript. It preserves the approved sparse layout
and transparent ape. Open Themis expands the findings and evidence inline; each
watch row selects its category. Activity remains available without opening details.

The page independently reads `data/local.json` and `data/cloud.json` every minute.
Refresh reports fetches those records; it does not invoke a collector or model.
Each watch/source is merged by its own observation time and becomes stale after
45 minutes. A fresh cloud health report cannot refresh local project evidence.
Local analyst results stay distinct from the cloud's observation-only result.
Historical unresolved findings are labeled separately from current findings.

All provider text is inserted with textContent. Source links allow only HTTP/HTTPS,
and the page has a same-origin content security policy. It needs no browser tokens,
third-party scripts, or remote font requests.

The interface uses self-hosted Montserrat ExtraBold Italic and Inter, obtained
through the Google Fonts CSS API. Their SIL Open Font License files ship with the
site under `assets/fonts/`. The existing generated ape's prompt provenance stays in
its PNG and source sidecar. It is an original project character; the supplied
favorite-ape reference collection remains ignored local material.

## Verification

`node --test tests/report.test.mjs` covers timestamp merging, stale/missing/invalid
observations, distinct local reasoning, historical findings and unsafe URL schemes.
The first native Chrome pass at 1440px and 390px verified report loading, no horizontal
overflow, image/font loading, inline details, category selection, close/focus return,
and reduced motion. Screenshots and machine-readable results are in the ignored
`.impeccable/review/` folder. Deployment checks are recorded in the work log.

The second browser pass also exercises HTML-like text in a finding, activity and
source label. It verifies literal text, no created HTML element or script execution,
and no unsafe source link. It dispatches persisted page transition events and
confirms polling resumes without duplicate timers. All checks passed.

For an optional repeatable browser run, install `requirements-dev.txt`, build the
site and serve `_site` on localhost. Start an isolated Chrome profile with remote
debugging port 9227, then run:

```bash
python3 tests/browser_smoke.py --url http://127.0.0.1:4173/
```

The browser script expects that dedicated debugging session and local preview. It
navigates that test tab and injects synthetic provider content only after recording
the real-report screenshots. Do not point it at a personal signed-in browser.
