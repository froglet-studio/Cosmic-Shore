# E017 shoot notes (Gbox, 2026-12-12 night)

Setup: worktree D:\CosmicShoreBuild\loop-latest-wt, director C:\Claude\footage-loop\trailer-latest, scripts C:\Claude\footage-loop\scripts-e017
(cross.py = the two-stage "trail stops someone" stager; enc17.sh = 1280x720 60 fps crf 18 + 4x4 contact sheet jpg).
Every take: `colorset photic`, `sky _CellOverlayStrength 0.04`, `look reset` + `menu` between takes.

Boot problem: the first boot hung at Play behind the new "Play test" purpose picker (TestPurposePicker, a modal on
every Play when the editor has focus). Fixed by setting EditorPref CosmicShore.TestPurpose.AskEveryPlay to 0 for the
boot only, killing my own stalled Unity and relaunching; the pref was set back to 1 as soon as the director was up.
Lost ~15 min.

## How "trail stops someone" is staged (cross.py)
Code read: an enemy-team trail prism hit runs the victim's VesselPrismEffects. Squirrel: slowed up to 50% for 1 s,
boost reset, the prism shattered (VesselDamagePrism, debris at 1/3 ram speed). Sparrow/Orca/Wrasse/Scarab: also
rolled 60 deg. Danger prisms stop a hull dead (3x slow, 3 s). Rhino ploughs through instead.
Stage A starts the match and reads the trail-layer's position twice 0.4 s apart (direction of its fresh trail);
stage B `place`s the victim beside that trail point facing it, `aim`s it straight across, and films.
Joust gotcha: the turn often ends 3-6 s in (a joust lands), and then AI vessels freeze in place; the host seat keeps
flying. So the victim is the local (host) and the wall is ai0's trail, staged at sec 2.5.

## Takes

| take | mode / vessel | verbs | what it shows | rating |
|---|---|---|---|---|
| e017-stop-1 | DogFight 2 I1 Sparrow | place ai0 across the z axis at sec 3, crane | geometry guess was wrong (spawn side flips): no enemy trail there; but the Sparrow rams a big Boneyard wreck wall that shatters into shards. Low camera, cluttered floor. | 1 (maybe hook material) |
| e017-stop-2 | Joust 2 I1 Squirrel | cross.py side cam, sec 6 | turn had ended; the victim froze. Nothing. | 1 |
| e017-stop-3 | Joust 2 I1 Squirrel | cross.py side, sec 2.5, ai0 victim | magenta Squirrel ploughs through the blue trail, blocks scatter. True, but the victim is a speck at the left edge (crane look lag). | 2 |
| e017-stop-4 | Joust 2 I1 Squirrel | cross.py far side, slowmo 5 | Squirrel threads a web of trails with sparks, then slams a pink block stack that bursts red and ends at speed 2 (stopped). Busy frame. | 2 |
| e017-stop-5 | Breach 2 I2 Orca | cross.py side, sec 4 | Orca victim stops dead on the trail point (speed 15) but the frame is ringed by a red fire vignette (start gate / burn), unusable. | 1 |
| e017-stop-6 | Breach 3 I3 Orca | cross.py wide, sec 10 | yellow Orca stalls at the local's trail, debris off its nose; the wall itself does not read, rings and crystals clutter. | 1 |
| e017-stop-7 | Joust 2 I1 Squirrel | cross.py behind the victim | victim never in frame. | 1 |
| e017-stop-8 | Joust 2 I1 Squirrel | tq on ai0 victim | turn ended at 3 s, ai0 froze. | 1 |
| e017-stop-9 | Joust 2 I1 Squirrel | local victim, tq 14 55 4, slowmo 6 | Squirrel big in frame flies into thick purple trail bars: white star shatter, shards everywhere, it tumbles through. Reads as a crash. Bars fill the frame at impact for a few frames. | 2-3 |
| e017-stop-10 | Joust 2 I1 Squirrel | local victim, tq 16 25 5 (from behind), side 70, slowmo 6 | best: Squirrel alone on dark sky, the blue/purple trail wall slides into frame, impact star-burst, it hops up over the broken bars and flies on slowed. Clean and legible. | 3 |
| e017-stop-11 | DogFight 2 I1 Sparrow | local victim, tq 16 25 5, slowmo 6 | boost beams and the Boneyard box field swamp the frame; no readable wall. | 1 |

Goal-1 verdict: e017-stop-10 is the keeper, e017-stop-9 the alternate (closer, more chaotic). Joust (Squirrel) has the only
trails thick enough to read as a wall; Sparrow trails are thin bead lines and Orca races are too busy (rings, crystals).
Nothing here shows a hull frozen dead: the effect a normal trail does is a 50% slow + shatter, so the read is "smashes
through and stumbles", not "stops". A true dead stop needs a danger prism (Breach I3+/I4 danger walls), which I did not
manage to frame cleanly (e017-stop-5 stops dead but under a red vignette).

