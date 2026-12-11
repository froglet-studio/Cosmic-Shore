# The Thresher's arcade kit: a plan (2026-12-01)

A plan only. Nothing here is built, nothing is merged or retired, and no `GameModes` id is claimed. Dolphin, Squirrel
and Swordfish are restructured first; the Thresher waits for Yash's word. What is on
`claude/thresher-games-c273fc` (the 2026-12-01 fun pass) stands and stays in the merge queue.

## The direction (Yash's account of 2026-12-01, not confirmed by Garrett)

The repo's record is Yash's core game rule of 2026-12-02 ([`PLAN.md`](PLAN.md), "Yash's core game rule"): one Time, one
Charge and one Mass-Space game per vessel, Party games later. Yash's account of 2026-12-01 adds, in paraphrase:

- A vessel's kit is **Charge, Time, one Mass-Space game, and a Party game**. The first three come first.
- A core game **teaches the vessel's ability for its element**. A Party game teaches nothing; it is something fun to do
  with the vessels.
- **Time:** if a vessel's race is not fun, the Time game is made so that moving the vessel is fun; then the AI is
  trained to move well, then it races in Regatta.
- **Mass-Space:** a kit is usually either a creator or a destroyer.
- **Charge:** a Charge hit takes away the victim's Charge and Space abilities for a moment
  (`Docs/ElementalAbilitySystem/SILENCE.md`; `PLAN.md` lists Charge as still open).
- An idea, not a ruling: level 5 might be earned by collecting omni crystals.

## The kit at a glance

| Slot | Game | Teaches (from `ElementalAbilityMaps/Thresher.asset`) | Teaches it today? | State |
|---|---|---|---|---|
| Time | Thresher Time (66) | **Plant**: brake, pivot, launch. Time winds the spin up faster (x1 to x1.75). L5 Anchor Ward | Yes from I2. I1 never asks for it | raced in Unity |
| Charge | Jackstraw (85) | **Wrecking Ball**: the ball and chain strike a hull and steal petals. Charge lowers the smash speed (x1 to x0.6). L5 Magnet | The strike and the silence, yes. At I2 and up the Magnet aims for you | never run in Unity |
| Mass-Space | ONE game from Haul (93) and Harvest (88) | **Mass Mode** (the ball steals, shields, lays trail; L5 Armoured Trail) and **Winch** (the chain cuts and banks a blast; L5 Breaker) | Each half in its own game today | both never run in Unity |
| Party | later | nothing, by rule | | not started |

Omni on every card: the **Windmill** (12 s, the red-hot ball circles the ship at chain length).

**The standard ladder on every core game** (`Docs/ElementalLoop/PLAYBOOK.md` step 2; the platform does all four rows,
a mode authors none): I1 every hull at rest. I2 every hull starts at level 5 in the game's element. I3 team crystals of
that element, 4 a team, each grows back in 12 s. I4 fauna of that element in the cell's colour.

## Time: Thresher Time

- **The fun movement** is the sling: plant at a corner, wind in, launch on the next leg's line. Release speed 136 to
  479 u/s against a 125 u/s cruise (`THRESHERTIME.md` section 1). An AI that launches aimed won every race of that
  doc's table, so the course does reward it.
- **Where it falls short of the direction.** I1 has 0 of 8 corners that cost a sling (1 / 2 / 3 at I2-I4). A first
  flight is a cruise race, and the ability is not shown until I2.
- **Change, environment first (proposed, not built):** one corner at I1 that a plant wins, marked by something to
  swing round. Then per-rung lap counts if I3 and I4 run long for a person too (the AI's medians are 89 / 120 / 148 /
  218 s; one lap count serves every rung today).
- **Ladder:** I1 rest. I2 Time 5: spin x1.375, Anchor Ward on. I3 Time team crystals beside the rings, plus the danger
  mace heads Anchor Ward answers. I4 the Belfry's shutters and ruins, plus Time fauna in the cell's colour.
- **Then, in the elemental loop's order** (`Docs/ElementalLoop/PLAYBOOK.md`): a person signs the rungs off, the AI is trained to move well on them (it still does
  not time the I4 shutters), and that genome is the Thresher's Regatta seat.
- **Guess:** that one plant corner is enough at I1; a person's time on the Belfry (nobody is recorded on it).

## Charge: Jackstraw

- **Teaches:** land the ball or chain on a rival hull. A strike is a point, takes 1 petal an element and silences the
  victim for about 3 to 4 s: their ball and chain bounce off rival prisms and take nothing from pilots, and they can
  still fly, plant and winch. That is the Charge idea above, and it is already how the game plays (`SILENCE.md`
  section 3; no code needed). The heap is the price: a swing through sticks arrives slow, a red ball blasts through.
- **Where it falls short.** At I2 and up the standard ladder starts every hull at Charge 5, which is the Magnet: the
  ball is pulled to any rival inside 150 u. The lab (`Tools/Build/thresher_arcade_lab`, `JACKSTRAW.md` Fun pass) gives
  a strike every 2 to 3 s once two pilots are close, and 56 a minute against a pilot who only laps, at every AI level.
  Aiming, the thing the game teaches, stops mattering. The 2026-12-01 pass only hedged: targets 3 / 9 / 12 / 15.
- **Change, environment first (proposed, not built):** none in the heap. The fix is the floated omni rule (below): if
  level 5 is earned from the omni crystal, the Magnet becomes the prize in the centre clearing, where that crystal
  already spawns out of the sticks' cover. If the rule is not adopted, the per-rung targets stay as the hedge.
- **Ladder:** I1 rest, 408 prisms, no danger. I2 Charge 5 (smash speed x0.8, Magnet), 1,122 prisms, red tips and
  ironwood. I3 Charge team crystals, 2,114 prisms. I4 Charge fauna, 3,566 prisms.
