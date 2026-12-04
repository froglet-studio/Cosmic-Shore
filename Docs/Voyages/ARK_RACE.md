# The Ark Race (The Gullbone Cup)

Shombith, 2026-11-30: "Build it. Final." The Gullbone Cup (`voyage.race.tollmoor`, type `job.race.ark`; it was The
Tollmoor Crossing until his play-test that evening: "give a better name to this") is a race of three Arks, Jade, Ruby and
Gold, instead of the escort it replaced. Its type is the quay's first card, and it asks for no archetypes: anyone can race. Plan page with the drawings:
https://claude.ai/artifact/Lx5fF5WcGu2TrcQqyj1fD9.

## The rules (`VoyageArkRace`, `Assets/_Scripts/Data/Voyages/VoyageArkRace.cs`)

- **Arks.** Jade, Ruby and Gold. The squad's colour is its Ark's (the lobby's pick); the other two Arks get AI squads.
  No rival crews.
- **Cells.** Four, in order: Tollmoor, Gullfold, Hookwater, Gullbone. Three legs.
- **Routes.** Thicket, predator badlands, kaiju water. Each Ark keeps its own lane, and the route on
  that lane swaps every leg: every Ark sails every route once, and no two Arks share a route on a leg
  (`ArkRaceRoutes.Offsets/RouteOf/Lanes`, seeded from the day and the voyage).
- **Hoops.** Three a leg on every route and for every Ark, a quarter, a half and three quarters of the way from one cell's
  centre to the next (`ArkRaceRoutes.HoopsPerLeg`, `HoopAlong`), in the Ark's colour (`RaceGateRing`). The thicket's
  zigzag (out, across, out), the badlands bend in one arc, kaiju water runs straight (`ArkRaceRoutes.HoopSide` times
  `VoyageToyDefinitionSO.RaceBend`). A leg's hoops are laid once and struck when the Ark reaches the next cell.
- **Speed.** Every Ark sails the Ark's own open-water speed (the Arkway's speed before a named voyage's cell clock, times
  its cruise factor; Shombith: "we need the original ark speed"), times the hull's pace: 85 % at the out line, 115 %
  whole. The routes' shapes make the thicket the longest way and kaiju water the shortest.
- **Start.** After the intro every vessel this machine flies is held still (stationary, its AI waiting) and the Arks with
  them. Ready and the count are the arcade games' (`VoyageArkRaceGun`, MENU_REDESIGN_B 22.2): the Ruby Ready with the A
  keycap, then 3, 2, 1, GO in Aldrich in a hex that fills each beat. Before the first leg the Arks run in to Tollmoor.
- **Gullfold.** A mandatory minute's stop. The Ark is safe (every live plate super-shielded).
- **Hookwater.** Sail through, or stop when ordered from the pause menu ("Stop at Hookwater"; "Sail on" when stopped).
- **Gullbone.** Safe. The bank window (60 s) opens at the first arrival and closes for everyone.
- **Out.** An Ark below 25 % hull stops dead and scores nothing. The squad's own going out ends its race.
- **Winner.** Most crystals banked; a tie goes to the first into Gullbone.
- **Difficulty.** One: 5. **End board.** Finish, or Race again. No Venture further.
- **Party.** Invite a friend is hidden on the Your Ark page for the race. Each machine runs its own race from the same
  seed; a friend's Ready is not shared yet.

## On screen

- **Race plate** (`VoyageRacePlate`, top right where a rival's plate stands): every Ark in standing order, its colour,
  name, crystals banked, hull and where it is (`VoyageObjective.RaceStandings`, `VoyageRaceArkFix`, RaceBoard* lines).
- **Pause map** (`VoyagePauseChart.RaceArks`): the other two Arks on the course where they have got to, in their colours.
- **Voyage page and quay** (`VoyageRaceCourse`): the race's own course on the HyperSea map, from
  `VoyageToyDefinitionSO.RaceStart` (Tollmoor) through Gullfold and Hookwater (`RaceCell*` lines) to Gullbone.

## In the world (`VoyageRun.ArkRace.cs`)

- The squad's Ark is steered through its hoops by `ArkwayRun.SteerVia` and arrives at each cell through the corridor
  (`ArkRaceAnchorSeconds` decides the stop there).
- The squad's own route is real: the voyage's raiders on badlands and (slower) thicket legs (`TickRaiders`), the kaiju
  in kaiju water (`TickKaiju`), flora walls and loose crystals planted in the thicket (`PlantThicket`).
- The other two Arks are real hulls of prisms laid beside the squad's, so a pilot can break them. Their squads are
  simulated: crystals per minute (`raceAiHaulPerMinute`, `raceAiBankPerMinute` in Gullbone) and the bites their routes
  take out of their hulls (`raceAiBite`, through `Prism.Damage`).
- Crystals are carried and banked at the Ark the way a Crystal Run does it (`Raiding`), without a goal and without the
  leaking hold.

## Tuning (Voyage.asset, "Ark Race")

`arkRace` (the plan: count, stop, bank window, out line, pace), `raceStart`, `raceLaneSpread`, `raceArkScale`,
`raceRaiders`, `raceRaidSeconds`, `raceThicketCrystals`, `raceThicketFlora`, `raceAiBite`, `raceAiHaulPerMinute`,
`raceAiBankPerMinute`, `raceArriveRadius`, `raceHoopMouth`, `raceThicketBend`, `raceBadlandsBend`. Every word is a
`VoyageLines` Race* line (`VoyageLines.ArkRace.cs`, authored in `voyage_slice.json` under `hud`).

## Not done yet

- A friend's Ready in a party (the race starts on the local press).
- Real AI squads for the other two Arks (they are simulated).
- Run in Unity: see `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Ark Race".
