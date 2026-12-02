# Spec lobby-seat-card: the lobby's picked seat card, soft choices and team set-ups

Board: R164EArcade.dc.html and R164CArena.dc.html ("Rev 164 - The lobby, F kept, its choices softer", Frogma v2, Lobby and AI Seats tab), version 1796240066-f464
Status: approved (Shombith, 2026-12-02, in the thread: "Lets build E arcade but remove the pilots tab there please. For arena C is good and remove the pilots tab and even teams etc from there as well") - built in this PR; Q1-Q3 open, the build follows each "Meanwhile"
Allowed overrides: 0
Generators: Tools/Build/author_menu_configure.py, Tools/Build/author_ui_kit_sprites.py
Extracted with: by hand from the two boards and their generator (`Docs/MenuRedesignB/rounds/r164_lobby_f_softer.py`)

Built: the right column's card of the Arcade and the Arena configure windows. Arcade is board E (segmented choices,
the team set-up cards); Arena is board C (pills, no team set-ups). On both the PILOTS caption row and its count are
removed, as asked.

## Target

- `ConfigureView.prefab` (Arcade) and `ConfigureArenaView.prefab` (Arena), both written by
  `Tools/Build/author_menu_configure.py`; mounted in Menu_Main by `ArcadeGameConfigureModal`.
- `ConfigureSeatPedestal.prefab` (the lineup's seat), same generator.
- **Not here**: the Maelstrom window (it keeps its Rev 4 column), the preview, the controls panel, START, and
  intensity (the signal sign picked in Rev 25 stays; the boards' 1 2 3 4 was not what this round decided).

## Regions

Top to bottom inside the card (680 wide, 602 inner): intensity; (Arcade) the three team set-up cards; the lineup;
a rule; the picked seat's head (dot, "Seat 3", name, status); (Arena) that seat's vessel strip; the Domain row;
the Difficulty row (an AI seat only).

## Components

| Board | Unity | Notes |
|---|---|---|
| lineup pedestals, one open seat | `ConfigureSeatLineup` + `ConfigureSeatPedestal` | nine pedestals; the lineup shows the seated pilots and ONE open seat and shares the row (max 150 wide) |
| x on an AI seat | `ConfigureSeatPedestal.kickButton` | 22 px soft button; replaces the 28 px Cancel KitButton |
| seat head | `ConfigureSeatCard` | new view |
| Domain tiles | `ConfigureSeatCard.tiles` | new; replaces the < Ruby > stepper on every pedestal (`ConfigureTeamStepper`, deleted) |
| Difficulty choices | `AIDifficultyPicker` (unchanged code) | moved onto the seat card, soft plates |
| team set-up cards (Arcade) | `ConfigureTeamPresets` + `TeamPresetDeal` | new |

## States

- A choice at rest: a 1-unit outline in `SurfaceLight` (pill), or nothing inside the segmented bar; picked: the
  `Selection` band over a 20 % wash of it, label `TextLight`; at rest the label is `NeutralLightest`.
- A team tile: picked is a 2-unit band in the TEAM's colour over its wash (`SO_ColorSet.GetDomainSignalColor`).
- Hover / focus: the plate's ColorTint (0.8 at rest, brighter pointed at or focused).
- Locked: the set-ups dim to 0.45 for a guest or with no AI to deal; a tile is not interactable for a seat this
  pilot may not move.

## Text

All authored in the prefabs: "Difficulty", "Domain", "Jade", "Ruby", "Gold", "EVEN TEAMS", "FRIENDS VS AI",
"ME AND THE AI VS FRIENDS", `ConfigureSeatCard.seatLine` ("Seat {n}"), the lineup's `seatLine` ("Add an AI").

## Icons

`chrome_close` on the x. No new icon.

## Motion

The rows rise with the card (`KitEntrance` Rise). No new motion. No sound slot added: the choices play the menu's
existing option click (`MenuAudio`).

## Devices

- PC: 1920x1080, the card 680x578.
- Phone: the PC UI scaled by the canvas (390 tall is 0.36). Upright, the card widens to the column and the lineup takes the
  width; the set-ups and the seat card keep their 602 width on the left.
- iPad: the PC UI scaled by the canvas (820 tall is 0.76). No tablet layout.
- Gamepad: the tiles, the set-up cards and the choices are Buttons with automatic navigation; a seat's pick button
  is reachable as before. X still adds an AI (there is no prompt for it now, Q2).

## Literals

| Literal | Count | Token |
|---|---|---|
| #00D4FF | - | Selection (the picked band and its wash) |
| #434C89 | - | SurfaceLight (outlines) |
| #E6E9FF | - | TextLight |
| #747BAD | - | NeutralLightest |
| #222645 | - | SurfaceDark (the rule) |
| #00041F | - | SurfaceVeryDark (the x button) |
| team colours | - | the worn colour set's domain signal colour (dots, the picked tile) |

## Questions

- **Q1.** The team set-ups cannot move other people: a pilot picks their own team. Board: the dots show friends
  moved too. Meanwhile: a set-up deals the AI seats only (even teams fills the smallest team; friends against the AI
  puts the AI on the first team with no human; you and the AI puts them on your team), and a card is lit while the
  lobby matches it.
- **Q2.** ADD AI PILOT (gamepad X). Board: not drawn; the open seat adds an AI. Meanwhile: the button is removed, the open seat adds an AI
  and X still works without a prompt.
- **Q3.** The Arena vessel row. Board: round icon buttons, no CLAIM. Meanwhile: the existing vessel strip (CLAIM /
  CHANGE, the hull tiles) is kept as it is; only its place changed.

## Build map

| Change | File | Where | Shared? |
|---|---|---|---|
| `kit_round8_*`, `kit_pill_*` (line1, sel1, sel2) | `Tools/Build/author_ui_kit_sprites.py` -> `Assets/_Graphics/UI/Kit/` | generator | new sprites only |
| `ConfigureSeatCard`, `ConfigureTeamPresets`, `TeamPresetDeal` | `Assets/_Scripts/UI/Elements/Configure/` | code | - |
| lineup: one open seat, shared width, no team stepper; pedestal: no team row | `ConfigureSeatLineup.cs`, `ConfigureSeatPedestal.cs` | code | Arcade and Arena windows |
| `ConfigureTeamStepper` deleted | - | code | - |
| the card and the set-ups wired; the host may pick any placed AI | `ArcadeGameConfigureModal.SeatCard.cs`, `.SeatLineup.cs`, `.cs`, `ArcadeLaunchPanel.cs` | code | - |
| the card's sections, the soft difficulty row, nine pedestals | `Tools/Build/author_menu_configure.py` -> the three prefabs above | generator | Menu_Main (the configure window) |
| tests | `Assets/_Scripts/Tests/Editor/TeamPresetDealTests.cs` | edit mode | - |

## Differs from the board

- **Difficulty is the last row**, under Domain (the board has it above): it hides for a pilot's own seat, so nothing
  moves when it does.
- **Seats**: the boards say 12 (Skim Race) and 9; the game seats at most 9 on any card today. The lineup now draws
  all nine (it drew 4 and 6 while the modal already seated 9).
- **Intensity** stays the signal sign.
- **An AI seat names no pilot** ("AI pilot"): the match deals its own, as before.
- **The x's ring** is the round8 outline shrunk to 22 px (a circle), and the dots are discs on both windows.
- **Rounded corners** break style guide section 6 ("nothing is rounded") for these choices; Shombith's pick.
