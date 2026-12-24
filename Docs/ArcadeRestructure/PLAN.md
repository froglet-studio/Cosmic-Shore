# The arcade restructure: Mass-Space games and Party (Garrett, 2026-11-17)

The full plan is the Claude Doc **"Arcade restructure: cell duels and party games"**
(https://claude.ai/artifact/Qr8FMCmj3rUA7RnxReUc4Y). This page is the repo's copy of what is decided and what has
landed, so a session can find it without the doc.

## Garrett's words (2026-11-17)

"lets combine all mass games and space games into one filtered category in the arcade. systematically work your way
through vessels that have one and turn it into a duel for the cell match where players try to get fauna to spawn in
their domain. thus every mass-space game becomes the perfect training for brood rush. every charge game is training
for broadside, and every time game is training for regatta. then the remaining arcade games are not fixed to an
element (or two) they are labeled "party". scurry is the first that can be moved over. [...] creation and destruction
simply form a pair that should be scored and trained together, so it is fine if a vessel is poor at one as long as
they are great at the other."

## Yash's core game rule (2026-12-02)

This is Yash's decision, not Garrett's. It chooses games. It does not choose designs, win rules, code or deletions.

- Each vessel has three core games: one Time game, one Charge game and ONE Mass-Space game, which covers both creation
  and destruction. The first six vessels come first. Party games wait.
- Separate Mass and Space games are merged into one Mass-Space game.
- If there is only one such game, it is changed into the Mass-Space game where that works.
- A new game is built only when there is nothing to change, or when a new one is better. The games it replaces are then
  deleted. The rule does not name any. Sessions added a safeguard that is not part of Yash's rule: before anything is
  deleted, Yash gets the exact list and must say yes.
- If a vessel has more than one game of the same type, Yash is told, so that they can be merged.

**A reading, which Yash can correct:** a lone Space game is treated the same way as a lone Mass game.

**Garrett's earlier rulings (2026-11-17, "Decided" below) are separate.** Row 2 makes each vessel's Mass and Space games
ONE Mass-Space game, and Yash's rule follows that. Row 6 says retired cards and code are deleted, not parked, and
anything of value is flagged first. Yash's rule does not change any "Decided" row, including row 2's Brood Rush rule and
row 7's order.

**The first six** are the vessels in `Docs/Reports/SIX_VESSEL_MATRIX.md`, not the first six in row 7. The table below
does not set an order. Its current games are from `Docs/ElementalLoop/STATUS.md`. Treeline is listed separately because
it is not merged:

| Vessel | Time | Charge | Mass | Space | Mass-Space under the rule |
|---|---|---|---|---|---|
| Dolphin | Switchback | The Bends | excused | Rampage | Change Rampage if that works (a reading, above) |
| Sparrow | Breakwater | Dog Fight | none | Salvo, Wildlife Liberation | Merge the two Space games into one, then make that the Mass-Space game |
| Squirrel | Skim Race | Joust | none | excused | Treeline, which is unmerged on `claude/squirrel-games-192f41` |
| Swordfish | Spearline | Riposte | Palisade | Cleave | Merge Palisade and Cleave |
| Thresher | Thresher Time | Jackstraw | Haul | Harvest | Merge Haul and Harvest |
| Tiger Moth | Waystation | Dustup | Tapestry | Sirocco | Merge Tapestry and Sirocco |

**Not part of the first six:** the Serpent has two Mass games, Hedgerow and Longshot, and no Space game. Nothing about
them changes here.

**Still open, and not changed here:**

- **Charge.** `Docs/ElementalAbilitySystem/SILENCE.md` describes today's rule: abilities still work but cannot do harm.
  Whether a Charge hit in the core games works the same way is still open.
- **Crystal counts.** `Docs/ElementalLoop/PLAYBOOK.md` step 2 gives each team four crystals at I3.
  `Docs/ECOSYSTEM.md` section 29.3 sets a count from the number of players and the intensity. Which count each core
  game uses is open.
- **Vessel AI choices.** These include whether Mass and Space use one genome per element or one coupled genome
  (`Docs/ElementalLoop/PLAYBOOK.md` section 9, decision 4).

## Decided

| # | Ruling (Garrett, 2026-11-17) |
|---|---|
| 1 | Four arcade categories: **Time** (trains for Regatta), **Charge** (Broadside), **Mass-Space** (Brood Rush), **Party** (nothing downstream). `ArcadeCategory`, answered by `ModeGenre.CategoryFor`. |
| 2 | Each vessel's Mass and Space games become ONE Mass-Space game: Brood Rush's rule (fauna born under your nucleus claim score your team) in an environment built for that vessel, learning from its old games' I1-I4 environments. Creation and destruction score as one pair. |
| 3 | **Teams, not duels.** Brood Rush and the Mass-Space games play in teams like the other arena and party games. Every game opens to **9 vessels, at most 3 per team**; multi-seat vessels raise player counts later. |
| 4 | **Party games have no rules or boundaries** (Shombith agrees), but every exception is explicit and, where possible, told to the player in the card's description (`PARTY RULES: ...`). |
| 5 | Party now: **Scurry**, **Scarab Scramble**, **Maelstrom** (`ModeGenre.IsParty`). **Tollway stays** and is a big part of Mass-Space play. |
| 6 | Retired cards and code are **deleted**, not parked; anything of value is flagged first. |
| 7 | First vessels: Dolphin (pilot), Scarab, then the rest of the Regatta ten without Stoat (Sparrow, Urchin, Squirrel, Swordfish, Brittle Star, Serpent, Tiger Moth). Stoat later, after its rework. |

| 8 | I4 in a Mass-Space game: the brood hatches as fierce Mass and Space creatures that graze the exterior and hunt, in the controller's one colour (option A). |
| 9 | Standing rule: every vessel has a parameter and an L5 upgrade for all four elements, plus an omnicrystal ability. |
| 10 | Three teams in a Mass-Space match: the first team to 3 broods wins (2026-11-18). |
| 11 | With 9 vessels an arena hull is still flown once in the WHOLE match, not once per team (2026-11-18). |
| 12 | The Mass-Space end scoreboard: VC (volume a pilot increased in their own domain) + VD (volume they reduced from the opposing domains; a steal counts as both, shield shells and growth are VC, shrinking is lost) = their score, a personal measure independent of the win; summed per team. With two teams the difference of team totals must equal the difference of volume left at the end: a check that results are reported right. Super-shields broken shown too (2026-11-18). |
| 13 | **Charge games share one wildlife standard** (2026-12-09): every Charge arcade game spawns a varied handful of fauna (the Ray and the other grown creatures, very few QuadFish) and pays a small share for them, five creatures for one hit on a pilot, so two defensive teams still finish while pilots stay the target. Table: `Tools/Build/charge_wildlife.json`; writer: `author_charge_wildlife.py --report`. Joust and Broadside are not covered yet. |

## Landed

| Date | What |
|---|---|
| 2026-11-17 | Categories: `ArcadeCategory`, `ModeGenre.IsParty` / `CategoryFor`, the arcade filter (All, Time, Charge, Mass-Space, Party), party cards draw no petal, party descriptions say their rules. Party games keep their genre for their intensity ladder and analytics. `elemental_loop.py` no longer counts a Party game in a vessel's kit. |
| 2026-11-18 | Nine vessels, three a team: the lobby carries 8 AI seats (protocol 35), the launch panel caps 9 and 3 a team (`SO_ArcadeGame.MaxPerTeam`, `TeamSeatCap`), 86 cell-ring cards say 9 players, Brood Rush opens to three teams (first to 3 broods). Arena hulls stay unique in the whole match, so an arena card seats at most its hull count. Fixed-spawn scenes and Maelstrom keep their caps. |
| 2026-11-18 | Volume books (`VolumeLedger`): every prism change books VC, VD and loss per pilot; the end count of the field is sent with Brood Rush's results; the scoreboard shows VC, VD and total per pilot, team sums and volume left, and the two-team check (gap shown and logged as a warning). Protocol 36. |
| 2026-12-03 | Meerkat: **Undermine** (`GameModes` 129, `UNDERMINE.md`), one Mass-Space game merging Warren and Cave-in, on Treeline's shape (timed, won on the volume books; the brood is I4's environment). Unmerged, on `claude/meerkat-undermine-7c41`; Warren and Cave-in are deleted only after Yash approves the list. |
| 2026-12-09 | Brood Rush's volume books count only the nucleus (Garrett: "only measuring the right amount that you produce inside"): `VolumeLedger.SetZone`, set by `BroodRushController` at the GO; mass laid, grown, shielded, destroyed or stolen outside scores nothing and the end count measures only the prisms inside. Stolen volume follows the thief (`Prism.BooksOwner`), a shell broken by an opponent is their VD (`Prism.BreakShieldsBy`), steals are booked from the server's field, and a team's super-shielded prism holds the nucleus claim (`PrismSpatialIndex.EnvMassClaimOnly`; neutral super-shielded structure still does not). Checked by `VolumeBooksAudit` (Amoebius judge `"audit": "volume-books"`). |
| 2026-12-09 | Every Mass-Space game moves onto the nucleus books (Garrett chose "nucleus-only everywhere" and "only team mass counts": the elemental games are training for the arena, only Party games break its rules). Phase 1: `ScoringMetric.VolumeBooks` (14) ranks on the pilot's books total (VC + VD inside the nucleus), replicated as `RoundStats.BooksTotal` (protocol 48); `MassSpaceBooks` opens each round with the nucleus as the zone; Tapestry, Windrow, Starweave, Palisade, Honeycomb, Warren and Reefbuild moved (table `Tools/Build/mass_space_books.json`, writer `author_mass_space_books.py`, with every pending game and why). Mass-Space wildlife standard: `MassSpaceWildlifeSO`, 10 Mass/Space species led by the Ray, 11 seeded / 20 live, in 37 games (`mass_space_wildlife.json`, `author_mass_space_wildlife.py`). Phase 2 (fields into the nucleus, wreckers to team mass) is open. |
| 2026-12-11 | Phase 2 audit of the twenty wreckers (scored on neutral mass broken): none can move by switching its rule to `VolumeBooks`, because each card's whole verb is breaking a neutral field that lies outside the nucleus (or in a cell with none: Cleave, Landslide), so on the books it would score 0. Each needs its field moved inside the nucleus as cover and stealable stock, a volume target or a clock, and its AI pointed at team mass; most fold into their vessel's one Mass-Space game (row 2). `Tools/Build/mass_space_books.json` `pending` now has one `wrecker.<Game>` row per card with what it needs and its open design call (Wrecking Ball, Longshot and Sirocco are nearest; Fulmen is parked by Yash; Bloomrush must first be called Party or Mass-Space; Cave-in is superseded by Undermine but still listed). Nothing was re-scored. |
