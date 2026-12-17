# The Heist and Lure the Leviathan

Shombith, 2026-11-29: "Remove the Crystal Ark mission and bring me a very interesting mission in place of that". From
three options he picked **Heist a rival Ark's heart**, then added "I want the kaiju the leviathan one too". Both are
named voyages (difficulty 1-9 only, never I1-I4), offered on the board like Salvage, Bounty and Hold the Core. Not yet
run in the Unity editor: `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

The **Crystal Run** (`job.raid.crystals`) is off the board: it was dropped from `VoyageToyDefinitionSO.openJobs`, so the
lock leaves it off every board and `VoyageLaunch` refuses it. Its template, rules (`VoyageRaid`) and tests stay, because
saved records name its id and Salvage shares its rules. To bring it back, add the id to `openJobs`.

## 1. The Heist (`job.heist.heart`)

A crew that sails its own Ark keeps her alive with one crystal: the omni heart in her reactor well.

- The Ark sails the voyage's cells to where the rival Ark lies **at anchor**, full size (`heistArkScale` 1) so her mouth
  and tube fit every vessel. Her crew's three hulls are AI vessels in the crew's domain round her, released by the host
  as a Bounty's are.
- **Take the heart**: once her hull is laid, a pilot (a human seat) that is not silenced and flies within
  `heistGrabRadius` (45 u) of it takes it. AI wingmates never lift it out of her well (2026-11-29: they took it the moment
  her crew showed and banked it, and the heist was over before it began); they may take it once it is loose. The crystal
  (the model's own `ArkModel.ReactorCrystal`) leaves her well and rides above the carrier. It is drawn beside the
  carrier and never becomes part of the vessel.
- **Drop it**: a carrier who is silenced (a scored petal hit) drops it where they are. It floats loose for any seat to
  take, and **flies home to her** after `ReturnSeconds`.
- **Bank it**: the carrier within `heistBankRadius` (160 u) of the squad's own Ark banks it. The heist is done, her hold
  bursts as loose crystals (`Hold`) and she goes dark.
- **Her clock** starts once her hull is laid and runs only while her heart is in her (she cannot run without it). While it is out of her, she hunts it at
  `heistChaseSpeed`, but never closer to the squad's Ark than two thirds of `bountyDistance`, so her hull never rams it. When the clock runs out her crew sails her off and the heist is lost.
- AI wingmates (`VoyageWingmateDuties.Heist`): while the heart is in her they hunt her crew; the carrier flies it to the
  Ark; while it is loose the first two seats go for it and the rest hunt; while a seat carries it the others hunt the
  crew chasing it.
- **The end board**: Finish (B, Escape, or the pad's B) sails the Ark home escorted, as on every voyage. The press that
  chooses on the board no longer also opens the pause menu (`VoyageScoreboard.HoldsInput`).

| Difficulty | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Her clock, s | 150 | 145 | 140 | 130 | 125 | 120 | 110 | 105 | 100 |
| A loose heart flies home after, s | 14 | 13 | 12 | 11 | 10 | 9 | 8 | 7 | 6 |
| Her hold spills, crystals | 12 | 14 | 18 | 20 | 24 | 26 | 30 | 32 | 36 |

Named voyages (`voyage_slice.json`): **The Undertow Sleeps** (difficulty 3, 2 cells, Black Tide's *Undertow* at Pale
Anchorage) and **Old Jaw's Burning Heart** (difficulty 7, 4 cells, the Rusted Grin's *Old Jaw* at Gullbone Landing).
Given by NEEDLE (Pell, a Thief). Seats asked: Sapper, Harraser, Nuke.

## 2. Lure the Leviathan (`job.hunt.kaiju`, the Hunter's kaiju job)

- As the Ark sets sail the Leviathan **wakes** `leviathanWakeDistance` (600 u) behind her: one kaiju, a grazer of a leg
  cell held against the squad, grown as every kaiju is (`KaijuScale`), on its own leash.
- It **follows the Ark through every cell** and eats her hull. It **grows** by `GrowPerCell` each time she enters a new
  cell.
- **The lure**: its leash orders the nearest squad trail prism within `leviathanLureRadius` (420 u) that it can eat
  before her plates (`ArkRaidLeash.Bait`). A seat that lays trail across its nose draws it off her.
- **At the destination it turns** (cornered) and stands for `StandSeconds`. Fell it there, or anywhere before, and the
  voyage is done. When the stand runs out it sinks into the deep and the voyage is lost.
- AI wingmates (`VoyageWingmateDuties.Leviathan`): weave across its nose a third of the way from it to the Ark (Lure),
  and hunt it once it is cornered. The first seat stays on the Ark while creatures threaten her.

| Difficulty | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Growth each cell | 1.04 | 1.05 | 1.06 | 1.07 | 1.08 | 1.09 | 1.10 | 1.11 | 1.12 |
| Its stand at the destination, s | 150 | 140 | 130 | 120 | 115 | 110 | 100 | 95 | 90 |

Named voyages: **The Gnawreach Shadow** (difficulty 3, 3 cells, to Gnawreach) and **What Follows to the Maw** (difficulty
7, 5 cells, to the Maw). Given by TALON (Brisk Amadou, a Hunter). Seats asked: Pumper, Sapper, Nuke.

## 3. Where it lives

- Rules (pure, run by the headless harness): `Data/Voyages/VoyageHeist.cs`, `VoyageLeviathan.cs`,
  `VoyageWingmateDuties.cs`; tests `Tests/Editor/VoyageHeistTests.cs`.
- The run: `Controller/Voyages/VoyageRun.Heist.cs`, `VoyageRun.Leviathan.cs`, `VoyageRun.Duties.cs`.
- Numbers: `VoyageToyDefinitionSO` (Heist and Lure the Leviathan headers).
- Words: `voyage_slice.json` `hud` (written into `VoyageLines` by `author_voyage_assets.py`); the objective strip
  (`VoyageObjectiveText.HeistLine`, `LeviathanLine`) and the end board (`VoyageScoreboard.Kind.Heist`, `Leviathan`).

## 4. Open

- Neither has been played in Unity. The grab radius against the round Ark's glass-fronted mouth, the heart's ride
  height, the lure radius against how close a kaiju really feeds, and whether every leg has a leashable grazer cell
  (with none, the Leviathan wakes at the destination instead) all need a play test.
- Party play: each machine runs its own heist and its own Leviathan from the same seats, as a Bounty does; it is not
  replicated.
- No pause-chart or Frogma mockup yet for the heart's state or the Leviathan's lure share.
