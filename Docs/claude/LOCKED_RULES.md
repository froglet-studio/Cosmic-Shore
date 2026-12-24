# Rules locked by their owners (moved verbatim from CLAUDE.md, 2026-12-03)

CLAUDE.md lists each rule in one line; this is each rule's full text, its owner's words and why.

## The canon of the HyperSea is Froglet's (LOCKED rule, Garrett, 2026-12-12; Froglet's first rule)

This rule outranks every other rule in this file and in every Froglet repository. Its full text, Garrett's words and
what it means in practice are in [`Docs/Canon/OWNERSHIP.md`](../Canon/OWNERSHIP.md); it is `law:canon-is-froglets`,
the first law in `Docs/Canon/laws.yaml`. In short: code is MIT and open to all; fan works are welcome and their makers
never need to fear trouble; the HyperSea's story, world, characters, names and marks are Froglet's alone, never under
an open license, and become canon only through the final gate (`Docs/Canon/STAGE_GATES.md`).

## AI learning is automatic (LOCKED rule, Yash, 2026-10-26)

"I don't wanna click any commands or anything. Never." Every race played in the editor is recorded and sent on its own
(`HumanFlightRecorder`, `BugHuntAutoSend`), and the daily **AI learning sweep** relearns the AIs from it
(`Tools/Build/ai_learn.py --run`), judges whether they now race like the person, fixes what numbers cannot, and pushes
to `Ys-bleeding-edge`. **Never ask a person to run a learner, a report or a test command**: run it yourself or leave it
to the sweep. A new learner joins `ai_learn.py`. **The AIs train in each vessel's OWN minigames (its Time minigame
first), never in Regatta**; the arena games are rebuilt later from those skills (Yash, 2026-10-27,
`Docs/AI_SYSTEM/MINIGAME_TRAINING_PLAN.md`). Details and what is not automatic yet: `Docs/AI_SYSTEM/AUTO_LEARNING.md`.

## AI training serves one plan (LOCKED rule, Garrett, 2026-11-02)

**Read [`Docs/AI_SYSTEM/AI_PLAN.md`](Docs/AI_SYSTEM/AI_PLAN.md) before any AI training, tuning or learner work.** In
a voyage, a squad seat's AI is chosen by its cards:
- the **vessel and element** choose the genome (one universal AI per vessel per element, trained on that element's
  arcade game and scored on I1-I4 together);
- the **pilot** biases its choices toward what its callsign sees;
- the artifact comes later.

The ladder is the element's arcade intensities, then its arena game balanced against those FIXED AIs, then voyages.
**Every AI effort names the plan step it serves** (`Docs/AI_SYSTEM/ai_plan.json`):
- a compute job off the plan is never run, and `compute.py validate` fails on it;
- a commit that trains or tunes an AI says `Plan step: <id>`;
- work that serves no step is a proposal to Garrett first.

A new round grows from every genome that exists. No AI is trained inside an arena game.

**Froglet Compute is PAUSED (Shombith, 2026-11-06): analytics has the priority.** Until he switches it back on, queue
no compute job, send no run and install no agent; the console's hourly sync scheduled task is paused, and the rule below
waits with it. Train or check an AI by hand only as the AI plan allows. The hourly AI learning sweep (`ai_learn.py`) is
separate and unchanged.

