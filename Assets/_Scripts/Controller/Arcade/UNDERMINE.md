# Undermine (`GameModes.Undermine = 129`)

The Meerkat's **MASS-SPACE** game: a timed team race on the volume books. It replaces the Meerkat's two separate games,
Warren (Mass, 106) and Cave-in (Space, 107), under Yash's core game rule of 2026-12-02 and Garrett's rulings 2, 3, 8 and
12 (`Docs/ArcadeRestructure/PLAN.md`). It follows Treeline's shape (the Squirrel's Mass-Space game, `TREELINE.md`).
Warren and Cave-in still exist on this branch: deleting them waits for Yash's yes on the exact file list.

Warren was **building** (volume standing in your colour, exit portals). Cave-in was **breaking** (a soliton swallows
plates, fired prisms annihilate). Undermine scores both as one pair on the same books:

- **Build (VC).** Everything a Meerkat lays is its own volume: its trail, and the **exit portal** every soliton rings
  its way out with (six of its prisms on a hexagon, bigger with Mass; Danger Portal at Mass 5; `MEERKAT.md` §10.4).
- **Raid (VD).** A soliton formed beside mass **swallows** it and fires it out of its way out. Each fired prism that
  runs into another breaks both, credited to the soliton's maker (`MeerkatSwallow`, `PrismMotion.Annihilate`). A
  rival's prism broken that way is volume taken from another team.
- **Steal (Space 5).** Every prism a soliton swallows becomes the maker's as its run starts. A neutral plate is volume
  built; a rival's prism is built and taken, counted twice.
