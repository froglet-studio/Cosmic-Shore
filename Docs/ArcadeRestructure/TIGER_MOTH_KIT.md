# The Tiger Moth's arcade kit: a plan (2026-12-01)

**A plan only. Nothing here is built.** Dolphin, Squirrel and Swordfish are restructured first. Tapestry and Sirocco
are not merged or retired until Yash says so. What was pushed on 2026-12-01 (the petal bank, the Loom, the flues, the
match-end data lines) stands.

## 1. The direction (Yash's account of 2026-12-01, not confirmed by Garrett)

The repo's record is Yash's core game rule of 2026-12-02 ([`PLAN.md`](PLAN.md), "Yash's core game rule"): one Time, one
Charge and one Mass-Space game per vessel, Party games later. Yash's account of 2026-12-01 adds, in paraphrase:

- Every vessel's kit is **Charge, Time, Mass-Space (ONE game) and a Party game**. The first three come first.
- A core game teaches the vessel's ability for its element. A Party game teaches nothing; it is something fun to do
  with the vessels.
- Time: if a vessel's race is not fun, the Time game is made so that moving the vessel is fun; then the AI is trained
  to move well, then it races in Regatta.
- Mass-Space: a kit is usually either a creator or a destroyer.
- Charge: a Charge hit takes away the victim's Charge and Space abilities for a moment
  (`Docs/ElementalAbilitySystem/SILENCE.md`; `PLAN.md` lists Charge as still open).
- An idea, not a ruling: level 5 might be earned by collecting omni crystals.

## 2. The kit at a glance

| Slot | Game | Ability it teaches | Teaches it today? | What changes |
|---|---|---|---|---|
| Time | Waystation (58) | the Drop: hold to fall along the belly through everything | Yes: every hop is a Drop. Whether the Drop is fun to MOVE with is not known | Measure a person first, then the course; the vessel only if the course cannot fix it |
| Charge | Dustup (59) | Scale Dust: hold above a rival, the dust steals the petals they hold | Half: the dust is the only way to score, but a dusting does not silence | Nothing in the mode. One vessel change proposed to Garrett: a dusting silences |
| Mass-Space | Tapestry (60) + Sirocco (61) become one | Mass mode's wide wake and the dust's work on prisms | Each half, in two games, on rules the merged game drops | One game on Brood Rush's rule, in the Loom |
| Party | later | nothing | - | Candidate: Sirocco's flue run |

**Creator or destroyer: creator.** The Tiger Moth makes mass (the wake is 5 times wide in Mass mode) and its only
destruction is the dust's roll, a third of which is a steal that becomes its own mass. Both prism upgrades protect its
own mass (Gilded Wake, Diamond Dust). This is a reading of the kit, for Garrett to confirm.

All four cards author no starting-element row, so each already takes the standard ladder
(`Docs/ElementalLoop/PLAYBOOK.md` step 2): I1 at rest, I2 level 5 in the game's element, I3 team crystals (4 a team,
regrow 12 s), I4 that element's fauna in the cell's colour.

## 3. Time: Waystation

**The ability.** The Drop: hold to fall along the hull's own down through everything, let go to land. Time shortens
the recharge (half at Time 10). Level 5 is Afterburn: 3 s incorporeal with a boost after the drop.

**Does the game teach it?** Yes. Every tower hop is a hold, the lanterns show its depth, and the recharge prices a
tight hop (`WAYSTATION.md` fun pass: Verb 9).

**Is the movement fun?** Not known, and this is the question behind Garrett's redesign flag
(`Docs/ElementalLoop/REDESIGN.md` "TigerMoth"). Measured there: in Regatta the hull is 2.14 times slower than the
polished five, and a cheaper Drop changes nothing. The Drop falls along the belly, so on a course not built for it
every drop costs a 90 degree turn and a roll, and between drops the hull cruises at 67 u/s. Waystation hides this by
turning each exit gate square to the next cluster, so the next drop needs no turn.

**What changes, in order:**

