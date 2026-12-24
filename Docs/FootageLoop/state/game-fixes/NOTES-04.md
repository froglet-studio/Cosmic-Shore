# Fix 04: one Frenzy rule for every cell (Gbox, night of 2026-12-19)

Commit under test: **780d9d58d2** "feat(cells): one Frenzy rule for every cell" (origin/claude/project-thread-l245ht).
BEFORE = its parent **4a270deea0** (the fix03 fauna cap already reverted). Under the new rule a cell leaves Frenzy once its volume drops
below 85% of its entry line, the prism-count backstop moves up to at least twice the count its volume line implies, the Ark's live hull is
left out of the measures of the cell its centre is in, and the voyage's Frenzy reads the whole cell instead of the largest domain.

**Short answer: the rule does what it says, but on the escort worlds it does it by switching Frenzy off.** With only the squad's trails,
neither Scarab nor Garland got anywhere near Frenzy under the new rule. Scarab peaked at 145k measured volume against a 391k entry line,
and Garland at ~655k against 2.53M. So "how fast does a cell leave Frenzy after the squad goes" has no AFTER answer from play: there was
no Frenzy to leave. When I forced one for a moment, it came straight back down (0.5 s, three times out of three). Under the old rule both
worlds Frenzied off the squad's trail and the Ark's hull within minutes, and Garland stayed in Frenzy 96 s after the squad left in one run and never came down (294 s) in the other.
Scarab's old-rule Frenzy lifted +35.5 s and +25.4 s after the squad left.

**The Ark's hull is left out, but by where its centre is, not by which of its prisms are inside the cell.** So the measured volume still jumps
when the Ark crosses a membrane. When the Ark sailed out of Scarab, the cell's measured volume jumped from 124k to 219k in one sample.
The cell went **Calm -> Restless for 7.5 s with nobody in it**. It did it in both AFTER runs (8.5 s in run 2), and you can see it in the
film at 0:30. That is a bug in the commit. It is small on these worlds only because their Frenzy lines are now so far away.

## 1. Build

- `D:\CosmicShoreBuild\gapfix-wt`. I ran `git stash push -m "fix04-night director verbs + local edits (gapfix-wt at 5a9968da2f)"`, fetched
  `claude/project-thread-l245ht`, then `git checkout --detach` to each commit with the stash applied each time.
  The director (`Assets/_Scripts/Editor/Trailer/`) is untracked, so it stayed put. Neither commit touches a file with local edits.
- Unity 6000.3.17f1 compiled both commits with **0 errors** (`error CS` count 0 in D:\FootageLoop\clips-fix04\unity-before.log,
  unity-after.log, unity-before2.log). I did not run the edit-mode tests (CellPhaseRulesTests OneRule_*). The commit message says it was
  never compiled in Unity: it compiles.
- The lines each build actually resolved (`ResolveThresholds`, logged every sample):

| world | build | Frenzy count enter / exit | Frenzy volume enter / exit |
|---|---|---|---|
| Scarab Reef | BEFORE | 5,810 / 5,600 | 391,000 / 388,000 |
| Scarab Reef | AFTER | **48,875 / 41,543** | 391,000 / **332,350** (85%) |
| Garland Shallows | BEFORE | 11,747 / 11,147 | 2,529,242 / 2,519,642 |
| Garland Shallows | AFTER | **316,156 / 268,732** | 2,529,242 / **2,149,856** (85%) |

  The commit does exactly what it says in code: exit at 85% of entry, and a count ceiling of ceil(2 x enterV / 16).

## 2. How it was run

- Escort, eseed 12 (Garland Shallows -> Scarab Reef -> The Swarm -> Maw), d4, squad Squirrel, Sparrow and Rhino, all AI, claim AI on,
  holder on. This is the same setup as fix03. Script: C:\Claude\footage-loop\scripts-fix04\sb.txt / sa.txt (filmed), sb2.txt / sa2.txt (unfilmed repeats).
- Garland: the squad leaves on its own when the Ark sails on. I time from the first sample with no ship in the cell. At leg 1 I also hold
  Garland at Frenzy for 1 s and let go (a "push"): it tests whether the cell is still over its exit line.
