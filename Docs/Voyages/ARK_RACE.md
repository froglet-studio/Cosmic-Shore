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
  `VoyageToyDefinitionSO.RaceBend`), bending away from the other lanes. A leg's hoops are laid once and struck when the
  Ark reaches the next cell. Each hoop turns slowly (`RaceHoopSpin`, `raceHoopSpin`), the squad's next one is lit lime
  as the arcade gate races light it, and a hoop an Ark threads is gone after `raceHoopRetire` seconds (round 3: "the
  hoops do not disappear like Regatta").
- **Speed.** Every Ark sails `raceSpeed` (180, round 3: "the ark is still too slow") times the hull's pace: 85 % at the
  out line, 115 % whole; every hoop she threads gives her a surge (`raceSurgeSpeed` for `raceSurgeSeconds`). Her helm
  is the race's own while it runs (`raceLaunch`, `raceTurnRate`, `raceBank`: a quicker launch, a harder turn, a lean
  into it) and the Ark's own again after. The routes' shapes make the thicket the longest way and kaiju water the
  shortest. The lanes start `raceLaneSpread` (2600) apart ("the voyages start so close to each other").
- **Start.** The race always opens with a cutscene intro (`VoyageIntroSO.PickCutscene`), and from the first frame to GO
  every vessel this machine flies is held still (play test 4: "we can control the vessels as soon as we spawn"). After
  the intro every vessel this machine flies is held still (stationary, its AI waiting) and the Arks with
  them. Ready and the count are the arcade games' (`VoyageArkRaceGun`, MENU_REDESIGN_B 22.2): the Ruby Ready with the A
  keycap, then 3, 2, 1, GO in Aldrich in a hex that fills each beat. Before the first leg the Arks run in to Tollmoor.
- **Stops and berths.** Gullfold stands the Ourobor world and Gullbone the Orrery (`cellWorlds` on `job.race.ark`;
  play test 4: "there should be orrery or ourobor structures like our toybox"). The lanes run `raceLaneSpread` apart in
  open water and close in to three berths `raceBerthSpread` (700) apart round each stop's middle; an Ark slows onto her
  berth over `raceBerthSlow` and stops inside the cell ("None of the AI stopped at gullbone"). Tollmoor's start keeps
  the lanes' spread.
- **Gullfold.** A mandatory minute's stop. The Ark is safe (every live plate super-shielded).
- **Hookwater.** Sail through, or stop when ordered: hold H (D-pad up, or the prompt on a phone) once the last hoop
  before it is near, or from the pause menu ("Stop at Hookwater"; "Sail on" when stopped).
- **Gullbone.** Safe. The bank window (60 s) opens at the first arrival and closes for everyone.
- **Out.** An Ark below 25 % hull stops dead and scores nothing. The squad's own going out ends its race.
- **Winner.** Most crystals banked; a tie goes to the first into Gullbone.
- **Difficulty.** One: 5. **End board.** Finish, or Race again. No Venture further.
- **Party.** Invite a friend is hidden on the Your Ark page for the race. Each machine runs its own race from the same
  seed; a friend's Ready is not shared yet.

## On screen

Frogma Rev 157 (MENU_REDESIGN_B 263), picked by Shombith 2026-12-01: A's strip, B's race map, orders and the standings
down the left; the map confirmed on the plan page and stood on its side in the game ("this in the game should be
vertical ... showing the whole map ... showing where we are and all these can be slidden off"). `VoyageRaceHud`:

- **Strip** (top centre): the leg, its route and hoop and the clock (`RaceStrip*` lines), and every Ark at her place
  between Tollmoor and Gullbone with her standing (`VoyageRaceChart.Share`).
- **Standings** (left): a row per Ark in her colour: place, name, route, hull with the out line marked, crystals banked.
- **Race map** (left, under the standings): a round minimap like GTA's (play test 4, "the map should be inside a
  circular thing"): the pilot is the arrow in its middle, the map turns so the camera's way is up, about 3400 u to its
  rim; the cells at their real size (the next stop brighter), each lane in her colour, the hoops still to sail (the
  squad's next one lime), every Ark with her heading; the other Arks and the next stop wait on the rim when off it
  (`VoyageRaceChart`, filled by `VoyageRun.ArkRace.Chart.cs`; drawn by `VoyageRaceChartGraphic` with `Radar` on).
- **Orders**: H (held) the race order, M the panels, Menu the race map and orders; Ready before the start.
- **Slide off**: a tab on each panel's edge, or M for all of them, slides a panel off the screen and back.
- **Hold prompt** near Hookwater: "Hold to stop at Hookwater" (or to sail through, or to sail on), with a ring that
  fills while it is held (`raceOrderHold`). It gives the pause menu's own order (`PauseMenuAction`).
- **Bank clock** under the strip while Gullbone's window is open.
- **Start**: Ready and the count (`VoyageArkRaceGun`), with "Every vessel is held at the line until GO" under it.
- **Pause** (`VoyagePauseChart.Race.cs`): the whole course across the chart at one scale (round cells, no route
  washes), the standings over the left column, a legend for the hoops; the race order is the pause's action button.
  The race HUD steps aside while the pause shows (`VoyagePauseChart.Showing`).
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
`raceAiBankPerMinute`, `raceArriveRadius`, `raceHoopMouth`, `raceThicketBend`, `raceBadlandsBend`; "Ark Race helm":
`raceSpeed`, `raceLaunch`, `raceSurgeSpeed`, `raceSurgeSeconds`, `raceBank`, `raceTurnRate`, `raceHoopSpin`,
`raceHoopRetire`, `raceOrderHold`; berths: `raceBerthSpread`, `raceBerthSlow`, `raceBerthSpeed`. Every word is a
`VoyageLines` Race* line (`VoyageLines.ArkRace.cs`, authored in `voyage_slice.json` under `hud`).

## Not done yet

- A friend's Ready in a party (the race starts on the local press).
- Real AI squads for the other two Arks (they are simulated).
- Run in Unity: see `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Ark Race".
