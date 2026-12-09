# The Sparrow's arcade kit: a plan (2026-12-01)

> **Replaced by Yash's core game rule of 2026-12-02** ([`PLAN.md`](../ArcadeRestructure/PLAN.md), "Yash's core game
> rule"): the Sparrow's two Space games, Salvo and Wildlife Liberation, are merged into ONE Mass-Space game. The
> 2026-12-01 decision below (Wildlife Liberation as the base, Salvo as the Party game) stays as the record of that day;
> where it differs, the 2026-12-02 rule applies. Which parts of the two games the merged game keeps is not decided.

**Decided by Yash, 2026-12-01, as proposed: the Sparrow's Mass-Space game is built on Wildlife Liberation,
and Salvo is its Party game.** The order of section 7 is part of what was agreed: Dolphin, Squirrel and Swordfish are
restructured first and the Sparrow follows their pattern, so **nothing here is built, merged or retired yet**. Written from the code, the assets and each
game's doc on `claude/sparrow-games-5d1f60`; nothing was flown. Section 6 lists what is a guess.

## 1. The direction (Yash's account of 2026-12-01, not confirmed by Garrett)

The repo's record is Yash's core game rule of 2026-12-02 ([`PLAN.md`](../ArcadeRestructure/PLAN.md), "Yash's core game
rule"): one Time, one Charge and one Mass-Space game per vessel, Party games later. Yash's account of 2026-12-01 adds,
in paraphrase:

- Every vessel's kit is **Charge, Time, Mass-Space (ONE game) and a Party game**. The first three come first.
- A core game teaches the vessel's ability for its element. A Party game teaches nothing; it is something fun to do
  with the vessels.
- Time: if a vessel's race is not fun, the Time game is made so that moving the vessel is fun; then the AI is trained
  to move well, then it races in Regatta.
- Mass-Space: a kit is usually either a creator or a destroyer.
- Charge: a Charge hit takes away the victim's Charge and Space abilities for a moment
  (`Docs/ElementalAbilitySystem/SILENCE.md`; `PLAN.md` lists Charge as still open).
- An idea, not a ruling: level 5 might be earned by collecting omni crystals.

This replaces the decision this branch recorded earlier the same day (the Sparrow gets no new game). That entry is
withdrawn from `GAME_KIT_ROSTER.md`, `SIX_VESSEL_MATRIX.md`, `loop.json` and Garrett's `/approve` queue.

## 2. The kit at a glance

| Slot | Game | Ability it teaches | Does it teach it today? | What changes |
|---|---|---|---|---|
| Time | Breakwater (50) | Afterburner: hold to boost, one strafing roll a press; Time 5 Elemental Ward | Yes on paper, not flown on its current ladder | Nothing now. A person's flight decides (section 3) |
| Charge | Dog Fight (41) | Skyburst Rockets | Yes: a rocket is 10 / 20 / 30 of the 40 points, a bullet 1, and every scored hit silences | The crystals, if Garrett's one-crystal rule binds core games (section 5). The AI is loop step 3 |
| Mass-Space | **owed.** Decided 2026-12-01: built on Wildlife Liberation (40). Replaced 2026-12-02: merge Salvo and Wildlife Liberation (see the top) | Turret Stance (Mass) and Pulsefire Cannons (Space) | **No.** No game scores Turret Stance; Salvo and Wildlife Liberation score destruction and kills, most of it by rocket | A new rule (Brood Rush's) in Wildlife Liberation's cages (section 4) |
| Party | later. Decided 2026-12-01: Salvo (44). Replaced 2026-12-02: Salvo goes into the Mass-Space merge (see the top) | none | - | Nothing now |

**Creator or destroyer: destroyer.** Three of the Sparrow's four abilities take mass away (the guns, the rockets,
and a turret round hits like a bullet). It creates only from Turret Stance, where it must stop. Garrett, 2026-11-17:
"it is fine if a vessel is poor at one as long as they are great at the other."

## 3. Breakwater (Time) and Dog Fight (Charge)

**Breakwater.** The Sparrow's movement is the held afterburner and the strafing roll. The course asks for both: a
station's port is set to the side, "you cannot fly it flat — you have to roll and strafe onto it" (`BREAKWATER.md`),
and from I2 the Elemental Ward is what carries a boosting pilot down a minefield's thread. Fun 6.5 on paper. The test in
section 1 is whether the race is fun to a person, and no person has flown this ladder, so nothing changes before a flight.
In the flight: how many ports were entered rolled, and whether the afterburner stayed lit through the I3 thread.

**Dog Fight.** Scored on combat hits, so the rocket is the game, and silence is already in it: a shockwave silences
the victim 4 s, a blast or a direct hit 8 s, a bullet 0.4 s (`VesselSilenceConfig.asset`). While silenced, the
victim's guns, rockets and turret rounds deflect and score nothing; it still flies and still lays its own mass. That
is the Charge idea of section 1, built. Its floor is the AI (one hand-set pursuit loop on every lobby level), which the
environment cannot raise.

| Rung | Breakwater (Time) | Dog Fight (Charge) |
|---|---|---|
| I1 | hulls at rest; port 72 u; no barrier | hulls at rest; Boneyard 9,043 prisms |
| I2 | Time 5 start; port 60 u; curtains on legs 1, 5, 9, 13 | Charge 5 start (skybursts spare your own domain); 16,100 prisms |
| I3 | 4 Time crystals a team beside the stations, regrow 12 s; port 50 u; curtain, minefield, lock | 4 Charge crystals a team, 120 to 400 u from the centre, regrow 12 s; 24,807 prisms |
| I4 | Time fauna in the cell's colour; port 42 u; seven ruins, all six barrier kinds | the scavengers become Charge fauna; 34,654 prisms |
| Free crystals, every rung | omni: one a player + 5, within 900 u | omni: 4; plus 14 elemental pickups |

## 4. The Mass-Space game

**Rule (Garrett, 2026-11-17, `Docs/ArcadeRestructure/PLAN.md`):** Brood Rush's. Volume inside the nucleus decides who
holds the cell; every 30 s the cell births a brood in the holder's colour and that team scores; first to 3. Teams of up
to three, nine vessels. The board shows each pilot's VC (volume made) and VD (volume taken from rivals).

**Why Wildlife Liberation becomes it, not Salvo** (the 2026-12-01 reasoning; replaced by the 2026-12-02 merge, see the
top).
- The rule needs a centre to hold and fauna to be born. Wildlife Liberation has three cages round the cell's centre
  (1050 / 600 / 200 u), a fauna roster and one omni crystal at the exact centre. It has no nucleus today; one goes
  inside the core cage. Salvo's yards have no centre, no nucleus and no fauna of their own.
- Its two lowest floors are what the rule repairs. Today a pilot reaches 30 kills without passing a bar (29.5 % of
  the wildlife is outside the outer cage at I1 and I2, 74 % at I3 and I4) and every kill pays 1. With the score in the
  core, all three cages stand between every pilot and the score on every rung.
- Salvo's score is mostly the rocket, which is Charge and is Dog Fight's lesson. Its fun is the shared reload, which
  teaches no element. It also scatters several omni crystals through the yard, the same break of the HyperSea's
  one-crystal rule that made Scurry a Party game. So Salvo is the Party candidate, as it stands today.

**How both abilities score.** A turret round stays where the bullet would have died: at the end of its range (258 u
from a cold gun) or, below Space 5, on the first prism it meets. **That makes the window an I1 idea only.** At I1 a
round stopped by a cage bar lodges on the bar, outside the nucleus, and claims nothing, so the pilot fires through an
opening, shoots a window in the bars first (Pulsefire Cannons), or flies inside. From I2 everyone starts at Space 5
and rounds pierce, so the bars no longer stop them: range decides where the mass lands, and the bars only stop hulls.
On every rung, to out-hold a rival, gun their rounds out of the nucleus (VD) and lay your own (Turret Stance, VC).
**So above I1 the two abilities meet in the nucleus, not at the bars.** Whether the cages still matter enough there is
the first thing to test when this is built (section 6). Turret Stance stops the hull within reach of every rival, which is the risk that makes the claim cost
something. The rocket still matters without being the score: a hit silences a rival, whose rounds then stop breaking
yours for up to 8 s.

**Environment, first.** The four cage configs already exist and carry over as the rungs (PLAN ruling 2: "learning
from its old games' I1-I4 environments"). From Salvo: hulks in the open water outside the cages, falling 12 / 8 / 3 / 2
by rung, as rocket ammunition (a gunned prism returns 1 % of a rack) and as food for the brood.

| Rung | Cage openings, outer / middle / core | Standard ladder | What the pilot meets |
|---|---|---|---|
| I1 | spheres, 251 / 179 / 79 u | hulls at rest | wide openings: post up outside the core and fire through one |
| I2 | spheres, 180 / 144 / 60 u | Mass 5 and Space 5 start (`ElementLadder.LevelFiveIn` takes two elements) | rounds arrive shielded and pierce: one round clears a line of rival mass and still lodges at its range |
| I3 | outer box, 87 / 103 / 48 u | team crystals, 4 a team, regrow 12 s, in the room between the middle and core cages. **Not laid today:** `ElementLadderCrystals` stands down on a two-element card (section 6) | a reason to leave the post; flat walls to shoot through |
| I4 | three boxes, 67 / 38 / 19 u; danger traps in the core | the brood hatches as fierce Mass and Space creatures that hunt (PLAN ruling 8) | a core a hull (24.6 u) cannot enter without opening a bar, and a brood that comes for the post |

**What goes and what stays, only on Yash's word.** Goes: Wildlife Liberation's kill count, its standing wildlife
roster (the brood replaces it) and "no nucleus". Stays: the cages and their generator, the scene, the card art's
arena. Salvo keeps its card, its four yards and its crystal ladder untouched (2026-12-01 plan; under the 2026-12-02
rule Salvo is merged in, see the top). The Sparrow is already seated in Brood
Rush, so the arena side needs nothing.

## 5. Omni crystals

On the Sparrow an omni crystal wards its elements for 8 seconds; in Salvo alone it also reloads the team's rockets.
Today's counts: Breakwater one a player + 5, Dog Fight 4, Salvo one a player + 5 / 3 / 1 / 0, Wildlife Liberation 1
at the centre. The Mass-Space game keeps Wildlife Liberation's one, in the nucleus, which is the HyperSea's rule.

- **Open for Garrett:** does the one-crystal rule bind the core games? If yes, Breakwater and Dog Fight drop to one
  omni crystal at the cell's centre: one field on each scene's crystal manager, and neither cell has a nucleus. Dog
  Fight's 14 elemental pickups are a separate question.
- **The floated idea** (omni crystals to reach level 5) is not planned for. If ruled in, it replaces I2's level-5
  start on all three games, and the single crystal becomes the thing every pilot fights over.

## 6. What was read from the code, and what is still a guess

Read on 2026-12-01, after the decision (no run, no compile):

- **A lodged turret round counts toward the claim.** The claim is every environment prism whose position is inside
  the nucleus radius, summed by domain on each refresh (`PrismSpatialIndex`, the `CellNucleusEnvVolumeBySlot` sum). A
  turret round is an ordinary prism of the shooter's domain (`FullAutoBlockShootActionExecutor`: `ChangeTeam`,
  `Initialize`), and one stopped early is moved to where it stopped and re-filed (`NotifyPositionChanged`). The
  Sparrow's trail counts the same way.
- **Below Space 5 a round stops on the first prism it meets and stays there; from Space 5 it pierces to the end of its
  range** (the same executor, `stopOnFirstPrismImpact: !piercing`). Going by that flag, the cage stops rounds at I1,
  where its openings are widest, and not from the I2 start. A pilot knocked below Space 4 loses the pierce again
  (`RelockBelowLevel`). Not read: whether a shielded bar or a danger trap stops a piercing round anyway.
- **Holding is relative.** The leader is whoever has more volume inside (`Cell.DominantDomain`); one round claims
  an empty nucleus. So the question is not how many rounds a claim takes but how fast a rival's guns remove them.
- **A mode can set the nucleus's size** (`Cell.SetNucleusWorldRadius`, as Astro League does), so the size is one
  number on the mode, not a new prefab.
- **I3's team crystals are not laid on a two-element card.** `ElementLadderCrystals` returns when the card's genre
  has a second element. Every vessel's Mass-Space game meets this, so it belongs to the shared pattern (step 2 of
  section 7): either that component learns two elements or each mode lays its own.

