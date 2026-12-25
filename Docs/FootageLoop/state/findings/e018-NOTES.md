# E018 shoot notes (Gbox; night of 2026-12-12/13 + daytime 2026-12-13)

Setup: worktree D:\CosmicShoreBuild\loop-latest-wt, director dir D:\FootageLoop\trailer-e018 (this folder is a link to
D:\FootageLoop\clips-e018), scripts C:\Claude\footage-loop\scripts-e018. Every take is 1280x720 60 fps with a 4x4 contact
sheet (NAME.sheet.jpg). Every take: `shields off`, `colorset photic`, `sky _CellOverlayStrength 0`
(and `_CoreBrightness 0.3`, `_GalacticBrightness 0.25` from pvp-15 on), `hud off`, `gamevol 0.5 1`.

Rated against a shipped trailer (Lethal League Blaze, Rocket League announce): 3 = would survive in that cut,
2 = usable as a beat with trimming, 1 = not usable.

## Goal 0: game audio in every take: WORKS
- How: FMOD renders non-realtime into a wav (FMOD.OUTPUTTYPE.WAVWRITER_NRT, 48 kHz stereo, 800-sample DSP blocks
  = 1/60 s, SYNCHRONOUS_UPDATE). It is switched on by env var CS_FMOD_NRT=D:/FootageLoop/trailer-e018/session.wav
  at Unity launch (local-only edit in Assets/Plugins/FMOD/src/RuntimeManager.cs, NOT committed). The director logs
  the FMOD master DSP clock at the first and last filmed frame (`audioclock NAME c0 c1`, ~798 samples/frame),
  aud.py cuts that span out of session.wav, and enc18.sh muxes it (AAC 192k, loudnorm -16 LUFS).
- Every take except e018-impact-1 (shot before the capture worked; silent) has an audio stream. Raw levels before
  loudnorm: mean about -19 to -25 dB, peaks -1 to -12 dB, so it is real game sound (music 0.5 + sfx 1), not silence.
- Caveat: audio is rendered in game time, so slow-motion stretches into low, slow sound. I did not listen to it
  (no speakers here); it should be checked by ear before a cut.

## Goal 1: no shield bubbles: WORKS
`shields off` (director verb, added last night) hides the skimmer's glassy hull renderers every frame (Rhino
CrystalSkimmer capsule, Swordfish ForceFieldSkimmer, and Squirrel's skimmer). Colliders stay, so the game plays the same.
Rhino packs now read as hulls: e018-hook-1, hook-2, hook-4.

## Goal 2: `sky _CellOverlayStrength 0`: on every take.

## Goal 3: trail impact, big and close
cross.py places the victim (local Squirrel, Joust 2 I1) beside ai0's fresh trail and aims it straight across it;
`chase` camera behind the victim. Today I narrowed the lens (fov 22-32) to make the hull fill more of the frame
from 15-20 back. Whether the hull shatters the wall or slips under/over it is luck: 3 hits in 13 tries today.
Raising the victim 2 units (YOFF=2) did not help (1 try).
Breach I3+/I4 danger wall (true stop): NOT FILMABLE yet. Breach forces Orca, and every Breach frame has a red
torn-paper border around the whole screen. It is screen-space: it stays at chase 55 and chase 120, and with
`dark on` (all 1172 world prisms hidden). It is not in the `renderers` list, so it is probably a UI/post overlay of
that mode. I did not find its source within the time I gave it.

| take | verbs | what it shows | rating |
|---|---|---|---|
| e018-impact-27 | cross.py chase 18 3 0, side 50, slowmo 4, fov 30 | best: the magenta wall comes at the lens, the Squirrel (about 1/5 of the frame) smashes through, the wall bursts into a cyan shard storm around the hull | 3 |
| e018-impact-35 | chase 17 3 0, side 70, slowmo 2 then cue 50 slowmo 4, fov 28 | same hit, hull large, shards burst past; the burst is shorter | 2-3 |
| e018-impact-17 | (night) chase 20 4.5 0, slowmo 2 then cue 50 slowmo 8 | hull smaller, rich shard spray, nebula sky busy | 2-3 |
| e018-impact-13 | (night) chase 22 5 0, slowmo 2 then cue 60 slowmo 8 | same hit on a dark sky, clean; hull small | 2-3 |
| e018-impact-19, -20, -18 | (night) chase 10-15, fov 50-55 | wall passes over, blocks fall onto the hull / magenta dust | 2 |
| e018-impact-30, -32, -34 | chase 17-18, fov 27-30 | the hull goes through the wall: a magenta flash fills the frame, no shards | 2 |
| e018-impact-25, -26, -28, -29, -33, -37, -39 | chase 15-20, fov 22-32 | the wall passes under or over the hull, no contact | 1 |
| e018-impact-11, -12, -6 | (night) Breach Orca | red screen border, rings; unusable | 1 |
| e018-impact-1..10, -14 | (night) chase 11-14, fov 50 | the wall passes, the hull is small, ring clutter | 1 (9, 10: the hull tumbles after crossing, 1-2) |

