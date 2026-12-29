# E020 shoot notes: the Ark escort voyage (Gbox, night of 2026-12-14/15)

Setup: worktree D:\CosmicShoreBuild\loop-latest-wt (director + FMOD NRT capture, uncommitted), director dir
D:\FootageLoop\trailer-e020 (raw frames under raw\NAME), scripts C:\Claude\footage-loop\scripts-e020. Every take
1280x720 60 fps, game audio (FMOD NRT, loudnorm -16 LUFS), NAME.sheet.jpg contact sheet. Time scale 1.
Look on every take: `hud off`, `shields off`, `colorset photic`, `sky _CellOverlayStrength 0`, `gamevol 0.5 1`.

New director verbs tonight (TrailerShoot.cs, local, uncommitted):
- `escort D CLASS,CLASS,CLASS [intro]`: sets sail from the menu exactly as the Voyage window does
  (`VoyageLaunch.Begin(ForEscort)`); every seat on the escort AI unless `intro` (then the game's own intro and stern
  launch play, local seat on the human stick).
- `estatus`: the escort's status (leg, world, inside/hostile/pacified, distance to core, hull, assault phase).
- `waitescort leg N|inside|outside|attack|assault|pacified|core D|healing|lost N|threat R|intro [x] [TIMEOUT]`.
- `arkcam EYE TARGET [EYE2 FRAMES]`: camera in the Ark's own level (yaw-only) frame, x right, y up, z bow; sails with
  the Ark's course pose, world-up horizon; EYE2 rails it.