- Scarab: I waited at the core for Scarab to Frenzy off the squad's trails (up to 300 real s). Then I held it at Frenzy, deactivated all
  three ships, let go, and timed the lift. Deactivating the ships is how I flew the squad out of the cell (same as fix03). The Ark is not a
  ship: it stays at the core and leaves on its own 90-160 s later, which gives the "Ark inside, then outside" comparison with nothing else moving.
- Logged **every game second**, every cell: phase, LiveVolume, LiveBlockCount, the resolved lines, ships in the cell, Ark in the cell
  (centre), the Ark's live hull (count / volume / domain), the "measured" volume and count (cell minus hull while the Ark's centre is
  in, which is what the AFTER rule reads), domain and control volumes, and the volume HUD's three wedges (`DomainVolumeIndicator`).
  Every phase change was logged the moment it happened. The new `FX` log line is a local, uncommitted edit to the director's `FTrack`.
- Times are game seconds (captureFramerate 60).

## 3. Seconds from the squad leaving to the cell leaving Frenzy (cap 300 s)

| world | run | BEFORE (4a270de) | AFTER (780d9d5) |
|---|---|---|---|
| Scarab Reef | 1 (filmed) | **+35.5 s** (Frenzy from t 257.2, ships gone t 275.5, Calm t 311.0, Ark still inside) | **no Frenzy**: 300 s at the core with the squad, peak measured 145k vs 391k; my 1 s hold didn't register (the game clock moved 0.3 s during it) |
| Scarab Reef | 2 | **+25.4 s** (Frenzy from t 225.0 off the squad's trail, 5 s before the Ark arrived; ships gone t 249.6, Calm t 275.0 at 5,596 prisms, Ark still inside) | **no Frenzy** in 300 s (peak measured 146k); my 1 s hold -> Frenzy, then **Calm 0.5 s** after letting go (ships gone t 815.9) |
| Garland Shallows | 1 | **+96.1 s** (Frenzy from t 139.1 with the squad in, last ship gone t 217.9, Ark gone t 238.9, Calm t 314.0) | **no Frenzy** (peak measured ~655k vs 2.53M); push at leg 1 -> **Calm in 0.5 s** |
| Garland Shallows | 2 | **never in 294 s** (Frenzy from t 98.0 with the squad in; Ark gone t ~213, last ship t 229.3, still Frenzy at t 523.3 with 12,455 prisms against the 11,147 line, and the count flat for minutes) | **no Frenzy**; push at leg 1 -> **Calm in 0.5 s** |

What held each BEFORE Frenzy was the **count line**, never volume. Volume was 4-6x under the volume line every time:
- Scarab run 1 went into Frenzy at the moment the Ark's centre entered (count 5,603 -> 5,911 as the hull's ~640 prisms came in, line 5,810).
  It came out when the count fell to 5,599, one prism under 5,600, with the Ark still parked inside.
- Garland run 1 went into Frenzy at 11,827 prisms of squad trail and Ark hull (line 11,747). It came out at 11,140, 7 under 11,147, 96 s after the
  squad left and 75 s after the Ark left. Only a MassBrittlestar grazing moved the count.

### Scarab, run 1, every ~10 s after the squad left ("measured" = minus the Ark's hull, what the AFTER rule reads)

BEFORE (decides on: blocks against 5,600, LiveVolume against 388,000)

| t | phase | ships | Ark in | LiveVolume | measured vol | blocks | measured n |
|---|---|---|---|---|---|---|---|
| 275.5 | Frenzy | 3 | 1 | 151,408 | 54,668 | 6106 | 5464 |
| 281.2 | Frenzy | 0 | 1 | 152,271 | 55,531 | 6108 | 5466 |
| 291.8 | Frenzy | 0 | 1 | 149,934 | 58,354 | 5995 | 5375 |
| 302.5 | Frenzy | 0 | 1 | 138,341 | 54,960 | 5759 | 5172 |
| 307.8 | Frenzy | 0 | 1 | 135,138 | 53,142 | 5650 | 5066 |
| **311.0** | **Calm** | 0 | 1 | 134,246 | 52,250 | **5599** | 5015 |
| 350.5 | Calm | 0 | 1 | 147,800 | 57,862 | 5680 | 5057 |
| 403.8 | Calm | 0 | 1 | 157,989 | 64,774 | 5718 | 5078 |
| 425.2 | Calm | 0 | 1 | 146,635 | 53,419 | 5642 | 5002 |
| 435.8 | Calm | 0 | 0 (left t 433.7) | 112,286 | 112,286 | 5483 | 5483 |
| 446.5 | Calm | 0 | 0 | 69,176 | 69,176 | 5277 | 5277 |

