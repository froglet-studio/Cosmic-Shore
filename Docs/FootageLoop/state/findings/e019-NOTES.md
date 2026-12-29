# E019 shoot notes (Gbox, night of 2026-12-13/14)

Setup: worktree D:\CosmicShoreBuild\loop-latest-wt (director + FMOD NRT capture edits, uncommitted), director dir
D:\FootageLoop\trailer-e019 (raw frames under raw\NAME), scripts C:\Claude\footage-loop\scripts-e019 (copied from
scripts-e018, paths moved to e019; enc19.sh = enc18.sh). Every take: 1280x720 60 fps, game audio (FMOD NRT, loudnorm
-16 LUFS), NAME.sheet.jpg contact sheet. Every take: `shields off`, `colorset photic`, `sky _CellOverlayStrength 0`,
`sky _CoreBrightness 0.3`, `sky _GalacticBrightness 0.25`, `hud off`, `gamevol 0.5 1`.

Rated against a shipped trailer (Lethal League Blaze, Rocket League announce): 3 = would survive in that cut,
2 = usable as a beat with trimming, 1 = not usable (also: 1 for any moving take where nothing in frame holds still).

## Goal 1: the follow camera (Orca and every hull): FIXED
What it was: not a gun seat. Every director camera already rode the vessel ROOT (the Orca prefab has one
VesselController, on its root; `subject local -> Orca(Clone)`) and already kept a world-up horizon. The strange angles
came from the camera's HEADING: chase / tq / ots took `transform.forward` with its full pitch, so when a hull dives or
climbs (a Headlong Rhino dives at -70 deg pitch while rolled -138 deg, camprobe log in e019-orca-old-1) the chase camera
sat straight above or below it, looking down/up at an upside-down hull. The Orca also flies rolled on its side a lot
(DepthCharge: roll -73..-82 deg, pitch +30..44; its AI only levels wings when its pitch stick is small).
Fix (TrailerShoot.cs, local, uncommitted, like the FMOD edit):
- The camera heading now follows where the subject TRAVELS (its low-passed velocity; transform.forward only below
  3 u/s) and is clamped to 12 deg of pitch from level (`camhead vel|fwd [MAXPITCH]`; `camhead fwd 90` = the old camera).
- New `upright SUBJ|off`: for the drawn frame only, the hull is turned about its own nose so its wings are level; the
  true rotation is put back at the end of the frame (WaitForEndOfFrame), so the game never sees it. `menu` clears it.
- New `camprobe EVERY COUNT`: logs the subject's forward / up / velocity / roll for diagnosis.
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-orca-old-1 | Headlong (forces Rhino), `camhead fwd 90` (old camera), chase 70 14 | BEFORE: camera above a diving, rolled hull; the horizon is gone | 1 |
| e019-orca-level-1 | same, new camera | AFTER: level horizon, the hull dives away down the frame, a blue block field passes under it | 2 |
| e019-orca-level-DepthCharge | DepthCharge Orca (AI), chase 80 16, new camera | level camera, but the Orca itself flies on its side (outriggers vertical) past a crystal cluster | 2 |
| e019-orca-level-2 | DepthCharge Orca, chase 80 16, `upright local` | wings level for most of it; a cyan turret beam sweeps the frame | 2 |
| e019-orca-ref-1 | ref.py DepthCharge Orca, driven level at 45 past a crystal (10 u off), chase 70 12 | best Orca: big level hull from behind, turrets on the outriggers, flora clusters and crystals all round it, blue blocks overhead | 3 |
(PodHunt never started: the scene never loaded and the take filmed the menu.)

