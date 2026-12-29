# Fix 03: does the ecology always bring a Frenzy down? (Gbox, night of 2026-12-18)

Commit under test: **5a9968da2f** "feat(ecology): the ecology always brings a Frenzy down" (origin/claude/project-thread-l245ht).
In a Frenzy every fauna species' cap drops to its seed floor (`Cell.ResolveFaunaCap` -> `FaunaReproductionRules.FrenzyCap`),
and escort worlds stop luring fauna onto the Ark while in a Frenzy.

**Short answer: not shown, and probably not yet.** The commit compiles and its test passes, but in these runs it did not make a Frenzy
come down faster, and the Frenzies that never came down stayed up with or without it. The Frenzies I measured are held by the
**prism-count backstop** (LiveBlockCount against the cell's FrenzyExit count), not by volume, and the prisms holding them are mostly
squad trail (escort worlds) or prisms that keep appearing with no ship in the cell (freestyle Scarab). Capping fauna at the seed floor
leaves fewer grazers to eat those prisms, so where it changed anything it made the lift slower, not faster.
**Caveat found at the end of the night:** in freestyle, deactivating the ships did not stop their prisms arriving (the ships' domains kept
gaining ~26 prisms a second with no active ship, check run below), so the two freestyle "never" results are my staging, not the ecology.
The escort results are not affected by that: escort cells hold every ship's trail in a Frenzy, and their counts fell once the ships were gone.

## 1. Build and tests

- `D:\CosmicShoreBuild\gapfix-wt` moved from 4f0e177843 to **5a9968da2f** (`git checkout --detach`; none of the commit's 6 files had local
  edits, so the director verbs and the other local changes stayed as they were; no stash needed).
- Unity 6000.3.17f1 batchmode compile: **0 errors** (`error CS` count 0 in D:\FootageLoop\clips-fix03\tests-unity.log).
- Edit-mode `CosmicShore.Tests.FaunaReproductionRulesTests`: **24/24 passed**, including **FrenzyCap_HoldsAtTheSeedFloor**
  (results: D:\FootageLoop\clips-fix03\tests-FaunaReproductionRules.xml).

## 2. How BEFORE and AFTER were run

- Same build. BEFORE = a local runtime switch `Cell.Fix03OldFrenzyCap = true` (director verb `fz03old on`): `ResolveFaunaCap` skips the
  Frenzy branch and the escort lure stays on in a Frenzy, i.e. exactly 4f0e177843's behaviour. AFTER = the switch off (the commit as is).
  The switch was two local lines in Cell.cs and ArkEscortRun.Chaos.cs; **I reverted both after the runs** (gapfix-wt's game code is exactly
  5a9968da2f again; the director's `fz03old` verb now only logs that the switch is gone).
- Escort: eseed 12 (Garland Shallows -> Scarab Reef -> The Swarm -> Maw), d4, squad Squirrel, Sparrow, Rhino, all AI, claim AI on, holder on.
  Scarab: once Scarab was in Frenzy with the squad at its core (it got there on its own every run), I **deactivated all three ships**
  (`despawn all`) and timed the lift. The Ark is not a ship: it kept sailing and left the cell 150-170 s later.
- Garland: the squad leaves it on its own when the Ark sails on to Scarab; I time from the first sample with no ship inside.
- Non-escort cell: freestyle with the **Scarab Scramble Cell Config** (same Frenzy lines as escort Scarab: count enter 5810 / exit 5600) and
  7 ships (my Squirrel on autopilot + 6 AI Squirrel/Sparrow/Rhino). Once it reached Frenzy on its own, all 7 ships were deactivated.
  (Scarab Scramble the arcade game has no fauna or flora at all, and freestyle Kelpwood's tadpoles ate it down to 11k volume and it never
  came near Frenzy, so neither could test this.)
- New director verbs (local, uncommitted, gapfix-wt TrailerShoot.cs): `fz03old on|off`, `ftrack SPEC EVERY` (logs every cell every N game s and every
  phase change), `ft SPEC`, `despawn all|CELL`, `waitlift CELL MAXGAMESEC`.
- All times are **game seconds** (the director runs at captureFramerate 60, so game time is exact whatever the real frame rate).
  Samples every 10 game s. "Fauna body" = live HealthPrisms under each fauna's transform (count / volume); it misses most of the body for
  some species, so treat it as a rough read. Logs: D:\FootageLoop\trailer-fix03\director.log (+ director-part1.log);
  per-run extracts and tables in C:\Claude\footage-loop\scripts-fix03 (log-sb, log-sa, log-sb2, log-sa2x, log-ksb, log-ksa3; `episodes.py`, `fparse.py`).

## 3. Time from the ships leaving to the Frenzy lifting

| cell | run | BEFORE (old rule) | AFTER (5a9968da2f) |
|---|---|---|---|
| Scarab Reef (escort) | pair 1 (filmed) | **+53.5 s** (Frenzy t 233.3, ships gone t 253.7, lifted t 307.2) | **+167.0 s** (Frenzy t 668.8, ships gone t 692.6, lifted t 859.6, the moment the Ark sailed out) |
| Scarab Reef (escort) | pair 2 | **+15.5 s** (ships gone t 523.3, lifted t 538.8) | **+21.1 s** (ships gone t 250.3, lifted t 271.4) |
| Garland Shallows (escort) | pair 1 | **never in 235 s** (Frenzy from t 125.3, empty from ~t 199.5, still Frenzy at t 434.4) | natural Frenzy lifted **+28 s** after the ships left, only when the Ark's hull left the cell (count 11,406 -> 11,121, 26 under the line); my 1 s push back into Frenzy at t 677.8 (count 11,227) then **never lifted in 196 s** |
| Garland Shallows (escort) | pair 2 | **never in 72 s** (empty from ~t 467, run ended t 538.8, count 11,636 vs line 11,147) | lifted with ships still inside (Frenzy t 150.0 -> 187.5); my push at t 235.0 lifted in 1.1 s (count 10,400, under the line) |
| Garland Shallows (escort) | pair 3 (despawn at leg 1, then a 1 s push) | natural Frenzy t 1938.5 lifted t 1976.0 (37.5 s) with the squad still there, at the moment the Ark left; push at leg 1 lifted in 0.4 s (count 10,662, under the line) | natural Frenzy t 2174.7 lifted t 2210.7 (36 s) as the Ark left; a second natural Frenzy t 2236.2 lifted **+9.5 s after the ships left** (t 2271.2, count 11,763 -> 11,108); push at leg 1 lifted in 0.4 s (count 11,077) |
| Scarab Scramble config (freestyle; **confounded**, see the check run) | 1 | **never in 300 s** (Frenzy t 737.6, 7 ships gone t 737.7, still Frenzy at t 1038.2) | **never in 300 s** (Frenzy t 1507.3, 7 ships gone t 1507.5, still Frenzy at t 1807.9) |

Every number above is n = 1. The 1 s "push" (a phase floor for 1 s, then released) only tests whether the count is still over the line; when it is under, the cell drops straight back to Calm. Run-to-run spread inside the same rule (Scarab BEFORE: 15.5 s vs 53.5 s) is bigger than any BEFORE/AFTER gap I can claim.

## 4. Tables (every ~10 game s, from the moment the ships left)

LiveBlockCount is the number the Frenzy rides on in every run below; the FrenzyExit count is in brackets. FrenzyExitVolume is 388,000 for Scarab and
2,519,642 for Garland, far above LiveVolume in every sample, so the volume rung never held a Frenzy tonight.

### Scarab Reef, escort, pair 1 BEFORE (ships deactivated t 253.7)

| s after ships left | phase | LiveVolume | LiveBlockCount (exit) | fauna | body prisms / vol | by species | Ark in cell |
|---|---|---|---|---|---|---|---|
| 0 | Frenzy | 162,036 | 6,115 (5,600) | 9 | 9 / 2 | TadPole 9 | yes |
| 16 | Frenzy | 159,661 | 6,013 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 26 | Frenzy | 157,786 | 5,928 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 36 | Frenzy | 149,398 | 5,814 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 47 | Frenzy | 130,938 | 5,670 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| **54** | **Calm** | 128,130 | 5,586 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 77 | Calm | 129,454 | 5,416 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 107 | Calm | 131,639 | 5,190 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 138 | Calm | 133,766 | 5,019 | 14 | 32 / 85 | MassBrittlestar 2, TadPole 12 | yes |
| 158 | Calm | 111,078 | 4,809 | 11 | 29 / 85 | MassBrittlestar 2, TadPole 9 | leaving |
| 178 | Calm | 64,578 | 4,466 | 11 | 29 / 85 | MassBrittlestar 2, TadPole 9 | no |

### Scarab Reef, escort, pair 1 AFTER (ships deactivated t 692.6)

| s after ships left | phase | LiveVolume | LiveBlockCount (exit) | fauna | body prisms / vol | by species | Ark in cell |
|---|---|---|---|---|---|---|---|
| 0 | Frenzy | 162,745 | 6,168 (5,600) | 9 | 9 / 6 | TadPole 9 | yes |
| 17 | Frenzy | 159,608 | 6,076 | 10 | 19 / 44 | MassBrittlestar 1, TadPole 9 | yes |
| 38 | Frenzy | 148,006 | 5,945 | 10 | 19 / 44 | MassBrittlestar 1, TadPole 9 | yes |
| 58 | Frenzy | 151,028 | 5,952 | 10 | 19 / 44 | MassBrittlestar 1, TadPole 9 | yes |
| 78 | Frenzy | 153,620 | 5,975 | **2** | 2 / 5 | TadPole 2 | yes |
| 98 | Frenzy | 156,212 | 5,981 | 2 | 2 / 5 | TadPole 2 | yes |
| 119 | Frenzy | 158,804 | 5,987 | 2 | 2 / 5 | TadPole 2 | yes |
| 129 | Frenzy | 160,532 | 5,993 | **0** | 0 / 0 | - | yes |
| 139 | Frenzy | 161,871 | 5,996 | 6 | 15 / 43 | MassBrittlestar 1, TadPole 5 | yes |
| 159 | Frenzy | 137,658 | 5,832 | 6 | 15 / 43 | MassBrittlestar 1, TadPole 5 | leaving |
| **167** | **Calm** | 85,355 | 5,575 | 6 | 5 / 6 | MassBrittlestar 1, TadPole 5 | no |

What happened here: the grazers fell from 10 to 2 (and once 0) and were not replaced above that, the count stopped falling at ~5,950 and then
**crept up** (+3 prisms and +1,296 volume every 10 s, perfectly steady) while the Ark sat in the cell, and the Frenzy only ended when the Ark's hull
sailed out and took ~250 prisms and ~50k volume with it. In BEFORE pair 1 the grazers stayed at 14 and ate the count under the line at +54 s with the
Ark still inside.

### Scarab Reef, escort, pair 2 (short: both lifted fast)

| rule | s after ships left | phase | LiveVolume | LiveBlockCount (exit 5,600) | fauna |
|---|---|---|---|---|---|
| BEFORE | 0 / 14 / **16** | Frenzy / Frenzy / **Calm** | 143,055 / 125,925 / 124,255 | 5,786 / 5,620 / 5,592 | 12 / 14 / 14 (MassBrittlestar 2, TadPole 12) |
| AFTER | 0 / 16 / **21** | Frenzy / Frenzy / **Calm** | 97,723 / 95,495 / 95,568 | 5,898 / 5,680 / 5,599 | 13 / 14 / 14 (MassBrittlestar 1, TadPole 13) |

### Garland Shallows, escort, pair 1 BEFORE (empty of ships from ~t 199.5; Ark gone ~t 210)

| s after ships left | phase | LiveVolume | LiveBlockCount (exit) | fauna | by species |
|---|---|---|---|---|---|
| 0 | Frenzy | 726,304 | 11,781 (11,147) | 3 | MassBrittlestar 2, QuadFish 1 |
| 30 | Frenzy | 624,540 | 11,281 | 0 | - |
| 60 | Frenzy | 620,754 | 11,236 | 0 | - |
| 91 | Frenzy | 609,429 | 11,207 | 4 | MassBrittlestar 2, QuadFish 2 |
| 121 | Frenzy | 608,290 | 11,226 | 4 | MassBrittlestar 2, QuadFish 2 |
| 151 | Frenzy | 608,290 | 11,230 | 0 | - |
| 182 | Frenzy | 608,290 | 11,230 | 0 | - |
| 212 | Frenzy | 608,268 | 11,228 | 4 | MassBrittlestar 2, QuadFish 2 |
| 235 | Frenzy | 608,268 | 11,256 | 0 | - |

### Garland Shallows, escort, pair 1 AFTER (empty of ships from ~t 639.6)

| s after ships left | phase | LiveVolume | LiveBlockCount (exit) | fauna | by species | Ark in cell |
|---|---|---|---|---|---|---|
| 0 | Frenzy | 760,615 | 11,672 (11,147) | 1 | QuadFish 1 | yes |
| 20 | Frenzy | 713,666 | 11,406 | 0 | - | no |
| **28** | **Calm** | 654,608 | 11,121 | 0 | - | no |
| 38 | Frenzy (my 1 s push) | 653,764 | 11,227 | 0 | - | no |
| 80 | Frenzy | 650,024 | 11,211 | 2 | MassBrittlestar 1, QuadFish 1 | no |
| 131-182 | Frenzy | 645,473 | 11,219 (flat for 50 s) | 0 | - | no |
| 212 | Frenzy | 637,433 | 11,176 | 2 | MassBrittlestar 1, QuadFish 1 | no |
| 232 | Frenzy | 632,959 | 11,149 (2 over the line) | 2 | MassBrittlestar 1, QuadFish 1 | no |

Garland has 0 to 4 creatures at any time, BEFORE and AFTER, so the new cap has nothing to cap there. The count only moves when a
MassBrittlestar is in the cell (it falls ~20 prisms per 10 s); with no creature it is flat for minutes.

### Freestyle, Scarab Scramble config, BEFORE (7 ships deactivated t 737.7)

| s after ships left | phase | LiveVolume | LiveBlockCount (exit) | fauna | by species |
|---|---|---|---|---|---|
| 18 | Frenzy | 61,221 | 5,987 (5,600) | 34 | MassBrittlestar 4, TadPole 30 |
| 48 | Frenzy | 64,946 | 6,492 | 33 | MassBrittlestar 3, TadPole 30 |
| 78 | Frenzy | 67,670 | 6,812 | 34 | MassBrittlestar 4, TadPole 30 |
| 108 | Frenzy | 76,824 | 7,829 | 34 | MassBrittlestar 4, TadPole 30 |
| 148 | Frenzy | 87,605 | 9,002 | 32 | MassBrittlestar 4, TadPole 28 |
| 198 | Frenzy | 97,622 | 10,114 | 34 | MassBrittlestar 4, TadPole 30 |
| 248 | Frenzy | 110,080 | 11,443 | 34 | MassBrittlestar 4, TadPole 30 |
| 298 | Frenzy | 122,214 | **12,811** | 34 | MassBrittlestar 4, TadPole 30 |

With no active ship in the cell and flora growth frozen by the Frenzy, the count **more than doubled** in 300 s. See the check run below: this is
most likely the deactivated ships' trails still arriving.

### Freestyle, Scarab Scramble config, AFTER (7 ships deactivated t 1507.5)

| s after ships left | phase | LiveVolume | LiveBlockCount (exit) | fauna | by species |
|---|---|---|---|---|---|
| 0 | Frenzy | 59,024 | 5,828 (5,600) | 28 | MassBrittlestar 1, TadPole 27 |
| 31 | Frenzy | 61,857 | 6,321 | 28 | MassBrittlestar 2, TadPole 26 |
| 61 | Frenzy | 71,658 | 7,418 | 28 | MassBrittlestar 2, TadPole 26 |
| 91 | Frenzy | 80,811 | 8,437 | 28 | MassBrittlestar 2, TadPole 26 |
| 121 | Frenzy | 87,692 | 9,196 | 27 | MassBrittlestar 2, TadPole 25 |
| 151 | Frenzy | 96,983 | 10,175 | 27 | MassBrittlestar 2, TadPole 25 |
| 181 | Frenzy | 104,446 | 11,014 | 24 | MassBrittlestar 2, TadPole 22 |
| 241 | Frenzy | 124,171 | 13,179 | 24 | MassBrittlestar 2, TadPole 22 |
| 300 | Frenzy | 140,226 | **14,891** | 24 | MassBrittlestar 2, TadPole 22 |

The new cap does show here: the creatures stop being replaced (28 -> 24 over 300 s, against 30-34 held in BEFORE). It changes nothing about the
outcome, because the count is driven by prisms that keep arriving (about 30 a second, see bug 2), not by the creatures.

### Check run: do deactivated ships still lay prisms? (freestyle, Scarab Scramble config, Calm, 7 ships deactivated t 2392.7)

| game t | phase | blocks | Jade vol | Gold vol | Ruby vol | active ships |
|---|---|---|---|---|---|---|
| 2392.8 (just after) | Calm | 2,735 | 4,094 | 954 | 13,958 | 0 |
| 2399.9 | Calm | 2,966 | 5,026 | 1,194 | 14,273 | 0 |
| 2407.3 | Calm | 3,282 | 5,732 | 1,434 | 16,592 | 0 |
| 2414.6 | Calm | 3,340 | 6,439 | 1,661 | 15,560 | 0 |
| 2422.1 | Calm | 3,428 | 7,357 | 1,901 | 15,045 | 0 |
| 2436.8 | Calm | 3,877 | 8,902 | 2,368 | 14,137 | 0 |

The fleet's own domains (Jade, Gold) more than doubled in 44 s with every ship deactivated; the creatures (30 TadPoles, 2 MassBrittlestars)
did not change. So in freestyle the freestyle results above measure trail that keeps arriving, not the ecology. (Blue, the fourth fleet
domain, is not in the director's readout.)

## 5. Video

**C:\Claude\game-fixes\03-frenzy-comes-down.mp4** (90 s, 1920x540, h264, 18.3 MB, no audio). Side by side, BEFORE left, AFTER right, escort pair 1:
the same fixed camera on Scarab Reef (`orbit name:ArkwayCell_1 1500 450 0 30`, fov 55), starting the moment the ships were deactivated, 180 game
seconds at 2x speed. Top right: game seconds since the ships left. Bottom left: FRENZY until the lift, then "FRENZY LIFTED at +54 s" / "+167 s".
What you can see: the faint red Frenzy cage around the nucleus, and when it lifts the cage turns teal (the squad's claim colour), at video 0:26 on the
left and 1:23 on the right. The Ark sails through both frames on different paths (the two runs differ). Fauna are specks at this distance and the
lavender cytoplasm shards fill the foreground, so "fauna eating it down" does not read on camera; the cage colour and the labels carry it.
Sources: D:\FootageLoop\clips-fix03\fz03-b-scarab.mp4, fz03-a-scarab.mp4 (1280x720, 30 fps = 2x game) and .sheet.jpg contact sheets;
raw frames in D:\FootageLoop\trailer-fix03\raw. Last night's 01/02 videos in this folder are untouched.

## 6. Ratings (1-5, honest)

| what | rating | why |
|---|---|---|
| The commit does what it says in code (cap at seed floor in a Frenzy, no lure) | 4 | Test passes, compiles, the AFTER logs show fauna held low in Scarab's Frenzy (2 to 10 instead of 9 to 14). |
| "The ecology always brings a Frenzy down" in play | **1-2** | Escort Scarab came down in both rules, AFTER not faster (+167 vs +54, +21 vs +16). Garland came down only when the Ark's hull or a MassBrittlestar took the count under the line, in both rules, and otherwise sat in Frenzy for 200+ s with 0-2 creatures. Freestyle is confounded by my staging. |
| Evidence quality | 2 | Real game, exact game-time logs, but n = 1 per cell and rule, and the variance between repeats is large. |
| Video | 2 | Readable as a phase change (red cage -> teal, labels), but it does not show creatures eating anything. |

## 7. Bugs and design notes (described only, nothing changed or committed)

1. **The count backstop, not mass, holds these Frenzies, and nothing ages it out.** Every Frenzy tonight was LiveBlockCount over FrenzyEnter
   (Scarab 5,810, Garland 11,747) with LiveVolume far under the volume rung (Scarab ~60-160k vs 391k; Garland ~600-760k vs 2.53M). The exit is
   only 210 (Scarab) / 600 (Garland) prisms under the enter line. In Garland the prisms left behind are the squad's (count 1,263 at the start of the run,
   ~11,800 after the squad passed), and with 0-4 creatures in the cell they just stay: flat at 11,219-11,230 for minutes. So "the ecology brings it down"
   can only work where there are enough grazers for the prisms that are left. Capping grazers at the seed floor in a Frenzy works against that in
   cells whose Frenzy is squad trail. Options to consider: let the trail of vessels that left decay in a Frenzy, measure the backstop on
   ecology prisms only, or count the Frenzy's own grazing as the way out (eat rate floor) rather than the population.
2. **A deactivated vessel's prisms keep arriving.** Freestyle: +6,800 (BEFORE) and +9,000 (AFTER) prisms in 300 s, and +1,150 in 44 s in the check run,
   all in the fleet's domains, with every vessel GameObject inactive. Either the trail is spawned by something that outlives the vessel, or queued/growing
   prisms keep landing. It may matter for real play too (a player who leaves or disconnects). Separately, escort Scarab AFTER pair 1 gained exactly
   +3 prisms and +1,296 volume every 10 s while the Ark sat in the cell in a Frenzy (Ark regrowth is supposed to be off then); source not found.
3. **The Ark's hull counts as the world's prisms and volume** (same as fix02 bug 4): in 2 of the 4 escort Scarab runs and 1 Garland run the Frenzy
   ended at the moment the Ark sailed out of the cell, because its ~250 prisms / ~50k volume left the count.
4. **Garland's Frenzy line sits just above what a squad leaves.** Garland entered Frenzy in all 4 escort runs while the squad was there (t 125, 535, 150, 394),
   at ~11,750-11,870 prisms. That is the squad's trail, not the world's ecology.
5. Fauna populations in Scarab's Frenzy dropped to 0-2 in AFTER pair 1 and stayed there for ~50 s, even though the seed floor should top a species back up;
   the spawner waves may be slower than the deaths. (In AFTER pair 2 they stayed at 13-14.)
6. Director only: `FTrack`'s fauna body volume reads only HealthPrisms under the fauna's transform; for TadPoles that is 1 prism per creature.

## 8. Housekeeping

- Unity: my director editor (gapfix-wt) only; no other Unity editor or Claude CLI was running when I started. I restarted it 3 times (to abandon the
  arcade and Kelpwood attempts), deleting gapfix-wt\Temp\__Backupscenes each time. Unity quit through the inbox `quit` at 05:17 ET. Garrett's main checkout and C:\Claude\parity-golden were never touched; nothing was committed or pushed.
- Prefs: backed up at 02:11 (D:\FootageLoop\clips-fix03\*-before.reg), AskEveryPlay set to 0 for the run. At the end my editors had changed 11 values in
  the Cosmic Shore editor PlayerPrefs (session ids, daily-challenge dates, SettingsModifiedUtc, PT_Run, LaunchFlags, **OfflinePreferred**, plus a new
  ReplayDeviceId) and 13 in EditorPrefs (session ids, UnityConnectUrlConfiguration, AskEveryPlay, 9 MCP relay port/pid entries from my editors). I put back
  exactly those from the backups (restore-cs.reg, restore-ed.reg) and the three keys now match the backups with **0 differences** (AskEveryPlay 1,
  OfflinePreferred 0, ColorSet blueringedoctopus, voyage.state untouched: no escort berthed). HKCU\Software\Froglet Games\Cosmic Shore never changed.
- Errors: the director log has no exception lines. The Unity logs hold only editor noise (SearchDatabase index ArgumentOutOfRange at boot, 403s from
  offline services) and stack dumps from the three editors I killed.
- Scripts: C:\Claude\footage-loop\scripts-fix03 (s*/k*/g*/kv director scripts, run.sh, enc.sh, sbs03.sh, fparse.py, episodes.py, prefdiff.py).