AFTER (decides on: measured n against 41,543, measured vol against 332,350; Restless enters at ~164,000)

| t | phase | ships | Ark in | LiveVolume | measured vol | blocks | measured n |
|---|---|---|---|---|---|---|---|
| 318.1 | Calm | 2 | 1 | 245,593 | 135,045 | 13463 | 12739 |
| 339.5 | Calm | 0 | 1 | 247,612 | 137,064 | 13479 | 12755 |
| 371.5 | Calm | 0 | 1 | 251,931 | 141,384 | 13489 | 12765 |
| 392.8 | Calm | 0 | 1 | 255,040 | 144,492 | 13445 | 12721 |
| 407.7 | Calm | 0 | 1 | 235,049 | 124,502 | 13362 | 12638 |
| **408.8** | **Restless** | 0 | **0 (centre just left)** | 218,594 | **218,594** | 13310 | 13310 |
| 414.1 | Restless | 0 | 0 | 181,885 | 181,885 | 13146 | 13146 |
| 416.3 | Calm | 0 | 0 | 153,229 | 153,229 | 13028 | 13028 |
| 425.9 | Calm | 0 | 0 | 146,710 | 146,710 | 12975 | 12975 |
| 489.9 | Calm | 0 | 0 | 146,710 | 146,710 | 12978 | 12978 |

The squad lays far more in AFTER (13.5k prisms, 246k volume at Scarab, against 6.1k / 151k in BEFORE). That is because a Frenzy stops
vessel trails (9c552c3), and in AFTER there was no Frenzy to stop them. Grazers came and went in waves in both builds (0-17 creatures,
TadPoles and MassBrittlestars). Nothing ate the AFTER trail down: Scarab sat at 146.7k with nobody in it until the end of the run.

### Garland, run 1 BEFORE (decides on blocks against 11,147)

| t | phase | ships | Ark in | LiveVolume | blocks |
|---|---|---|---|---|---|
| 139.1 | **Frenzy** | 3 | 1 | 743,871 | 11,827 (enter 11,747) |
| 217.9 | Frenzy | **0** | 1 | 726,503 | 12,076 |
| 240.9 | Frenzy | 0 | **0** | 689,285 | 11,838 |
| 261.0 | Frenzy | 0 | 0 | 615,216 | 11,404 |
| 292.9 | Frenzy | 0 | 0 | 610,466 | 11,257 |
| **314.0** | **Calm** | 0 | 0 | 608,503 | 11,140 |

In AFTER, Garland held 14-15k prisms and ~650k measured volume (760k live) with the squad in. That is ~5% of the count ceiling and 26% of the
volume line. Every 1 s sample is in the logs (section 7).

## 4. The Ark parked inside the cell, then outside it

AFTER is meant to make the cell's measured volume ignore the Ark. It does while the Ark sits still, but not at the membrane:

| crossing | BEFORE run 1: LiveVolume (what it decides on) | AFTER run 1: measured volume (what it decides on) |
|---|---|---|
| Ark's centre enters Scarab | 63k -> 85k -> 113k over 2 s (count 5,603 -> 5,911: **this tripped the Frenzy**) | 68.5k -> **0** -> 18.6k (the whole 110k hull is taken off while only ~26k of it is inside yet) |
| Ark parked at the core, no ships | 135k-160k, creeping up ~+1,300 every 10 s | 135k-145k, the same creep (it is not the hull: the hull stays 724 / 110,548 all through) |
| Ark's centre leaves Scarab | 147k -> 127k -> 69k over 10 s | **124.5k -> 218.6k in one sample** (+94k), then 203k, 182k, 153k, 147k. **Calm -> Restless for 7.5 s** |
| AFTER run 2, Ark leaves Scarab | | 123.0k -> **234.0k**, **Calm -> Restless for 8.5 s** |
| Garland, AFTER run 1, Ark leaves | | 627k -> 737k (+110k), no phase change (line 2.53M) |

