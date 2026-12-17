# What the Meerkat's merged Mass-Space game will need from its AI

Written 2026-12-03 (Yash's ask, in the session that trained Sentry's AI, elemental loop step 3 for the Meerkat's
Charge). Warren (Mass, 106) and Cave-in (Space, 107) are being merged into ONE Mass-Space game in a separate session,
so **nothing here touches Warren, Cave-in or their files**. That game has since landed as **Undermine**
(GameModes 129, `UNDERMINE.md`; its AI `PickUndermine` is hand-set, nothing trained). This is a list for whoever
trains its step 3. AI plan step: `mass-arcade` and `space-arcade` (the AI plan's `massspace-arena` is Brood Rush itself).

## The score it trains on

- The volume books, as every other Mass-Space AI was trained (Goby, Swordfish, Shrike, Tiger Moth; `loop.json`):
  VC + VD per seat (`VolumeLedger`, `Docs/ArcadeRestructure/PLAN.md` row 12), mirror matches, I1-I4 at once
  (mean plus half the worst rung), on fresh seeds for the confirm.
- The judge exists: `RaceJudge` with `"volume": true` on any domain game (`BroodJudge.cs`), Amoebius headless. Creation
  and destruction score as ONE pair (row 2): a seat may be poor at one if it is great at the other, so the search must
  not weight VC and VD separately.
- Teams: up to 9 vessels, 3 a team (rows 3, 10). Judge at least 2v2 and once 3v3; a Meerkat-only mirror needs the card
  to seat several Meerkats (arena seating flies a hull once per match, row 11, so check the merged card is not an arena
  card, or the mirror cannot be seated).

## What the hook already gives, and what it lacks

- `MeerkatArcadeSteer` (steering only; the hull's autopilot plans each soliton toward the steer point and presses RT)
  is the one hook all three games share. The merged game should keep it and give it ONE picker that does both halves:
  Warren's `PickBurrow` (lay in open space, raid behind the nearest rival's fresh trail, take omni crystals) and
  Cave-in's `PickTunnel` (mine one plate, move on along the fired line, raid a rival's trail). Each half's ladder is a
  SentrySettings-style per-level ladder; the generator's monotone check (`meerkat_games_common.ladder_errors`) carries
  over unchanged.
- Lesson from Sentry (this session): **where the Meerkat leaves something is where it was when it pressed RT**, not
  where it steers. A soliton's way in is the hull's own position, so every "put X on the rival's line" picker has to
  bring the HULL to that line first. Sentry's shipped picker lost most of its zaps to this (see `SENTRY.md`
  "AI (step 3)"). The Mass-Space picker's raid has the same shape: steer for where the rival's trail will be swallowed,
  and the soliton forms only once the hull is past `aiBentMinDistance` (120 u) / `aiStraightMinDistance` (300 u) from
  the steer point (`MeerkatSolitonConfig`), so a steer point nearer than that forms nothing at all.
- A sentinel never zaps or swallows for a rival riding a tube (`SolitonIsolation.Sealed`); a Meerkat mirror spends much
  of its time in tubes, so expect mirror numbers well below a mixed field's.

## The knobs the search should own (mode only; the vessel kit stays as designed)

- The picker's genes per AI level (retarget seconds, raid chance and reach, crystal reach, plate dwell, line-up chance,
  aim error), each a four-rung ladder, Legendary the searched optimum and the lower rungs a weaker blend, monotone.
- A ThrottleScale through the Mass-Space AI row if one exists for the merged game (Tiger Moth and Dolphin both gained
  from it); that is a platform row, not a vessel edit.
- Not the kit: `MeerkatSolitonConfig` (surface area, swallow share, sentinel pool, guard share) is the vessel's, and
  the LOCKED rule (a game mode never changes the vessel) keeps it out of any mode search.

## Running it

`Tools/Compute/evaluators/sentry_search.py` is the pattern: in-memory `overrides` of the settings asset per candidate,
three game processes at once on a 4-core, 15 GB box (four were OOM-killed), 180 s matches for the search, 300 s and
fresh seeds for the confirm. Compute is paused (Shombith, 2026-11-06), so the search runs in a cloud session.
