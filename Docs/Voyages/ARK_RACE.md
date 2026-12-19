# The Ark Race (The Gullbone Cup)

Shombith, 2026-11-30: "Build it. Final." The Gullbone Cup (`voyage.race.tollmoor`, type `job.race.ark`; it was The
Tollmoor Crossing until his play-test that evening: "give a better name to this") is a race of three Arks, Jade, Ruby and
Gold, instead of the escort it replaced. Its type is the quay's first card, and it asks for no archetypes: anyone can race. Plan page with the drawings:
https://claude.ai/artifact/Lx5fF5WcGu2TrcQqyj1fD9.

## The rules (`VoyageArkRace`, `Assets/_Scripts/Data/Voyages/VoyageArkRace.cs`)

- **Arks.** Jade, Ruby and Gold. The squad's colour is its Ark's (the lobby's pick); the other two Arks get AI squads.
  No rival crews.
- **Cells.** Four, in order: Tollmoor, Gullfold, Hookwater, Gullbone. Three legs.
- **Routes and lanes.** Thicket, predator badlands, kaiju water. Each route keeps its side of the course for the whole
  race (left, straight or right, dealt from the race's seed: `ArkRaceRoutes.Sides`), and every Ark sails every route
  once, so every Ark sails the left, the straight and the right lane once and no two Arks share a lane on a leg
  (`VoyageArkRace.SideOf`). Shombith, 2026-12-07: "the host is always getting the straight path only" (until then each
  Ark kept one lane and the squad's was always the middle). The lanes run `raceLaneSpread` (1500) off the line between
  the cells, so the side lanes cross the cells too ("left, right should have had cells"); the start line stays
  `raceStartSpread` (2600) wide.
- **Hoops.** Three a leg on every route and for every Ark, a quarter, a half and three quarters of the way from one cell's
  centre to the next (`ArkRaceRoutes.HoopsPerLeg`, `HoopAlong`), in the Ark's colour (`RaceGateRing`). The thicket's
  zigzag (out, across, out), the badlands bend in one arc, kaiju water runs straight (`ArkRaceRoutes.HoopSide` times
  `VoyageToyDefinitionSO.RaceBend`), bending away from the other lanes. A leg's hoops are laid once and struck when the
  Ark reaches the next cell. Each hoop turns slowly (`RaceHoopSpin`, `raceHoopSpin`), the squad's next one is lit lime
  as the arcade gate races light it, and a hoop an Ark threads is gone after `raceHoopRetire` seconds (round 3: "the
  hoops do not disappear like Regatta").
- **Speed.** Every Ark sails `raceSpeed` (120; 180 from round 3 until play test 8, 2026-12-07: "too fast now"; surge 160, boost 200) times the hull's pace: 85 % at the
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
- The other two Arks are real hulls of prisms laid beside the squad's, so a pilot can break them. Each flies a real AI
  crew (round 5, Shombith 2026-12-03, `VoyageRun.ArkRace.Crews.cs`): `raceCrewA` (Sparrow, Squirrel, Dolphin) for the
  first and `raceCrewB` (Thresher, Swordfish, Tiger Moth) for the second, spawned on the host beside their Ark with the
  voyage AI (`ArkEscortPilot` on a `RaceCrewHost` per Ark, the hull's own pilot hunting the cell she sails through).
  `raceCrewCrystals` loose crystals are spilled along each rival lane every leg; a crew vessel carries what it picks up
  and banks it within `raidBankRadius` of its own Ark; nothing is credited any other way. A crew vessel farther than
  `raceCrewLeash` is put back beside her. The bites their routes take are still simulated (`raceAiBite`).
- Loose crystals on the race lanes (the squad's thicket and the rival lanes) join the nearest race cell's crystals
  (`RaceSeekable`), so AI pilots go after them; before this no AI ever chased a loose crystal.
- The squad's wingmates seek crystals the whole race and bank at the Ark (`RaceWingmateErrand`).
- The crews fly only on the host. Its tally course to the party (`VoyageCourse.RaceHolds`, `RaceCrewTally`,
  `RaceCrewArk`) carries every Ark's hold and each crew vessel's take, so a friend's race, boosts, pass calls and end
  board show the same rival counts (`SendRaceCrews`, `TakeRaceCrews`).
- Crystals are carried and banked at the Ark the way a Crystal Run does it (`Raiding`), without a goal and without the
  leaking hold.

## Play test 6 (Shombith, 2026-12-07)

- **Empty start.** Tollmoor grows no plants or creatures, and the scene cell's shards (its cytoplasm) are hidden while
  the race runs (`raceStartEmpty`; `VoyageRun.OnPrepareCell`, `QuietSceneShards`).
- **Crystals on every lane.** `raceLegCrystals` (30) loose crystals along your lane every leg, whatever the route, in
  clusters at each hoop and halfway between (`SpillAlong`); the rival lanes get `raceCrewCrystals` (30) the same way.
  The badlands and kaiju water get `raceRouteFlora` plants by their hoops; the thicket keeps its walls and crystals.
- **Loose crystals are anyone's.** A loose crystal is now Blue (the free-for-all sentinel); the elemental prefabs carry
  no domain, and an AI pilot skips any crystal that is neither Blue nor its own colour, so no AI (crew or wingmate)
  had ever gone for one.
- **Crews fly at GO.** A crew vessel held at the line the frame it spawned was released with no AI; it now always flies
  its AI at GO.
- **Raiders.** The first `raceCrewHunters` (1) seat of each crew flies at the nearest of your pilots within
  `raceCrewHuntRange` (1800), outside the stops, and its kit takes their petals (PvP is petals only).
- **Frame cost.** The race HUD's strip kept rebuilding its marks, names and pins with new components ten times a second
  while the Arks moved; it builds them once and moves them. The other two Arks file their prisms every other frame while
  the camera is more than `raceFarSyncDistance` (1500) from them (`Ark.FarSyncDistance`).

## Play test 8: raid war (Shombith, 2026-12-07: "Ark is too fast now" and "Let's do raid war")

The race was not fun because nothing the player did in the moment decided it. Of four directions on the plan page
("What makes the race fun?": tow, helm, raid war, clear the way) he picked raid war (`VoyageRun.ArkRace.Raid.cs`):
- **Slower Arks**: `raceSpeed` 120 (was 180), surge 160, boost 200.
- **Lanes close**: `raceLaneSpread` 1100 (was 1500), so the Arks race within raiding reach; the hoops still clear.
- **Hull is speed**: pace runs from 0.55 at the out line (was 0.85) to 1.15 at a full hull (`VoyageArkRacePlan`).
- **Banking repairs**: every crystal an Ark's squad banks grows `raceRepairPerCrystal` (2) broken plates back
  (`Ark.RepairOne`, with or without a reactor). Plates otherwise stay broken.
- **Raiders out, guards home**: each rival crew has `raceCrewHunters` (2) raiders that go for your pilots and, when none
  is near, your Ark (`raceCrewArkRaiders` 2); its other seat guards: it flies at your pilots who come within
  `raceCrewGuardRange` (1200) of its Ark.
- Not built yet: your own AI wingmates still escort as before (they do not split into raiders and guards).

## Play test 7: strikes on an Ark (Shombith, 2026-12-07, pick A of the plan page's "Hits on an Ark you can see")

"Struck ark, that's when I need these, not vessel." Shooting a rival Ark did nothing you could see: most of its plates are
shielded or super-shielded, and a super shield shrugged every shot off with a small wobble. Now every Ark in the race
shows its strikes (`ArkStrikes`, armed by `VoyageRun.ShowRaceStrikes`; the plates hear hits through
`Prism.StrikeListener`, `Prism.Strikes.cs`):
- **Plates wear down a tier per hit.** A pilot's hit on a super-shielded plate sheds the super shield as debris and leaves a
  one-hit shield (`raceStrikeCracks`); the next hit pops that shield; the next breaks the plate. A broken plate's slot
  stays empty (no healing outside cells), so a beaten Ark reads as broken from afar. Creature bites keep their own armour
  rule; silenced pilots still deflect.
- **The Ark reacts.** A light flashes at the struck plate in the Ark's domain colour (`raceStrikeLight`, range, seconds),
  her jets and wings flinch away from the blow (`ArkModel.Flinch`, `raceStrikeFlinch`), and `raceStrikeSound` plays at
  the plate (shipped empty).
- **Raiders go for your Ark.** When none of your pilots is near, a rival crew's first `raceCrewArkRaiders` raider flies at
  your Ark's hull within `raceCrewHuntRange` and its kit strikes the plates.

## Round 5: the race's feel (Shombith, 2026-12-03, `VoyageRun.ArkRace.Feel.cs`, `VoyageRaceHud.Feel.cs`)

- Boost: every `raceBoostEvery` (10) crystals an Ark banks buy her `raceBoostSeconds` (5) at `raceBoostSpeed`. A boost
  waits while she is stopped; one runs at a time. The boost bar over the standings fills toward the next one.
- Pass calls: a few times a second each pair of Arks is compared on the water (`RaceProgress`); getting ahead by
  `racePassMargin` is a pass, called in a toast (at most one per pair every `racePassSeconds`) and pulsed on the minimap.
  Every crew vessel is a dot in its Ark's colour on the minimap.
- Speed: each of the squad's hoops kicks the camera (`raceKick`, `raceKickSeconds`) and plays `raceWhooshSound`; a boost
  kicks twice as hard. Speed lines (`raceSpeedLines`, 0 draws none) show while the Ark boosts or surges.
- Finish card: coming into Gullbone shows the cell, the squad's place in (arrival order), when, what it banked and the
  bank window, for `raceFinishSeconds`, with `raceFinishSound`.
- The end board (`VoyageRaceBoard`, the plan page's "Play test 5: the end board"): every Ark in finishing order with her
  crew and what each vessel collected, the race's top haul and your best.

## Tuning (Voyage.asset, "Ark Race")

`arkRace` (the plan: count, stop, bank window, out line, pace), `raceStart`, `raceLaneSpread`, `raceStartSpread`,
`raceStartEmpty`, `raceLegCrystals`, `raceRouteFlora`, `raceCrewHunters`, `raceCrewHuntRange`, `raceFarSyncDistance`, `raceArkScale`,
`raceRaiders`, `raceRaidSeconds`, `raceThicketCrystals`, `raceThicketFlora`, `raceAiBite`, `raceCrewA`, `raceCrewB`,
`raceCrewCrystals`, `raceCrewLeash`, `raceArriveRadius`, `raceHoopMouth`, `raceThicketBend`, `raceBadlandsBend`; "Ark Race helm":
`raceSpeed`, `raceLaunch`, `raceSurgeSpeed`, `raceSurgeSeconds`, `raceBank`, `raceTurnRate`, `raceHoopSpin`,
`raceHoopRetire`, `raceOrderHold`; berths: `raceBerthSpread`, `raceBerthSlow`, `raceBerthSpeed`; "Ark Race round 5":
`raceBoostEvery`, `raceBoostSeconds`, `raceBoostSpeed`, `racePassMargin`, `racePassSeconds`, `raceKick`,
`raceKickSeconds`, `raceSpeedLines`, `raceWhooshSound`, `raceFinishSound` (both shipped empty), `raceFinishSeconds`. Every word is a
`VoyageLines` Race* line (`VoyageLines.ArkRace.cs`, authored in `voyage_slice.json` under `hud`).

## Three squads, their own Arks (Shombith, 2026-12-08; Frogma Rev 181, picked Lobby A, HUD C, End A)

"3 squads can play this ark racing voyage, so 3 squads controlling separate arks with multi seat vessel support." Step 1
of the Rev 181 networking plan is built (`VoyageRun.ArkRace.Squads.cs`, `VoyageRaceLink.cs`):

- **Lobby A, step 1.** On the Your Ark page of the race the domain row reads JOIN AN ARK: Jade, Ruby, Gold with how
  many people race for each. Everyone presses the Ark they race for (`VoyageLobbyLink.PickSquad`, message
  `cosmicshore.race.seat`); the host carries every pick in its lobby (`VoyageLobbySeat.Squad`, `VoyageLobbyState.Squads`).
  Your squad's seats show only the people of your Ark; the AI flies the rest.
- **One order.** The Arks stand Jade 0, Ruby 1, Gold 2 on every machine (`ArkRaceRoutes.Order`); each machine races as
  its own Ark's index, so every machine deals the same lanes and routes.
- **Domains.** A person's vessel and their machine's own Ark fly their squad's domain (`VoyageLobbyLink.SquadOf`, read by
  `MenuServerPlayerVesselInitializer` and `VoyageRun.LiveDomain`); outside the race everyone still flies the one Ark domain.
- **The host sails all three Arks** and sends them five times a second (`cosmicshore.race.arks`, with the race phase);
  every friend's machine puts its three Arks where the host's are on the first message, then pulls them along.
- **One start.** Every person presses Ready; a friend's goes to the host (`cosmicshore.race.ready`), the host counts
  everyone in the session, and its countdown starts every machine's (`VoyageArkRace.StartNow`). After 45 s from the
  host's own press it starts anyway.
- **Holds.** A friend racing for another Ark than the host's reports each crystal it banks with its Ark
  (`VoyagePartyReport.Squad`); the host adds it to that Ark's tally, and every machine reads the three holds from the
  host's tally course (`VoyageCourse.RaceCrewPerson` marks the people among the crew rows).
- **Crews.** The host launches an Ark's AI crew only for the seats nobody holds (people fly her first seats).
- **HUD C, step 1.** A Rivals feed on the right: another Ark banked, passed (you or another Ark), went out, came in. The
  standings' route line says how many people race for each Ark when squads race.
- **End A.** The end cards stand as a podium: the winner in the middle and highest, second left, third right, a step
  lower each; people are named on their rows, and each card says how many people raced for her.
- Network protocol 47 (bleeding-edge was at 46 when this was built).

Not in step 1 (the plan's steps 2-4): strikes on another squad's Ark shared between machines (each machine still breaks
plates in its own world), crystals by seeded id, crew vessels' seats (Orca, Goby and Pistol) in the lobby, brackets on
rival people in the world, the full three-column Docks lobby screen, the next race with the same squads.

## Not done yet

- Steps 2-4 of the three-squad networking plan (above).
- The crews' AI trained on how Shombith plays (for now they fly their set voyage actions).
- The whoosh and finish sounds (their slots ship empty).
- Run in Unity: see `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Ark Race".
