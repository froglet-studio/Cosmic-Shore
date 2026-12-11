# The voyage beginner AI

Shombith, 2026-11-29: "Why cannot I select the other vessels for AI? We need to create a beginner AI for voyages
through code only and then later train it as users pick it ... The same mind of the AI should be used here in voyages
as well. ... If it is a salvage mission then the AI should salvage, if its task is pumping it should pump mass as per
the voyage requirements."

AI plan step: `squad-ai` (`Docs/AI_SYSTEM/ai_plan.json`): a squad seat's AI is chosen by its cards, vessel x element.

## What changed

- **Every real hull can sit in an AI wingmate seat.** Vessels and the Your Ark swap card asked
  `ArkEscortRoles.HasRole`, true for only the eight hulls with a tuned escort role (Sparrow, Squirrel, Dolphin, Serpent,
  Scarab, Thresher, Tiger Moth, Swordfish); every other owned hull read "Needs a person in the seat". Both now ask
  `ArkEscortRoles.AiCanFly` (any concrete hull). A hull with no vessel prefab on the build still sails empty, as before.
- **The hulls without a tuned role fly `VoyageBeginnerRole`** (replaces `HeartChaserRole`). It is not a new pilot: it flies
  the hull's own arcade AI and picks which one fits the work.

## The two minds

| Mind | What it is | Where it was learned |
|---|---|---|
| Arcade | The hull's `AIPilot` ability cycle, as authored on the prefab | its Time and Charge arcade games |
| Mass-Space | The hull's row in `Resources/AIMassSpacePlan.asset` (`AIMassSpacePlanSO`) | its own Mass and Space games (`massspace_ai_plan.py`) |

While the Mass-Space mind is on, the role pauses the arcade cycle (`AIPilot.SetCycledAbilityFilter`) and presses the
row's abilities on the row's durations and cooldowns, one instance per seat, exactly as the cycler does in a Mass-Space
mode. Rows exist today for Dolphin, Sparrow, Urchin, Stoat, Meerkat and Tiger Moth; every other hull flies its arcade
mind everywhere until it is trained.

## Curated to the voyage's task (`VoyageWingmateDuties.Mind`, tested)

| The seat's work | Mind | Where it flies (unchanged) |
|---|---|---|
| Pumping (Hold the Core, `VoyageDuty.Fill`) | Mass-Space | round the nucleus |
| Salvage (crystal hunt or bank errand) | Arcade | its own pilot hunts crystals, then banks at the Ark |
| Hunt / Breach (Bounty, a core's retake crew) | Arcade | the rival hull, her open Ark |
| Guarding the Ark (escort, no duty) | Mass or Space seat: Mass-Space; Time or Charge seat: Arcade | the claimed creature's heart, else its station |

The seat's element is the squad slot's (`ArkEscortPilot.SeatElement`, set by `VoyageRun.Escort`). Nothing here changes
a vessel or its kit (the LOCKED game-mode rule): it only chooses which of the hull's own AIs presses.

## Not done yet

- Never run in Unity. The duty and mind rules are edit-mode tested; the presses are the cycler's.
- Training "as users pick it": the beginner role is the floor. Each hull that people seat often gets a tuned role or a
  learned voyage genome under `squad-ai` once Froglet Compute is switched back on (paused, Shombith 2026-11-06).
- Crew and passive hulls (Starling, Jacks, Goby, Wrasse, Honeyguide, Orca) fly as their autopilot flies them in a mode
  that drives no crew seat: expect little from them until they get roles.