Why: `Cell.PhaseExemptHull` takes off the **whole** live hull when `FindCellContaining(ark.Position)` is this cell, and nothing when it isn't.
The hull is ~250 u in radius, so for the few seconds it straddles a membrane, its prisms count fully or not at all. The truth sits in between.
Once the Ark is fully gone, Scarab reads 146.7k. While it was parked, the rule read 124.5k-145k, so even parked it was 2-22k off,
depending on how much of the hull hung outside the cell. **Fix idea:** subtract only the hull prisms the cell actually holds (each prism's
cell membership, as LiveVolume already counts them), not the whole hull keyed on the centre.

**The volume HUD:** `DomainVolumeIndicator` is screen-space UI, and the director's render-texture capture does not include it, so it is not in
the film. I logged its three wedge values every second instead:
- BEFORE: per-domain mode. The jade wedge is the jade domain's whole-cell volume over the Frenzy line, and every prism of the Ark's hull is jade. So the HUD counted the Ark: Scarab's jade wedge fell **0.377 -> 0.326 -> 0.287 -> 0.181** as the Ark left.
- AFTER: the voyage is now whole-cell, so the HUD takes its nucleus-control branch. The jade wedge read **1.000** before, during and after the
  Ark left (jade held the whole control zone). So the HUD doesn't change with the Ark, but only because it **no longer shows anything about Frenzy**
  in the voyage. It shows who holds the core. The commit didn't touch the HUD. If the voyage HUD is meant to show how close a world is to Frenzy,
  it now shows something else.

## 5. Video

**C:\Claude\game-fixes\04-one-frenzy-rule.mp4** (60 s, 1920x540, h264, ~17 MB, no audio). BEFORE on the left, AFTER on the right, Scarab
run 1. The same fixed camera on the cell (`orbit name:ArkwayCell_1 1500 450 0 30`, fov 55) starts the moment the ships were deactivated and
runs 180 game seconds at 3x. Burned-in labels come from the 1 s log: seconds since the squad left, the phase, the count and volume the build's
rule reads against its exit lines, and whether the Ark is in the cell.
- Left: FRENZY until **0:12** (+35.5 s), then CALM. The count crosses 5,600 while volume sits at a third of its line.
- Right: CALM throughout ("no Frenzy: never reached the line"), except **RESTLESS from 0:30 to 0:33** (+90.6 s to +98 s), when the Ark sails out.
- On screen, the Frenzy shows only as the faint red cage around the nucleus. As in fix03, the camera sits inside the blue lattice and the
  lavender shards fill the foreground, so the labels carry the story. The two runs differ (the Ark takes different paths, and the AFTER
  squad laid twice the trail).
- Sources: D:\FootageLoop\clips-fix04\fz04-b-scarab.mp4 and fz04-a-scarab.mp4 (1280x720, 90 s at 2x game), with .sheet.jpg contact
  sheets; raw frames in D:\FootageLoop\trailer-fix04\raw.

## 6. Verdict (honest)

| what | rating 1-5 | why |
|---|---|---|
| The code does what the commit says (85% exit, count ceiling, whole cell, hull out) | 4 | Every line resolves exactly as described, and it compiles. The hull exemption is centre-based, see the bug. |
| A Frenzy comes down once the squad leaves | n/a for play, 5 for forced | No Frenzy happened naturally in 4 AFTER world-visits. Forced ones dropped in 0.5 s (3 of 3). |
| The Ark no longer holds a world up or down | 2 | Parked: mostly yes. Crossing a membrane: the measure jumps by up to +94k for a few seconds, and Scarab went Restless twice with nobody in it. |
| Escort worlds still have Frenzy as a mechanic | 1 | Scarab would need 2.7x and Garland 3.9x the volume a full squad laid in ~5 min at the core. In practice the escort's Frenzy (and everything gated on it: Ark regrowth gating, trail stop, friendly fire, steals to destruction) is now off. |

