# Performance checkup, 2026-12-02

Goal (Yash): 100+ fps in the lava lamp (menu), arena games and multiplayer.
Sources: the multiplayer test logs (`Tools/Build/net_logs.py`), Load Time Insights, the automatic captures on the
`bugledger/<user>` branches, and the earlier session notes. Every number below is from a record; where one is missing,
the table says so.

## 1. The morning test (2026-12-02, about 04:15-05:50 IST)

Caleb hosted and Yash joined, both in the Unity editor on `bleeding-edge` 9df939b50c (today's tip), for about 90 minutes
and about 15 games. Caleb's editor runs scripts in Release; Yash's runs them in Debug, so Yash's numbers are slower
than a player's and are compared only with Yash's own earlier ones.

The previous comparable run is the 2026-11-23 two-machine test on f4f6930898 (Caleb host, Yash client, editors with the
same settings, Regatta and Broadside then).

| What | 11-23 (f4f6930898) | 12-02 (9df939b50c) | Change |
|---|---|---|---|
| Caleb, return to menu (median of 3) | 11.2 s, worst frame 3.46 s | 8.5 s, worst frame 2.44 s | -24 %, worst frame -30 % |
| Caleb, launch into a game (median) | 9.6 s, worst frame 2.57 s | 4.6 s, worst frame 1.28 s | -52 %, worst frame -50 % |
| Yash, return to menu (median) | 11.5 s, worst frame 4.94 s | 8.8 s, worst frame 3.79 s | -23 %, worst frame -23 % |
| Yash, launch into a game (median) | 13.4 s, worst frame 4.70 s | 4.1 s, worst frame 1.97 s | -69 %, worst frame -58 % |
| Yash, freezes of 3 s or more after the menu was up | 4 in 45 min, longest 7.9 s | 6 in 75 min, longest 4.7 s | about the same rate, longest -40 %; all are scene changes now |
| Caleb, freezes of 3 s or more | 2 in 34 min, longest 3.7 s | 2 in 94 min: **9.4 s** and 3.8 s, both in Cleave | **new: a 9.4 s host freeze in play** |
| fps in play (Caleb, Release, capped at 120) | no capture that day | Grizzly Time 119.2, Lantern Run 116.9, Serpent Hood 103.8 (p95 21.4 ms) | not comparable: no earlier capture of these games |
| Memory (Yash's editor) | managed 1.6 GB -> 2.2 GB over 45 min | managed 1.5 GB -> 2.2 GB over 75 min | the same climb, slower; a leak is not proven |
| Frames over budget in play | not recorded | Grizzly Time p99 11.4 ms; Serpent Hood p95 21.4 ms | not comparable |

What the gains came from (inferred from timing, not separately measured in this test):
- **Returns to the menu**: the plant-limb exit fix (33201fc32a, in #2486), measured alone in a built player as a
  Bloomrush return of 13.5 s -> 11.1 s. Also the KitText fix (58985d4d8c, in #2486), which stops the menu's labels
  being laid out again in the first frames after a return; its own share was never measured.
- **Launches**: the scene-load work of 11-21 (B45) was already in 11-23's commit, so the halving came later; no single
  commit is proven to own it.
- **The once-a-second freeze**: no commit in #2486 is named as that fix, and neither morning record shows a freeze
  that repeats every second.
- **The lava lamp budget**: `bleeding-edge` keeps the 20,000 wait (the 13,000 change was reverted as a design change). That is
  the slower of the two measured builds: built player 90.5 fps against 97.9 at 13,000 (2026-11-27).

Not in this test: a built player, the lava lamp left alone for minutes, four players, a phone.

## 2. What is left toward 100+ fps, ranked

| # | Item | Measured cost | Size | State |
|---|---|---|---|---|
| 1 | **The UI theme sweep with menu windows open.** Each time a window, toast or row comes or goes, the whole menu canvas is re-themed | 60-97 ms of `ThemeManager.Update` per sweep (Caleb, Shombith, Release). With the label re-layout before 58985d4d8c: 370-730 ms frames, up to 18 in 15 s, menu 47-66 fps against 115 bare | S, one file | **PR #2504**: a sweep of the menu canvas 23.9 -> 12.3 ms (Debug, edit mode) |
| 2 | **Host freeze in Cleave**: 9.4 s (script Update) and 3.8 s (physics), host only, in play | Relay drops a player at about 10 s | M, cause unknown | Looked into (#2509, merged): cause not found; an AI-only rerun did not freeze. An online editor freeze now names its script: read the host's `stallFrame` line after the next two-machine Cleave test. #2511 (merged) cut the Swordfish AI's sword search, 45-55 ms a frame on the host |
| 3 | **Return to the menu** | 8.5 s, worst frame 2.4 s (Release editor); built player 10.9-11.2 s with 4 frames over 1 s. Made of: about 1,900 texts generated in the first menu frame (0.8-1.0 s), scene integration 0.8 s, garbage collection 0.4-0.9 s, the menu vessel's 2,048 prisms | M-L | Part fixed in the 2026-12-03 PR (the menu vessel's 2,048 contacts, below); the texts, the scene integration and the garbage collection are open |
| 4 | **Lava lamp itself, built player** | 90.5 fps on `bleeding-edge` (p99 21.8 ms, 4 frames over 50 ms); Release editor 104-115 fps on Caleb's PC (capped at 120); 68.6 on Shombith's (Ryzen 5 2600X) | M | The biggest single term that grows is the light fauna scans (item 6) |
| 5 | `ControllerButtonPress.Start`: 1.3 s in one frame when the end-of-game screen opens | 1.3 s, one profile | S | Open, not looked at |
| 6 | Light fauna scans grow with the prisms in the cell | 12-16 ms at 20,000 prisms (Release editor), 27 ms at 24,000 (built player) | M | Open (ecology area) |
| 7 | Manta freestyle stutter on Garrett's PC | No capture from his PC: his editor is in Debug, which captures nothing. 902e33dfc1 (merged) sends a light record in Debug | ? | Waiting for one play from Garrett with 902e33dfc1 |
| 8 | KitText fix 58985d4d8c, its effect | Caleb's menu captures after it: canvas rebuild max 2 ms (was 307-316 ms), 104-115 fps, no frame over 200 ms; whether a window was open is not recorded | - | Likely working; confirm with item 1's capture |
| 9 | Mono build trial for faster non-timing builds | Not fps: build time only | S | Needs a build slot |

## 3. What happened this checkup

- PR #2504: the UI theme sweep (item 1). Measured in batchmode Unity on 9df939b50c (edit mode, Debug code, i7-8700K):
  one sweep of Menu_Main's canvas (5,271 graphics, 30 sweeps a run, two runs each) took 23.9 and 62.4 ms median before
  (minimum 22.5 and 24.5) and 12.3 and 10.5 ms after (minimum 10.4 and 10.0): about half. Same colours, same objects.
  Not measured: in play with windows open, or in Release.
- The PR rechecked before merging (2026-12-02): still level with `bleeding-edge` 9df939b50c, and no other branch
  touches `UIThemeLive`. Three small changes: a text that turns its vertex gradient on after it was settled is swept
  again; the record of a root canvas that was destroyed is dropped (it stayed until the next theme change); and the
  test now counts what each sweep painted, so it fails on a sweep that never skips (it only checked colours before,
  which the old sweep also passed).
- Found in passing: `ColorSetUIThemeTests.EveryShippedSet_GivesTheConsolesTheme` fails on `bleeding-edge` (Dusk's
  SurfaceVeryDark is #150100 in the game, #000818 in the console's themes.css).

## 4. 2026-12-03: the menu vessel's 2,048 prism contacts (part of item 3)

The 2026-11-27 capture's frame 3 (535 ms) is explained. A batch of 2,048 cloned prisms stood at its parent's origin with
colliders on for the physics steps between being cloned and being laid, and the menu vessel is at that origin: 7,684
trigger callbacks, 2,048 prisms "destroyed" (effect request, stat raise, sound each) and then reset by the lay. 255 ms
of physics and 37 ms of collision drain in that frame, at every start and every return to the menu.

Fix: batch prisms wait far below the world until the lay poses them (`EnvironmentPrismPool.LayWaitPosition`). The laid
world is unchanged. Compiled offline with 0 errors; not run in Unity and the saving not measured yet.

Still open in item 3, in order of cost: about 1,900 texts generated in the menu's first frame (0.8-1.0 s; 1,760 of
them auto-sized, most in windows that are not on screen), scene integration 0.8 s, garbage collection 0.4-0.9 s.

## 5. 2026-12-03: the lava lamp after the day's merges

Every lava-lamp record sent since the checkup (Release editors; Yash's editor runs Debug code and sent none):

| Who, commit | Vessel | fps | CPU busy | GPU | Worst frames |
|---|---|---|---|---|---|
| Caleb, 45bc6a36cf (every merge to 12-03 05:54 IST but #2552) | Squirrel | **118.3** (cap 120) | 6.5 ms | 2.5 ms | none over 14 ms |
| Caleb, 0dc90af274 (12-03 00:57 IST), two records | **Meerkat** | 87.3 / 82.8 | 10.2 / 10.8 ms | 6.4 / 8.8 ms | a 0.4 s run of 34-39 ms frames, CPU and GPU both |
| Gradi, 607eec5a0b and 68c4924c5e, four records (RTX 3080, capped at 60) | Squirrel | 56.5-58.8 (cap 60) | 6.5-8.6 ms | 4.7-6.4 ms | one 150-357 ms frame in three of the four (held in the game; outside the Profiler's 180 frames) |

- **With the Squirrel there is no drop**: Caleb's 118.3 fps on today's merges is the best his PC has recorded (106-115
  before). Gradi's CPU time, 6.5-8.6 ms, is above 100 fps; his records are capped at 60.
- **With the Meerkat the lava lamp loses about 30 fps** on Caleb's PC, and that was before the two tunnel-look merges of
  12-03 (#2541, #2549), which are not measured. Where it goes: the GPU doubles (the tunnel lens is a full-screen scene copy
  and a full-screen shell march whenever any tunnel is live, on screen or not), `SolitonTunnelView.Draw` 1.26 ms of CPU
  (the reticle mesh, rebuilt each frame), `Meerkat.Swallow.Move` 0.31 ms.
- Gradi's long frames: the Profiler window caught `LightFauna.Tick.PrismScan` at 11.6 ms in one frame (item 6) and an
  Entities `ResolveSceneReferenceSystem` at 21 ms in another; the 150-357 ms frames themselves were not caught.

Fixed now: the reticle (PR from `claude/lavalamp-perf-1203`), 1.22 -> 0.44 ms per reticle offline, same vertices.
Not touched: the tunnel lens, because Yash's `meerkat/tunnel-spacetime-view` is changing that pass and its shader
right now. The lens could skip its two full-screen passes when no tunnel's bounding sphere is in view and the camera
is in none, if the shader leaves a pixel whose ray misses every tube unchanged: to be checked on that branch.
