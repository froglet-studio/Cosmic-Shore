# The six-vessel matrix: Squirrel, Sparrow, Dolphin, Swordfish, Thresher, Tiger Moth

**2026-11-27. Yash's current focus: complete these six vessels.** Garrett's elemental loop still covers every vessel
(`CLAUDE.md`, top priority); this is Yash's focus inside it, not a change to it.

Read from the shipped files on `origin/Ys-bleeding-edge` at `57268fb3f3`, not from memory. Nothing was
run in Unity. "Unconfirmed" means the files I read did not settle it. The Swordfish is audited in more depth in
[`SWORDFISH_COMPLETION.md`](SWORDFISH_COMPLETION.md) (2026-11-26; its closing note lists what landed since).

"Complete" here means: every ability and level-5 upgrade seen working by a person, a full game kit, I1-I4 signed
off for each game, and an AI for each element.

## 1. Abilities and level-5 upgrades

Source: `Assets/Resources/ElementalAbilityMaps/<Vessel>.asset`. Every upgrade unlocks at level 5 and relocks below 4.
"Gate" is the `IsUpgradeActive` call that switches the upgrade on (paths under `Assets/_Scripts/`).

### Squirrel

| Element | Ability | What the element scales | Level-5 upgrade | Gate |
|---|---|---|---|---|
| Charge | Crystal Joust: overtake a creature's crystal or a rival pilot while faster | lowers the joust speed, 90 u/s to 45 u/s at level 10 | Shepherd: jousting your own domain's creature nourishes it | wired: `VesselWitherLifeformByCrystalEffectSO.cs:74`, `SquirrelVesselWitherLifeformByCrystalEffect.asset` `allyUpgradeElement: 1` |
| Mass | Boost Ring: a ring of prisms ahead | shortens the cooldown, x1 to x0.5 | Twin Rings: a second ring | wired: `SquirrelTubeActionExecutor.cs:164` |
| Space | Steal: skim a prism to take it | grows the skimmer, 15 to 30 | Iron Grip: shielded prisms are stolen and keep their shield | wired: `SkimmerStealPrismEffectSO.cs:32`, `SkimmerStealPrismEffect.asset` `superStealElement: 3`, in the Squirrel's skimmer container |
| Time | Skimming: skim prisms for boost | skim energy up to x2, cruise a fifth faster | Live Wire: danger prisms pay x10 | wired: `SkimmerBoostPrismEffectSO.cs:72`, `SkimmerBoostPrismEffect.asset` `dangerBonusElement: 4`, same container |
| Omni | "bursts into a ring of shielded blocks" | - | - | - |

### Sparrow

| Element | Ability | What the element scales | Level-5 upgrade | Gate |
|---|---|---|---|---|
| Charge | Skyburst Rockets, stocked by breaking hostile prisms | widens the prism blast | Domain-Safe Skybursts | wired: `FireGunActionExecutor.cs:305` |
| Mass | Turret Stance: stop and fire prisms | stretches the fired prisms; they swell x3 to x6 in flight | Shielded Prisms | wired: `FullAutoBlockShootActionExecutor.cs:211` |
| Space | Pulsefire Cannons | **settled 2026-12-01 from the code: the guns' range is fixed** (`FullAutoActionSO.ResolveSpeed` returns the authored 1350 u/s; no element reads it). Space scales only the skimmer, 20 to 40 (`Sparrow.prefab:1867`), and that skimmer's effect container is empty, so below level 5 Space changes nothing a pilot feels. The map text now says so; which ability the Space row should name is Garrett's re-cut | Piercing Bullets | wired: `FullAutoActionExecutor.cs:211`, `FullAutoBlockShootActionExecutor.cs:195` |
| Time | Afterburner: hold to boost, one roll a press | boost speed; the roll snaps (half the time at 10) | Elemental Ward: no debuffs while boosting | wired: `VesselElementalImmunity.cs:136`, `Sparrow.prefab:1628` `upgradeGate: 4` |
| Omni | "wards its elements for 8 seconds" (was "reloads its missiles") | - | - | **settled 2026-12-01**: the Sparrow's one crystal effect is `SparrowVesselWardByCrystalEffect` (`wardSeconds: 8`); rockets reload from prisms shot with the guns (`VesselRearmOnPrismDestruction`). Salvo alone still reloads a team's bays on an omni crystal, by its own rule |

### Dolphin

| Element | Ability | What the element scales | Level-5 upgrade | Gate |
|---|---|---|---|---|
| Charge | Echo Sight: hold to light what the next blast will destroy | blast thickness, x0.75 to x1.5 | Pilot Echo: the sight shows vessels too | wired: `EchoSightActionExecutor.cs:373` |
| Mass | Crystal Seeding: passive, a crystal seeded on a timer | recharge 15 s, half at 10 | Claimed Seed: seeds are team-locked | wired: `DeployTeamCrystalActionExecutor.cs:284` |
| Space | Echo Obliteration: the cone blast on a crystal | reach, x2 at 10 | Clean Blast: spares your own domain | wired: `VesselExplosionByCrystalEffectSO.cs:212` |
| Time | Drift Charge: drift to bank boost | bank fill rate, x1 to x2.5 | Drift Ward: no elemental debuff while drifting | wired: `VesselElementalImmunity.cs:136`, `Dolphin.prefab:1832` `upgradeGate: 4` |
| Omni | "triggers its blast" | - | - | - |

