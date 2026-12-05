# Vessels flagged for redesign (elemental loop step 5)

Garrett, 2026-11-18 13:58 UTC: "don't cheat. our goal is to get our vessels balanced, not give them handicaps or
cheats so they can compete. if the tuning levers aren't working then flag the vessel for a redesign." And at 13:59:
"this applies to vessels that are too fast or too slow. either can be flagged for redesign."

A hull is listed here when its own vessel levers (its element parameters, using the knee method of step 5) cannot bring
it within the Regatta bar (1.10x of the polished five) without gutting the kit. A listed hull goes back to loop step 1
for Time on the board (`elemental_loop.py set <Vessel> Time 1 redo`). No course, per-mode or starting-Time handicap
props it up meanwhile.

How it was measured: the shipped Regatta shuffle (8 courses, `w3/shuffle/SET.md`, #2211), each hull racing solo in the
real game headless (`regatta_judge.py`), 3 seeds, geometric mean of the per-course medians. The card start is rest
(Time 0) for every hull, and the L5 start is Time 5, with no StartingElements rows since this change. The polished
five run 68.5-74.3 s on the card and 63.5-66.9 s at L5. Sweeps: `/mnt/project-files/regatta-flywheel/step5/r6/` and
`r8norows/`.

| Vessel | Card s | L5 s | vs the five | Mechanism | Levers tried (best result) |
|---|---|---|---|---|---|
| Serpent | 178.6 | 115.7 | 2.6x / 1.8x slower | Solid Fuel Pellets: pace comes from pellet burns, which last 1x at rest and 2.8x at Time 10; it raced Regatta at Time 10 only through its starting row | Pellet duration (Time): reaches the field only when it starts at 2.8 and peaks at 3.0 (card 78.7 s, L5 69.5 s), so Time no longer scales the ability. That is the row moved inside the kit, so it is flagged instead |
| Manta (L5) | 86.1 (card, in the field without its -5 row) | 27.9 | 0.42x at L5 | Soar, its Time level-5 upgrade: a held boost that turns 60 s laps into ~20-30 s | Soar's BoostSpeedMultiplier (Time, acts only once Soar unlocks) at x0.375: L5 43.5 s, about 0.66x |
| TigerMoth | 152.4 | 122.0 | 2.1x / 1.8x slower | One Drop per ring, each after a 90-degree line-up (heading square to the ring, belly rolled onto it), at a 67 u/s cruise between drops. Not the recharge: from 2x cheaper on, the Drop is back before the next line-up ends | Drop recharge (the Drop's own parameter; Garrett's 2026-11-18 pick, cruise kept): 2x / 2.5x / 3x / 4x / 5x cheaper than design all run card 152.4 s and L5 122 s, so 2x (shipped, #2207) is the knee and nothing past it moves. Time throttle slot, knee x2.0: card 104 s, L5 84 s (1.55x / 1.27x), and Waystation breaks (I4 2 of 3 DNF). Patch held: `step5/tigermoth/time-throttle-x1.9-2.1.patch` |
| Jacks | 158.3 | 153.6 | 2.15x / 2.37x slower | One herd-and-travel cycle per ring: the hull holds while the jacks run out at 208 u/s, lay the decoy past the ring and meet behind it, then the hull travels through. Between cycles it flies at the rig's 50 u/s. Time 5's second decoy rarely finds a second ring on the board, so L5 is no faster | No Time lever acts on race pace (Time scales the herd's speed, `herdSpeed`, not the jacks). Jack run speed (`dogSpeed`, kit) at the 37.5% lever cap: Ref1-Ref4 geo mean 162 -> 118 s, about 1.6x. Flagged |
| Meerkat | 294.3 | 256.7 | 4.0x / 4.0x slower | A 60 u/s cruise; its only speed past that is the wormhole ride (2.5x the entry speed at the throat, out at the speed it went in). Most of each Regatta leg is cruise | Time is the ride's rush (x1 at rest to x2 at level 10). At the 37.5% lever cap (x1.375 -> x2.75) Ref1-Ref4 go 285 -> 248 s (3.4x); doubling it (x2 -> x4) gives 224 s (3.0x). The trained wormhole autopilot is already at its optimum (Burrow Run search flat). Flagged. Proposal 2026-12-03 (§ Meerkat redesign): carry the slingshot, 1.30x card / 1.33x L5, needs a brake for Warpline |
| Orca | 386 | 359 (3 of 8 courses DNF at 400 s) | 5.3x / 5.5x slower | A 21 u/s cruise and a x5 burn (about 106 u/s) on a 3 s tank refilling 0.25 to 0.35 a second, with a burning hull's wide turn | Time is the tank's refill (0.25 at rest, 0.35 at level 10). Its ceiling, an endless tank with an AI that burns on every leg (any distance, nose within 45 degrees): 185 s against 366 s on Ref2, still about 2.5x. No Time value or burn rule reaches the field |
| Wrasse (pilot seat) | 144.2 | 124.0 | 2.0x / 1.9x slower | The Grouper hull cruises at 60 u/s and its only pace is the saved boosts (x5 for 1.5 s each) that the kite's Time loops bank; the AI pilot already spends one whenever the next ring is 180 u off and ahead. In Regatta it ran about 900 prism contacts a race | Time banks the boosts (`timeBankScale` x1 at rest, x2 at level 10, #2225). x2 at rest: 133.3 s. Boosts last 2x: 133.3 s. The ceiling, 4x the bank, 2x the length and 4x the cap together: 120.4 s (1.65x). The kite AI valuing Time loops 10x (with twice the race Time motes): 136.6 s. Its Wrasse Run nose pair (run1, 4.37/s, lead 0.69) in Regatta: 142.2 s |
| Angler | 323 | 312 | 4.4x / 4.8x slower | A 40 u/s cruise (the fleet's slowest); its pace is the leapfrog: throw a group of its school ahead at 150 u/s (x2 with Time), then dash 75% of the way to it in 0.35 s. Regatta has no prism mass clusters on the line to paint, so every throw is a plain sling along the nose | AI trained in Lantern Run (loop step 3, 2026-11-19): Regatta 358 -> 323 s card, 349 -> 312 s L5. Its pace levers at the 37.5% cap together (throw speed 150 -> 206, Time's throw scaling x2 -> x2.75, dash 0.35 -> 0.255 s): 308 / 301 s, about 5% more. Flagged |

| Honeyguide | 374 | 363 | 5.1x / 5.6x slower | A 60 u/s cruise; its pace is the Slip, a 480 u/s zip down a prism trail in a colour its battery holds (Ratel patterns, about one charge every 15 s). Solo in Regatta there is almost no trail to ride (inferred: slip levers barely move it), so it flies the course near cruise | Its Slip Line coach was searched three times (2026-11-17, no win). Its Slip Line nose (6.58/s) in Regatta: 369 / 355 s, noise. Its Time levers at the 37.5% cap together (zip 480 -> 660 u/s, slip reach 400 -> 550 u, Time's zip scaling x1.5 -> x2.06): 358 / 351 s, about 4%. Flagged |

## Angler

Measured 2026-11-19 (thread "Train and seat Angler and Honeyguide"): the shipped shuffle (8 courses), solo, real-game judge
(`regatta_judge.py`), seeds 1-5 (lever test 1-3), a 900 s limit, geometric mean of the per-course means, built from
bleeding-edge 05da4be58 with the #2238 boot break reverted (the fix is #2243). 0 DNF. Raw:
`/mnt/project-files/regatta-flywheel/train/Angler/regatta/`.

Its AI was never the limit. Trained in its own Time game (Lantern Run, `time_ai_search.py --hull Angler`, run1), the
leapfrog drive got 30-40% faster on every rung there (I1 201 -> 131 s, I4 240 -> 154 s, fresh seeds, 0 DNF) and 10% faster
in Regatta (shipped AI 358 / 349 s, trained 323 / 312 s). Its own pace levers at the cap together add about 5%. Lantern
Run itself takes 130-150 s for a course its doc estimated at 70-90 s.

The pace that is missing is the hull between throws: a 40 u/s cruise, a sling that only carries it as far as the group
flew, and nothing on a Regatta course to paint, so the throw is never aimed past a ring the way Lantern Run's clusters
let it be. A redesign that keeps "paint your path, zoom along it" needs either paintable mass the course or the hull
itself provides, or a dash that carries real distance. Garrett's call; the Angler stays off the card
(`author_regatta_assets.JUDGE_ONLY_HULLS`) meanwhile.


## Honeyguide

Measured 2026-11-19 (thread "Train and seat Angler and Honeyguide"), the same way as the Angler above: the shipped
shuffle, solo, seeds 1-5 (lever test 1-3), a 900 s limit, 0 DNF. Raw: `/mnt/project-files/regatta-flywheel/train/Honeyguide/`.

Not the AI. Slip Line's coach (the rail it rides, the race line between rides) is near its best: three searches
(`train/Honeyguide/NOTE.md`) found no confirmed win, and its trained nose rate changes nothing in Regatta. The levers that
make a slip faster or longer barely move the time either, which says the Honeyguide rarely slips in a solo Regatta (inferred from the lever test; slips were not counted): a slip
needs a prism TRAIL in a colour the battery holds, and alone on a Regatta course there is none on the line (Slip Line lays
its own rails for exactly this reason). So it cruises at 60 u/s. A redesign that keeps the two seats (the Ratel charges,
the pilot spends) needs trails it can count on outside Slip Line (its own, a rival's, the course's), or a pace term the
pilot earns without one. Garrett's call; the Honeyguide stays off the card meanwhile.

## Wrasse (pilot seat)

Measured 2026-11-19 (thread "Seat Shrike and Wrasse in Regatta"): the shipped shuffle (8 courses), solo, real-game judge
(`regatta_judge.py`), seeds 1-2, geometric mean of the per-course means, built from bleeding-edge at f6d85ce8d (the
#2238 boot break was on trunk then). The Wrasse finishes every course (0 DNF) at 2x the polished five. Raw:
`/mnt/project-files/regatta-flywheel/seat-sw/wrasse/`.

Not the AI's spending: the pilot spends a boost whenever the next ring is 180 u off and roughly ahead, and quadrupling
the bank with twice the boost length only reached 1.65x. The pace that is missing is the hull's 60 u/s cruise between
boosts and the rate at which the kite closes Time loops on a moving board. A redesign that keeps the crew (the kite
earns, the pilot spends) needs a pace term the pilot's own flying earns, or a much richer Time loop. Garrett's call;
the Wrasse stays off the card (`author_regatta_assets.JUDGE_ONLY_HULLS`) meanwhile.

## Serpent

Garrett's direction (2026-11-18), verbatim: "serpent will probably need a way to turn its wall 90 degrees so it can
easily drop a wall and keep flying without having to do the 90 degree turn like the tiger moth. being constrained to a
plane in order to grow its boost charges is already challenge enough. we will still need a way to keep stop and seed
indistinguishable to an opponent. so we will need to reorient both, but that is hard because the decoy becomes the
supershielded prism at the center of the wall, so its current orientation made sense."

Garrett is doing the Serpent redesign in another project. Its kit changes land on bleeding-edge from there; re-judge it
on the shuffle set when they do.

## Redesigned: Rhino and Swordfish, the ramp runs on ploughing and slicing (2026-11-18)

Garrett, 2026-11-18, verbatim: "so the rhino and sword fish have natural levers for their design changes. they like to
slice and plow. make their boosting resource tied to their slicing and plowing. that will slow them down over longer
time scales, while letting them keep their speed and reward them for their fun. win-win while keeping the identity and
feel of the speed"

Before: card 33.5 / 32.1 s (Rhino) and 38.6 / 37.5 s (Swordfish), about 0.5x of the five, on a free ramp that spools
to 16.8x (840 u/s) on any straight. The best lever (half the ramp top) reached only about 0.6x / 0.68x.

The kit change (every mode, `RHINO_RAMP_BOOST.md` § "Fuel"): the ramp burns a tank (0.1 a second at full power), each
prism the Rhino ploughs adds 0.0018 and each prism the Swordfish's bill slices adds 0.004 x Time (x1 at rest, x4.5 at
level 10). A full tank still reaches the 840 u/s top; an empty one tops out at 2.5x (125 u/s). The tank starts empty.

| Vessel | Card s | L5 s | vs the five (card 68.5-74.3, L5 63.5-66.9) |
|---|---|---|---|
| Rhino | 70.0 | 66.9 | inside at both starts |
| Swordfish | 70.8 | 65.8 | inside at both starts |

Measured like the table above (shuffle set, real-game judge, 3 seeds, geometric mean of per-course medians), on the
branch that ships it. What the search showed: without the empty-tank ramp the pace was bistable (27 s or 160-190 s per
course); a full starting tank left the short courses unchanged; the Swordfish's Time element had no pace term, so its
L5 start was slower than rest until Time scaled the slice fuel (decision card to Garrett). Sweeps:
`/mnt/project-files/regatta-flywheel/step5/fuel/`.

Back to loop step 1 for Time: the fun sign-off of the new ramp is a person's (Headlong for the Rhino, Spearline for the
Swordfish). Garrett chose "Time multiplies slice fuel" on the card (2026-11-18 21:39 UTC), as built.

### The AIs retrained with the tank (2026-11-18, Plan step: time-arcade)

- **Refuel gene** (`RaceAIRefuelGenesSO`, `Resources/RaceAIRefuelGenes`; `GateRaceController.RefuelDetour`): under a fuel
  threshold, turn toward the nearest live, unshielded prism between the vessel and its gate if the detour costs at most
  a slack. Searched with each drive by `time_ai_search.py` (`refuel_row`). The search left it OFF for both hulls: the
  shipped Rhino drive plus the gene at slack 30 / 47 / 120 was 50-60% slower on Headlong (confirm, seeds 11-12), and
  the Swordfish's winner sits at slack 0.3. Both rows ship at 0. Fuel comes from flying the line, which already ploughs
  or slices plenty.
- **Rhino, Headlong**: 36 candidates (I1-I4 and I1/I4 from Time 5), none beat the shipped drive with the tank in place;
  `RhinoAIBoostPolicy_Headlong` is unchanged.
- **Swordfish, Spearline**: its own policy at last (`SwordfishAIBoostPolicy`; the prefab named the Rhino's), and its own
  `_Spearline` drive from the search (crystal detour 168.7 in `Resources/RaceAICrystalGenes`, lead 2.82 at nose
  8.28/s). Confirm on fresh courses (seeds 101-103), every race finished: I1 174 -> 147 s, I2 170 -> 147, I3 167 -> 154,
  I4 215 -> 152. The ladder is now flat (I1-I4 within 5%); the I1-I4 fun sign-off should look at that.
- **Regatta variants**: copying each hull's home drive into Regatta was measured and rejected. The Rhino with Headlong's
  drive went 70.8 / 66.8 -> 90.6 / 84.6 s (card / L5), the Swordfish with its Spearline drive 75.1 / 69.8. So
  `RhinoAIBoostPolicy_Regatta` is unchanged and `SwordfishAIBoostPolicy_Regatta` holds what the Swordfish flew there
  before. Fixed-frame judge, shuffle set, solo, seeds 1-5, geo mean of per-course means:

| Vessel | Card s | x five | L5 s | x five |
|---|---|---|---|---|
| Rhino (unchanged) | 70.8 | 0.96 | 66.8 | 1.03 |
| Swordfish (own policy, crystal gene) | 72.2 | 0.98 | 65.5 | 1.01 |

The tank numbers did not need a re-fit. Data: `/mnt/project-files/regatta-flywheel/step5/fuel/retrain/` and
`/mnt/project-files/regatta-flywheel/train/{Rhino,Swordfish}/fuel1*/`.

## TigerMoth

Flagged 2026-11-18 after the Drop recharge curve. Garrett asked for a cheaper Drop with the cruise kept ("do b but try to
keep its cruise speed where it is and decrease the cooldown on the drop more"). Measured on the shuffle set, solo, 3
seeds, against the polished five (card mean 71.2 s, L5 66.8 s):

| Drop recharge vs design | Card s | L5 s | Card / five | L5 / five |
|---|---|---|---|---|
| 2x cheaper (10 s, shipped #2207) | 152.4 | 122.1 | 2.14 | 1.83 |
| 2.5x (8 s) | 152.5 | 121.9 | 2.14 | 1.82 |
| 3x (6.7 s) | 152.4 | 121.9 | 2.14 | 1.82 |
| 4x (5 s) | 152.4 | 121.9 | 2.14 | 1.82 |
| 5x (4 s) | 152.4 | 122.1 | 2.14 | 1.83 |

The curve is flat past 2x, so the knee is the shipped 2x and nothing is pushed further. What limits the hull is the
Drop's geometry. It falls along the belly, so every drop costs a 90-degree turn to put the ring abeam and a roll to put
the belly on it. A pilot (the autopilot's `RegattaTigerMothDrop`) gets one drop per ring that way, and flies the rest at
67 u/s. That is the same 90-degree constraint Garrett names for the Serpent's wall. Raw races:
`/mnt/project-files/regatta-flywheel/step5/tigermoth/drop-knee/`.

## Jacks

Flagged 2026-11-19. Before this the Jacks had no Regatta AI at all: off its own game's coach an AI Jacks keeps its
herding rhythm and crawls at 50 u/s (Ref1: 4 of 24 gates in 600 s). `RegattaJacksCoach` (Regatta's controller) now runs
Decoy Run's door cycle on every Regatta ring (`DecoyRunCourse.PlanCycle`, the same planner the Jacks race their Time game
with): roll the board onto the ring, herd, lay the decoy past it, take off behind it, travel through. Measured on the
shuffle set, solo, 3 seeds, geometric mean of per-course means (`regatta_judge.balance_score`):

| | Card s | L5 s | Card / five | L5 / five |
|---|---|---|---|---|
| Coach, shipped kit | 158.3 | 153.6 | 2.15 | 2.37 |
| Coach, jack run x1.375 (`dogSpeed` 520 -> 715, Ref1-Ref4 only) | 118 (refs) | - | ~1.6 | - |

What limits the hull is the cycle, not the AI: every ring costs a herd (the jacks' run, both swaps) and a travel, and the
take-off is a teleport that threads nothing (`DECOY_RUN.md` 1). Regatta's legs (461-858 u) are longer than Decoy Run's
(300-560 u), so the run is the cost. No Time parameter acts on it. Raw races:
`/mnt/project-files/regatta-flywheel/train/Jacks/regatta/`.

## Orca

Flagged 2026-11-19 when it was first judged in Regatta (thread "Train and seat Goby and Orca in Regatta"). It had never
been raced there. The shipped AI helm burns by `OrcaCrew.HelmAIWantsBurn` (Breach's rule without its walls) and
finishes every course it is given time for.

Shipped shuffle (8 courses), solo, seeds 1-3, geometric mean of the per-course means, a DNF counted at 400 s, against
the polished five's median (73.5 s card, 64.7 s L5, `step5/noise/FIELD2.md`):

| Start | Orca s | x five | Finished |
|---|---|---|---|
| card | 386 | 5.3 | 7 of 8 courses (Ref4 DNF on every seed) |
| L5 | 359 | 5.5 | 4 of 8 (Ref4, Course2, Course4, Course6 DNF) |

The Orca's Time element is its boost tank's refill: 0.25 tank-seconds a second at rest, 0.35 at level 10, and the L5
Afterburner keeps refilling under a burn. The lever's ceiling was measured by making the tank endless (refill 50, tank
1000 s), so the AI burns on every leg it is lined up for (card start, seed 1, limit 800 s):

| Course | shipped s | endless tank s |
|---|---|---|
| Ref2 | 366 | 291 |
| Course5 | 380 | 301 |
| Ref3 | 387 | 328 |

That run kept the shipped burn rule (next target 250 u or more away, nose within 8 degrees), which Regatta's gates
rarely allow, so it understated the hull. Checked again the same night with the rule opened up (any distance, nose
within 45 degrees, no minimum tank; Ref2, card start, seed 1):

| Variant | Ref2 s | prism hits |
|---|---|---|
| shipped | 366 | about 1,300 |
| open burn rule, shipped tank | 508 | 716 |
| open burn rule, endless tank | 185 | 497 |

So the AI's burn rule does cost the Orca about half its pace once the tank is not the limit, but with an endless tank
and a helm that burns everywhere it is still about 2.5x the field (Ref2's field is about 73 s). On the shipped tank the
open rule is slower, because the tank empties and only refills while the burn is let go. Neither the Time parameter
nor a better pilot brings it in, so the flag stands. The pace is the hull: a 21 u/s cruise, a x5 burn to about 106 u/s, and a burning turn that widens with speed (`BreachCourse`'s
numbers: turn 44 + 0.055/u). The field averages 200-plus u/s over the same courses. A redesign would have to give the
Orca a race pace (a faster burn or cruise, or a Time ability that carries it), which is a kit change for every mode and
Garrett's call.

Its Time AI was not trained for Regatta: the open-rule, endless-tank run bounds what any burn policy can give at
about 2.5x. Once the hull is redesigned, its Regatta burn rule needs training (a coach like Breach's), since the
shipped rule's 250 u minimum rarely fires between Regatta's gates. Breach's coach already
finishes all 24 of its ladder races (BREACH.md 5.1). Raw: `/mnt/project-files/regatta-flywheel/train/Orca/`.

## Meerkat

Flagged 2026-11-19 (thread "Train and seat Meerkat and Jacks in Regatta"). Shipped shuffle, solo, seeds 1-2, the shipped
AI (the race controller's run1 genes plus the wormhole autopilot), against the polished five's median (73.5 s card,
64.7 s L5):

| | Card s | L5 s | Card / five | L5 / five |
|---|---|---|---|---|
| Shipped kit | 294.3 | 256.7 | 4.0 | 4.0 |
| Time rush at the lever cap, x1.375 -> x2.75 (Ref1-Ref4) | 248 | - | 3.4 | - |
| Time rush doubled, x2 -> x4 (Ref1-Ref4) | 224 | - | 3.0 | - |

Ref1-Ref4 alone run 285 s on the card, so the rush probes are compared with that. The AI is not the limit: a
search over the wormhole autopilot's own knobs (`time_ai_search.py --hull MeerkatDrive`: when to form a straight or a bent
tunnel, how long to shape it) in Burrow Run I1-I4 plus I1 at Time 5 and a wide course found nothing better than the
shipped values (best loss 2.252 against 2.25 for the shipped AI, 12 candidates). What limits the hull is the 60 u/s cruise. The
ride is the only speed past it, and it comes out at the speed it went in, so a Regatta leg is mostly cruise. Raw races:
`/mnt/project-files/regatta-flywheel/train/Meerkat/`.

### Meerkat redesign: a proposal for Garrett (Yash, 2026-12-03)

A measured PROPOSAL, not a change: the kit is Garrett's, nothing here is merged, and every option is prototyped on
`claude/meerkat-redesign-proposal` behind fields whose defaults reproduce the shipped ride exactly. Each option keeps the
Meerkat a wormhole vessel whose pace is the tunnel. A game mode changes nothing: each option is a change to the vessel,
so it would apply in every mode.

**How it was measured.** The real Regatta judge (`regatta_judge.py`, Amoebius headless, the shipped AI: the gate race's
steering plus the wormhole autopilot), solo, start "card" (rest) or "L5". The screens use Ref1-Ref4 with seed 1. The full
runs use the shipped 8-course shuffle with seeds 1-2, scored by `balance_score` (geometric mean of the per-course mean;
a DNF counts as 400 s). Warpline (the Meerkat's Time game) was run at I1-I4. Every option is an in-memory override, so
nothing is written. Built from bleeding-edge b7383b0a. The engine needed six offline stand-ins to build, because the
port no longer compiled on trunk; they are on `claude/amoebius-auth-cloudsave-shims`, Port only. Compute is paused, so
everything ran by hand on one 4-core box. The polished five: 73.5 s card and 64.7 s L5, so the 1.10x bar is 80.9 s and
71.2 s.

**Why the shipped ride cannot reach the field.**
- The slide inside a tube is clamped to 30-119 u/s (× the Time rush). The way out is the slide speed × `exitMultiplier`
  1.2, but `MeerkatVesselTransformer.TrackedExitSpeed` caps it at 1.2 × cruise (72 u/s). The fleet's 1.5/s ease then
  takes the hull back to 60 u/s within about a second.
- A speed trace on Ref2 (finished in 255 s): the hull averages 81 u/s over a 19.7k u path. It spends 94 s at cruise and
  never goes above 150 u/s. To finish near 73 s on that path, it would need to average about 250 u/s.
- So a faster tube alone is not enough. The speed has to last **between** tunnels.

| Option (what changes) | Kind | Regatta | vs the five | Warpline I1-I4 |
|---|---|---|---|---|
| Shipped kit | - | 300.1 s card (1 DNF), 256.2 s L5 | 4.08x / 3.96x | 102.5 s (I2 rerun alone: 116 / 87 s) |
| **A. A faster throat**: tube ceiling 119 -> 240 / 360 u/s (push 25 -> 120 / 180, floor 60) | `SolitonTunnel.asset` numbers only | screen 212.5 / 201.2 s (shipped 282.6) | about 2.7x | not run |
| A + exit × 3 (the cap follows it to 3x cruise) | numbers only | screen 178.0 s | about 2.4x | not run |
| Exit × 2 / × 3 alone | numbers only | screen 258.1 / 220.9 s | 3.5x / 3.0x | not run |
| Longer tunnels (`shaftMax` 600 -> 1200) | numbers only | screen 276.5 s | no gain | not run |
| **B. Carry the slingshot**: leave at 3 × the slide speed, carried up to 4.5 × cruise (270 u/s), bled back at 25 u/s each second | 2 fields + 1 line (`exitCarryCap`, `exitBleedRate`) | **95.4 s card, 86.1 s L5, 0 DNF** | **1.30x / 1.33x** | **330.4 s, 5 of 8 DNF** |
| C. B, with Time raising the carry cap (5.5x at L5) | B + Time | 99.4 s L5 | 1.54x | not run |
| D. B, with the carry held only within 25° of the tunnel's exit heading | B + 1 field | not run | - | screen 262.3 s |
| E. B, with an AI that drops the carry while its target is more than 30° off its nose | B + AI | screen 134.4 s | about 1.8x | screen 151.3 s, 0 DNF |
| E at 15° | B + AI | not run | - | screen 127.7 s, 0 DNF (I1 94 s, I4 194 s) |

How the carry cap and bleed shape B (Ref1-Ref4 screens, exit × 3, shipped tube unless noted; the shipped kit is 282.6 s):

| Cap (× cruise) | Bleed (u/s each second) | Ref1-Ref4 |
|---|---|---|
| 3 | 20 | 124.2 s |
| 4 | 10 / 20 / 30 | 88.0 / 95.4 / 87.4 s |
| 4, with exit × 2.5 | 20 | 86.2 s |
| 5 | 20 | 84.9 s |
| 6, with a 360 u/s tube | 10 / 20 | 105.9 / 120.4 s |
| 8, with a 480 u/s tube | 10 | 172.2 s |

A single-seed screen moves a few percent from seed to seed. The cap is the knob that matters; the bleed and the exit
barely matter between 2.5 and 3.

**What the numbers say.**
- **A (a faster tube)** is the cheapest change, numbers only. It tops out near 2.7x: past about 240 u/s the ride is no
  longer the limit, because the time between tunnels is still spent at cruise.
- **B (carry the slingshot)** is the only option near the field: 4.0x to 1.3x, 0 DNF in Regatta. It is the Meerkat's
  identity sharpened: you leave a tunnel faster than you entered it and keep that speed, so a chain of tunnels is the
  pace.
  - Ref1-Ref3 and Course5 already run 67-89 s, in the field.
  - Ref4 and Courses 2, 4 and 6 (100-156 s) are where the AI carries 270 u/s into a turn and overshoots.
- **B breaks Warpline** with today's AI. Its five rings on a 600 u circle need a turn radius of about 29 u at cruise;
  at a carried 250 u/s and 120°/s of turn, the radius is about 120 u. The trace shows the AI circling ring 0 for 50 s at
  250 u/s and digging new tunnels in the wrong direction.
- **Making B turn is the open problem.**
  - D (the carry ends when the hull turns off its exit line) barely helps.
  - E (an AI that brakes whenever its target is off its nose) rescues Warpline to 151 s at 30° and 128 s at 15°,
    with 0 DNF, but at 30° it costs Regatta (134 s).
  - So the brake has to know whether the ring can be made at this speed (its turn radius against the distance to the
    ring), not just its angle.
- **More speed is worse while the AI cannot brake.** A cap at or above 6x, or C (Time raising the cap), is slower.
- **Time under B.** The Time rush still raises the slide and so the exit: card 95.4 s to L5 86.1 s, about 10%. The cap
  binds first, so above Time 5 Time does little. What Time should do once the AI brakes (raise the cap, shorten the
  bleed, or keep the rush) is Garrett's call.
- **Two levers that do nothing:** longer tunnels (`shaftMax` 1200), and exit × 2 kept under the shipped 1.2 × cruise
  cap (most of that speed is clipped).

**Recommendation.** Take **B, carry the slingshot**, as the redesign direction. It is the one option that brings the
Meerkat from 4.0x to about 1.3x in Regatta while keeping "the pace is the tunnel". Do not ship it on its own. It needs
two things first:
1. **A way to shed carried speed, for a person and for the AI.**
   - For a person, a kit decision for Garrett. Candidates: X (the stance, today a hold) drops the carry; releasing RT
     drops it; or a bent tunnel, which already throws you on the heading you aimed, keeps it and nothing else does.
   - For the AI, a turn-radius-aware brake trained in Warpline. That is loop step 3, which must hold Warpline within its
     shipped 102 s.
2. **Then a re-fit of the cap**, currently 4.5x and probably 4-5x once the AI brakes, against the 1.10x bar at the card
   and at L5, with 15 seeds.

Not measured here:
- the Meerkat's Charge, Mass and Space games (Sentry, Warren, Cave-in);
- Broadside and Brood Rush (B changes the vessel everywhere);
- multiplayer, where the carry runs on the simulating machine like the rest of the ride;
- a person flying it (the feel of a 270 u/s carry, the camera, the dolly zoom);
- the AI planning gap in `Docs/Reports/MEERKAT.md` item 3: the planner assumes it slides at `MaxSpeed`, but it measured
  about 80% of that. B makes the slide matter less, because the exit is what carries.

Prototype: `MeerkatSolitonConfigSO` "Proposal" header (`exitCarryCap`, `exitBleedRate`, `exitCarryConeDegrees`,
`aiCarryBrakeDegrees`, all off by default), `MeerkatVesselTransformer.LeaveRide` / `TrackedExitSpeed` /
`DropCarryOffLine`. Raw results (`results.jsonl`) and the runner are in the PR.

## Not flagged (levered into the field instead)

- Scarab: Time throttle curve x0.625 -> x0.9375 reshaped to x0.95 -> x1.0 (card 111.2 -> 73.5 s, L5 78.5 -> 64.0 s).
- Sparrow: afterburner (Time BoostSpeedMultiplier) x1 -> x2.25 reshaped to x2 -> x2.75 (card 121.5 -> 74.3 s, L5
  85.2 -> 66.9 s). 2026-11-19: that reshape had been making up for an untrained AI; with the Breakwater drive in
  Regatta (`SparrowAIBoostPolicy_Regatta`) the afterburner is re-fit to x1.75 -> x2.15 (card 71.2 s, L5 65.0 s).

- Goby: Time dart pace (dartPace) x1.0 -> x2.2 reshaped to x1.25 -> x1.95, the level-5 value unchanged (card 83.3 ->
  78.1 s, L5 62.6 s, 15 seeds), after Regatta got its own Goby dart coach (REGATTA.md 6.6).
  2026-11-19 (night 3): flattened again to x1.45 -> x1.75, level-5 value still x1.6 (card 75.7 s, L5 62.7 s, 15 seeds,
  trunk a1b85ab): the card start was the field's slow edge at 1.10-1.11x.
- Shrike: Time sling cooldown 4.75 -> 3.75 s flattened to 4.4 -> 4.1 s, level-5 value still 4.25 s (card 78.2 -> 75.4 s,
  L5 65.8 -> 64.9 s, 15 seeds, trunk a1b85ab). 4.5 -> 4.0 gave 76.7 s at 5 seeds but 78.2 s at 15; a flat 4.25 overshoots
  (card 70.1 s).
- Regatta field after these (night 3, trunk a1b85ab with #2261 and #2262): Urchin, Scarab, Sparrow, Dolphin, Squirrel,
  Thresher, BrittleStar, Rhino, Swordfish, Goby, Shrike = 11 hulls at 1.076x card / 1.077x L5. The Serpent at pellet Min
  1.5 (measured only; its kit is Garrett's other project's) would be the twelfth: 73.1 / 67.9 s, 12 at 1.076x / 1.083x.
  Data: /mnt/project-files/regatta-flywheel/night3/regatta/.

## Which AI each hull flies in Regatta (audit, 2026-11-18)

A hull can look like a balance outlier because Regatta flies an AI that was never trained. The Dolphin's two-line racing
(single-seed spread 6-10%) came from exactly that: Regatta resolved `DolphinAIBoostPolicy` (the untrained defaults), not
the drive trained in Switchback. `AIBoostPolicySO.ForMode` loads `Resources/AIBoostPolicies/<asset>_Regatta` when it
exists, otherwise the base asset the prefab wires.

| Hull | Regatta flies | Trained in its Time game | Verdict |
|---|---|---|---|
| Dolphin | `_Regatta` = the Switchback drive (from this change) | Switchback | Fixed; Drift Charge re-fit to x1.25 -> x2.76, then rest x1.375 (2026-11-19 card 77.3 -> 74.6 s, L5 65.0 s, 15 seeds) |
| Sparrow | `_Regatta` = the Breakwater drive (2026-11-19) | Breakwater (#1846; holds up in the real game) | Fixed; afterburner re-fit to x1.75 -> x2.15 |
| Rhino | `_Regatta` = base + cornerSpeed 333 | Headlong | Partly trained; the Headlong genes predate the #2233 fuel tank |
| Swordfish | the Rhino's `_Regatta` (shared asset) | Spearline flies the Rhino's Headlong genes | Never trained for the Swordfish |
| Scarab | base, trained (#2087 wrote it) | Scarab Rally | OK |
| Thresher | `_Regatta` = the Thornline drive | Thornline | OK |
| Squirrel | base, defaults | none (Skim Race trains `SkimRaceAIConfig`) | No trained boost policy (loop step 3) |
| BrittleStar | `_Regatta` = its Speed Mode policy trained in Brittle Star Time with the coach off (2026-11-18) | Brittle Star Time (`time_ai_search.py --hull BrittleStarDrive`) | Fixed; Speed Mode back to x6 -> x8 (card 71.3 s, L5 63.0 s, 15 seeds) |
| Urchin | rail autopilot | Skein genome is Skein-only | Not a boost policy; check separately |
| Manta, Serpent, TigerMoth | - | - | Flagged above; revisit with the redesigns |
| Jacks | `RegattaJacksCoach` (Decoy Run's door planner, 2026-11-19) | Decoy Run's coach is that course's own; the planner is shared | Flagged above (2.15x) |
| Meerkat | the gate race's steering + its own wormhole autopilot | Burrow Run (run1 controller genes; autopilot searched 2026-11-19, shipped values best) | Flagged above (4.0x) |

## Brood Rush (Mass-Space): Shrike, too strong (2026-11-19)

Brood Rush judge (`brood_judge.py`, branch `claude/project-thread-sfixg0`), 3v3 against the Brood Rush thread's tuned
trail-volume field: the Shrike's index is **3.15** (bar 0.9-1.1), and **1.02 with no nests at all** (`nestCooldown`
9999). The nest is the whole edge. A nest is a cup of super-shielded blocks, and since 2026-11-18 the net-control books
count a super-shield at 13.5x its box (`VolumeLedger.ShieldExtra`), so one 12-block nest of 4.5 u cubes books about
14.8k against a ~33k field-mean pilot for the whole match.

| Lever (3 seeds unless noted) | Index |
|---|---|
| shipped | 3.15 |
| `nestBlocks` 12 -> 6 | 2.05 |
| `nestCooldown` 8 -> 24 s | 2.29 (the AI's nest rate is set by its docking, not the cooldown) |
| `nestBlockSize` 4.5 -> 2.5 u | 1.21 |
| `nestBlockSize` 4.5 -> 2.2 u (12-hull field, 8 rounds) | 0.90 |

The block-size knee (about 2.2-2.3 u, about 0.13x the nest's volume) breaks the Shrike's own Mass game:
`author_thornbush_assets.py --check` fails, because Thornbush scores `VolumeRemaining` (box volume, no shield extra), so
at 2.3 u one nest (146) is worth less than four times a nest's share of the trail (510). Thornbush stops being a nest
game, and its comeback rate goes dead. Brood Rush counts nests at 13.5x, Thornbush at 1x, and no Shrike lever fits both,
so the Shrike is **flagged for Brood Rush**. Its Regatta seat is unaffected. Garrett has the choice: the flag, the
shrink with a Thornbush rework, or nests that are plain-shielded (4.5x). Raw data: `regatta-flywheel/seat-sw/brood/`.

**Redesigned 2026-11-19 (Garrett: "shrink shrike's trail so it is almost nothing ... its nest can gain more and
maintain its place as the source of mass"; "protected from most sides by a polyhedron of supershielded prisms, but ...
normal and shielded prisms as part of the shrikes unique structure").** The cruising trail's `trailVolume` 1.35 ->
0.0675 (`brood_trail_levers.py`) and the sling trail's `trailThick` 2.6 -> 0.5. The nest (`ShrikeRules.NestPieces`) is
now a shell of super-shielded plates, each as wide as the plates go without touching and `nestShellThickness` thick,
round three hoops of tilted shielded twigs and a lining of plain pads at the hull. Same judge, 16 rounds (n=32):

| Shell thickness | Index | Held | Win |
|---|---|---|---|
| 1.2 u | 1.44 | 21.4k | 6% |
| **0.7 u (shipped)** | **1.09** | 13.8k | 9% |
| 0.5 u | 0.81 | 10.2k | 12% |

0.7 u sits at the top of the bar, the nest is the Shrike's mass (VC share 1.17 against a trail of almost nothing), and
Thornbush stays a nest game (`author_thornbush_assets.py --check`: one nest 361 against a trail of 69; comeback rate
rescaled to 0.00382). The Shrike is **in** for Brood Rush. Its win rate stays low (9%): it holds mass, its team still
loses the nucleus.

The Thresher (index 2.95, from its Mass Mode ball trail) came in on its own Mass lever: `massTrailScale` 1 -> 2 became
0.45 -> 0.9, giving 1.00 in the same field. Its own games pass their checks.

## Brood Rush (Mass-Space): the hulls the trail lever cannot reach (2026-11-19)

Brood Rush is balanced on net control of space: a pilot's VC + VD from the match's VolumeLedger, divided by the mean of
the six pilots in the match (1.00 is the field, bar 0.90-1.10). The judge is `Tools/Compute/evaluators/brood_judge.py`
(3v3 in the real game, every seat its shipped AI, shuffled rounds). The lever is each hull's trail prism volume,
`trailVolume` on its prism controller (`Tools/Build/brood_trail_levers.py`), capped at 0.4x-2.5x of what shipped. It is a
vessel change, so it acts in every game. The "uncapped" column is the factor a 48-match challenge run gave the hull
against the tuned field; a hull is flagged when the lever does not act on it, or when the factor it needs is past the cap.
Shipped indexes are from 80 matches on the #2260 engine (ed4ae800f5). Results and the full table:
`/mnt/project-files/regatta-flywheel/night3/broodrush/RESULT.md`.

| Vessel | Shipped index | Uncapped lever: factor, index | Why the lever does not fit | What to change |
|---|---|---|---|---|
| Manta | 2.91 (3.76 at Medium 3x3) | Mass-scaled trail, 0.13x at rest: 0.95 | It laid ~10x a field pilot's volume (2x the speed, 2.6x the blocks, 4x each block) | 2026-11-21: `trailVolume` now scales with Mass (0.13x at rest, 0.6x at level 10; Regatta unchanged, 84.4 s card / 28.5 s L5). 2026-11-25: the 3x3 Medium refit (`2adc902632`, brood_trail_levers.py) scaled it x0.856: 0.1113x at rest, 0.5136x at level 10, floor 0.065 kept. Alternatives judged: rails 2 wide every 18 u, 1.03. Data: /mnt/project-files/regatta-flywheel/broodrush-deep/manta/RESULT.md |
| Serpent | 1.98 | x0.16, 1.92 | Its VD is 2.8x the field: it destroys prisms more than it lays them, so the trail does nothing | A Space lever on its destroy (its redesign happens in Garrett's other project; here it is only measured) |
| Grizzly | 1.75 | x0.3, 1.27 | VD-heavy like the Serpent (3.1x); at 0.4x trail it is still 1.4 | A lever on how much it takes off the opposing domains (its claw or charge volume) |
| JewelWasp | 0.36 | x8.1, 0.83 | Lays 0.10x the field's mass; past 3x the cap it is still under the bar | Its Mass ability needs a real trail (a lay rate, not a multiplier on a near-zero trail) |
| Angler | 0.24 | x4.85, 0.67 | The fleet's slowest cruise (40 u/s), so it lays little whatever the prism size | Its Mass game: the school's paint should book as created volume, or the cruise rises |
| Rhino | 0.19 | x3.2, 0.31 | Its 3x3x0.5 plough blocks are flat; the lever barely moves its score | A Mass kit that lays volume as it ploughs (the plough's own blocks) |
| Jacks | 0.07 | x16.6, 0.68 | The hull holds while the jacks herd; it lays almost nothing (0.06x) | Kit-limited: the herd and the net rhythm change nothing (seat thread); the jacks themselves need to lay or claim |
| Goby | 0.02 | x1 (the lever does not act) | Before #2257 it was 0.52 and its AI spent 9 s of 103 in the nucleus. Since #2257's `aiHomeRadius` 600, its leash, anchored at its spawn, pins it in the nucleus (79 s a match) laying almost nothing | Anchor the leash to its own islands instead of its spawn (the Goby/Orca thread's proposal, trained in Den Builder and Riptide), then re-judge |
| Swordfish | 0.66 | x2.5, 0.82 | Its VC is not mostly trail, so 2.5x gives about 10% | **Done 2026-11-21**: its mass is its afterimages; afterimage volume x1.7 at rest gives 1.03 at Medium 3x3 (`SWORDFISH.md` § "Brood Rush") |
| BrittleStar | 0.71 | x2.5, 0.87 | A 1x1x6 trail: 2.5x the volume is still a thin line | Its arms' lay (more prisms or a wider block), then re-judge |

The Shrike (above) and the Thresher (in on its `massTrailScale`) are the Shrike / Wrasse seat thread's.
Caveats. Only the Goby and the Swordfish have a trained Mass and Space AI (loop step 3, STATUS.md); the other 21 hulls
fly an AI not trained for either element, so part of every number above may be the pilot, not the kit. No Brood Rush AI
has a nucleus objective: most seats are inside the nucleus 85-95% of a match anyway, the Goby (trained on the volume
books, not the claim) is the exception at 9%.
