# Spec maelstrom-menu-and-hub: the Maelstrom window's dealt wall and the hub's briefing

Board: R166B.dc.html (menu) and R165D.dc.html (hub) ("Rev 165 / 166 - Maelstrom", Frogma v2, Lobby and AI Seats tab)
Status: approved (Shombith, 2026-12-02, in the thread: "I like B for menu ... and for hub I like D", then on Rev 166 B "Yeah good build it") - built in this PR; Q1-Q3 open, the build follows each "Meanwhile"
Allowed overrides: 0
Generators: Tools/Build/author_menu_configure.py, Tools/Build/author_maelstrom_ui.py, Tools/Build/author_card_short_lines.py
Extracted with: by hand from the two boards and their generator (`Docs/MenuRedesignB/rounds/r165_maelstrom.py`)

Built: the Maelstrom configure window as board B (the dealt games as a wall of posters where the empty picture frame
was, beside the Arcade window's card) and, in the hub between rounds, board D's briefing under the live preview (the
next game's name, its one line, the vessel that is coming and its element).

## Target

- `ConfigureMaelstromView.prefab` and `ConfigurePoolRow.prefab` (the poster), written by
  `Tools/Build/author_menu_configure.py`; mounted in Menu_Main by `ArcadeGameConfigureModal`.
- The hub in `Assets/_Scenes/Multiplayer Scenes/Maelstrom.unity`, written by `Tools/Build/author_maelstrom_ui.py`
  (new objects under GameView only; no prefab instance gains an override).
- `ArcadeGameBrief` (new): one game told as a picture, a name, one line, a hull and its element. The poster and the hub
  briefing both use it.
- **Not here**: the Arcade and Arena windows, the hub's round cards, pilots row and READY (moved, not redrawn), the
  stats and summary screens.

## Regions

Menu, left (1100 wide): the deal line ("This Maelstrom deals", "6 of 85 games, drawn at random", DEAL AGAIN); the
wall, three posters a row, two rows showing, more scroll; "A different game every round."; the race target; the card's
briefing. Menu, right: the card (Games, Intensity, the lineup, the picked seat, Difficulty, Domain), then START.

Hub, right column (580 wide): the live preview (300 tall); the briefing (216 tall); the pilots; READY; the caption.

## Components

| Board | Unity | Notes |
|---|---|---|
| poster | `ConfigurePoolRow.prefab`: `MaelstromPoolEntry` + `ArcadeGameBrief` | card art (`KitCoverImage`), the element's flower, the hull's icon, name, "{hull} · {element}", the short line |
| Games chips | `MaelstromGameSetChip` x4 in the card | All, Time, Mass-Space, Charge; the curated squad test set has no chip |
| deal line, DEAL AGAIN | `MaelstromPoolListView.summaryText`, `KitButtonSmall` | |
| card | the Arcade window's card (`g_column`) | four seats drawn large; no controls panel (the hull changes every round) |
| hub briefing | `RoundBrief` under GameView: `ArcadeGameBrief` | `MaelstromSceneView.roundBrief` |

## States

- A Games chip: at rest a 1-unit `SurfaceLight` outline; picked the `Selection` band over its wash.
- A poster is a readout: no hover, no focus, no pick.
- The briefing shows the pending round; with no pending round it is cleared (empty texts, the hull and flower hidden).
- A game with no element shows its hull only; a game any hull may fly says "Any vessel".

## Text

All authored: the per-game short line (`SO_Game.ShortDescription`, table `Tools/Build/card_short_lines.json`, 48
characters at most); `ArcadeGameBrief.detailLine`, `hullLine`, `elementLine`, `anyHullName`, `elementNames`;
"This Maelstrom deals"; `MaelstromPoolListView.summaryFormat` ("{dealt} of {total} games, drawn at random");
"A different game every round."; `winTargetLine` ("First domain to {points} points wins"); the hub's "Next round",
"You fly", "Element"; `hubCaption` ("The round starts as soon as every pilot is ready. No timer.").
While the party is held (at least one pilot ready, at least one not) the caption reads `hubWaitingOn`
("Waiting on: {names}", names joined by `hubWaitingOnSeparator`), from the replicated ready flags; an optional
`WaitingOnText` line takes it instead when the scene has one (2026-12-11, round.party hole: no timer, so name who holds it).
After a pilot has been ready for `MaelstromDataSO.StartWithoutThemSeconds` (60 s) while someone is not, the HOST
alone sees `hubStartWithout` ("Start without them"): the scene's `startWithoutButton`, or a copy of the Ready button
made beside it (above it when nothing lays the row out). Pressing it launches the round; the AI flies each unready
pilot's seat for that game (2026-12-11, round.party hole: the host decides, no timer).

## Icons

The element is the HUD's flower (`KitElementFlower`). The hull is `SO_Vessel.IconActive`. No new icon.

## Motion

The rows rise with the window (`KitEntrance` Rise). No new motion, no new sound slot.

## Devices

- PC: 1920x1080 as drawn.
- Phone: the PC UI scaled by the canvas. Upright, the wall narrows its posters to three a row in the column
  and the card goes under it.
- iPad: the PC UI scaled by the canvas. No tablet layout.
- Gamepad: the Games chips and DEAL AGAIN are Buttons with automatic navigation; the posters take no focus.

## Literals

| Literal | Count | Token |
|---|---|---|
| #00D4FF | - | Selection |
| #434C89 | - | SurfaceLight |
| #E6E9FF | - | TextLight |
| #747BAD | - | NeutralLightest |
| #222645 | - | SurfaceDark |
| #00041F | - | SurfaceVeryDark |

## Questions

- **Q1.** The focused poster. Board: one poster has a Jade outline. Meanwhile: none; a poster cannot be picked, so an
  outline would promise a choice.
- **Q2.** "Fly it now" in the hub preview. Board: a Y button on the preview. Meanwhile: the preview keeps "Tap to
  play", which Shombith says does not work; that fault is not diagnosed (it needs what happens when it is pressed).
- **Q3.** The Y keycap on DEAL AGAIN and the A on START. Board: drawn. Meanwhile: START has its prompt as on the Arcade
  window; DEAL AGAIN is the kit's small button with no keycap.

## Build map

| Change | File | Where | Shared? |
|---|---|---|---|
| `ShortDescription` on `SO_Game`, written into 86 cards | `SO_Game.cs`, `Tools/Build/author_card_short_lines.py`, `card_short_lines.json` | code, generator | the same field and table as Shombith's open PR 2356 |
| `ArcadeGameBrief` | `Assets/_Scripts/UI/View/ArcadeLaunch/` | code | - |
| poster, wall, Games in the card, deal line | `Tools/Build/author_menu_configure.py` -> the two prefabs | generator | Menu_Main (the configure window) |
| a set with no chip falls back to the first chip | `MaelstromLaunchPanel.cs` | code | - |
| briefing under the preview, column moved down | `Tools/Build/author_maelstrom_ui.py` -> `Maelstrom.unity`, `MaelstromSceneView.cs` | generator, code | the Maelstrom scene only |

## Differs from the board

- **Short lines** are the 48-character lines of the PR 2356 table, not the longer drafts on the boards.
- **Intensity** is the signal sign, as on the Arcade window (the board draws 1 2 3 4).
- **The format line** under the wall is the race target only; "6 pilots, AI fill the open seats" is not written.
- **Four seats** are drawn large; more share the row as on the Arcade window.
- **The hub's top-right pills** (game pool, round, leading) and the round cards are as they were.
- **The proof is a simulation** drawn offline from the prefab and scene files; Unity has not opened this build.
