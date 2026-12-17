# Spec crew-seats: Rev 170 B - crew seats drawn on the hull, on the Arcade seat card

Board: R170B.dc.html ("Rev 170 - Crew seats", Frogma v2, Crew Seats tab), version live
Status: approved (Shombith, 2026-12-08, in the thread: "Lets build B") - built in this PR; Q1-Q6 open, the build follows each "Meanwhile"
Allowed overrides: 0
Generators: Tools/Build/author_menu_configure.py
Extracted with: frogma_to_unity.py extract, finished by hand from the board and `Docs/MenuRedesignB/rounds/r170_crew_seats.py`

Built: on the Arcade configure window's seat card, a crew stage appears when the picked pedestal's hull has crew seat
data (today the Orca): the hull art with a face ring on each gun, and a four-row seat list beside it. Picking a row or a
face sits the person there; the server checks it and the pick is carried into the match, where a rider is seated on
their friend's hull and an own-hull gunner seat is taken at spawn.

## Target

`ConfigureView.prefab` (Menu_Main's configure window, Arcade cards), the right column's `SeatCard`, a new `CrewStage`
section between the card's header and the Difficulty row. Controller: `ArcadeGameConfigureModal` (partial
`.CrewSeats.cs`). View: `ConfigureCrewStage`. Rules: `LobbyCrew` (server-checked, tested by `LobbyCrewTests`).

## Regions

- Left: the hull's squad art (`SO_Vessel.SquadImage`), a face ring per seat at `SO_Vessel.CrewSeats[i].Anchor`.
- Right: the seat list, one row per seat: seat name, element, who sits there, the verb.
- The Difficulty and Domain rows move down by the stage's height only while it shows.

## Components

| Component | Role | Token(s) | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| Hull art | picture | - | - | - | - | `CrewStage/Picture/Hull` Image |
| Seat face (x4) | button | ring: you TextLight, AI SurfaceLight, friend the team colour | - | 28 px face | round | `CrewStage/Spot<i>` Button + Ring + Face + AI badge |
| AI badge | label | plate SurfaceVeryDark, label NeutralLightest | data-small | - | pill | `Spot<i>/AiBadge` |
| Seat row (x4) | button | plate SurfaceLight line; picked plate Selection | body-small / data-small | 4 px row gap | round8 | `CrewStage/Row<i>` |
| Verb | label | Sit here: Selection; Your seat: TextLight; Taken: NeutralLightest | data-small | - | - | `Row<i>/Verb` |

## States

| State | Looks like | Token / rule |
|---|---|---|
| rest, hull without crew data | no stage; card as before | `ConfigureSeatCard.State.ShowCrew = false` |
| your seat | picked plate on the row, white ring on the face | Selection plate, TextLight ring |
| an AI seat you can take | "Sit here", row and face interactable | Selection verb |
| a friend's seat | "Taken", not interactable | NeutralLightest |
| an empty seat a friend could take (arc.social, 2026-12-11) | the face's **Invite** pill (Selection plate, TextLight word, under the face); the row reads "Invite" when a press cannot seat you there; either press closes the card and puts focus on the party panel's friends list | Selection |
| ready or weekly-locked | nothing interactable | as the other rows |

## Text

Font sizes on the board (px at 1920) and their type roles:

- 8px: Q: no type role at this size
- 10px: Q: no type role at this size
- 11px: Q: no type role at this size
- 12px: Q: no type role at this size
- 13px: Q: no type role at this size
- 14px: button-small
- 15px: body-small, data-small
- 16px: Q: no type role at this size
- 18px: body, button
- 22px: h3
- 24px: Q: no type role at this size
- 46px: Q: no type role at this size

## Icons

The board's role glyphs per seat are not built (no glyph sprites in Unity yet); the element is written as a word.

## Motion

None (the board has none beyond the shared hover).

## Devices

- PC: the stage at 144 px tall in the card's column; mouse picks a row or a face.
- Phone: same layout scaled by the canvas (match height); rows stay 4 deep.
- iPad: as PC.
- Gamepad: rows and faces are buttons with the shared focus ring, automatic navigation within the column.

## Literals