### Swordfish

Full audit: [`SWORDFISH_COMPLETION.md`](SWORDFISH_COMPLETION.md) section 1.

| Element | Ability | What the element scales | Level-5 upgrade | Gate |
|---|---|---|---|---|
| Charge | Energize: hold both triggers to light the blade | petals a sword hit takes | Sword Steal | wired: `VesselOvertakeBySkimmerEffectSO.cs:256` |
| Mass | Afterimage: the cooling blade leaves prism copies | afterimage volume | Danger Afterimages | wired: `SwordfishSwordAfterimageConfigSO.cs:91` |
| Space | Blade Reach | blade 24 to 40 | Shield Breaker | wired: `ShieldSkimmerScaleConfigSO.cs:197` |
| Time | Quickdraw | hold 1 s to 0.4 s, cooldown 5 s to 2 s, swipe recovery 0.35 s to 0.14 s | Flurry | wired: `SwordfishShieldSwipeConfigSO.cs:142` |
| Omni | Surge | - | - | - |

### Thresher

| Element | Ability | What the element scales | Level-5 upgrade | Gate |
|---|---|---|---|---|
| Charge | Wrecking Ball: passive; red at smash speed | lowers the smash speed, x1 to x0.6 (`ThresherConfig.asset` `smashSpeedScale`) | Magnet: the free ball is drawn to the nearest rival | wired: `ThresherExecutor.cs:325` |
| Mass | Mass Mode: the ball builds, steals and shields | trail prism size, x1 to x2 | Armoured Trail: laid shielded | wired: `ThresherExecutor.cs:327` |
| Space | Winch: chain rigidity; chain kills bank blast energy | largest blast, x4 to x8 diameter | Breaker: a red ball breaks super-shields | wired: `ThresherExecutor.cs:329` |
| Time | Plant: brake, pivot and launch | spin-up rate and cap, x1 to x1.75 | Anchor Ward: danger prisms cannot drain a planted Thresher | wired: `ThresherExecutor.cs:334` |
| Omni | "windmills the ball round the ship" | - | - | - |

### Tiger Moth

| Element | Ability | What the element scales | Level-5 upgrade | Gate |
|---|---|---|---|---|
| Charge | Scale Dust: in Dust mode the dust steals a rival's petals | shred rate, 1 a second to 10 a second | Toll Gate: your wormhole strips rivals who thread it | wired: `TigerMothDropActionSO.cs:164` |
| Mass | Mass / Dust Mode: Mass mode paints a wide wake | wake width, x5 to x20 at Mass 15 | Gilded Wake: Mass mode lays shielded prisms | wired: `SpreadWingsActionSO.cs:99` |
| Space | Dust Reach: the dust works on prisms | capsule length | Diamond Dust: sometimes raises a super-shield on your plain mass | wired: `SkimmerScaleDustPrismEffectSO.cs:196`, `ButterflyScaleDustPrismEffect.asset` `superShieldUpgradeElement: 3` |
| Time | Drop: hold to fall through everything | recharge, half at Time 10 | Afterburn: 3 s incorporeal with a boost after the drop | wired: `TigerMothDropActionSO.cs:156` |
| Omni | "blooms its dust all around" (label added 2026-12-01; `AOEButterflyBloom` applies the Scale Dust to every prism its wavefront reaches and cleanses the pilot and allies) | - | - | - |

All 24 upgrades are wired through `IsUpgradeActive`. None is recorded as seen working by a person in the files read.

## 2. Games

Cards: `Assets/_SO_Assets/Games/ArcadeGame*.asset`. Every card runs I1-I4 and is locked to its vessel. "Domains" is
min-max teams. Game docs: `Assets/_Scripts/Controller/Arcade/<GAME>.md`. Loop marks from
`Docs/ElementalLoop/STATUS.md` (steps 1 fun, 2 intensities, 3 AI): `D` done, `b` built, `.` todo, `R` redo,
`x` no game, `-` excused.

### Squirrel - loop: Time `b b b`, Charge `b b .`, Mass-Space `b b .` (Treeline, 2026-12-01), Space excused

Kit by the four slots of Yash's account of 2026-12-01 (not confirmed by Garrett; Yash's core game rule of 2026-12-02 in [`PLAN.md`](../ArcadeRestructure/PLAN.md) keeps Time, Charge and Mass-Space, Party later): **Charge** Joust, **Time** Skim Race, **Mass-Space** Treeline, **Party** Scurry (later; it is already a Party card). The Squirrel is a **creator**: Boost Ring and trail add volume, Steal changes its owner, nothing destroys. Joust already follows the fleet's silence rule through the platform (a joust silences the loser 3.2 s: no joust, no steal, skimming kept). Skim Race already lays a track to skim on every rung; since 2026-12-01 its rings stand on that line too, harder to line up at each rung (`SKIMRACE.md`, "Rings on the skim line"; not run in Unity). Each game's doc has the section.