**Froglet Compute is the default way to train an AI** (Shombith, 2026-11-02). A search, a Unity trainer run or a
re-run of a learner goes on the team's machines through Compute, never as a sweep a session runs by hand or a trainer
session in one person's editor: a new search is a `/compute-job` (its job names its plan step), a Unity trainer run
is the console's **New run** (`compute.py request` from a terminal), and the console's **AI plan** page
(https://130-210-34-146.sslip.io/#plan; the raw doc at `/ai_plan.md`) shows each step and the searches serving it.
Run something by hand only to prove an evaluator before queueing it (`/compute-job` §4). The hourly AI learning sweep
(`ai_learn.py`) stays as it is.

## Only a party game breaks the rules of the HyperSea (LOCKED rule, Garrett, 2026-12-19)

"A high level rule is that the only thing which can break the rules of the hypersea is a party game, which is a specific
type of non-elemental arcade game." Every cell, vessel and creature plays by one set of rules in every elemental arcade
game, arena game, voyage, mission and freestyle; cells differ only in their ecology. A Party game (`ModeGenre.IsParty`,
Docs/ArcadeRestructure/PLAN.md) may break them, and says so on its card (`PARTY RULES: ...`).

Garrett's companion rule the same week: "consistency is good, exceptions are bad. the moments where we collide with the
fundamentals and pull the perceived need for exceptions should be the moment we consider broadening our solution space
instead. ... the response to failing a stress test is to fix the system, not bolt on new problems and call them
solutions." When a case seems to need an exception, find the flaw in the fundamentals and fix that. The first case was
Frenzy: escort-voyage cells sat in Frenzy forever on a hand-typed count line, and the fix is one derived load measure for
every cell, not per-cell or per-mode overrides.

## A game mode never changes the vessel (LOCKED rule, Shombith, 2026-10-31)

"The vessel kit as designed always stays the same, we just make the game mode interesting." A mode makes itself
interesting with its **track, environment and AI**, never by changing what a vessel's ability does: no rationing an
ability (Serpent Time's crystal-bought sniper rounds), no press vetoes, no added contact effects (its walls that cost
speed), no per-mode rescaling, no edits to vessel code or assets for one mode. Both of those Serpent Time rules were built
and retired for this. A kit change is a vessel change, made on the vessel (its owner hears of it through `/approve`), never through
a mode. `/arcadegame` §6.

## Performance never changes the design (LOCKED rule, Yash, 2026-11-27)

"If we stop spawning prisms, we can never stop spawning prisms." A performance change makes the SAME game cheaper.
One that buys frames by giving the player less is a design change and lands only with a person's yes:
- fewer, paused or held prisms or trails, a cap, an earlier wither;
- fewer creatures or crystals, a removed or thinned effect;
- a feature switched off on a device tier, or a changed rule.

Ask Yash and the area's owner with the measured numbers. Then write `Design-approved-by: <name> (<where they said it>)`
in the commit. Everything else in performance work is automatic: measure, fix, prove, commit, no questions.

Run `py Tools/Build/check_perf_design.py` before committing performance work (`--self-test` proves it fires). It fails
on a changed content lever (the `PlatformProfileSO` content fields, `SetTierHold`, trail caps) without that line.

Why: a performance commit (2fadca9772, 2026-11-21) made the menu trail wait at 20,000 cell prisms through a field the
Toy Box shares, so every vessel's trail stopped for good in freestyle (Caleb found it; #2417 fixed it). A second
(5c5affcecf) lowered the lava lamp's wait to 13,000 and was reverted. Both were measured wins, and nobody had asked
for either design change.

## Every colour comes from the colour set (LOCKED rule, Garrett, 2026-11-10)

"All colors come from a color set. If that rule is broken then it is a sign of incompleteness or a bug, not something
to be respected." Every colour the game draws (UI, world, sky, effects, vessels, textures, code, configs) is a value
the worn `SO_ColorSet` carries: its domain and environment blocks, or its `TracedColors`. Photic holds the values the
game was authored in. No area, vessel or owner is exempt and none decides otherwise: a colour that does not follow the
set is a bug to fix (route it through the set: `ColorTrace.Retrace`, a domain material set, a set field, the texture
grade), never a choice to keep or a question for someone. `python3 Tools/Build/colour_trace.py --check` fails on a new
colour that is not traced. How it works and what is still unfinished: `Docs/VesselModels/COLOR_TRACE.md`.

## Trails tell the story of the flight (LOCKED rule, Caleb, 2026-11-19)

A vessel's trail records how it moved: drifts, turns, boosts, speed. Every per-vessel modifier to the general lay
equation (the drift reorient and stretch, shielded drift lines, turn flares, the Manta's speed shape, the fleet stretch,
boost sizing, Mass growth) is part of that story and **is preserved**. When a modifier causes a problem, fix the
problem (move the prism, time its collider, make the rider tolerate it) and keep its visible effect; never switch it
off or flatten it. The modifier table and the Dolphin's worked example are in
`Docs/claude/DESIGN_PHILOSOPHY_EMERGENCE.md` § Trails tell the story of the flight.