- **To reconcile at I3:** the clearings already float 3 elemental crystals each, growing back in 8 s. From I3 these
  should be the ladder's team Charge crystals (4 a team, 12 s), not a second set.
- **Guess:** every strike rate (a simple hull in open water, no sticks); whether a victim's silence reads on screen.

## Mass-Space: one game from Haul and Harvest

**Creator or destroyer: destroyer.** The lab's reason: a slack chain destroyed 98 of a hoop's 98 prisms and stole
none, and the chain cuts in Mass Mode too. Stealing is the skilled half: Winch held, lapping inside the ring, 64 to 92
of 98 stolen in 15 to 20 s. On the volume books a steal counts as built (VC) and as taken (VD), so the Thresher builds
by taking. It lays little mass of its own (the Mass Mode trail's volume was never measured).

**Rule (`PLAN.md` ruling 2): Brood Rush's.** The team with the most volume inside the nucleus owns it; every 30 s the
cell hatches a brood in the owner's colour; first team to 3 broods wins. The end board shows VC + VD per pilot. Teams
of up to 3, up to 9 vessels. A two-team match runs 90 to 150 s.

**Environment, from the two old games' I1-I4 fields:**

- **Inside the nucleus (about 392 u): Haul's hoops**, neutral at the start. A hoop turned to your colour is claim
  volume. Six to eight two-ring hoops fit on a 300 u shell (paper geometry: a hoop is a 129 u disc, the far edge sits
  at 327 u). Steal a rival's hoop and the claim swings twice.
- **Outside it: Harvest's wheel sheaves.** Mowing spokes with the chain banks energy in the ball (up to 70). The bank
  is carried in and spent as one blast on a rival's hoop. So each pass at a rival hoop is a choice: steal it with a
  held Winch (15 to 20 s, swings twice) or blast it (seconds, swings once).
- **Omni crystals** respawn inside the nucleus, 4 / 3 / 3 / 2 as in Haul. A Windmill there is a raid: the red-hot
  ball breaks every colour, yours included.

| Rung | Starting levels | Nucleus | Outside | Crystals | Adds |
|---|---|---|---|---|---|
| I1 | all at rest | 6 neutral hoops, 2 rings (588 prisms) | 6 neutral sheaves | 4 omni | the steal lap |
| I2 | Mass 5, Space 5 (Armoured Trail, Breaker; trail x1.5, blast cap x6) | 8 hoops, 2 rings (784) | 8 sheaves, shielded cores, 1 in 4 a team's colour | 3 omni | rival mass outside to cut for the bank |
| I3 | as I2 | 8 hoops, 3 rings, inner ring shielded (1,256) | 10 sheaves | 3 omni; team crystals, 4 a team, 12 s | the shielded ring: Breaker, or steal round it |
| I4 | as I2 | as I3 | 12 sheaves, every 4th spoke danger | 2 omni; team crystals | the brood hatches as fierce Mass and Space creatures that graze outside and hunt (`PLAN.md` ruling 8) |

**AI:** `HaulHauler` (laps a ring with the Winch held) is the inside half and `HarvestReaper` (mow, climb, dive) the
outside half; a census picks which. One genome for the pair (`AI_PLAN.md`), its plan step named when it is built.

**What stays and what goes, on Yash's word only.** Stays: `HaulField`'s hoops and `LapPoint`, `HaulHauler`, the
census, `SpawnableHarvest`'s sheaves, `HarvestReaper`, the lab's `haul` and `harvest` scenarios. Goes: the two cards
and ids 93 and 88 (ruling 6: deleted, not parked), Haul's 90 s volume clock, Harvest's race to 600. The fun pass's
hoops and reaper carry over; its two targets do not.

**Guesses, all of it is paper:**
- that hoops this size leave room to lap with 9 hulls in a 392 u nucleus (every chain there also strikes hulls, and a
  silenced pilot cannot steal);
- that a mode-laid prism a pilot steals counts in the nucleus claim (`Cell.DominantDomain`; not read yet);
- hoop and sheaf counts, the I3 team crystals' elements (2 Mass and 2 Space a team is the first try), 30 s a brood;
- the rule itself: the Squirrel's Treeline took a 90 s volume-books race, not broods. That is the cheap fallback here
  too (it is close to Haul as pushed, with sheaves added). A call for Yash and Garrett.

## Omni crystals

Today: Thresher Time has a crystal in the core of every third nest at the gates; Jackstraw 8 / 4 / 3 / 1 for four seats, in the centre clearing; the merged
game 4 / 3 / 3 / 2 in the nucleus. Each is a Windmill. If Garrett rules that level 5 is collected from omni crystals,
I2's "start at level 5" changes on every card. For the Thresher that helps Jackstraw most (the Magnet is earned, see
above) and makes the nucleus crystal in the merged game worth a fight (Breaker and Armoured Trail).

## Party game (later): candidate "Skittles"

Bowling, with the vessel as the ball. Stacks of neutral prisms stand at the end of a lane; plant, wind up and launch
through them, and the trailing ball takes what the hull misses. Pins down is the score, a few throws each, turns or
side by side. It teaches nothing new and anyone knows the rules. A guess; the second idea is a hammer throw for
distance from the same launch.

## Order of work when the Thresher's turn comes

1. Yash flies Thresher Time and Jackstraw as pushed, and writes down the numbers in each doc's flight table.
2. Yash and Garrett pick the Mass-Space rule (broods or the books race) and say yes to merging Haul and Harvest.
3. Build the merged game (`/arcadegame`), judge it in the lab first, then one person flies I2.
4. Ladder sign-off, then the AI, per `PLAYBOOK.md` steps 2 and 3. The Party game after the three core games.