## Hook
| take | mode / vessel | verbs | what it shows | rating |
|---|---|---|---|---|
| e017-hook-1 | Headlong 6 I2 Rhino | tq local 140 30 30 at sec 2 | the 6-Rhino pack in shield capsules, but parked in the top-left corner; no wall. | 1 |
| e017-hook-2 | Shatterplane 4 I2 BrittleStar | tq local 45 35 12, cue 30 action all Button1Action | a Brittle Star near a plate, white boost slashes, plate barely changes. | 1-2 |
| e017-hook-3 | Cleave 2 I2 Swordfish | tq local 30 40 8, cue action Button1Action | clean big Swordfish hero with red blade lines; no event. Nice hero, not a hook. | 2 |
| e017-hook-4 | Headlong 6 I2 Rhino | squadron local 12 4 1.5, tq all 110 20 12 | the pack flew straight past the camera; empty sky after 3 s. | 1 |
| e017-hook-5 | Headlong 6 I2 Rhino | squadron local 12 4 1.5, chase local 90 22 0, slowmo 3 | 6 Rhinos swoop in from wide and lock into a line, flying through a yellow ring at a blue sphere. Strong for goal 3 too. | 2 (hook) / 3 (friends) |
| e017-hook-6 | Headlong 6 I2 Rhino | squadron local 10 4 1.5, tq local 55 0 6 (head-on), slowmo 4 | best hook: the pack charges at the lens and ploughs through a giant blue block wall; blocks burst into shards, then the whole V rises over the broken wall at camera. Shield capsules add some glassy clutter. | 3 |

## Fly with friends
| take | mode / vessel | verbs | what it shows | rating |
|---|---|---|---|---|
| e017-friends-1 | Headlong 6 I2 Rhino | squadron local 14 3 2, tq all 80 110 14 drift 10 | pack seen small for ~2 s through a ring, then lost. | 1 |
| e017-friends-2 | Breach 3 I3 Orca | squadron local 30 3 2, chase local 130 30 0 | three Orcas close into a row behind rings; busy (rings, speed streaks, crystals). | 2 |
| e017-friends-3 | Redline 6 I2 Manta | squadron local 10 3 2, tq all 50 150 10 | mostly empty; the last second has 4 coloured trails converging into a ring, hulls are specks. | 1 |
| e017-friends-4 | Headlong 6 I2 Rhino | squadron local 10 4 1.5, chase local 65 14 0, slowmo 2 | best friends: the pack swoops in and locks into one tight wing-to-wing line through a yellow ring, then over a blue block field. Shield capsules overlap (glassy). | 3 |
| e017-friends-5 | Cleave 4 I2 Swordfish | squadron local 9 4 1.5, chase local 40 9 0 | Swordfish squad cuts through coloured panes: huge bright slicing bursts in sec 1-2, then a ragged pack. Energetic, hard to read. | 2 |
| e017-friends-6 | Headlong 6 I2 Rhino | sec 9, squadron local 11 4 1.5, chase local 70 16 0, slowmo 2 | the pack banks together in a diagonal line, then all six charge a blue block wall and it shatters around them. Friends + impact in one. | 3 |

## Round 2 (variants on the best)
| take | mode / vessel | verbs | what it shows | rating |
|---|---|---|---|---|
| e017-stop-12 | Joust 2 I1 Squirrel | as stop-10, tq 18 20 4, slowmo 8 | front view: the wall passes between lens and Squirrel; impact half hidden behind bars, bright galaxy band behind. | 2 |
| e017-stop-13 | Joust 2 I1 Squirrel | tq 20 35 3 drift 6, side 90 | impact inside the Joust gyroid structure; cluttered. | 2 |
| e017-stop-14 | Joust 2 I1 Squirrel | tq 22 70 3 (side profile) | side profile: Squirrel flies left to right into a fan of purple trails, star shatter, carries on slowed. Wall reads well, hull small. | 2-3 |
| e017-stop-15 | Joust 2 I1 Squirrel | as stop-10 with a speed ramp: slowmo 2, cue 72 slowmo 8 | the ramp works (trails rush in, then time stretches), but the hit lands behind the bars against the galaxy band. | 2 |
| e017-hook-7 | Breach 3 I3 Orca | squadron local 25 4 1.5, tq local 110 0 12 (frontal), slowmo 4 | Orca trio through a ring in a storm of orange sticks; busy. | 2 |
| e017-hook-8 | Headlong 6 I2 Rhino | as hook-6 at sec 9 | wall burst again but the pack ends too close and stacked; capsules smear. | 2 |
| e017-hook-9 | Cleave 4 I2 Swordfish | squadron, tq local 40 0 5 frontal, slowmo 4 | Swordfish squad slicing panes, backlit by the galaxy band; messy. | 1-2 |