## Goal 3: steal takes, closer (victim >= 1/6 of the frame), level 3/4 camera
steal.py as in E018 (ai0 held at the head of its fresh trail, the local Squirrel driven straight down that trail OFF u
to the side), now with a 3/4 `tq ai0` camera 16-22 u from the victim (E018's best was 38) and the level camera.
Staging retries are common tonight: at sec 2.5 the Joust AI is often still climbing (trail dir y 0.84), and the flat
check refuses it (steal-1 failed all 5 tries; no take).
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-steal-6 | tq ai0 19 45 3, fov 34, off 3, back 60, speed 80, slowmo 3 | best: the purple victim sits on its purple wall beside a cyan lane; the cyan attacker pulls level with it, both hulls about 1/5 of the frame, then the stolen blocks flip red-edged and tumble past the lens | 3 |
| e019-steal-2 | tq ai0 17 55 2, fov 36, off 4, back 70 | the victim is big on its purple bar, the attacker arrives over it, then the stolen blocks blow at the lens and fill the frame red/pink | 2-3 |
| e019-steal-5 | tq ai0 16 70 2, fov 40 | low and level along the cyan wall: the attacker passes the victim on the wall; the near blocks are large | 2-3 |
| e019-steal-4 | tq ai0 22 35 3, fov 32, slowmo 4 | the victim on a CURVED purple trail, the attacker's cyan line cuts in; the flip is hard to read | 2 |
| e019-steal-9 | tq ai0 17 45 2.5, fov 36, off 3, back 50, speed 70, slowmo 4 | the victim on its purple/cyan wall; a red-edged stolen block flips beside it and the attacker's hull sweeps through the foreground | 2-3 |
| e019-steal-10 | tq ai0 19 35 3, fov 32, off 2.5 | as steal-6 with a sun flare behind the pair; the stolen block turns red-edged right beside the victim | 2-3 |
| e019-steal-12 | tq ai0 18 50 2.5, fov 34 | the attacker pulls alongside the victim on the cyan/purple wall in a sun flare; the block beside them turns pink-edged | 2-3 |
| e019-steal-11 | tq ai0 19 45 3, fov 34 | the trail runs diagonally up through the frame (AI still climbing): the pair, the flip and pink blocks read, the diagonal is busy | 2-3 |
| e019-steal-7 | tq ai0 18 40 3, fov 34 | the attacker closes on the victim along the wall; one big pink block flips; the victim is a little small | 2-3 |
| e019-steal-8 | tq ai0 21 50 3.5, fov 34 | the victim banks hard on a curving trail; the flip is unclear | 2 |
| e019-steal-3 | tq pair:local,ai0 30 60 4, fov 40 | long purple and cyan lanes stream past, but both Squirrels are specks | 1 |

## Goal 4: trail impacts, hull >= 1/4 of the frame, wall shards streaming past
New: cross2.py. With XSPEED set, the victim is DRIVEN at that speed on the exact level line through the trail point
(E018 placed it and let its pilot `aim`, so it slipped over/under the wall 3 times in 4). Camera `chase local 11-14`,
fov 28-32: the Squirrel hull is about 1/3 of the frame width.
Hit rate tonight: 11 of 17 filmed takes hit (5 of 5 once stagings off the plane were refused, YMAX=0.5, at the cost of ~1 min per refusal), and the rule is clean: all 6 takes whose trail point lay ON the Joust plane (y = 0, the AI's straight diagonal run, dir +-0.7,0,+-0.7) hit; all 6 whose trail point was off it (y 1 to 14, a curving ribbon) missed. Next time: refuse stagings with |y| > 0.5 instead of filming them (the miss had a diagonal, rising trail). Staging is the bottleneck: the flat
check refused 18 stagings in a row (the Joust AI is still climbing at sec 2.5). I relaxed it: a sloped trail now gets a
level crossing through the trail point, and only trails steeper than y 0.5 are refused.
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-impact-2 | cross2 XSPEED 60, chase 13 2.5 1, fov 28, side 45, slowmo 4 | best: the hull (1/3 of the frame) hits the lilac wall head-on, the wall bursts into a cyan shard storm that streams past both sides of the hull, purple wall stumps still below | 3 |
| e019-impact-17 | plane-gated (YMAX 0.5), XSPEED 65, chase 12 2.2 0, fov 29, slowmo 3 | dark, clean: the hull (1/3 of the frame) runs under the lilac wall's edge, it bursts into a cyan shard storm that streams past for the rest of the shot | 3 |
| e019-impact-16 | plane-gated, XSPEED 70, chase 11.5 2.2 0.6, fov 30 | the same hit with the Joust lattice hexes behind; the shard storm fills the frame | 3 |
| e019-impact-19 | plane-gated, XSPEED 65, chase 12 1.6 -0.8, fov 28, slowmo 4 | the hull rolls as it crosses; lilac wall then a cyan shard storm | 2-3 |
| e019-impact-20 | plane-gated, XSPEED 65, chase 12 2.2 0, fov 29, slowmo 3 | the hull bursts the lilac wall from below; the cyan shard storm streams past over the nebula | 3 |
| e019-impact-21 | plane-gated, XSPEED 70, chase 11.5 2 0.6, fov 30, slowmo 3 | the textured purple wall fills the frame just before contact, then the hull banks through a cyan shard storm | 3 |
| e019-impact-10 | XSPEED 65, chase 12 2.2 0, fov 29, side 50, slowmo 3 | clean dark sky: the hull runs at a lilac wall, crosses it, and the wall becomes a cyan shard field streaming past the hull | 3 |
| e019-impact-9 | XSPEED 55, chase 11 2 -0.8, fov 31 | the hull barrel-rolls through the wall into a dense cyan shard storm | 2-3 |
| e019-impact-14 | XSPEED 70, chase 11.5 2.2 0.6, fov 30, slowmo 3 | dark sky, the hull crosses the lilac wall and a dense cyan shard field streams past it for the rest of the shot | 3 |
| e019-impact-11 | XSPEED 60, chase 12.5 2 0, fov 30, slowmo 4 | the same hit over the nebula; shards stream past, the hull a little lower | 2-3 |
| e019-impact-3 | XSPEED 80, chase 11 3 0, fov 32, side 60 | the same hit, the hull sits low in the frame (cut at the bottom); the shard field is denser | 2-3 |
| e019-impact-7, -8 | XSPEED 60, chase 12-13 2 0-0.8, fov 28-30 | the trail point was on a curving magenta ribbon above the hull: it sweeps over, no burst | 1-2 |
| e019-impact-12, -13, -15 | XSPEED 60-65, chase 12 2-2.4, fov 28-29 | trail point off the arena plane (y 6.6 / -13.9 / -6.4): magenta ribbons sweep over the hull past the Joust lattice ring, no contact | 1 |
| e019-impact-1 | XSPEED 60, chase 12 3 0, fov 30 | the trail rises diagonally; magenta bars sweep over the hull, no burst | 1-2 |

## Goal 5: Rhino / Squirrel pack along a wall (round 1)
steal.py staging reused: ai0's fresh trail is the wall; the local hull is driven straight down it OFF u to the side,
`hold off` lets ai0 go, `squadron local` packs every AI around the local hull.
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-pack-2 | Headlong 6 Rhino, chase local 60 12 0, squadron local 11 4 1.5, off 14 along ai0's trail, slowmo 2 | the Rhino pack (no capsules) threads a yellow ring with a blue block field below and the trail ribbons beside; at the end the pack crowds the lens in a big wall of hulls | 2-3 |
| e019-pack-3 | Joust 6 Squirrel, tq local 26 150 3, squadron local 5 1.5 1 | level 3/4: yellow and cyan Squirrels race in a line over cyan lanes, red/pink shards tumble past | 2-3 |
| e019-pack-1 | Joust 6 Squirrel, chase local 22 4 0 | laser-lane chaos, a cyan burst; the pack is small | 2 |
| e019-pack-4 | Headlong 6 Rhino, tq local 70 150 10 | Rhinos fill the frame round a white ring; no wall | 2 |

Round 2 (ref.py staging: the local hull driven level past a crystal, `squadron local` packs the AIs round it).
Shatterplane forces Brittle Stars (local and AI), so these are Brittle Star packs, not Rhino/Squirrel:
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-pack-7 | Shatterplane 6, crystal 12 u off, speed 80, chase local 70 10 -12, squadron 10 3 1.5 | a six-hull Brittle Star pack in three colours flies a canyon between towering blue block walls, then out over open sky with orange and cyan trails | 3 (first half) |
| e019-pack-5 | Shatterplane 6, tq local 70 130 8 | the pack beside a blue block plate (left of frame), ribbons whipping round it | 2-3 |
| e019-pack-6 | Shatterplane 6, tq local 30 130 4 | the near hull fills the frame | 1-2 |

Round 3: the MENU cell (ref.py `MENU:CLASS,N`: `vessel CLASS`, `clearfleet`, `spawn vessel CLASS N`), which has big blue
lattice block structures; the hull is driven level past a crystal with `squadron local` around it. Real Rhinos and Squirrels:
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-pack-12 | MENU Rhino x6, crystal 16 u off, speed 80, chase local 110 14 -20, squadron 15 5 1.5 | best Rhino hook: six Rhinos (no capsules) in a long banked line thread a blue lattice tower and run along a chain of blue/orange blocks that stays in frame the whole shot | 3 |
| e019-pack-16 | as pack-12 plus `upright local` | the Rhino line streams past blue lattice pillars and a block chain, big blue shard triangles stream by underneath | 3 |
| e019-pack-17 | MENU Squirrel x6, crystal 7 u off, tq local 30 140 4 | the Squirrel line along a lattice girder, a lime crystal bursts beside the lead hull, an orange flora disc behind | 2-3 |
| e019-pack-9 | MENU Squirrel x6, crystal 8 u off, speed 70, tq local 30 140 4, squadron 5 1.5 1 | best hook: six Squirrels (blue, yellow, lilac) race in a staggered line along a blue lattice block wall and under a block arch, magenta/cyan trail bars and a crystal beside them; the wall is in frame for the first two-thirds | 3 |
| e019-pack-11 | MENU Squirrel x6, crystal 6 u off, tq local 32 140 4 | the Squirrel line streams under a blue lattice arch past a lime crystal; the lattice is in frame most of the shot | 2-3 |
| e019-pack-14 | MENU Rhino x6, crystal 14 u off, tq local 120 140 15, squadron 15 5 1.5 | 3/4 view of the Rhino line running along a curving blue lattice girder that stays in frame | 2-3 |
| e019-pack-13 | MENU Squirrel x6, chase local 26 5 -6 | the pack bursts through a pink/orange hexagonal block ring, then flies on as a V with five coloured trails over open space | 2-3 |
| e019-pack-15 | MENU Squirrel x6, tq local 36 130 5, squadron 6 2 1 | the staggered line passes gold crystal spikes and cyan pillars, then open sky | 2-3 |
| e019-pack-8 | MENU Rhino x6, crystal 14 u off, speed 80, chase local 70 10 -12, squadron 11 4 1.5 | a Rhino pack streams past a blue lattice and block pillars with orange/teal/purple boost trails; the hulls are huge and overlap (chase too close, spread too tight) | 2-3 |
The ai0 trail is a ribbon, not a block wall; Headlong's blue block fields only pass under the pack for part of the shot.

## Goal 2: reference shots (fixed mass 5-20 u from the subject, level camera)
New: ref.py. Stage A starts the match and logs where the nearest ANCHOR (crystal / flora) and the local hull are;
stage B DRIVES the local hull level (constant height) past the anchor, OFF u to its side, on the flat line from the
hull toward it, so crystals, flora clusters and block plates stream past 5-20 u away while the camera stays level.
Best venues: DepthCharge (forces Orca; hundreds of crystals and flora clusters) and Shatterplane (BrittleStar; big blue
block plates). Headlong's crystals float in open space (ref-4: nothing holds still).
| take | verbs | what it shows | rating |
|---|---|---|---|
| e019-ref-7 | DepthCharge Orca, crystal 9 u off, speed 90, chase 60 6 0, fov 45 | level Orca from behind, flora clusters drifting past on every side, then a lime crystal mass slides by 5-10 u off the outrigger | 3 |
| e019-orca-ref-1 | DepthCharge Orca, crystal 10 u off, speed 45, chase 70 12 0 | (also in goal 1) big level Orca, flora and crystals all round it | 3 |
| e019-ref-12 | DepthCharge Orca, crystal mass 8 u off, speed 90, chase 60 6 0, fov 45 | level Orca in a dense flora field; a white spiky flora bursts past the left outrigger, a crystal shard slab sweeps the corner | 3 |
| e019-ref-16 | DepthCharge Orca, flora 9 u off, speed 90, chase 60 5 0 | the Orca flies into a Borromean flora: a cloud of pink/blue blocks bursts round the hull, the lilac shard streaks stream past below | 2-3 |
| e019-ref-17 | MENU Squirrel solo, crystal 6 u off, speed 70, chase 14 2.5 0 | level Squirrel along a blue lattice girder and a row of blue blocks, a lime crystal bursts beside it | 2-3 |
| e019-ref-18 | MENU Sparrow solo, crystal 7 u off, speed 80, chase 20 3 0 | the Sparrow flies past a diagonal chain of blue blocks and a crystal burst; level horizon | 2-3 |
| e019-ref-20 | as ref-19 plus `upright local` | same lattice pass; the Rhino still looks banked. Its transform is level (drive poses it with world up and upright de-rolls it), so the tilt is the Rhino model's own asymmetric pods, not the camera | 2 |
| e019-ref-19 | MENU Rhino solo, crystal 12 u off, speed 80, chase 45 7 0 | Rhino through a dense blue lattice, but the hull is rolled ~60 deg | 2 |
| e019-ref-10 | Shatterplane BrittleStar, crystal 8 u off, speed 80, tq local 24 120 2 (side) | level side view: the Brittle Star glides over a blue block plate that stays in frame the whole shot, scoops a yellow crystal | 2-3 |
| e019-ref-5 | Shatterplane BrittleStar, crystal 8 u off, speed 60, chase 30 5 0 | a blue block plate streams under the Brittle Star, it takes a crystal (yellow burst), green ribbons whip past | 2-3 |
| e019-ref-2 | DepthCharge Orca, crystal 6 u off, speed 80, chase 55 8 0 | level Orca, crystal field and flora passing; the hull is smaller | 2-3 |
| e019-ref-8 | DepthCharge Orca, flora 7 u off, speed 90, chase 65 8 -6 | the Orca flies through a cactus flora: long lilac spines sweep past the hull | 2 |
| e019-ref-13 | DepthCharge Orca, tq local 90 140 6 (side) | level side view over the lilac shard streaks; the hull is small | 2 |
| e019-ref-14 | Shatterplane BrittleStar, tq local 22 110 1.5 | a blue plate overhead at the start, a crystal scooped; then open sky | 2 |
| e019-ref-15 | Shatterplane BrittleStar, tq local 20 135 2 | a plate corner at the start, then the hull alone | 1-2 |
| e019-ref-9 | Shatterplane BrittleStar, chase 26 4 0 | a plate at the start only, then the hull alone | 1 |
| e019-ref-11 | Shatterplane BrittleStar, chase 22 3 0, 4 u lower | a cyan spark cloud far behind; nothing near | 1 |
| e019-ref-4 | Headlong Rhino, crystal 8 u off, chase 45 8 0 | the hull alone in boost streaks: nothing holds still | 1 |
| e019-ref-3 | DepthCharge Orca, tq local 32 110 3 | the Orca's engine fills the frame (tq 32 is far too close for an Orca) | 1 |
| e019-ref-6 | DepthCharge (forces Orca), chase 14 3 0 | the hull fills the frame | 1 |

## Best 10 (in order)
1. e019-impact-17 - trail impact, hull 1/3 of the frame, wall bursts into a cyan shard storm streaming past (dark sky)
2. e019-pack-12 - six Rhinos along a blue lattice tower and block chain (menu cell), wall in frame all shot
3. e019-steal-6 - victim and attacker side by side on the purple wall, stolen blocks flip red-edged past the lens
4. e019-pack-9 - six Squirrels race along a blue lattice block wall and under a block arch
5. e019-impact-2 - head-on into the lilac wall, shards stream past both sides of the hull
6. e019-ref-7 - level Orca, flora clusters drifting past, a lime crystal mass slides by the outrigger
7. e019-impact-21 - the textured wall fills the frame, then the hull banks through the shard storm
8. e019-pack-7 - Brittle Star pack in a canyon between towering blue block walls
9. e019-orca-ref-1 - big level Orca from behind (the camera fix), flora and crystals all round
10. e019-ref-12 - level Orca in a dense flora field, a white spiky flora bursts past
Also rated 3: impact-10, -14, -16, -20, pack-16.

## Wrap-up
Unity quit 04:55. Prefs: OfflinePreferred 0, ColorSet blueringedoctopus, TestPurpose.AskEveryPlay 1 (all verified in the
registry). Nothing pushed or committed. The bad PodHunt take (filmed the menu) is in clips-e019\_bad.
Uncommitted local edits in D:\CosmicShoreBuild\loop-latest-wt: TrailerShoot.cs (camhead / upright / camprobe, travel
heading with a 12 deg pitch cap) plus E018's RuntimeManager.cs FMOD edit.