| Element | Game (id) | Seats / domains | Objective and scoring | Environment I1 / I2 / I3 / I4 | AI |
|---|---|---|---|---|---|
| Time | Skim Race (33) | 1-4 (the card said 12 until 2026-12-01; the scene has four start points) / not set | collect every ring first; race time, golf | flat octagon / tilted undulating loop / dumbbell circuit / "Relativity", five lobes, with garden ruins | `SkimRaceAIConfig`, trained, model only, editor check pending |
| Charge | Joust (34) | 2-4 (four start points) / 2+ | joust points for overtaking rivals; golf | a standing structure to skim, torus knot / Hopf / Schwarz P / gyroid, in the Barren cell; Charge 5 from I2, team Charge crystals at I3, Charge fauna at I4 (the platform's ladder) | the stock pilot chasing the nearest rival; since 2026-12-01 it lays the Boost Ring to reach joust speed (`SquirrelAIBoostPolicy_Joust`), hand-set, not run in Unity; loop step 3 is todo |
| Mass-Space | Treeline (128), new 2026-12-01 | 1-9 / 1-3 | most volume built and taken on the volume books (VC + VD) when the 90 s clock ends | avenues of neutral fins to fly down: 8 x 2 rails / 10 x 3 / 12 x 4, a quarter shielded / 14 x 4 on a bend, a third shielded (592 / 1,110 / 1,776 / 2,072 prisms; 426k / 799k / 2.4M / 3.4M volume against 64k of trail a pilot lays in a round); Mass 5 and Space 5 from I2, team Mass crystals at I3, Mass fauna at I4 | hand-set steering down the bores, rings from the hull's boost policy; type-checked with the editor's compiler, not run in Unity |
| Space | excused (Treeline scores Space with Mass) | | | | |

### Sparrow - loop: Time `b b b`, Charge `b b .`, Mass no game, Space `b b .`

**Kit (Yash's core game rule, 2026-12-02, [`PLAN.md`](../ArcadeRestructure/PLAN.md)):** Charge, Time and ONE Mass-Space game, Party games later. The Sparrow has no
Mass-Space game yet: Salvo and Wildlife Liberation both score destruction and neither scores Turret Stance. The plan
is `Docs/ElementalLoop/SPARROW_KIT_PLAN.md` (nothing built; Dolphin, Squirrel and Swordfish go first). Under the
2026-12-02 rule that game is made by merging Salvo and Wildlife Liberation; the plan's 2026-12-01 base (Wildlife
Liberation, with Salvo as the Party game) is replaced.

Fun pass on paper for all four games, 2026-12-01 (each game's doc, top section; branch `claude/sparrow-games-5d1f60`).

| Element | Game (id) | Seats / domains | Objective and scoring | Environment I1 / I2 / I3 / I4 | AI |
|---|---|---|---|---|---|
| Time | Breakwater (50) | 2-9 / 2-3 | fourteen walled stations in order; time, golf | port 72 / 60 / 50 / 42 u, sharper corners each rung; barriers since 2026-12-01: none / curtains on every second bare leg / curtain, minefield, lock / all six kinds, with ruins and fauna at I4 | `SparrowAIBoostPolicy_Breakwater`, trained, model only; pace by difficulty set 2026-11-17; the course rungs do not slow the AI |
| Charge | Dog Fight (41) | 2-9 / 2-3 | guns 1 point, rockets 10 / 20 / 30 by how close; first domain to 40 | the Boneyard: 9,043 / 16,100 / 24,807 / 34,654 prisms; I3's team Charge crystals now stand inside the yard (2026-12-01) | hand-set lead pursuit, the same at every lobby level; not editor-verified |
| Mass | none: owed as half of the one Mass-Space game (`Docs/ElementalLoop/SPARROW_KIT_PLAN.md`) | | | | |
| Space | Salvo (44) | 2-9 / 2-3 | first domain to destroy 700 hostile prisms; team rocket reload | its own four yards since 2026-12-01: Stockpile / Yard / Lattice / Pickings, 16,698 / 16,100 / 15,424 / 7,404 prisms, hulks 12 / 8 / 3 / 2; omni crystals players + 5 / + 3 / + 1 / + 0 | platform default, hand-set; not editor-verified |
| Space | Wildlife Liberation (40) | 1-9 / 2-3 | first domain to the kill count | three cages: 9,206 / 12,696 / 13,244 / 13,956 prisms, openings shrink (outer 251 u to 67 u) | hand-set room patrol; not editor-verified |

### Dolphin - loop: Time `D b b`, Charge `b b .`, Mass excused, Space `b b b`

| Element | Game (id) | Seats / domains | Objective and scoring | Environment I1 / I2 / I3 / I4 | AI |
|---|---|---|---|---|---|
| Time | Switchback (45) | 2-9 / 2-3 | gates in order, lead runner; time, golf | mouth 72 / 48 / 32 / 20 u; hairpins from I2; Blast Run walls, bore 30 / 26 / 22 / 18 u, movers from I2; I4 gauntlet | trained drive, promoted 2026-11-08, model only; fun signed by Garrett 2026-11-13 |
| Charge | The Bends (42) | 2-9 / 2-3 | catch a rival pilot in the blast; three bends win | Rampage's forest, same four configs | hand-set drift aim; not editor-verified |
| Space | Rampage (2) | 1-9 / not set | first domain to smash 2,000 rival prisms (card text) | forest density x5.00 / x3.67 / x2.33 / x1.00, crystals 2 a player / 1 each / one fewer / exactly one; I4 is the play-tested arena | trained on the volume books 2026-11-21 |

### Swordfish - loop: `b b b` on all four elements

| Element | Game (id) | Seats / domains | Objective and scoring | Environment I1 / I2 / I3 / I4 | AI |
|---|---|---|---|---|---|
| Time | Spearline (96) | 4 / 2-3 | five laps, sealed rings count only through a cut hole; time, golf | seals a lap 2 / 3 / 4 / 5, armour none / 120 / 180 / 240 deg; garden: fuel hedges at I1, pillars and danger by I4, ruins at I4 | trained boost policy + coach; raced I1-I4 in Unity with the garden (130 / 133 / 118 / 141 s); ladder flat |
| Charge | Riposte (97) | 4 / 2-3 | six strikes win; golf | the Lists: 480 / 1,110 / 2,090 / 3,410 prisms | `RiposteDuelist`, hand-set; judged headless; a human seat the AI holds now duels too; I1-I4 played in Unity 2v2 (`34e1b0cfb4`); not watched |
| Mass | Palisade (98) | 4 / 2-3 | most standing volume when the clock ends; re-judged 2026-11-27: Afterimage is about 90% of the score (`07ada7c6bf`) | picket lanes, frames, rubble: 78 / 57 / 38 / 38 arena prisms, more shielded and danger each rung; crystals 24 / 16 / 10 / 6 | sword hand trained 2026-11-19; re-judged headless with the arena and played I1-I4 in Unity 2026-11-27 (`46c85ba2ed`) |
| Space | Cleave (39) | 4 / 2-3 | first domain to cut 165 / 235 / 550 / 600 prisms (`1de131d837`, aimed at a 90 s match); golf | Panes / Swell / Cage / Twistbands, with lances | all four rungs in Unity at 1x: 165 / 154 / 110 / 94 s on 300 / 400 / 550 / 600; I1-I2 not re-played on 165 / 235 |

### Thresher - loop: Time `b b b`, Charge `b b .`, Mass `b b .`, Space `b b .`

| Element | Game (id) | Seats / domains | Objective and scoring | Environment I1 / I2 / I3 / I4 | AI |
|---|---|---|---|---|---|
| Time | Thresher Time (66) | 2-9 / 2-3 | two laps of swinging rings, lead runner; time, golf | the Belfry: hard corners 0 / 1 / 2 / 3 of 8, mouth 96 / 72 / 58 / 46 u, maces, ruins at I4 | `ThresherAIBoostPolicy_ThresherTime`, trained, model only; cruise pace with slings on sharp corners |
| Charge | Jackstraw (85) | 2-9 / 2-3 | a strike is a point; first domain to 3 / 9 / 12 / 15 (per intensity since 2026-12-01: the Charge 5 Magnet arrives at I2); golf | stick heap: 408 / 1,122 / 2,114 / 3,566 prisms, danger tips and shielded sticks from I2 | `JackstrawHunter`, hand-set per level, now runs out after a pass; judged in `thresher_arcade_lab`; not run in Unity |
| Mass | Haul (93) | 1-9 / 1-3 | most volume in your colour when the clock ends (90 s) | hoops you lap inside with the Winch held (2026-12-01; bales before): 784 / 1,176 / 1,884 / 2,512 prisms in 8 / 12 / 12 / 16 hoops, inner ring shielded from I3, omni crystals 4 / 3 / 3 / 2 | `HaulHauler`: laps each ring with the Winch held; judged in `thresher_arcade_lab` (160-220 prisms a minute); not run in Unity |
| Space | Harvest (88) | 1-9 / 2-3 | first domain to destroy 600 hostile prisms (750 until 2026-12-01); golf | sheaves: 4,058 / 4,129 / 4,448 / 4,561 prisms; shields from I2, team Space crystals at I3, danger spokes and fauna at I4 | `HarvestReaper`, hand-set per level, longer mow and dive since 2026-12-01; judged in `thresher_arcade_lab` (130-320 prisms a minute at 100 u/s); not run in Unity |

### Tiger Moth - loop: Time `R b .`, Charge `b b .`, Mass `b b b`, Space `b b b`

| Element | Game (id) | Seats / domains | Objective and scoring | Environment I1 / I2 / I3 / I4 | AI |
|---|---|---|---|---|---|
| Time | Waystation (58) | 2-9 / 2-3 | ring clusters joined by Drop hops; time, golf | rings a cluster 3 / 4 / 5 / 6, mouth 56 / 50 / 44 / 40 u, longer hops; ruins at I4 | trained 2026-11-17 (151-323 s); loop step 3 still todo; **the vessel's Time is flagged for redesign** |
| Charge | Dustup (59) | 2-9 / 2-3 | 3.2 petals shredded is one dusting; first domain to 4; golf | Dog Fight's Boneyard configs, plus the mode's petal bank: 18 / 12 / 8 / 6 elemental crystals that grow back (2026-12-01) | hand-set hover hunt, now after rivals who hold petals; compiled in Unity, not run |
| Mass | Tapestry (60) | 2-9 / 2-3 | most standing volume at the clock (90 s) | the Loom (2026-12-01): 4 / 4 / 3 / 2 spools of neutral cloth Dust mode steals, in the bare cell; crystals 24 / 16 / 10 / 6 | trained on the volume books 2026-11-21; spool runs added 2026-12-01; compiled in Unity (the Loom type-checked outside it), not run |
| Space | Sirocco (61) | 1-9 / 2-3 | first domain to destroy 60 hostile prisms a one-pilot team, 105 for two, 150 for three (2026-12-01, a paper model; 400 before); golf | the flues (2026-12-01): 4 / 3 / 2 / 1 dust tubes of 1 / 2 / 3 / 3 shells in the clearing of Rampage's forest (295 / 217 / 137 / 59 plants) | flue runs added 2026-12-01; compiled in Unity (the flues type-checked outside it), not run |

Only the Swordfish has an AI recorded on all four elements. Only one step for these six is signed off by a person:
the Dolphin's Time fun pass (Garrett, 2026-11-13).

## 3. What is left, per vessel

Each list is in order. "Editor" needs Unity (one run at a time, on Yash's go). "Person" needs someone to fly or decide.

**Squirrel**
1. Done 2026-12-01 (`claude/squirrel-games-192f41`): Yash decided ONE Mass-Space game; Treeline (128) is authored. Garrett hears of the kit decision and the game through `/approve`.
2. Editor: open Treeline (its C# passes the editor compiler's type check, nothing has run), run `TreelineTests`, then one all-AI match a rung. Its toast rows and HUD row went in on Yash's go after a by-name collision with the in-game HUD lane; those lines were not in the type check. The checks are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
3. Done 2026-12-01: Joust's ladder was found in the assets and written into `JOUST.md`; its AI seat can now reach joust speed (hand-set). Editor: one all-AI Joust a rung. Loop Charge step 3 (a judged AI) is still to do.
4. Done 2026-12-01: Joust's card has a description; Joust and Skim Race seat 4, what their scenes hold.
5. Person flies each ability and upgrade, then Skim Race, Joust and Treeline at one intensity (fun cards), then I1-I4.
6. Editor check of the trained Skim Race AI.
7. Card art for Treeline (`/cardart` cannot run on the Windows machine; the card wears the placeholder).
8. Decide: move Joust and Skim Race to the cell-ring start so they seat 9 like the other cards (a scene change).

**Sparrow**
1. **The Mass-Space game (Yash's account of 2026-12-01, not confirmed by Garrett).** Every vessel's kit is Charge, Time and ONE Mass-Space game, so
   the Sparrow needs one where Turret Stance and the Pulsefire Cannons both score. This replaces the "no new game"
   decision recorded here earlier the same day, which is withdrawn (the `loop.json` excuse and the `/approve` entry
   with it). Decided by Yash the same day (`Docs/ElementalLoop/SPARROW_KIT_PLAN.md`): built on Wildlife Liberation's cages with a nucleus in the core; Salvo
   is the Party game. Built after the Dolphin, Squirrel and Swordfish; until then both cards play as today.
   **Replaced** by Yash's core game rule of 2026-12-02 ([`PLAN.md`](../ArcadeRestructure/PLAN.md)): one Mass-Space
   game made by merging Salvo and Wildlife Liberation.
2. ~~Settle the two map questions.~~ Settled 2026-12-01 (section 1). Left for Garrett: re-cut the Space row, since
   Space below level 5 changes nothing a Sparrow pilot feels.
3. Person flies abilities and upgrades, then the four games, one fun card each, then I1-I4. What to look for on each
   rung is in each game's doc (top section) and in `Docs/UNITY_VERIFICATION_CHECKLIST.md` (2026-12-01, four entries).
4. Wildlife Liberation: decide how the cages should bite (pay a kill by size or by place, move the wildlife, or
   spawn the pilots inside: `WILDLIFE_LIBERATION.md`, top section). Nothing asks a pilot to enter a cage on any rung,
   and at I3 and I4 about 74 % of the wildlife is outside every cage (the box cages have faces at 606 u), against
   29.5 % at I1 and I2.
5. AI for Charge (Dog Fight) and Space (Salvo, Wildlife Liberation) through loop step 3; all are hand-set, unjudged
   and the same at every lobby level.
6. Breakwater: the ladder for a person is still unmeasured; fly I2 and I3 with the new barriers.

**Dolphin**
1. Time step 2: fly Switchback I1-I4 (fun is already signed).
2. AI for Charge (The Bends) through loop step 3.
3. Person flies abilities and upgrades, fun cards for The Bends and Rampage, then I1-I4.
4. Editor check of the trained Switchback and Rampage AIs.

**Swordfish**: the ordered list is in [`SWORDFISH_COMPLETION.md`](SWORDFISH_COMPLETION.md) section 5. Second edition, 2026-11-27: all four games now compile, pass their tests and play I1-I4 all-AI in Unity; what is left is a person flying them and five decisions.

**Thresher**
1. Run Jackstraw, Haul and Harvest in the editor: none has been run in Unity (they compile there). The 2026-12-01 fun pass (`claude/thresher-games-c273fc`) reshaped Haul's field and its AI, gave Jackstraw's AI a run-out and a per-intensity target, and retuned Harvest's AI and target, all from a headless lab (`Tools/Build/thresher_arcade_lab`); the four checklist entries dated 2026-12-01 are the editor steps.
2. One all-AI match per rung in each, at clock 1x.
3. AI for Charge, Mass and Space through loop step 3 (all hand-set; the lab judges all three now, in open water, with a simple hull).
4. Person flies abilities and upgrades, four fun cards, then I1-I4. Targets (3 / 9 / 12 / 15 strikes, 600 prisms) are unplayed, set from the lab. Open question for Garrett: the Charge 5 Magnet in Jackstraw at I2 and up (`JACKSTRAW.md`, Fun pass).
5. Editor soak of the trained Thresher Time AI.

**Tiger Moth**
1. Time redesign (Garrett, 2026-11-18): the vessel cannot be brought inside the Regatta field. Blocks Time steps 1-3.
2. Done 2026-12-01: `omniAbilityLabel` added to `TigerMoth.asset` (queued for Garrett's `/approve`).
3. Open Dustup, Tapestry and Sirocco in the editor: none has been run. Their C# is in the editor's compiled assembly; the 2026-12-01 additions (petal bank, Loom, flues) were type-checked outside the editor only.
4. AI for Charge (Dustup) through loop step 3. Time one Sirocco match a rung against the new 60 / 105 / 150 target.
5. Done 2026-12-01: all four cards say "Tiger Moths".
6. Person flies abilities and upgrades, fun cards, then I1-I4.
7. The kit (Yash's core game rule, 2026-12-02, [`PLAN.md`](../ArcadeRestructure/PLAN.md): Charge, Time, ONE Mass-Space game, Party games later): the plan for this hull is `Docs/ArcadeRestructure/TIGER_MOTH_KIT.md`. Nothing is built from it; Tapestry and Sirocco stay two cards until Yash says.

## 4. Gaps and corrections

Gaps found (not changed: they are game assets or need a decision):

- Closed 2026-12-01: `TigerMoth.asset` has its `omniAbilityLabel`.
- `ArcadeGameJoust.asset` description was "Joust joust joust". Written 2026-12-01.
- Closed 2026-12-01: all four Tiger Moth cards say "Tiger Moths".
- `ArcadeGameSkimRace.asset` seated 1-12; `SKIMRACE.md` says 1-4 players. The code holds 4 (four fixed start points); the card says 4 since 2026-12-01. Joust's card had the same fault and the same fix.
- ~~Sparrow: the map and the codex table disagree on what Space scales and on the omni crystal.~~ Settled
  2026-12-01: the map and the codex now say what the code does. Open: the Space row's re-cut (Garrett).
- Sparrow, found 2026-12-01: `SparrowSkimmerImpactorDataContainer` has no effects, so the skimmer Space widens does
  nothing; Wildlife Liberation's one omni crystal always spawns at the exact centre of the core
  (`noNucleusSpawnRadius: 0`, no nucleus).
- Squirrel Mass: the map says the ring is "conserved prism mass"; the codex table says "danger prisms". Both are true: `SquirrelTubeAction.asset` has `danger: 1`, and the prisms are permanent mass (8 of 64 volume a ring).
- The published Fleet Codex is stamped 2026-11-13 (`bleeding-edge` at `27ee35db8`), two weeks behind.

Docs corrected in this change:

- `Docs/FleetCodex/abilities.json`: Dolphin Time was "Charge Fill Rate" (the map says Drift Charge) and Swordfish Time
  was "Ramp Spool" (the map says Quickdraw). The generator drops an entry whose name differs from the map, so both
  were missing from the page. Thresher Charge said Charge steals more petals; the asset says it lowers the smash speed.
- `Docs/FleetCodex/README.md` and `Docs/ElementalLoop/GAME_KIT_ROSTER.md` called Scurry the Squirrel's Mass game; the
  playbook (Garrett, 2026-11-17) makes Scurry a Party game and the board shows the Squirrel's Mass as missing.
- `Assets/_Scripts/Controller/Arcade/RIPOSTE.md` section 5 said the Lists were not compiled by Unity; the checklist
  (`ba00cb40a1`) records that the open editor compiled them. Another session corrected it first (`d3649dd000`), so
  this change does not touch it.

## 5. Test log

One row per run or flight, newest last (Yash, 2026-12-01: "more thorough testing and data collecting for inspection
and diagnosis"). A machine run is not a flight: **no vessel has been flown by a person in this log until a row says
so.** Times are IST. Captures and flight records are in `Documents\CosmicShore Diagnostics\` (`Flights\` for the
flight records); the after-play send puts new ones on `bugledger/<user>`.

What records by itself in Play on Yash's editor, checked 2026-12-01 21:10:
- `PerfAutoCapture` is on (no `CosmicShore.PerfAutoCapture.Off` key). Code Optimization is Debug, so it writes the
  light record (`diag_<scene>-debug`: frame statistics, per-system timings, stuck frames, the machine block), not a
  full capture. The newest capture on the machine before this log is 2026-11-24.
- `HumanFlightRecorder` works (records from today 05:57). It records a match from Go to its end, so a Toybox flight
  leaves no flight record.
- The fun card is on. `Logs/RedConsole/` does not exist in this checkout yet.
- "Script Changes While Playing" is "Recompile And Continue Playing": a script saved in the checkout during Play
  recompiles under the pilot.

| # | Time | Commit | What | Vessel / game / rung | Result | Frame data | Errors | Lowest free commit | Logs | Answers / changed afterwards |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 20:59-21:19 | `cbc18eb109` + 3 uncommitted Gyroid scripts | batch Unity, `verify_unity.sh --allow-dirty --filter` (Swordfish kit, ArenaSeating, the six vessels' games) | none flown | compile OK, 0 errors (21:04:28). EditMode tests: **no result**. The checkout was moved to `38ee8a0026` at 21:17:52 by another session's commit and merge while the tests ran, so the run was stopped | none (no Play) | none in the compile | 9.17 GB at 21:06 | session scratchpad `verify_six/compile.log`, `editmode.log` (machine-local) | Unity rewrote seven `Assets/_Graphics/Video/Ark/*.mp4.meta` (trailing spaces only); left as they are |
| 2 | 12-02 00:42-00:45 | `cc9d654828` | the editor's own refresh after the branch switch (not a test) | none flown | 1 script build (79.51 s) with 0 compile errors, 1 script reload, 82 imports, refresh 134.9 s | none (no Play) | no compile errors; the Console was not read until about 01:12 (Note 2) | **3.52 GB at 00:43:54, below the 6 GB limit**; 8.04 GB just before row 3 | editor log not usable before 00:46:14 (Note 2) | no test group was started until memory recovered |
| 3 | 12-02 00:50-00:58 | `cc9d654828` | eight EditMode groups in the open editor's Test Runner, one group at a time (Run Selected; Note 3) | none flown | **258 of 259 passed**, 0 skipped, 0 inconclusive: `RedlineHeatTests` 9/9, `ArenaSeatingTests` **17/18**, `DustTubesTests` 13/13, `MissionFrenzyRulesTests` 18/18, `CellPhaseRulesTests` 26/26, `VoyageArkRaceTests` 73/73, `UgsRequestPolicyTests` 85/85, `PartyRefreshRecoveryTests` 17/17 | none (no Play) | one failure (Note 4); the Console showed 0 errors at about 01:12, not checked after each group | 6.33 GB, in a memory log from about 00:46 to 00:58, which also covers the time before the first group | result files kept on the test PC, not in the repo | nothing changed; no group was rerun |
| 4 | 12-02 01:16-01:23 | `cc9d654828` | one editor Play from Bootstrap, about 7 minutes, controlled on screen by a Claude session; one person in the editor, **no match, nobody flew** (Note 5) | Menu; Spearline and Riposte launch screens, not played | Menu, 2 min 10 s: no Lobby error seen. Spearline: the card reads 2 - 4 and opens with 4 seats (the host and 3 AIs); AIs could be removed down to 2 seats, the last AI had no remove button, and no AI was added back in the few seconds watched. Riposte: with both pilots on one team, Start turned grey and showed "Put a pilot on a second team to start."; with two teams, it looked available again | none used: the one automatic capture overlapped the Spearline check, so it is not a menu-only result, and a busy editor's frame rate is not a performance result | 1 red error, `E-930ca435ca` (Note 6); the 15, then 16, warnings were not readable | 6.49 GB at 01:16:30, with gaps between readings; Unity briefly did not respond while loading | no new flight record | seats and teams put back to how they started; git status showed no new project change |

Notes on rows 2 to 4 (2026-12-02). `cc9d654828` has the same Assets, Packages and ProjectSettings as `72e3961b56` and
`6423177d83`.

- **Note 1. Who asked, and what it is not.** Yash asked a Claude session to run the editor tests that did not need a
  person, then chose the three checks in row 4. Nobody flew. Rows 2 to 4 support no fun, intensity or AI sign-off, and
  **no vessel has been flown by a person in this log yet.**
- **Note 2. A mistake damaged the editor log.** At 00:46:14 the session tried to bring Unity into focus with an "open
  application" action, which started a second Unity with no project. It had closed by itself by 00:46:35 and the open
  editor kept running, but it overwrote the start of the editor log. Everything in that log from before 00:46:14
  counts as lost, so row 2's numbers come from readings taken before then. The computer-use tool also hid other
  windows just before row 2's refresh started. That may have given Unity focus and started the refresh, but this is
  not proven. The action is not used on Unity any more.
- **Note 3. Checks made only at the end.** For the first six groups, git status was checked after all six, not after
  each one. Free memory was read just before the first group, then after each group. For the last two groups, both
  were checked each time. For `ArenaSeatingTests`, the assembly row was selected by mistake, but the search filter
  limited the run to its 18 tests.
- **Note 4. The one failure.** `ArenaSeatingTests.ArenaCard_SeatsEachHullOnceInTheWholeMatch` expected 9 seats and got
  4. It also failed on `1800adcfd4`. An arena hull is flown once in the whole match
  (`Docs/ArcadeRestructure/PLAN.md`, "Decided", row 11), and that fits 4, so the test looks out of date. Garrett
  decides. It stays a failure, and the test is unchanged. `RedlineHeatTests.Grade_boundaries` failed on `1800adcfd4`
  and passes in Unity on `cc9d654828`, with 9 of 9 in its group. That is not a play test of Redline.
- **Note 5. What row 4 does not show.** Whether clicking Start is blocked (it was never clicked), a match with 2 or 3
  pilots, a three-person match, multiplayer, performance, or fun, feel and look. No Lobby error was seen, but one
  session does not confirm the Lobby rate-limit fix. Previews started by themselves when the launch screens opened,
  and were not clicked or flown. Pending invites and joins were not checked separately. What a preview or a team
  change might save was not fully traced.
- **Note 6. The red error.** The ledger matched it to `E-930ca435ca` by the error's signature, and reported no other
  error ID for this Play. That does not rule out other errors or warnings. The ledger does not name the cloud script.
  The backend hand-off [`H-20261121-backend-d2b886`](../Handoffs/H-20261121-backend-d2b886.json) says it is
  `launch-flags`, which is not deployed on the backend this editor uses.
- **Note 7. Bug Ledger credit is not test evidence.** Row 4 gave 24 PlayMode fixes their first clean run (1 of 2),
  which is not evidence that they are fixed, and closed none. As of this entry, another Play of 15 seconds or more
  could close up to 24 of them, if their errors do not come back and they are still eligible. One of their two clean
  runs would be this menu-only Play. Separately, 22 EditMode fixes reached 2 of 2, taking open issues from 111 to 89.
  They were credited for time in the editor at two script reloads (00:44:15 and 01:23:29). Their errors were not
  recorded in that time, but this does not show that anyone tested those fixes. This list is for rechecking; nothing
  was reopened or edited. To recheck:
  E-14118549ba, E-15034bdc73, E-207c4fcf7a, E-25b4ba509d, E-270a8af1ef, E-34127459e3, E-49e7cdae67, E-5298b5f813,
  E-57c0298011, E-61bdbed499, E-6821a96b89, E-6f8a396c25, E-8909c619e5, E-8b349e9b84, E-a771e8a767, E-ba3a604f7b,
  E-d25fe6be93, E-d369a5da76, E-e339480c7b, E-e6f444fe2c, E-ea423dc7e2, E-f7eea0fbbd.
- **Note 8. The after-play send.** It started when Play stopped. Its window counts newly noticed files before the
  limit of 12 files per send, so it does not show how many were sent. At about 01:25, nothing from this send had
  reached GitHub. Scripts reloaded 7 seconds after Play ended. That may have stopped the send, but this is not proven,
  and neither is the cause of the reload. It was not retried. A later Play may try again.
- **Note 9. Merged before these tests.** #2496 and #2498 were merged before the planned Unity tests were done; who
  merged them is not recorded here. On #2496, Static validation failed before the merge, and again on `6423177d83`.
  #2498 was merged before its own check finished; that check passed after the merge, and Static validation passed on
  `cc9d654828`. The job called "Unity compile" on `cc9d654828` used the reference compile because Unity's licence did
  not activate, so it was not a Unity compile. The editor's compile is in row 2. None of this is a play test.

**Still to do:** Yash's flights, a three-person Swordfish match, the two-PC lobby and multiplayer checks, a player
build, the full EditMode suite (the Test Runner showed 7,178 tests on 2 December, and they have not all been run), and
the Start click in Riposte with one team.