- **The plates (from I2)** are Shatterplane's neutral plates. Tunnel one that lies between you and a rival, and what
  comes out of the far side caves in their mass. A plate broken while still neutral is on **nobody's** books
  (`VolumeLedger.BookLoss`: it was nobody's volume), so the plates pay only as ammunition and, with Steal, as loot.

Most volume built and taken when the clock runs out wins.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameUndermine.unity`, cloned from `MinigameTreeline.unity` (identity, monitor, controller fields, cells, spawn ring, crystals and the four AI hulls swapped) |
| Controller | `Undermine/UndermineController.cs`: Treeline's books machinery (clear at the whistle, post VC + VD as each pilot's replicated score, count the field, send the books with the end snapshot), without a laid field; the plates are the cell config's environment. Lead sampler, steering-only AI, a match record |
| Rule | `UndermineScoringRuleSO : TreelineScoringRuleSO`: the same books rule (timed, highest wins, a domain is its pilots' posted books); only the authored words on the asset are Undermine's |
| Metric | the volume books, `VolumeLedger` (VC + VD). The rule's serialized metric is `VolumeRemaining` (12), which names the element (Mass) for the standard ladder (I3 team crystals, I4 fauna) |
| Turn monitor | `TurnMonitors/UndermineTimeTurnMonitor.cs` |
| Round length | `EndConditionOverridesSO.undermineRoundSeconds` (**90**) |
| Comeback | **0.00005** a point: a quarter of a reference domain score (119,988 = two pilots laying half the round, 31,821, plus a third of the I2 plates, 88,167) behind buys 1.5 element levels |
| Arena | four `Undermine Cell Config`s: the standard 1,200 u cell with Barren's nucleus (~392 u), no flora; Shatterplane's plate prefabs from I2, read-only |
| Omni crystals | the scene's `NetworkCrystalManager` (6 / 4 / 3 / 2), respawning inside the nucleus |
| Spawn ring | 780 u at every rung (Shatterplane's: clear of every plate layout by at least 274 u) |
| Players | 2-9, 2-3 teams, at most 3 a team (ruling 3). The raid needs a rival; AI backfill seats the rest |
| Objective arrow | `HostileMassObjectiveProvider` (Cave-in's: the densest standing hostile mass) |
| Toasts | 211 `UndermineHint` (new), 130 lead change (the controller's own sampler), 30 comeback |
| Sounds | none added. The mode plays no sound of its own, so it has no slot to wire |
| Generator | `Tools/Build/author_undermine_assets.py` (`--check`) |
| Card art | **not rendered**: the card wears the placeholder until `/cardart` renders it |

## The intensity ladder

The better arena pieces of both old ladders (Warren's bare cell, Cave-in's plates) and the card's own
`StartingElements` (a Mass-Space game raises both elements; a card that authors any row owns its whole table,
`ElementLadder`):

| | Name | Arena | Plate prisms (a soliton can move) | Plate volume | Omni | Starts at | Platform adds |
|---|---|---|---:|---:|---:|---|---|
| I1 | Burrow | bare cell | 0 | 0 | 6 | rest | |
| I2 | Billboards | ten plates facing out (Shatterplane 1) | 5,290 (5,290) | 264,500 | 4 | **Space 5** (Steal) | |
| I3 | Shelves | five stacks of three plates (Shatterplane 3) | 6,615 (6,615) | 330,750 | 3 | **Mass 5 and Space 5** (Danger Portal) | team Mass crystals |
| I4 | Reliquary | plates behind super-shielded grilles (Shatterplane 4) | 4,588 (3,232) | 161,600 | 2 | Mass 5 and Space 5 | **the brood**: Mass fauna in the cell's colour |

- **I1** teaches the pair with nothing in the way: lay, and raid the rival's fresh trail.
- **I2** brings in neutral mass, and Steal makes every plate a soliton swallows yours.
- **I3** stacks the plates (one tunnel, three plates) and makes every exit portal a Danger Portal.
- **I4** puts the plates behind grilles that never break, and the brood hatches (ruling 8, option A: the platform's
  I4 fauna wear the cell's controlling colour, `Cell.FaunaRoster`).

## The numbers behind the choices (2026-12-03)

Computed from authored values (`author_undermine_assets.py` prints them). **Nothing is a measurement of play.**

| Quantity | Value | From |
|---|---:|---|
| A Meerkat's trail | 354 volume a second at cruise; 31,821 a round | `Meerkat.prefab` (Warren's model) |
| Four pilots' whole-round trail | 127,284 | |
| One plate prism | 50 | Shatterplane: 5 x 5 x 2 |
| Plates against four pilots' trail | 2.1 x (I2), 2.6 x (I3), 1.3 x (I4) | the generator fails a rung under 1 x |

## What to measure in a flight

Turn on the **ArcadeMatch** log channel (FrogletTools > Toolbox > Logging) before the match. At the whistle the server
logs one line, `[Undermine] record: ...`. Copy it here under a dated heading.

| Question | Read from the record | The number that says it works |
|---|---|---|
| Does the raid pay, or only the build? | each pilot's `taken` against `built` | the winner's `taken` is not 0 |
| Do the plates matter (I2-I4)? | `stolen` against `laid` | `stolen` is a real share of `built` for pilots who mined |
| Do the books balance? | `built` less `lost` against `standing` | within 0.1% |
| How does the AI spend its choices? | `raids`, `mining`, `building`, `crystals` | all four non-zero at I2-I4 |

By eye, with no number yet: whether a soliton formed against a plate swallows enough of it to matter, and whether
prisms fired through a plate reach a rival's mass.

## AI: steering only

`UndermineController` arms every AI Meerkat through `MeerkatArcadeSteer` and presses nothing; the hull's own autopilot
plans and forms the solitons toward the point it is given. Each choice (`PickUndermine`), in order:

1. **Raid**, by `aiRaidChance`: just behind the nearest rival in `aiRaidRange`, where their freshest trail is.
2. **Crystal**: an omni crystal within `aiCrystalReach`.
3. **Mine**, where the arena has plates, by `aiMineChance`: points on one plate's face for `aiChoicesPerPlate`
   choices, then the next plate - by `aiAimAtRivalChance` the one lying between it and the nearest rival
   (`MeerkatArcadeSteer.PlateToward`), else the nearest.
4. **Build**: a fresh point in open space between the nucleus and three quarters of the membrane.

| Ladder (Easy, Medium, Hard, Legendary) | |
|---|---|
| `aiRetargetSeconds` | 3.5, 2.8, 2.1, 1.5 |
| `aiRaidChance` | 0.15, 0.25, 0.35, 0.45 |
| `aiRaidRange` | 300, 450, 600, 800 |
| `aiRaidBehindSeconds` | 0.5, 1, 1.5, 2 |
| `aiMineChance` | 0.3, 0.45, 0.6, 0.7 |
| `aiChoicesPerPlate` | 2, 3, 4, 5 |
| `aiAimAtRivalChance` | 0.1, 0.3, 0.5, 0.7 |
| `aiAimError` | 100, 65, 35, 15 |

Hand-set from Warren's and Cave-in's ladders. Nothing is trained and Froglet Compute is paused. Plan step:
`mass-arcade`. The plate helpers (`CollectPlates`, `NearestPlate`, `PlateToward`, `PointOnFace`, `OpenSpacePoint`)
were added to `MeerkatArcadeSteer`, the shared hook, so the next Meerkat game reads plates the same way.

## Where this differs from the restructure plan

Ruling 2 says a Mass-Space game uses Brood Rush's rule (fauna born under your nucleus claim score your team), with the
volume books as the personal measure (ruling 12). Undermine, like Treeline, is **won on the books themselves**; the
brood is only I4's environment (ruling 8). That was the brief (Yash, 2026-12-03: follow Treeline's shape). Moving both
games to the brood win rule is Garrett's and Yash's call; it would change the win rule and the end screen, and keep the
arena and the AI.

The I4 brood is **Mass** creatures only. The platform's ladder pins I4 fauna to the game's ONE element
(`Cell.LadderFaunaApplies` gives a two-element game no ladder fauna), so "Mass and Space creatures" (ruling 8) needs a
platform change in the ecology area.

## Known limitations

- **One comeback rate for all four rungs.** I1 has no plates, so its scores are smaller and the same rate is weaker
  there.
- **The per-pilot HUD column** reads the rule's serialized metric (standing volume), while the domain boxes read the
  books (Treeline's limitation).
- **A client's steals** reach the books through the platform's client round-trip, as in every mode.
- **No offline model.** No AI can be searched for this mode until one exists.

## Verification status

Authored headless in a cloud session. What ran: the generator and its `--check` (watched failing on a mutated asset,
a drifted C# ladder and a mutated scene block), `arcade_mode_lib --self-test`, `meerkat_games_common` self-test,
`unity_refcompile` and the `/ship` gates (results in the commit). **Not opened or played in Unity.** The editor steps
are in `Docs/UNITY_VERIFICATION_CHECKLIST.md` ("Meerkat: Undermine").
