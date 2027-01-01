# Hotseat (`GameModes.Hotseat = 130`), a party game

One nucleus, three pilots, no teams. Alone inside the nucleus you score a point a second. With a rival inside nobody
scores. First to 30 wins.

## Design brief: Hotseat, 2027-01-01, claude/party-one-nucleus

| | |
|---|---|
| The fundamental it serves | The nucleus is what a cell is fought over |
| The principles it obeys | P-modes-02 (about 90 seconds; 30 points is an estimate), P-modes-08 (no ship is changed), P-modes-13/16 (the standard Cell), P-modes-17 |
| The one it comes closest to | "Only a party game breaks the rules of the HyperSea" (Garrett, 2026-12-19). It breaks two, so it is Party and its card says so: presence holds the nucleus instead of mass, and there are no teams |
| What it changes for a player | They fight for one spot with their ship, not by building |
| The cheapest prototype | None: built straight in Unity on Brood Rush's scene, one clone and five small scripts |
| Who judges it, and where | Meshak2002 asked for it and flies it first; Garrett owns the party rules |
| The retire condition | Matches stall with everyone inside, or one ship wins most of them |

The rules Meshak2002 chose on 2027-01-01: hold it in the middle, everyone for themselves, any ship with no repeats.
The nucleus stays one size (440): it shrank while contested at first, and Meshak2002 cut that the same day because the
goal became hard to see. Nothing else breaks a stall with two pilots inside yet, so watch for it.

## How it works

- `HotseatRules` (pure, `HotseatRulesTests`): who holds the seat, and the points a hold banks.
- `HotseatController`: the server counts who is inside the cell's nucleus each frame, pays the lone pilot
  (the `NucleusHeld` metric, kept on `GoalsScored`). One NetworkVariable carries the holder to every peer.
- The look (`Cell.ShowControlAsGoal`): the nucleus glows in the colour set's free-to-take colour while nobody has it or
  two are fighting over it, and brighter in its holder's colour while one pilot is alone inside.
- `HotseatScoringRuleSO`, `HotseatTurnMonitor`: first pilot to the target. The target is in the End Game Conditions
  window (`hotseatPointTarget`).
- AI: steering only. It flies to the nucleus and circles inside it. Each hull's own autopilot keeps its abilities.
- The arrow is Brood Rush's: it points at the nucleus and hides while you are inside.

Reused, not forked: Brood Rush's cell (with its creatures, born in the holder's colour), and scene.
- Ships: every ship that is on some other arcade or arena card, each flown once.

## Seats

Three, one per colour. `ArenaRules` gives every ship to one pilot only; before this it was for arena cards, and
`ArenaSeatingTests` now allows it on a Party card with a ship for every seat. The launch screen holds Start while two
pilots share a colour (`ArcadeGameConfigureModal.IsEveryPilotForThemselves`).

## Tuning

`HotseatSettings.asset`: the radius, seconds per point, how brightly it glows free and held, the colour
change, and how the AI circles. Everything serialized is written by `Tools/Build/author_hotseat_assets.py`.

## Verification

See the PR. Not tried online with a second person.
