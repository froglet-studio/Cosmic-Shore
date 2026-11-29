# Crew morale and recruiting (Milestone 3 proposal, 2026-11-29)

**Status: first build on branch `claude/project-thread-r13auh` (2026-11-29, Shombith: "build it"); not merged into
`voyages` until he says, not run in Unity.** Built: the rules (`CrewMorale`, drive x temper, bands, the dock settle,
`CrewMoraleTests`), the saved state (`CrewMoraleStore`, PlayerPrefs `voyage.crew.morale.v1`), the dock hook
(`CrewMoraleDock`, on `VoyageScoreboard.Changed`), real leaving and joining (`PilotLoadoutStore.Discharge` / `Enlist`),
and the UI of Rev 155 (`ArkCrewScreen` Crew morale button and real morale bar, `CrewMoraleScreen`). Defaults built in: the captain never
leaves, a crew of three never shrinks, a request waits three voyages, bunks = the larger of 8 and crew + 2, morale moves
only at the dock. Not built yet: mood shifted by drive or by a restless pilot, the forecast on the seat picker, crew
lines on the end board, rival-crew rosters (a defector is a pool pilot named after the beaten rival), a former pilot
coming back, the numbers as an SO (they are constants in `CrewMorale`), pay.

Asked by Shombith (2026-11-29): fix the pilots' mood and morale with a proper UI in the Pilots tab; pilots leave if
they are sent on voyages they are reluctant about; personalities; pilots join from rival Ark missions; an impressed
pilot can ask to join at the end of a voyage. Currency is not designed, so pay and rewards are hooks without numbers.

The design page: https://claude.ai/artifact/GQunEpijVVGQZxpcYo6esJ (copy: `Docs/Voyages/Codex/CrewMorale.html`).

## The proposal in short

- **Personality** (fixed): one drive (Glory, Plunder, Duty, Wanderlust, Kinship, Vendetta) and one temper (Steadfast,
  Fickle, Cautious, Proud, Hothead, Easygoing). Authored for painted pilots, rolled from the seed for rolled ones.
- **Mood** (per job): today's faction lookup (`VoyageMood.Of`) stays the base; the drive and a Restless morale move it
  at most one step; Refuses still comes only from the faction lists. The "why" line becomes a list of reasons.
- **Morale** (0-10, starts 6): Devoted 9-10, Content 6-8, Uneasy 4-5, Restless 1-3, leaves at 0. Moves only at the
  dock: Keen +1, Reluctant -2, won +1, failed -1, Ark lost -2, drive met +1, bench rests up to 6; +2/-4 a voyage at most.
- **Leaving**: a Restless pilot sent Reluctant leaves at the dock; morale 0 leaves at the dock. Never mid-voyage, never
  while away, always a warning and a seat forecast first. A departed pilot can be met again.
- **Recruiting**: defectors from beaten rival crews (rival crews get three named people from the painted pool), join
  requests from people a voyage impressed (one a voyage at most, waits three voyages), the port board. All need bunks.
- **UI**: a Crew tab on Your Ark (roster by morale, dossier, Rest / Make captain / Let go), morale and forecast on the
  Rev 149 seat picker, crew lines and the join request on the end board. Frogma round after the decisions.

## Open decisions

Crew size and bunks; whether painted pilots and the captain can leave; a crew floor of three; morale kept off flying;
who crews rival crews; how long a request waits; quitting counts as failing; party seats only the owner's pilots.