1. **Measure a person** (no build): finish time on each rung against the model's 59 / 86 / 105 / 127 s, hops landed
   Deep, rings missed. No person's race on the current course is recorded.
2. **Course, if the race is long or flat**: one cluster fewer at I3 and I4 (named in the fun pass, not applied); then
   chains, where each landing already faces the next drop, so a good pilot never cruises.
3. **Vessel, only if the course cannot make the Drop fun**: that is Garrett's redesign, made on the vessel.
4. Then train the AI on the course, then bring the hull to Regatta, in the elemental loop's order
   (`Docs/ElementalLoop/PLAYBOOK.md`).

| Rung | Start | Crystals | Environment today |
|---|---|---|---|
| I1 | at rest: full recharge | none | 3 rings a cluster, 56 u mouth |
| I2 | Time 5: shorter recharge, Afterburn | none | 4 rings, 50 u |
| I3 | Time 5 | team Time crystals beside the rings, 4 a team, regrow 12 s | 5 rings, 44 u |
| I4 | Time 5 | the same | 6 rings, 40 u, garden ruins, Time fauna in the cell's colour |

## 4. Charge: Dustup

**The ability.** Scale Dust on a rival: the dust steals petals they HOLD, 1 a second at Charge 0, about 1.8 at
Charge 5, 10 at Charge 10. Level 5 is Toll Gate: the wormhole strips rivals who thread it.

**Does the game teach it?** Half. The dust is the only way to score (3.2 petals is one dusting, first team to 4), and
since 2026-12-01 the petal bank gives rivals something to hold at I1. But the Charge idea of section 1 is that a Charge
hit takes the victim's Charge and Space for a moment, and **a dusting silences nobody today**. Read from code, not run: the
dust's take goes through `ElementalTransfer.ApplyAuthoritative` (`VesselElementalDebuffBySkimmerEffectSO`), and
silence is decided only where a hit is admitted (`CombatHitDrain`).

**What changes:**

- **Mode: nothing new.** The petal bank and the hunter that goes after rivals who hold petals stand; they wait for a
  flight.
- **Vessel, proposed to Garrett (not made):** each dusting admits a hit worth its petals, so a dusted rival's own dust
  stops stealing and stops working on prisms for about 3 s, while their Drop and their Mass wake keep working. That
  makes a dusting a turn of the fight (the dusted pilot must drop away) and makes Dustup training for Broadside. It is
  a change to the silence rule's reach on this hull, so it is his.

| Rung | Start | Crystals | Environment |
|---|---|---|---|
| I1 | at rest: no petals held | petal bank, 18, any element, regrow 10 s | Boneyard |
| I2 | Charge 5: five petals to lose, shred 1.8 a second, Toll Gate | bank 12 | Boneyard |
| I3 | Charge 5 | bank 8, and team Charge crystals, 4 a team, regrow 12 s | Boneyard |
| I4 | Charge 5 | bank 6, and the team crystals | Boneyard, Charge fauna in the cell's colour |

## 5. Mass-Space: Tapestry and Sirocco as one game

**The rule** is Brood Rush's (`Docs/ArcadeRestructure/PLAN.md` rulings 2, 3, 8, 10, 12; `BROODRUSH.md`): mass standing
inside the nucleus decides who controls the cell, every 30 s a fauna wave hatches in the controller's colour and
scores that team a brood, first team to 3 wins. Two or three teams, up to 9 vessels, 3 a team. Each pilot's row shows
VC + VD.

**The abilities it teaches, together:**

- **Mass mode's wake** claims the nucleus: 5 times wide at rest, 10 times at Mass 5, shielded at level 5 (Gilded
  Wake).
- **The dust on prisms** takes a claim back: each rival prism under the capsule is destroyed, shrunk or stolen, a
  third each. A steal moves the claim both ways. Space is the capsule's length (60 u at rest, 105 u at Space 5); level
  5 is Diamond Dust, a super-shield on its own plain mass.

**The environment, learned from both old games: the Loom round the nucleus.** Both games already lay the same thing
(`DustTubes`, `DustTubeField`): tubes of neutral cloth with a 36 u bore, which the dust reaches at any roll.