- subjects `ark` (the escort's Ark) and `arkthreat` (the creature nearest the Ark).
- `escortlocal`, `leave`.

Rated 1-3 twice: against a shipped trailer (3 = would survive in that cut, 2 = usable with trimming, 1 = not usable)
and against "does it move the story" (S3 = the beat reads without words, S1 = it does not say the beat).

## Takes
### Escort 1: d4, Rhino + Sparrow + Manta, every seat AI (course Jade harbour > Tollmoor; worlds Garland Shallows > Scarab Reef > The Boneyard > The Maw)

| take | beat | verbs | what it shows | trailer | story |
|---|---|---|---|---|---|
| e020-b2-launch-intro | 2 launch | `escort 4 ... intro`, the game's own intro camera (cut from the probe e020-p1-intro, 3.4 s) | the authored intro: the squad in the Ark's hangar tunnel, the Ark far off with its orange engine bells, the three hulls coming out of the stern exit, the squad in formation. Fast cuts, two flat grey close-up frames | 2 | 2 |
| e020-b1-orbit-a | 1 establish | `orbit ark 520 140 4`, fov 50 | best establishing shot: the whole Ark (engine ring with orange bells and blue engine streams at the stern, the green omni crystal in the gap) turning slowly, orange flora clusters, pink fauna and the hex lattice all round it | 3 | 3 |
| e020-b1-wide-a | 1 establish | `arkcam 380,110,380 0,0,0 440,70,-40 600` (level frame) | the Ark from its quarter, diving away diagonally (its course pitches ~35 deg), flora and creatures beside it, star streaks | 2 | 2 |
| e020-b3-threat-c | 3 threat | Scarab Reef assault, `ots arkthreat ark 80 18 25` | creatures (Scarab tadpoles) on the hull, a black hole where plates are gone; hull 96% -> 90% in the take | 2-3 | 3 |
| e020-b3-threat-b | 3 threat | Garland, `ots arkthreat ark 90 20 30` | a brittlestar right in front of the Ark's engine ring, a Sparrow's cyan trail sweeping past it, blocks shattering | 2 | 2 |
| e020-b7-leave-a | 3 / 7 | `chase ark 450 70 60 400`, camhead vel 30 | the Ark's stern face-on: the ring of orange engine bells, tadpoles gnawing round it as it leaves Scarab Reef | 2 | 2 |
| e020-b7-crossing-b | 7 sail on | between Scarab Reef and The Boneyard, `chase ark -380 60 120 -200` | from ahead of the bow: the bow dish and the gapped, damaged hull sailing out of a world into open water | 2 | 2 |
| e020-b7-crossing-a | 7 sail on | Garland -> Scarab crossing, `arkcam 40,60,-520 0,0,400 ...` | behind and above the stern: the engine bells stream blue as the Ark dives into the open sea, warp streaks | 2 | 2 |
| e020-b7-arrive-a | 7 arrive | entering Scarab Reef, `arkcam 160,60,420 0,0,0 ...` | the Ark's middle and the green crystal, purple speed streaks; no world landmark, so "arriving" does not read | 2 | 1 |
| e020-b4-sparrow-a | 4 defend | `ots class:Sparrow arkthreat 45 8 10` | a Sparrow chasing a brittlestar and firing (white bolts); the Ark only at the frame edge | 2 | 2 |
| e020-b4-manta-a | 4 defend | `ots class:Manta arkthreat 45 8 10` | a Manta among pink shards and a brittlestar; the engine ring of the Ark in the background; busy | 2 | 1-2 |
| e020-b4-rhino-a | 4 defend | `ots class:Rhino arkthreat 55 10 12` | the Rhino big in frame but rolling (no `upright`), blocks and trails; the Ark far off | 1-2 | 1 |
| e020-b3-hullrail-b | 3 | Scarab assault, chase in the Ark's travel frame, `ease` stern to bow (hull 89% -> 80%) | hull plates close and streaming (fixed reference); plate loss does not read at this distance | 2 | 1-2 |
| e020-b6-regrow-a, -b | 6 regrow | in the crossing while `healing` (+4 plates), chase side 170 | too close: the camera sits in the hull plates; a big plate grows in at 3-5 s in -a | 1 | 1 |
| e020-b1-hullrail-a | 1 | `arkcam 105,25,-170 ... 105,25,170 600` (level frame) | inside the hull plates then past the bow into empty space (the level frame misses a diving Ark) | 1 | 1 |
| e020-b3-threat-a | 3 | `tq arkthreat 26 35 5` | a brittlestar fills the frame, no hull: no threat to anything | 1 | 1 |
| e020-p1-intro | probe | the escort with `intro`: the game's intro camera, then the menu | the escort ended itself ~20 s in (returned to the menu); see Findings | - | - |

Escort 1 notes: hull 98% through Garland (one plate-bite), Scarab Reef's assault took it to 68%; brief regrowth in the
crossing after Scarab (healing on, 68 -> 70%). The squad's AI stayed hunting creatures 300-700 u behind the Ark while
it sailed on (so squad and Ark are rarely in one frame). The Boneyard brought 637 creatures: the editor fell to ~6 fps
even when not recording (game time 10x slower than real), so I stopped that escort at 03:03 and restarted the director
with better Ark verbs.

### Escort 2: d4, Rhino + Sparrow + Manta, `eseed 12` (Garland Shallows > Scarab Reef > The Swarm > The Maw), `escort ... intro` then `escortlocal`, `eparam escort.pacifyShare 0.2` (the take-over line lowered from 0.6 so a world could turn inside the shoot; see beat 5)
`arkcam` now rides the Ark's full course frame (its pitch too), still no roll.

| take | beat | verbs | what it shows | trailer | story |
|---|---|---|---|---|---|
| e020-b1-hullrail-c | 1 establish | `arkcam 260,40,-200 30,20,-30 260,40,160 600` (course frame) | the best Ark close-up: the camera rails along the hull from stern toward the bow, plates streaming past, the green omni crystal in its gap, the galactic band behind, Garland's orange flora below | 3 | 2-3 |
| e020-b3-threat-e | 3 threat + 4 | Garland assault, `ots arkthreat ark 120 25 40`, fov 45 | a quadfish (violet X) in the foreground, the Ark's bow face-on behind it; at the end the Manta and Sparrow streak in (cyan trails, white bolts) | 2-3 | 3 |
| e020-b4-rhino-b | 4 defend | `upright class:Rhino`, `chase class:Rhino 45 10 0` | the Rhino big and level with its cyan jet, a quadfish and its violet tendrils beside it, the Ark's bow behind (6-9 s) | 2-3 | 2 |
| e020-b2-launch-a | 2 launch | `arkcam 30,50,-520 0,0,-120` during the game's intro | the Ark's stern face-on (the ring of orange engine bells); cyan trails loop out of the central stern exit: the squad leaving. The hulls are specks at 520 | 2 | 2 |
| e020-b4-all-a | 4 all three | `tq all 170 30 35` | the squad's middle: cyan trails, white hulls and the Ark's bow in a busy field of Garland flora; nothing reads as "one flank" | 2 | 1-2 |
| e020-b1-orbit-b | 1 | `orbit ark 700 160 3` | the diving Ark seen from above in lavender cytoplasm "pills" (speed lines); the Ark reads as a tower | 2 | 2 |
| e020-b6-nucleus-a | 4 guard (filmed for 6) | `orbit ark 650 120 4` during Garland's assault, core 432 (not yet at the nucleus: my wait verb typo) | one of the best: the whole Ark with a squad hull's cyan trail looping round it like a guard ring, Garland's flora behind, and at the end a magenta creature charges in from the right with a squad hull meeting it | 3 | 3 |
| e020-b7-scarab-orbit | 7 another world | entering Scarab Reef (after `timescale 3` in the crossing), `orbit ark 650 120 5` | the Ark in lavender speed "pills", a squad trail; looks the same as Garland from here | 2 | 1 |
| e020-b7-swarm-orbit | 7 / 4 | in The Swarm (hull 77% after Scarab's assault ran at x3 off camera), `orbit ark 650 120 5` | the Ark big and upright-ish; to its left the squad fights a knot of violet creatures (cyan trail, the Sparrow's white bolts), close enough to share the frame | 2 | 2 |
| e020-b8-maw-orbit | 8 The Maw | entering The Maw (hull 74%, ~4 fps at 637 bodies), `orbit ark 650 120 5` | the Ark big, tilted, speed streaks past it; the squad's trails loop round it and The Maw's magenta prism wall rises ahead at the top of frame: "sailing into the dangerous one" | 3 | 2-3 |
| e020-b8-maw-threat-a | 8 / 3 threat | Maw assault active (hull 71>67%), `ots arkthreat ark 120 25 40` | a violet orbiting creature sits on the Ark's hull, seen from under the stern, the Maw's purple flora wall behind and squad bolts streaking past; camera is close and low, the Ark reads as a mass more than a ship | 2-3 | 2-3 |
| e020-b8-maw-hull-a | 8 | `camhead vel 89`, `chase ark 260 40 250 0`, `ease -200 40 250 600` | hull rail along the battered Ark (plate gaps, the green omni crystal) against a solid wall of Maw flora; the wall is the fixed reference, the Ark tilted ~40° | 2 | 2 |
| e020-b8-maw-squad-a | 8 / 4 | `ots class:Sparrow ark 60 12 12` | chaos: the Sparrow inside a cloud of Maw prisms and creatures, the Ark glimpsed behind; one frame is all pink (a prism through the lens). Energy, but no reference to read speed | 1-2 | 2 |
| e020-b8-core-wide | 8 | approaching The Maw's core (core 300, hull 55%), `orbit ark 1100 200 4` | a wall of violet Maw flora; the Ark is lost inside it. Nothing reads | 1 | 1 |
| e020-b8-core-bow | 8 | `arkcam 260,90,900 0,0,0 180,60,500 600` toward the core | same: flora fills the frame, pink cubes and creatures; the escort ended during this take (see findings) | 1 | 1 |
| e020-b8-core-orbit-b | - | escort already over, no subject | static flora; discard | 0 | 0 |

### Escort 3: d4, Rhino + Sparrow + Manta, `eseed 12`, `escort ... intro` then `escortlocal` (Garland only)

| take | beat | verbs | what it shows | trailer | story |
|---|---|---|---|---|---|
| e020-b2-launch-b | 2 launch | `fov 55`, `arkcam 70,35,-360 0,0,-200` during the game's intro (trim the first ~0.5 s: a game intro camera cut) | the best launch: the Ark's stern big in frame, the ring of orange engine bells and red running lights; cyan trails curl out of the stern and loop away, the squad's blue hull-trails stream out under the bells; white prism shards all round stay still, so you feel the Ark creep forward | 2-3 | 2-3 |
| e020-b1-orbit-c | 1 establish | `orbit ark 900 160 4` early in Garland | the whole Ark, tilted, among hundreds of still white prism shards (the reference Garrett asked for), the galactic band behind, squad trails threading round it | 2-3 | 2 |
| e020-b4-flank-a | 4 flank | `arkcam 320,70,-150 260,0,500 320,70,250 600` | meant to look forward along the Ark's starboard flank; the Ark is only an edge at the left for 2 s, then speed pills and shards. Missed | 1-2 | 1 |
| e020-b3-threat-f | 3 threat + 4 guard | Garland assault, `ots arkthreat ark 220 40 40` | the Ark from above in Garland's blue flora; a violet creature's tendrils at its bow, a squad hull circles it with a big cyan trail and a Sparrow bolt streaks in. Busy, but the Ark is clear and still while the trail sweeps round it | 2-3 | 2-3 |
| e020-b4-guard-b | 1 / 4 | `orbit ark 700 100 4` in Garland's assault | the Ark big and nearly upright, green omni crystal lit, Garland's blue cell-flora drifting past as the fixed reference, galactic band behind; no squad in frame | 2-3 | 2 |
| e020-b3-flank-threat | 3 | `arkcam -320,60,-200 -200,0,400 -320,60,200 480` | the Ark's bow ring at the right edge, then flora, a violet star creature, and a squad trail; the Ark leaves frame halfway | 1-2 | 2 |
| e020-b4-manta-b | 4 Manta | `upright class:Manta`, `chase class:Manta 45 10 0` | level horizon (galactic band), speed pills streaming; the Manta is tiny in frame, a creature and Garland flora at start and end | 2 | 1-2 |
| e020-b4-sparrow-b | 4 Sparrow | `upright class:Sparrow`, `chase class:Sparrow 40 8 0` | the white Sparrow level on the galactic band, flora blocks streaming past, white bolts, a violet creature it turns on at the end: reads as a fighter in a fight | 2-3 | 2 |
| e020-b7-scarab-arrive-b | 7 another world | entering Scarab Reef, `orbit ark 750 140 4` | the Ark tilted, speed pills streaking past it, the band behind; same look as every other world | 2 | 2 |
| e020-b3-threat-g | 3 (Scarab assault, hull 94%) | `ots arkthreat ark 300 60 40` | a slow pass down the big hull to the stern face and its orange bells, plates broken open; the attacker is not in frame, so it reads as a hull beauty shot | 2-3 | 1-2 |
| e020-b3-hullrail-d | 1 / 3 (Scarab assault, hull 94>82%) | `arkcam 260,40,-200 30,20,-30 260,40,160 600` (course frame) | second angle of the best close-up: rail up the battered hull to the green omni crystal and bow ring, Scarab Reef's green lattice flora standing still behind, a violet star creature by the bow, and a squad hull's cyan trail sweeping across at the end | 3 | 2-3 |
| e020-b4-guard-c | 4 guard | `orbit ark 650 120 4` after Scarab's assault (hull 74%) | second angle of the guard ring: the whole Ark, green crystal lit, a squad hull's cyan trail curving round it, Scarab's lattice flora as the still reference | 2-3 | 2-3 |

### Escort 4: same course, `escort ... intro` for a second launch angle, then `leave` (no arrival, so no berth)

| take | beat | verbs | what it shows | trailer | story |
|---|---|---|---|---|---|
| e020-b2-launch-c | 2 launch | `fov 50`, `arkcam -170,90,-440 0,0,-180` during the intro (trim the first ~0.5 s: the game's intro camera) | second angle of the launch from the stern quarter: the stern face and its bells, the harbour's hexagon cell-wall and hundreds of still shards behind (very clear reference), cyan trails sweeping off the stern and, by the end, the squad's blue trails pouring out of the bells | 2-3 | 2-3 |
| e020-b1-bow-approach | 1 | `arkcam 60,140,1300 0,0,0 40,110,900 480` | the Ark head-on and small, coming at the camera through shards and speed pills; reads as a ring, not a ship | 2 | 2 |

## Findings for the game-changes list (what the game cannot show tonight)

1. **Pirates are not built.** Every threat is fauna.
2. **Taking the cell has no on-screen moment.** Pacifying a world (`ArkEscortRun.TryPacify`) only re-colours the live
   creatures to the squad's domain; the flora, the cell's light and the sky do not change. With AI squads it never
   triggered in seven world-visits tonight (escort 1 Garland/Scarab/Boneyard; escort 2 Garland/Scarab/Swarm/Maw),
   even with the line lowered from 0.6 to 0.2 of the world's control volume (`eparam escort.pacifyShare 0.2`). The
   escort AI hunts creatures; nothing in it tears down flora or lays the squad's mass on purpose.
3. **Regrowth barely shows.** The reactor regrows only in a held (pacified) nucleus; since no world turned, all I saw
   was a brief `healing` in a crossing (+2 to +4 plates of 724). Beat 6 cannot be filmed as written.
4. **The squad leaves the Ark.** The escort AI chases creatures 300-900 u from the Ark and keeps chasing a creature
   left behind in the last world while the Ark sails on. Squad and Ark share a frame only when a creature is on the
   hull. "Three hulls defending one flank" never happened.
5. **Roles do not read.** No take shows the Rhino's mass wall or the Manta's cut used for the Ark; all three hulls fly
   the same hunt. The Sparrow's guns (white bolts) are the only power that reads.
6. **Worlds look alike from the Ark.** Garland, Scarab Reef and The Swarm share the sky, the lavender cytoplasm
   "pills" and the lattice; only the creature species differ (brittlestars/quadfish, tadpoles, violet swarms). A crossing
   has no gate, membrane or colour change: the Ark just sails through open water and the next world's creatures appear.
   A crossing CAN be filmed (`waitescort outside` / `inside`), but it does not read as a new place.
7. **The Ark dives.** Its course pitches about 35 degrees between cores, so any level camera sees it diagonally;
   `arkcam` now rides its course frame (no roll).
8. **The Boneyard is too heavy to film:** 637 creatures, the editor fell to ~6 fps (game 10x slower than real).
   The Maw's crossing ran at ~4 fps too.
9. **The first escort with the intro ended itself** ~20 s in (back to the menu, no "[ArkEscort] Ended" reason in the
   log; the follow camera's target was destroyed). The second identical launch sailed normally.
10. **What reads well:** creatures on the hull and black holes where plates are gone (Scarab tadpoles), the hull
    streaming past in a rail, the Ark's stern bells, a squad trail circling the Ark.
11. **The voyage's end does not show.** Escort 2 reached The Maw's core and the run simply ended mid-take (no log line, no banner in frame, no harbour); near the core The Maw's flora fills every frame and swallows the Ark (core-wide, core-bow are unusable). There is no "arrive and sail on" moment to film.
12. **An escort started with the game's intro saves the galaxy when it arrives.** `ArriveOnCourse` runs whenever the run was not launched all-AI, so escort 2 (intro, then `escortlocal`) berthed the device's Ark at Tollmoor (voyage.state Day 195 > 226, At jade > tollmoor) in the shared editor PlayerPrefs. I restored the whole Cosmic Shore prefs key from the pre-shoot backup; the director runs offline, so no cloud copy was touched. A future director should treat `escortlocal` runs as sims (or snapshot voyage.state and put it back on quit).

## Wrap-up (04:45 ET)
- Unity (my pid 36584, the loop-latest worktree) quit cleanly via the director's `quit` at 04:41. Garrett's editor (32676) and its workers were never touched.
- PlayerPrefs: the Cosmic Shore key now matches the pre-shoot backup value for value (C:\Claude\footage-loop\prefs\cosmicshore-prefs-before-e020.reg; the post-shoot state is kept as after-quit-e020.reg). AskEveryPlay = 1, ColorSet = blueringedoctopus, OfflinePreferred = 0.
- TrailerShoot.cs director verbs (escort, estatus, arklevel, eseed, eroll, eparam, escortlocal, waitescort, leave, arkcam) are uncommitted in D:\CosmicShoreBuild\loop-latest-wt; nothing was committed or pushed.