**What looks wrong or worth deciding:**
1. **Frenzy is effectively gone from the escort.** The old count lines (5,810 / 11,747) were what made these worlds Frenzy, and the new rule
   makes volume the trigger without lowering the volume lines. If Frenzy is meant to happen in a voyage, the worlds' FrenzyEnterVolume needs
   to come down to what a squad lays (Scarab ~150-250k live, Garland ~750k), or the squad's own trail needs to count differently.
   That is a design call for Garrett, not something to tune overnight.
2. **The Ark crossing bug** (section 4): a phase can step up as the Ark leaves a cell and down as it arrives. Fix: exempt per prism, by cell.
3. **The voyage HUD no longer shows Frenzy progress** (section 4).
4. Seen in BEFORE: Scarab's count line (5,810) sits right at what a squad lays there. In run 1 **the Ark arriving** tipped it into Frenzy
   (t 257.2). In run 2 the squad's trail did it alone, 5 s before the Ark arrived (t 225.0). The AFTER hull exemption removes the first case.
5. Every number is from 2 runs at most. BEFORE run-to-run spread is large: Scarab took +35.5 s and +25.4 s tonight, and fix03 saw +15.5 s and +53.5 s.
   The Ark's hull also differed: 642 prisms in BEFORE run 1, 443-499 in run 2 (it took more damage), and 724 in both AFTER runs.

## 7. Housekeeping

- Before I started: only Garrett's own editor (C:\Users\gradi\source\repos\Cosmic-Shore, pid 19524, plus its two import workers) and other
  Claude CLI processes were running. Nothing was using gapfix-wt (no Temp\UnityLockfile). I never touched his editor, his checkout or
  C:\Claude\parity-golden. I committed nothing and pushed nothing.
- My director editors: three launches on gapfix-wt (BEFORE, AFTER, BEFORE again). Each one quit through the inbox `quit` and none hung or
  needed killing. The last one quit at 04:35 ET. No `__Backupscenes` was left behind.
- Worktree: back at **5a9968da2f** (where I found it) with the stashed local edits applied again. `git diff stash@{0}` shows no tracked
  differences. Unity had re-saved one material's float digits during the runs (SelectionRim.mat), so I put that file back from the stash.
  The stash entry `fix04-night director verbs + local edits (gapfix-wt at 5a9968da2f)` is still on the stack as a spare copy. It is safe to
  drop it once you're happy.
- One local edit stays in the untracked director: the `FX` log line in `TrailerShoot.FTrack` (Ark hull, measured volume, domain/control
  volumes, HUD wedges). It only logs.
- Prefs: I backed them up at 02:08 to D:\FootageLoop\clips-fix04\*-before.reg and set AskEveryPlay to 0 for the run. At the end my editors
  had changed 6 values in the Cosmic Shore editor PlayerPrefs (session ids, LaunchFlags fetch time, plus a new ReturnToScreen) and 13 in
  EditorPrefs (project paths, window geometry, session ids, UnityConnectUrlConfiguration, AskEveryPlay, and one deleted
  OpenGameViewOnEnteringPlayModeCache). I put back exactly those (restore-cs.reg, restore-ed.reg). All three keys now match the backups
  with **0 differences**: AskEveryPlay 1, OfflinePreferred 0, ColorSet blueringedoctopus, voyage.state untouched.
  HKCU\Software\Froglet Games\Cosmic Shore never changed.
- Errors: no exception lines in any director log, and 0 `error CS` in the three Unity logs.
- Files: logs are in D:\FootageLoop\trailer-fix04 (director-before.log, director-after.log, director-after2.log (+ -all), director-before2.log).
  Scripts and tables are in C:\Claude\footage-loop\scripts-fix04: sb/sa/sb2/sa2/sb2g director scripts, run.sh, enc.sh, sbs04.sh,
  gen_ass.py (burned-in labels), fx.py (per-second table for one cell), arkx.py (every Ark crossing) and tab-*.md.