- From Tapestry: **spools**, one shell of large slabs, where a steal is worth a lot. In the merged game the spools
  cross the nucleus, so a slab stolen there is claim volume at once, and a rival's dust steals it back.
- From Sirocco: **flues**, three shells deep, where Space decides how deep a run bites. They stand outside the nucleus.
  Mass there never scores, but it feeds the controller's brood and is where VD is earned.
- The Sirocco forest and the 90 s clock go. The standing-volume rule and the 60-prism target go.

| Rung | Start | Crystals | Environment |
|---|---|---|---|
| I1 | at rest: wake 5 times wide, dust 60 u | none | 4 plain spools through the nucleus, flues one shell deep |
| I2 | Mass 5 and Space 5: wake 10 times, Gilded Wake, dust 105 u, Diamond Dust | none | every 5th slab shielded, flues two shells |
| I3 | Mass 5 and Space 5 | team crystals, 4 a team, regrow 12 s, Mass and Space | every 4th shielded, danger at the mouths, flues three shells |
| I4 | Mass 5 and Space 5 | the same | the brood hatches as fierce Mass and Space creatures that graze the exterior and hunt, in the controller's colour (ruling 8) |

**Kept from what is built:** the tube layout and its 13 tests, both rung families as numbers, the AI's paint-or-raid
policy and its tube runs, the volume books, the match-end data line. **Goes, when Yash says:** both cards, their
scoring rules and turn monitors, the forest.

## 6. Omni crystals

The Tiger Moth's omni crystal blooms its dust all around: every prism the wavefront reaches takes the dust's roll, and
the pilot and allies are cleansed (silence lifted).

| Game | Where an omni crystal stands | What it does there |
|---|---|---|
| Mass-Space | one, at the nucleus, regrowing | a bloom inside the nucleus dusts the whole standing claim at once: the swing play |
| Dustup | a few in the Boneyard, fewer each rung | once a dusting silences, the bloom's cleanse is the way out |
| Waystation | none | nothing on a race course for the bloom to work on, except the I4 ruins |

If Garrett rules that level 5 is earned from omni crystals, I2's "everyone starts at level 5" becomes "omni crystals
on the map", and each table's Start column moves to its Crystals column. Nothing is planned on that until it is ruled.

## 7. A Party game (later)

- **Candidate A, recommended: Sirocco's flue run.** Fly through tunnels and bring them down, first team to the target.
  It is built and waits only for a flight, and it keeps the flues' work when the merge takes the card's Space slot.
  *Note (2026-12-02):* Yash's core game rule ([`PLAN.md`](PLAN.md)) merges Tapestry and Sirocco and deletes the games
  a merge replaces, once Yash has seen the list; keeping Sirocco's card as the Party game needs Yash's yes against that.
- **Candidate B: Moths to the lamp.** Waystation's lantern towers as a free-for-all: light the most lanterns before
  the clock. It needs new scoring.

## 8. What is a guess

- **Creator, not destroyer**: my reading of the kit.
- **That a dusting does not silence**: read from code, never run.
- **That mode-laid cloth inside the nucleus counts toward the claim once stolen**: not read from code. The cell's
  tally and how a no-team (Blue) slab is counted have to be checked before any building.
- **Every environment number in section 5**: the spool and flue numbers are the old games' and were paper models
  there; none has been flown.
- **The I3 crystal split between Mass and Space, and the petal bank standing beside the team crystals**: guesses.
- **Omni crystal counts and places.**
- **Time at level 5**: the recharge at Time 5 is taken as between full and half; the curve was not read.
- **The Party candidates.**

## 9. What waits on whom

- **Yash:** say when the merge starts (after Dolphin, Squirrel and Swordfish); fly Waystation, Dustup, Tapestry and
  Sirocco once so the plan has real numbers.
- **Garrett:** creator or destroyer; whether a dusting silences; whether the Drop is fun or the Time redesign goes
  ahead; the omni crystal ruling.