## Goal 4: PvP hit with a visible result: the steal
New today: steal.py. Squirrel's skimmer STEALS enemy trail prisms (SkimmerStealPrismEffectSO in
SquirrelSkimmerImpactorDataContainer). They turn the attacker's colour. Stage A reads ai0's trail line and `hold`s ai0
at its head (the victim). Stage B `drive`s the local Squirrel straight down that line 4 units to the side, so the
skimmer runs along the enemy wall. Result: the magenta/purple wall flips blue behind the attacker, and the
blocks around the victim burst when the attacker reaches it. Whether that burst is the steal or the hull hitting
prisms, the footage does not say. Best camera: a 3/4 `tq` view (tq local 28-30 130-150 6-8, or tq ai0 38 40 8).

| take | verbs | what it shows | rating |
|---|---|---|---|
| e018-steal-14 | tq ai0 38 40 8, fov 40, slowmo 3 | best: the purple victim sits on its purple trail, the blue attacker arrives, the enemy blocks blow out into a cloud of big blocks around the victim and cool to pink/red; the attacker's blue trail streams through | 3 |
| e018-steal-11 | tq local 30 135 8, fov 40 | clean dark sky: the attacker skims the purple wall, segments go blue behind it and stay purple ahead, it passes the victim | 3 |
| e018-steal-8 | tq local 28 150 6, fov 40 | wide 3/4: magenta + blue lanes, stolen blocks burst at the victim, then the whole field is blue; the victim is small | 2-3 |
| e018-steal-10 | tq local 22 150 5, fov 36 | as steal-8, closer, nebula sky busier | 2-3 |
| e018-steal-4, -7 | chase local 12 3 2, fov 40, slowmo 3 | from behind: the attacker is big, the victim is visible ahead, blocks scatter as it passes; the colour flip under the hull is subtle | 2 |
| e018-steal-2, -5, -6, -12, -13 | various | the flip happens but the trail was curved or the frame is cluttered (Joust lattice/rings) | 2 |
| e018-steal-1, -3, -9 | chase 16 / tq ai0 40 / chase 10 -5 | the victim is a speck or out of frame | 1 |
| e018-pvp-15, -20, -14 | (night) `ram local ai0` | contact readable (pvp-20: pink vs blue Squirrels touch), but nothing is visibly taken | 2 |
| e018-pvp-18, -22, -6 | (night) ram Riposte Swordfish / Joust / Headlong Rhino | close but chaotic; no readable result | 1-2 |
| e018-pvp-1..5, 7..13, 16, 17, 19, 21 | (night) teleport/ram/pace | chaos or specks | 1 |

## Goal 5: squad hook without shields, close blasts
| take | verbs | what it shows | rating |
|---|---|---|---|
| e018-hook-2 | (night) Headlong 6 I2 Rhino, squadron local 11 4 1.5, chase local 70 16 0, slowmo 2 | best: the Rhino pack, no capsules, sweeps through a yellow ring in a tight line over a blue block field | 3 |
| e018-hook-1 | (night) squadron, tq local 55 0 6 head-on, slowmo 4 | three-colour Rhino V at the lens; sun glare | 2 |
| e018-hook-4 | squadron, tq local 55 0 6, slowmo 4 | the pack forms behind the local Rhino, but the frame is upside-down and the hero hull blocks the middle | 2 |
| e018-blast-2 | (night) Shatterplane BrittleStar, orbit local 35 8 18, cue 50 blast 1500 30 | blue shard storm round the Brittle Star in the first second, then aftermath; still all blue | 2 |
| e018-blast-1 | (night) orbit 45 | busy, small | 1-2 |
| e018-blast-3 | Joust, hold ai0, orbit ai0 28 6 16, cue 40 blast ai0 900 40 | dust swirl round a Squirrel; reads as clutter | 1-2 |
| e018-blast-4 | Shatterplane, orbit local 26 6 18 | no prisms near the hull at that moment: no blast, just a nice Brittle Star hero orbit | 1 |

## Keepers
- Goal 3 (impact): e018-impact-27, e018-impact-35, e018-impact-17, e018-impact-13
- Goal 4 (PvP result): e018-steal-14, e018-steal-11, e018-steal-8, e018-steal-10
- Squad: e018-hook-2
- Blast: e018-blast-2 (weak)

## Lessons
- The steal is the PvP beat with a result: enemy colour becomes attacker colour, on screen, no UI needed.
- Narrow lens (fov 28-30) at chase 17-18 makes the hull big without losing the oncoming wall.
- Impact contact is the bottleneck, not framing: about 1 in 4 crossings hit squarely. A director verb that steers the
  victim into the wall's centre line (or a kinematic `drive` through it) would make it reliable.
- Breach is unusable for filming until its red screen border is found and turned off.
- Stager fix: cross.py/steal.py now wait for a NEW `=== end NAME` marker (retries reuse names and used to read the
  previous run's log). The irun.sh/srun.sh retry wrappers have no clock cutoff (frun.sh stops at 06:20).