## Destruction / volume
| take | mode / vessel | verbs | what it shows | rating |
|---|---|---|---|---|
| e017-blast-1 | DogFight 2 I1 Sparrow | pace local 0, orbit local 70 18 14, cue 60 blast local 500 45 | `pace` does not hold the host seat; the local flew off and the blast hit unseen Boneyard boxes. Nothing. | 1 |
| e017-blast-2 | Shatterplane 2 I1 BrittleStar | sec 25, orbit local 80 20 14, cue 60 blast local 700 40 | the Brittle Star's own spiral trail bursts into a deep 3D cloud of blue shards; the orbit's parallax makes it read as a volume, not a disc. Monochrome blue. | 2 |
| e017-blast-3 | Shatterplane 2 I1 BrittleStar | sec 25, orbit local 110 25 10, cue 50 blast local 1500 30 | bigger burst: blue shards stream across the frame, then a dense 3D mass around the Brittle Star. Volume reads; monochrome blue, subject small. | 2 |
| e017-blast-4 | Headlong 2 I2 Rhino | orbit local 100 20 12, cue blast local 1200 40 | mostly a Rhino in its shield capsule; shards only appear late at the bottom-left edge. | 1 |

## Round 3 (loop: critique -> fix -> re-shoot)
Problems carried from rounds 1-2: (a) impact hull small or hidden behind the bars with tq cams; (b) blasts monochrome and far.
Fix tried for (a): a `chase` camera variant added to cross.py (camera rides behind the victim, so the wall must come at the lens).
Fix tried for (b): a camera inside the cloud (orbit 45), a chase through it, and mixed-colour modes.

| take | mode / vessel | verbs | what it shows | rating |
|---|---|---|---|---|
| e017-stop-16 | Joust 2 I1 Squirrel | as stop-10 plus `dark on` (hid 1500 prisms) | `dark` did not clear the trail field: it still fills the frame and the hit is buried in purple/blue bars. Worse than stop-10. | 2 |
| e017-stop-17 | Joust 2 I1 Squirrel | cross.py chase 22 5 0, side 70, slowmo 6 | fix works: from behind, the magenta trail wall comes at the lens, the Squirrel smashes it, the frame flashes magenta, then cyan shards spray past. Clearest "hit a wall" of the night. | 3 |
| e017-stop-18 | Joust 2 I1 Squirrel | chase 14 4 0, side 50, slowmo 6 | closer: purple arches stack up, blue bars fall onto the Squirrel, star cracks, it flies on alone in sparks. Hull large and legible throughout. | 3 |
| e017-stop-19 | Joust 2 I1 Squirrel | chase 22 5 0, slowmo 2 then cue 60 slowmo 8 | the ramp finally lands: arches rush in at speed, time stretches as the blocks hit, a block dissolves into magenta dust around the hull. Best of the set. | 3 |
| e017-blast-5 | Joust 2 I1 Squirrel | sec 4, orbit local 55 15 12, cue 60 blast 1500 60 | far: a magenta trail dissolves into dust, the Squirrel is a speck. Two colours but no mass. | 1-2 |
| e017-blast-6 | Shatterplane 4 I1 BrittleStar | as blast-3 with 4 players | a column of blue shards around the hull plus a crystal plate wall at the right; volume reads, still blue. | 2 |
| e017-blast-7 | Shatterplane 2 I1 BrittleStar | as blast-3, orbit local 45 12 14 | the camera close: Brittle Star in front, behind it the trail columns erupt into a tall shard column and a flat shard disc. Foreground/background depth makes it the best volume read. Still blue. | 2-3 |
| e017-blast-8 | Shatterplane 2 I1 BrittleStar | as blast-3, chase local 30 8 0 | the hull fills the middle; the burst happens at the frame edges. Volume lost. | 2 |

Round-3 verdict: the chase cam fixed goal 1's framing problem (3 of 3 chase takes rated 3, vs 1 of 15 earlier).
Camera distance, not blast size, was what made blasts read as volume (blast-7). Still unsolved: a hull that stops dead
(needs a danger wall), and colour variety in blasts (photic + shard colour = blue).

## Keepers
- Goal 1: e017-stop-19, e017-stop-17, e017-stop-18, e017-stop-10
- Goal 2: e017-hook-6
- Goal 3: e017-friends-4, e017-friends-6, e017-hook-5
- Goal 4: e017-blast-7, e017-blast-3
