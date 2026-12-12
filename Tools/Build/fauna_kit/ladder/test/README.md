# The fauna ladder page's tests

Headless checks of the built page (`build.js` -> `$LADDER_WORK/out/ladder.html`), driven with Playwright's Chromium.

```bash
sh Tools/Build/fauna_kit/ladder/test/run.sh     # rebuild everything and run every bar (about 5 minutes)
```

| file | what it holds the page to |
|---|---|
| `parity.js` | the JavaScript limb builder (`wire.js`) against the kit's own vertices: every grown body within 1e-3 u |
| `choreo.js [alts]` | every step of the walk at nine moments, down and up: PAIRED, LIVE, ARC (a paired limb is moved as a limb), FLOAT (every prism on drawn wire or in the cocoon), ROOTED (every drawn limb's root on its parent or at the crystal), PLAN (the page's limb matching = `morph.py`'s); `alts` repeats it with every alternate body picked |
| `page.js [smoke\|full] [keys]` | end bodies exact, fades, centreline stretch, prisms conserved, every colony drawn at its top count, the colony walk down to shards and back, 0 page errors; pictures in `shots/` |
| `colony_motion.js` (+ `colony_motion.py`) | the page's colony motion against the kit's (`colony.posed`): place, turn and squeeze of every member, and again with a trial roll |
| `colony_kind.js [quick]` | a colony's change of kind, member by member: every tier change both ways, which kind a hurt colony becomes, the swarm of tadpoles, the walks from each Kaiju down to shards and back |
| `extras.js` | rungs marked new from the data, the watch toggle, a click on a prism kills that prism |
| `nca_band.js [page] [reduce]` | the learned-ladder band: every rung selectable, kill and feed move the goal, a cut regrows, the table shows `nca.json`'s own numbers |
| `reduce.js` | the page under prefers-reduced-motion: a body at rest holds still, a change lands on the right body and keeps its prisms, the walks finish |
| `cont.js [page]` | a MEASUREMENT, not a bar: the largest move of any drawn vertex between two moments 1/250 of a change apart, on eight steps. The nine-moment tests cannot see a pop between their moments; this can. On 2026-12-11 the page's worst was 5.7 to 11.8 u; a staggered-clock attempt that passed every nine-moment bar jumped 72 u and was dropped |
| `fps.js` | frame rate and script time a frame (in a software renderer here: says nothing about a real GPU) |
| `sheets.js`, `sheets_compose.py`, `strips.js`, `looks.js`, `mids.js`, `last.js`, `full_shot.js`, `colony_shots.js`, `colony_peek.js`, `realtime.js` | pictures for a person to look at (every rung, nine frames of a step, element forms, colonies, changes of kind, one held swarm frame) and the real-time button walk. They assert little: LOOK at what they write |

Paths:
- Scripts and the kit are found from each file's own place. Data, results and pictures live in `$LADDER_WORK`
  (default `/tmp/ladder`): `out/ladder.html`, `out/ladder.json`, `out/colony.json`, `test/*.json`, `test/shots/`.
  The kit's own exporters (`export.py`, `colony.py export`, and `build.js`, which reads `test/parity_result.json` and
  `test/choreo_result.json`) use `/tmp/ladder` whatever `$LADDER_WORK` says, so `run.sh` as a whole needs the default;
  a single test can be pointed at another folder (and most at another page with `PAGE=<file>`).
- **three.js r128, local.** The page loads three.js from cdnjs. The tests serve a local copy instead, so they run with
  no network: `$THREE_JS`, default `/tmp/three/package/build/three.min.js`
  (`mkdir -p /tmp/three && cd /tmp/three && npm pack three@0.128.0 && tar -xzf three-0.128.0.tgz`).
- Playwright and Chromium must be installed (`require('playwright')`).

These were written in `/tmp/ladder/test` by the sessions that built the page on 2026-12-11 and copied here with
their paths rewritten mechanically (every file syntax-checked). Run FROM THIS FOLDER against a private copy of the
built page (`LADDER_WORK=<copy>`), 12:20 to 12:26 UTC: `parity.js` (90 of 90 bodies within 1e-3 u), `colony_motion.js`
(PASS), `extras.js` (PASS), `colony_kind.js quick` (PASS, 0 page errors). `run.sh` as a whole, and the other files,
were NOT run from here: `run.sh` rebuilds the page in the default folder, which another worker owned at the time.
The scratch folder's `run.sh` (without its last two lines) passed there at 12:00 UTC. Debugging scripts were not kept.

Refreshed 14:00 UTC with the last scratch versions (20 scripts, each syntax-checked; `nca_band.js` and `reduce.js` are new and
were added to `run.sh` unrun from here).