Still a guess:

- The nucleus's size inside the 200 u core cage, and that the cage bars read as a wall to shoot through and not a
  nuisance.
- How fast a claim changes hands: rounds a second in against rounds a second gunned out, at each rung.
- That the cages still matter from I2, when piercing rounds pass their bars. They still stop hulls, but a pilot
  within range can claim from outside, so the tighter openings of I2 to I4 may not make holding the core harder.
- Where I3's team crystals go, and whether a team gets 4 in all or 4 of each element.
- Salvo's hulks as exterior food and ammunition: fauna grazing a hulk was not checked.
- That Salvo is fun enough as a Party game. Nobody has flown its new yards.
- Every fun score in this plan is from paper. No AI time on this branch's Breakwater ladder is measured.
- Whether the merged game keeps id 40 or takes a new one: left to the pattern the Dolphin's sets.

## 7. Order

1. Yash flies Breakwater, Dog Fight, Salvo and Wildlife Liberation as they stand on this branch (the checklist's
   2026-12-01 entries).
2. The Dolphin, Squirrel and Swordfish Mass-Space games set the pattern: the rule's code, the nucleus in a custom
   arena, the card.
3. Then the Sparrow's, through `/arcadegame`: nucleus in the core cage, the rule, the ladder above. Wildlife
   Liberation's kill count and standing roster retire with that build, and Salvo is marked Party
   (`ModeGenre.IsParty`) in the same change, not before: until then both cards play as they do today. *(2026-12-01
   order; under the 2026-12-02 rule Salvo is merged into the Mass-Space game instead, see the top.)*
