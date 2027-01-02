# Hotseat (`GameModes.Hotseat = 130`), a party game

One nucleus that travels a winding loop through obstacles, three pilots, no teams. Every second, whoever is inside the
nucleus and nearest its centre scores a point. Most points after 3 minutes wins; level on points, whoever is nearest the
centre when the clock runs out.

## Design brief: Hotseat, 2027-01-01, claude/party-one-nucleus

| | |
|---|---|
| The fundamental it serves | The nucleus is what a cell is fought over |
| The principles it obeys | P-modes-02 (3 minutes, Meshak2002's number), P-modes-08 (no ship is changed), P-modes-13/16 (the standard Cell), P-modes-17 |
| The one it comes closest to | "Only a party game breaks the rules of the HyperSea" (Garrett, 2026-12-19). It breaks three, so it is Party and its card says so: presence holds the nucleus instead of mass, the nucleus moves, and there are no teams |
| What it changes for a player | They fight for one spot with their ship, not by building |
| The cheapest prototype | None: built straight in Unity on Brood Rush's scene, one clone and five small scripts |
| Who judges it, and where | Meshak2002 asked for it and flies it first; Garrett owns the party rules |
| The retire condition | One ship wins most of the matches |

The rules Meshak2002 chose on 2027-01-01: hold it in the middle, everyone for themselves, any ship with no repeats.
The scoring rule changed twice that day, all Meshak2002's calls. First nobody scored with two inside: once the AI could stay
inside, 100 seconds went by 0-0-0. Then the last one in stole it, which they turned down. Now the nearest to the centre
scores and a 3-minute clock ends it, so a match cannot stall. The old rules are gone from the code.
The nucleus stays one size (440): it shrank while contested at first, and Meshak2002 cut that the same day because the
goal became hard to see. It travels instead (Meshak2002, the same day): an irregular closed
loop, with obstacles that slow whoever hits them, so nobody can sit still and hold it.

## How it works

- `HotseatRules` (pure, `HotseatRulesTests`): the nucleus's speed, the points a hold banks, and the tiebreak.
- `HotseatController`: every half second the server finds who is inside the cell's nucleus and nearest its centre, and
  pays them for it (the `NucleusHeld` metric, kept on `GoalsScored`). One NetworkVariable carries the holder to every peer.
- The course (`HotseatCourse`, pure, `HotseatCourseTests`): one seed a match, picked by the server. Every peer builds the
  same loop and obstacles (walls, pillars, triangles, rocks) from it and carries the nucleus along it with
  `Cell.MoveNucleus` (`HotseatController.Course.cs`); the server's distance corrects a peer that drifts. The loop starts at
  the arena's centre, so the three start at an equal distance, and it waits there until the countdown ends. It sets off at 50
  and gains speed steadily to 160 over three minutes (`HotseatRules.SpeedAfter`), so late on ships have to cut across the
  loop to meet it, which is what the AI does.
- The look (`Cell.ShowControlAsGoal`): the nucleus glows white while it is empty, and
  brighter in the colour of whoever is scoring. It can change twice a second at most, so it never strobes. A
  white Cacti, the game's own plant marks the centre (Meshak2002): its shape was recorded from
  a Breach match (`HotseatCacti.asset`), and it has nothing to hit, so ships fly through it.
- `HotseatScoringRuleSO`, `HotseatTurnMonitor`: most points when the clock runs out. The length is in the End Game
  Conditions window (`hotseatRoundSeconds`). The tiebreak is a fraction of a point on `Score`, under half, so a rounded
  score never shows it.
- AI (`HotseatController.AI.cs`, `HotseatFlight` pure, `HotseatFlightTests`): it finds the earliest point of the loop it
  can reach before the nucleus passes, brakes in time (it learns each hull's own brakes as it flies), and rides along
  on the centre, aiming where it will be in `aiCatchUpSeconds`, round the obstacles. It writes the stick
  and the throttle only (`AIPilot.SetThrottleProvider`, new; the Rhino's AI ignores it and flies flat out, so give its transformer the same hook before putting it back on the card). The
  platform's break-off is off here: it turned a hull that had just arrived round and sent it 4,000 units out.
- The AI draws from `SO_ArcadeGame.AIVessels` when nobody picked its ship: the Scarab, the Sparrow and the
  Grizzly. Not the Jewel Wasp or the Orca: the nucleus outruns them in AI hands. Never fewer than three, or a person flying one leaves both AIs the same ship.
- Difficulty (`HotseatSkill`, per seat): every level flies the same way, but a weaker one sees the nucleus late, misjudges
  the centre and notices obstacles later. Legendary makes no mistakes.
- To watch the AI, use AI Diagnose (F2).
- The arrow is Brood Rush's: it points at the centre and hides within 60 units of it.

Its own cell: Cleave's 3,600 membrane, and no creatures, because they would graze the obstacles away. The scene is cloned
from Brood Rush's.
- Ships: every ship that is on some other arcade or arena card, each flown once, except the nine under 10 units long
  (Urchin, Manta, Stoat, Meerkat, Squirrel, Goby, Dolphin, Angler, Thresher), which are too hard to see here, and four the nucleus outruns
  from the start (Wrasse, Shrike, Honeyguide, Jacks). Meshak2002 also took off the Swordfish, Serpent, Brittle Star,
  Rhino and Tiger Moth, which leaves five: Grizzly, Sparrow, Scarab, Orca, Jewel Wasp.

## Seats

Three, one per colour. `ArenaRules` gives every ship to one pilot only; before this it was for arena cards, and
`ArenaSeatingTests` now allows it on a Party card with a ship for every seat. The launch screen holds Start while two
pilots share a colour (`ArcadeGameConfigureModal.IsEveryPilotForThemselves`).

In the Maelstrom it is only drawn for three pilots or fewer (`MaelstromDataSO.GamesForThisField`): a fourth would share a
colour and pool points.

## Tuning

`HotseatSettings.asset`: the radius, the path's speed and reach, the obstacles, seconds per point, how brightly it glows free and held, the colour
change, and how the AI circles. Everything serialized is written by `Tools/Build/author_hotseat_assets.py`.

## How the AI does (2027-01-01, AI in all three seats, Unity editor at 2 to 2.5 times speed, one 3-minute match a row)

Measured before the Swordfish, Serpent, Brittle Star, Rhino and Tiger Moth came off the card.

| Ships (level) | Score | Times the lead spot changed hands |
|---|---|---|
| Swordfish, Serpent, Brittle Star (all Legendary) | 99-55-24 | 48 |
| Sparrow, Swordfish, Scarab (all Legendary) | 90-48-40 | 57 |
| Rhino, Scarab, Brittle Star (all Easy) | 79-66-32 | 62 |
| Serpent (Legendary), Swordfish (Medium), Sparrow (Easy) | 134-28-15 | 32 |
| Sparrow (Hard), Serpent (Medium), Swordfish (Easy) | 109-54-12 | 24 |
| Sparrow (Medium), Swordfish (Hard), Serpent (Easy) | 71-55-50 | 31 |
| Rhino, Serpent, Sparrow (all Hard) | 147-19-12 | 39 |

The five ships on the card now (2027-01-02, same setup):

| Ships (level) | Score | Times the lead spot changed hands |
|---|---|---|
| Sparrow, Scarab, Jewel Wasp (all Legendary) | 100-79-2 | 37 |
| Sparrow, Grizzly, Jewel Wasp (all Medium) | 103-77-1 | 30 |
| Sparrow, Jewel Wasp, Orca (all Easy) | 123-14-4 | 14 |

In the first table two or more were inside 83 to 98% of the time. Median distance from the centre while inside, over the non-Rhino hulls:
about 235 units on Easy, 165 on Medium, 110 on Hard, 90 on Legendary. Swordfish, Serpent and Brittle Star cannot hold the
nucleus's top speed (200 when these were flown; 160 since 2027-01-02) and fall out of it more in the last minute. Never measured against a person.

## Card, preview and opening

- **Preview** (`HotseatPreview.cs`, `IModePreviewStage`): the card plays the match in small. It follows the nucleus past the
  walls while three ships take turns at the white Cacti, and the nucleus wears the closest one's colour. Tapped, the player
  flies the real moving nucleus and scores a point a second inside.
- **Banner**: shot from that preview, with a rim glow added (`HAND_CAPTURED` in `render_card_backgrounds.py`).
- **Opening**: four quick shots, under seven seconds, in `Docs/IntroCameras/intro_scripts.json`.
- CageGraph bends a nucleus by its distance from `_mutonPosition`, the world's origin by default, so anything that moves or
  previews a nucleus has to tell it the centre (`NucleusControlTint.TellCentre`; `Cell.MoveNucleus` does).

## Verification

See the PR. Not tried online with a second person.
