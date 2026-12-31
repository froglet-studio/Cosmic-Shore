# The freeze when a match returns to the menu (2026-12-31)

What the 4 to 5 s frame is, where the unnamed 3.6 s went, what was fixed, and what only Unity can still tell us.

**Data.** The load reports of four returns on 29-30 December (`bugledger/yskha`: two from Slingshot;
`bugledger/bidipta`: two from Skim Race), the frozen-frame marks of 20 recorded returns on four machines (16-30 December), the code of the
load path, and the same return run in Amoebius. All the Unity data is the editor. yskha's machine sent no session record
for those dates, so its two freezes are matched to the 20 by shape, not measured marker by marker.

## The short answer

- **The big frame is one frame doing two jobs.** Unity swaps the scenes (about 3.2 s), and then, in the same frame, every
  script in the new menu runs its `Start` and the menu's first layout and drawing happen (about 1.5 to 2 s).
- **The load report filed the second job under the wrong name.** It said "200 ms pre-spawn delay: 2.4 s". The delay is
  200 ms; it only happened to begin inside the long frame.
- **The unnamed 3.6 s is five things in a row**, all behind or lifting the loading screen. One of them, a 0.75 s pause
  that is only useful while the game is booting, is gone from the return now.
- **The big frame itself is not fixed.** Its largest parts need one more recorded return in Unity to pick the right cut.
  That recording now names them by itself.

## 1. The big frame

Medians of the 20 recorded returns, in milliseconds. The lines are nested, so they do not add up to the total.

| Part | ms | What it is |
|---|---|---|
| Whole frame | about 4,670 | The mark adds the start of the following frame, so the frame is a little shorter |
| Scene swap (`UpdatePreloading`) | 3,190 | Everything in the three lines below |
| - garbage collection | 940 | Unity's own collect inside every scene swap |
| - waking the new scene (`AwakeFromLoad`) | 970 | Menu_Main holds 14,093 script components, 4,631 images and 1,754 texts |
| - the rest | about 900 | Destroying the match's scene and linking up the new one |
| Every script's `Start` | 990 | See "which script" below |
| Layout, text, drawing | about 590 | The menu's first picture; the 2 December check-up put its text at 0.8-1.0 s on another machine |

**Which script.** In Amoebius the whole `Start` queue took 539 ms and one script took 457 of them:
`ArcadeExploreView.Start`, which fills and measures the game grids of the Arcade and Arena windows while both are closed.
Read this as a ranking, not a cost: Amoebius's layout maths is far slower than Unity's, and that is most of the 457.

**A second frame** of 0.64-0.90 s follows it on every return (the vessel spawns in it). Not yet named.

**Skim Race has one more**, 1.1 and 2.0 s, just after the load is asked for and before the scene swap (Slingshot: 0.2 s).
Amoebius shows no such difference between the two games. Not yet named.

## 2. The unnamed 3.6 s

| ms | What it is | Now |
|---|---|---|
| 650-750 | The menu's cell waits 0.75 s after the player is ready before building its world | **Removed on a return** |
| 320-530 | One frame, the one in which the world's own cover lets go | Named as part of the held splash; its contents need a recording |
| about 700 | The game's own `GC.Collect` behind the loading screen (worked out from the frame's length, not measured) | Has its own line in the report |
| about 300 | The rest of that frame and two settling frames | Has its own line |
| about 1,200 | The loading screen dissolving into the menu | Has its own line. Deliberate look, left alone |

The remaining 150 ms is small gaps. The 1.5 s settle window (`menuReturnSettleSeconds`) costs nothing extra today: it
runs beside the world's build, which finishes later.

## 3. What changed

1. **The 0.75 s pause is skipped on a return from a match.** It lets a *booting* menu's network and audio start-up clear
   first. On a return the session is already running and the loading screen is opaque. Game entries already skipped it.
   A normal boot keeps it. Expected: about 0.7 s less loading screen. Nothing the player sees changes.
2. **The Arcade and Arena grids are measured once less when they fill.** A check for unreachable cards re-measured every
   card although the step before had just measured all of them. It now does so only if something sticks out. Small.
3. **The load report names the time.** New lines for everything in section 2, plus "First frame after the scene load",
   which takes that frame's time back from any wait that started inside it. Older reports read exactly as before.
4. **Frozen frames name scripts.** None of the 20 recorded returns named one, because Unity's names end in ` [Invoke]`
   and the old test did not match them, so no script was recorded at all (found and fixed on Ys-work, `5a3d64be07`; an
   earlier version of this note gave a wrong reason). Scripts now also get their own list, since each is far shorter
   than the engine's containers, `Awake` and `OnEnable` are included, and every frame over 150 ms in a load report
   carries the same line.

**Checked in Amoebius**, old code against new, Slingshot → menu: the world starts building 66 ms after the player is
ready instead of 1,366 ms, and unnamed time went from 4,443 ms to 19 ms. Skim Race: 41 ms unnamed. Run again
with Ys-work merged in: 66 ms and 17 ms after Slingshot, 75 ms and 29 ms after Skim Race. **The 0.7 s saving is not
measured**: Amoebius counts waits in frames, not seconds. No Unity editor has run any of this.

## 4. What needs a measurement in Unity

One recording settles most of it. Pull the branch, set the editor to Release code optimization, close other Unity
windows, play online, and do two returns each from Slingshot and Skim Race. Stop Play; the reports send themselves.

| Question | Where to read it | What it decides |
|---|---|---|
| Did the return get about 0.7 s shorter? | The gap between "Client ready" and the world's lay: under 0.1 s | Keeps or reverts change 1 |
| Which scripts hold `Start` and `Awake`? | The big frame's `scripts:` list. The record's `stallMarkers` line must show more than 0 script callbacks; at 0, Unity does not offer them and only our own markers are named | If `ArcadeExploreView.Start()` is over 100 ms, fill those grids when their window first opens |
| How much is text? | The `TMP` markers of the big frame | Over 500 ms: build off-screen windows' texts later, spread over frames |
| Is our own collect redundant? | "Covered garbage collect" | Unity has already collected in the swap. Before removing ours, check that no collect over 50 ms lands in the first minute of the menu |
| What is in the cover's last frame, the second frame, and Skim Race's early frame? | Their stall lines | Names three blocks of 0.3 to 2 s each |

Check first that the big frame's `PlayerLoop` figure is close to its length. If it is not, the reading is one frame off
and the names belong to a neighbour (`StallFrameMarkers.ReadLastFrame`).

## 5. The frame-rate captures

The two flagged captures (44-46 fps) are not usable: Debug code, and other Unity processes using 350-377% of a core.
There are two clean ones of the same menu from the same day on `bugledger/bidipta` (Release code, nothing else running,
built-in Radeon graphics): **57.7 fps with 13,234 prisms and 56.4 fps with 19,814**, 13.5 and 14.5 ms of CPU work. The
disabled renderers (15,946 and 22,879) are there too. So half as many prisms again cost about 1 ms on that machine.

A third capture from that laptop, 21 fps with freezes of 1.2 and 2.4 s, was taken with 1 GB of memory free: Windows was
paging. Memory is worth checking first when that machine freezes.

**A lead, not measured:** the Voyages board keeps updating its map and route every frame while its window is closed. It
is the largest per-frame script in Amoebius's menu, inflated by the same layout maths. Read `VoyageBoard.Update()` in a
Unity profile before touching it. Slingshot's 16.3-18.6 ms a frame was not looked into here.
