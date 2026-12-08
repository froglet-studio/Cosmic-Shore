# The Lamplighter at Lastlight

Shombith, 2026-12-08: "There is an merchant ark broken down in the unknown region (the dark region where kaijus etc
thrive) just at the beginning point. There can be two voyages based on the same lore ... I want this rather to a choice
for the user ... Piracy mission gets you more pay but loses massive morale in the pilots who are not pirates but in the
salvage mission pay is less and morale loss is also low."

Drawn as Frogma v2 Rev 180 (`Docs/MENU_REDESIGN_B.md` section 275). Picked: briefing **A** (the fork in the briefing) and
**HUD A** (the wreck keeps the score). The end board is the Dock board drawn there.

## 1. The voyage

- **Where**: Lastlight (`loc.lastlight`), a new Derelict place, the last lit cell before the Dark, on lanes from The Maw
  and Cinder Shoal. The Dark is not a map region yet; Lastlight stands at the kaiju edge of the chart.
- **One lore, two named voyages** of the same name, each naming the other as its `fork`
  (`voyage_slice.json` `voyages`; `author_voyage_assets.py` checks the fork goes both ways, to the same place, under
  the same name, with button words):
  - `voyage.lamplighter.mend`, type `job.wreck.mend` (Salvage), giver Merrin Tal (Volt, Merchant), difficulty 3.
  - `voyage.lamplighter.strip`, type `job.wreck.strip` (Piracy), giver Cass Morrow (Galleon, Pirate), difficulty 5.
- **Pay**: the templates' rewards are 8 (mend) and 20 (strip), so a strip pays about two and a half times a mend.
- **Suggested crew** (`author_voyage_archetypes.py` ASKS): mend Pumper, Harraser, Sapper; strip Nuke, Sapper, Harraser.
- The Rev 180 mockups named the givers Karenth and Jorin; the build uses existing pilots (Merrin Tal, Cass Morrow).

## 2. The rules (`Assets/_Scripts/Data/Voyages/VoyageLamplighter.cs`, numbers in `VoyageToyDefinitionSO`)

Per difficulty (`VoyageLamplighterPlan`): crystals of each element a mend asks (6 at difficulty 3), the crystals her
burst hold spilled, the share of her hull already gone, the hull share a strip breaks her at, her hold when she breaks,
and the seconds before the Dark takes her.

- **Mend her**: she lies dark with part of her hull gone, and her hold lies spilled across the cell. A pilot carries
  what they collect and banks it by flying to her (`lampBankRadius`); an AI wingmate's crystal goes straight into her.
  Each element counts up to the ask (extra is surplus). Each bank regrows her hull by the share mended. All four full:
  she relights and sails off. A silenced pilot drops what they carry back into the sea.
- **Strip her**: break her plates. At her break line her hold bursts and her Lamp (her model's omni crystal) floats out.
  A seat takes it (`lampGrabRadius`), a silenced carrier drops it, and the carrier who reaches the squad's Ark banks it.
  The Lamp goes into the Ark's hold as an artifact (`lampArtifact`, default `artifact.aegis`) and is banked at the dock.
- **The Dark**: her clock runs from the moment she is met. When it runs out she sinks and the voyage is lost.

## 3. What the player sees

- **Quay**: one card. The second path never takes a card of its own (`VoyageBoard.Offer.IsForkSecond`).
- **Briefing (Rev 180 A)**: under the map, "What will you do?" and the two paths in place of the stop buttons, the open
  one lit. Pressing the other opens that path's offer: giver, kind, pay, difficulty, suggested crew. Under the rewards,
  the crew's mood on the open path (`CrewMoraleStore.PreviewConscience`).
- **In the run (HUD A)**: the wreck keeps the score. Her hull grows back as a mend banks, and breaks as a strip breaks
  her. The strip shows one line: her to reach, then banked of the goal (or what you carry), or her hull against her break
  line, then the Lamp loose or carried. Her clock is the strip's figure and turns the line red in its last 30 seconds.
- **End board (Dock)**: relit, stripped or lost; the path and crystals banked; pay; the Lamp tile; the crew's mood line,
  in which a pilot brought to 0 leaves. One way out: Finish.

## 4. The crew's mood (`VoyageLamplighter.MoraleShift`, `CrewMorale.ConscienceShift`)

A WON Lamplighter moves every crew pilot by their house, seated or benched, on top of the usual seat or bench move
(`MoraleReason.Conscience`). A lost one moves nobody by it.

| House | Mend | Strip |
| --- | --- | --- |
| Pirate | -1 | +2 |
| Thief | -1 | +1 |
| Merchant | +1 | -4 |
| First responder, Diplomat | +1 | -3 |
| Aristocrat, Priest, Preservationist | 0 | -3 |
| Everyone else | 0 | -2 |

Seated pilots also feel the voyage type's keen and reluctant lists (`voyageTypes`: the mend's keen are merchants, first
responders and diplomats; the strip's keen are pirates and thieves, reluctant six houses). A pilot brought to 0 leaves
at the dock, never the captain and never below the crew floor. Plunder pilots count a strip as their drive met.

## 5. Where it lives

- Content: `Docs/Voyages/voyage_slice.json` (location, lanes, jobs, voyages, voyageTypes, hud words), written by
  `Tools/Build/author_voyage_assets.py`.
- Run: `Assets/_Scripts/Controller/Voyages/VoyageRun.Lamplighter.cs` (met from `OnRouteEnded`, ticked in `Update`).
- HUD and board: `VoyageHud.LampLine`, `VoyageScoreboard.Kind.Lamplighter`, words in `VoyageLines.Lamplighter.cs`.
- Briefing fork: `VoyageBriefPage.BuildFork` / `ShowFork`; fork links in `VoyageJobsView.RefreshBoard`.
- Tests: `Assets/_Scripts/Tests/Editor/VoyageLamplighterTests.cs`.

## 6. Open

- Party: each machine lays its own Lamplighter, and the mend's tally is each machine's own (not synced to friends yet).
- The four petal sockets on her hold that Rev 180 HUD A drew are not built; her hull regrowing carries the score.
- No sound slots of its own; it uses the toasts' sounds.
- Not run in Unity.
