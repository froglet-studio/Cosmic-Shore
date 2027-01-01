# Hotseat (`GameModes.Hotseat = 130`), a party game

One nucleus that travels a winding loop through obstacles, three pilots, no teams. Alone inside the nucleus you score a point a second. With a
rival inside nobody scores. First to 30 wins.

## Design brief: Hotseat, 2027-01-01, claude/party-one-nucleus

| | |
|---|---|
| The fundamental it serves | The nucleus is what a cell is fought over |
| The principles it obeys | P-modes-02 (about 90 seconds; 30 points is an estimate), P-modes-08 (no ship is changed), P-modes-13/16 (the standard Cell), P-modes-17 |
| The one it comes closest to | "Only a party game breaks the rules of the HyperSea" (Garrett, 2026-12-19). It breaks three, so it is Party and its card says so: presence holds the nucleus instead of mass, the nucleus moves, and there are no teams |
| What it changes for a player | They fight for one spot with their ship, not by building |
| The cheapest prototype | None: built straight in Unity on Brood Rush's scene, one clone and five small scripts |
| Who judges it, and where | Meshak2002 asked for it and flies it first; Garrett owns the party rules |
| The retire condition | Matches stall with everyone inside, or one ship wins most of them |

The rules Meshak2002 chose on 2027-01-01: hold it in the middle, everyone for themselves, any ship with no repeats.
`HotseatSettings.contest` has both contest rules. `NobodyScores` was the first: once the AI could stay inside, 100 seconds
went by 0-0-0 with two or more in it 96% of the time. `NewestTakesIt` (the last one in steals it) was
tried for that; Meshak2002 chose `NobodyScores` the same day, knowing good AIs may stall. The other stays as a setting.
The nucleus stays one size (440): it shrank while contested at first, and Meshak2002 cut that the same day because the
goal became hard to see. It travels instead (Meshak2002, the same day): an irregular closed
loop, with obstacles that slow whoever hits them, so nobody can sit still and hold it.

## How it works

- `HotseatRules` (pure, `HotseatRulesTests`): who holds the seat, and the points a hold banks.
- `HotseatController`: the server counts who is inside the cell's nucleus each frame, pays the lone pilot
  (the `NucleusHeld` metric, kept on `GoalsScored`). One NetworkVariable carries the holder to every peer.
- The course (`HotseatCourse`, pure, `HotseatCourseTests`): one seed a match, picked by the server. Every peer builds the
  same loop and obstacles (walls, pillars, triangles, rocks) from it and carries the nucleus along it with
  `Cell.MoveNucleus` (`HotseatController.Course.cs`); the server's distance corrects a peer that drifts. The loop starts at
  the arena's centre, so the three start at an equal distance, and it waits there until the countdown ends. It sets off at 50
  and gains speed steadily to 200 over three minutes (`HotseatRules.SpeedAfter`), so late on ships have to cut across the
  loop to meet it, which is what the AI does.
- The look (`Cell.ShowControlAsGoal`): the nucleus glows in the colour set's free-to-take colour while nobody has it or
  two are fighting over it, and brighter in its holder's colour while one pilot is alone inside.
- `HotseatScoringRuleSO`, `HotseatTurnMonitor`: first pilot to the target. The target is in the End Game Conditions
  window (`hotseatPointTarget`).
- AI (`HotseatController.AI.cs`, `HotseatFlight` pure, `HotseatFlightTests`): it finds the earliest point of the loop it
  can reach before the nucleus passes, brakes in time (it learns each hull's own brakes as it flies), and rides along
  inside at the nucleus's speed, round the obstacles. Robbed, it leaves by the front and comes back in. It writes the stick
  and the throttle only (`AIPilot.SetThrottleProvider`, new; the Rhino's AI flew flat out whatever it was told). The
  platform's break-off is off here: it turned a hull that had just arrived round and sent it 4,000 units out.
- The AI draws from `SO_ArcadeGame.AIVessels` when nobody picked its ship: the six that can keep up.
- Watching (temporary, editor and development builds): tick `watchAI` on `HotseatSettings`; the AI flies your ship too and
  the left and right arrows move the camera from ship to ship.
- The arrow is Brood Rush's: it points at the nucleus and hides while you are inside.

Its own cell: Cleave's 3,600 membrane, and no creatures, because they would graze the obstacles away. The scene is cloned
from Brood Rush's.
- Ships: every ship that is on some other arcade or arena card, each flown once, except the nine under 10 units long
  (Urchin, Manta, Stoat, Meerkat, Squirrel, Goby, Dolphin, Angler, Thresher), which are too hard to see here, and four the nucleus outruns
  from the start (Wrasse, Shrike, Honeyguide, Jacks).

## Seats

Three, one per colour. `ArenaRules` gives every ship to one pilot only; before this it was for arena cards, and
`ArenaSeatingTests` now allows it on a Party card with a ship for every seat. The launch screen holds Start while two
pilots share a colour (`ArcadeGameConfigureModal.IsEveryPilotForThemselves`).

## Tuning

`HotseatSettings.asset`: the radius, the path's speed and reach, the obstacles, seconds per point, how brightly it glows free and held, the colour
change, and how the AI circles. Everything serialized is written by `Tools/Build/author_hotseat_assets.py`.

## How the AI does (2027-01-01, AI in all three seats, Unity editor, the After column under `NewestTakesIt`)

| | Before | After |
|---|---|---|
| Two Rhinos and a Brittle Star | 30-0-0; each Rhino inside about 10% of the time | 5 minutes: 122-111-53, the nucleus held 285 of 300 s |
| Rhino, Serpent, Brittle Star | - | 30-28-22 in 84 s |
| Sparrow, Brittle Star, Serpent | - | 30-29-21 in 84 s |

Few matches each. The slower hulls a player may still pick (Tiger Moth, Jewel Wasp, Grizzly, Orca) win early or not at all.

## Verification

See the PR. Not tried online with a second person.