| Literal | Count | Token |
|---|---|---|
| #747BAD | 15 | NeutralLightest (web text-soft) |
| #434C89 | 10 | SurfaceLight (web surface-raised, line) |
| #E6E9FF | 9 | TextLight (web text) |
| #00D4FF | 8 | ControlActive (web control, selection) |
| #C9CDEA | 5 | Q: no token |
| #00041F | 3 | SurfaceVeryDark (web ground, on-fill) |
| #00010A | 2 | SurfaceBlack (web ground-deep) |
| #222645 | 2 | SurfaceDark (web surface) |
| #A600FF | 1 | Tooltip (web tooltip, commit, commit-fill) |
| #FFFFFF | 1 | UITheme.OnCommit (web on-commit) |
| #0B1033 | 1 | Q: no token |
| #758FFB | 1 | Q: no token |
| #96ACFC | 1 | Q: no token |
| #B9C9FA | 1 | Q: no token |
| rgba(0,0,0,.6) | - | Q: a translucent colour; name its token or rule |
| rgba(0,0,0,0) | - | Q: a translucent colour; name its token or rule |
| rgba(0,1,10,.45) | - | Q: a translucent colour; name its token or rule |
| rgba(0,1,10,.5) | - | Q: a translucent colour; name its token or rule |
| rgba(0,1,10,.82) | - | Q: a translucent colour; name its token or rule |
| rgba(0,1,10,.95) | - | Q: a translucent colour; name its token or rule |
| rgba(0,212,255,.14) | - | Q: a translucent colour; name its token or rule |
| rgba(0,212,255,.16) | - | Q: a translucent colour; name its token or rule |
| rgba(0,212,255,.2) | - | Q: a translucent colour; name its token or rule |
| rgba(0,212,255,.26) | - | Q: a translucent colour; name its token or rule |
| rgba(0,4,31,.78) | - | Q: a translucent colour; name its token or rule |
| rgba(0,4,31,.92) | - | Q: a translucent colour; name its token or rule |
| rgba(0,4,31,.95) | - | Q: a translucent colour; name its token or rule |
| rgba(117,143,251,.14) | - | Q: a translucent colour; name its token or rule |
| rgba(117,143,251,0) | - | Q: a translucent colour; name its token or rule |
| rgba(34,38,69,.7) | - | Q: a translucent colour; name its token or rule |
| rgba(34,38,69,.9) | - | Q: a translucent colour; name its token or rule |

## Questions

- **Q1.** A friend's seat. Board: "Ask to swap" sends a request. Meanwhile: the seat shows "Taken"; no swap request is
  built.
- **Q2.** The rider's own hull. Board: one hull per crew. Meanwhile: the rider's own hull still spawns and flies on its
  AI (the existing ride behaviour), so a 4-person Orca crew leaves three AI hulls in the match.
- **Q3.** Arena. Board: drawn on the Arcade card only. Meanwhile: Arcade only; the Arena card has no room.
- **Q4.** Other crew hulls (Wrasse, Goby, Honeyguide). Board: the Orca only. Built 2026-12-11 (the atlas's arc.social
  proposal): each has its two seats in `CrewSeats`, hull first as its crew numbers them (`ICrewStations`: seat 0 the hull,
  seat 1 the rider) - Grouper + Wrasse, Goby + Pistol, Honeyguide + Ratel - anchored on its `<Hull>_large.png` (the
  hull's cockpit; the Wrasse on the tail it flies off, the Pistol under the fins, the Ratel on the Dynamo's hex). Their
  element words are empty: both seats of a two-seat crew play all four elements, so no single word is true.
- **Q5.** Role glyphs. Board: a glyph per seat. Meanwhile: the element word.
- **Q6.** Board colours with no token. Board: #0B1033, #758FFB, #96ACFC, #B9C9FA, #C9CDEA and the translucent washes, the
  drawn hull and its shading. Meanwhile: the real hull art is used and every UI colour is a token above.

## Build map

| Change | File | Where | Shared? |
|---|---|---|---|
| crew rules | `Assets/_Scripts/Controller/Multiplayer/LobbyCrew.cs`, test `Assets/_Scripts/Tests/Editor/LobbyCrewTests.cs` | code | - |
| the pick on the person, applied in a match | `Player.LobbyCrew.cs` (new partial), `Player.cs` (partial, a rider may change seats on the hull they ride), `CrewStations.cs` (own-hull gunner seat at spawn) | code | every mode that seats a crew |
| seat data | `SO_Vessel.CrewSeats`, `SO_Class_Orca.asset`, `SO_Class_Wrasse.asset`, `SO_Class_Goby.asset`, `SO_Class_Honeyguide.asset` | data | - |
| the empty seat's Invite (arc.social) | `ConfigureCrewStage.Spot.Invite*` + `invite` word, `ArcadeGameConfigureModal.CrewSeats.cs` (`CanInviteTo`, `OpenFriendsListForSeat`), `FriendsListPanel.RequestOpen` | code + generator | the party panel's friends list |
| the stage view | `ConfigureCrewStage.cs`, `ConfigureSeatCard.cs` | code | - |
| wiring | `ArcadeGameConfigureModal.CrewSeats.cs`, `.SeatCard.cs`, `.SeatLineup.cs`, `.cs` | code | - |
| the stage's objects | `Tools/Build/author_menu_configure.py` -> `ConfigureView.prefab` (+ null fields on the Arena and Maelstrom views) | generator | Menu_Main (configure window) |

## Differs from the board

- "Ask to swap" is "Taken" (Q1); no glyphs (Q5); real hull art instead of the board's drawn Orca (Q6).
- The face rings are tinted at full colour at rest (`normal=1`), so a friend's team colour reads as drawn.
- The stage shows only when the picked pedestal's hull has crew seat data.
- Scale: the board's stage is 250 px with 40 px faces and 58 px rows; the build's is 144 px with 28 px faces and 33 px
  rows, because the Arcade card keeps its pilot pedestals (176 px) and had 8 px to spare. The faces sit on the board's
  anchors (fractions of `Orca_large.png`, the same art the board uses).
- The board's CREWS row ("Orca 1, 4 people / Orca 2, AI crew / Open, add an Orca") is not built: the lineup stays one
  pedestal per person plus AI seats, and a crew is formed by people picking seats on a friend's pedestal.
