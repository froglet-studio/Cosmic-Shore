# The Ark Race (The Tollmoor Crossing)

Shombith, 2026-11-30: "Build it. Final." The Tollmoor Crossing (`voyage.race.tollmoor`, type `job.race.ark`) is a race
of three Arks, Jade, Ruby and Gold, instead of the escort it replaced. Plan page with the drawings:
https://claude.ai/artifact/Lx5fF5WcGu2TrcQqyj1fD9.

## The rules (`VoyageArkRace`, `Assets/_Scripts/Data/Voyages/VoyageArkRace.cs`)

- **Arks.** Jade, Ruby and Gold. The squad's colour is its Ark's (the lobby's pick); the other two Arks get AI squads.
  No rival crews.
- **Cells.** Four, in order: Tollmoor, Gullfold, Hookwater, Gullbone. Three legs.
- **Routes.** Thicket (45 s), predator badlands (40 s), kaiju water (30 s). Each Ark keeps its own lane, and the route on
  that lane swaps every leg: every Ark sails every route once, and no two Arks share a route on a leg
  (`ArkRaceRoutes.Offsets/RouteOf/Lanes`, seeded from the day and the voyage).
- **Hoops.** The Arks sail through hoops in their own colour (`RaceGateRing`). Thicket hoops wind round the flora walls,
  badlands hoops bend, kaiju water hoops run nearly straight (`VoyageToyDefinitionSO.RaceHoops`).
- **Speed.** A leg's flat speed is the length of its hoop path over the route's time, times the hull's pace: 85 % at
  the out line, 115 % whole.
- **Start.** After the intro every vessel is held. Ready (Ruby: no way back), 5-4-3-2-1, GO
  (`VoyageArkRaceGun`). Before the first leg the Arks run in to Tollmoor at the Ark's own speed, all three alike.
- **Gullfold.** A mandatory minute's stop. The Ark is safe (every live plate super-shielded).
- **Hookwater.** Sail through, or stop when ordered from the pause menu ("Stop at Hookwater"; "Sail on" when stopped).
- **Gullbone.** Safe. The bank window (60 s) opens at the first arrival and closes for everyone.
- **Out.** An Ark below 25 % hull stops dead and scores nothing. The squad's own going out ends its race.
- **Winner.** Most crystals banked; a tie goes to the first into Gullbone.
- **Difficulty.** One: 5. **End board.** Finish, or Race again. No Venture further.
- **Party.** Invite a friend is hidden on the Your Ark page for the race. Each machine runs its own race from the same
  seed; a friend's Ready is not shared yet.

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

`arkRace` (the plan: count, stop, bank window, out line, pace, route times), `raceLaneSpread`, `raceArkScale`,
`raceRaiders`, `raceRaidSeconds`, `raceThicketCrystals`, `raceThicketFlora`, `raceAiBite`, `raceAiHaulPerMinute`,
`raceAiBankPerMinute`, `raceArriveRadius`, `raceHoopMouth`, and the hoops and bend per route. Every word is a
`VoyageLines` Race* line (`VoyageLines.ArkRace.cs`, authored in `voyage_slice.json` under `hud`).

## Not done yet

- A friend's Ready in a party (the race starts on the local press).
- Real AI squads for the other two Arks (they are simulated).
- Run in Unity: see `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Ark Race".
