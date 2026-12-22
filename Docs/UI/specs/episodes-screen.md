# Spec episodes-screen: the Episodes screen inside the Voyages window

Board: Frogma v2, tab Episodes, Rev 191 A, "The Ark arrives" (`Docs/MenuRedesignB/board/R191A.dc.html`)
Status: in PR. Picked by Shombith 2026-12-22, with its place: "I like A, but it should be inside a Voyages screen."
Allowed overrides: 0
Generators: none

## Target

Menu_Main, the Voyages window. An "Episodes" button on the quay (`VoyageBoard`) opens a screen of its own over the whole
window (`VoyageEpisodesPage`). Both are built in code with the board. Every word and picture is
`Assets/Resources/UpcomingEpisodes.asset` (`UpcomingEpisodesSO`). Nothing is on Home and nothing is in a match.

## Regions

The button: 220 x 44 at the right of the steps row; at the window's foot, centred, where that row is under 1290 wide.
The screen, of 1920 x 1080: the sea covers it, the Ark is 1440 wide with its centre 330 right of and 90 above the
middle, the words stand from (112, 104) at the bottom left, 640 wide, Back is 60 in from the top right.

## Components

| Component | Role | Token(s) | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| button "Episodes" | opens the screen | `VoyageKit.Quiet` | button 15 | 220 x 44 | 10 | `VoyageBoard.BuildEpisodes` |
| ground | takes the presses meant for the quay (the sea hides it) | none (clear) | - | full | - | `VoyageEpisodesPage` |
| sea, Ark | the picture | the sprites' own colours | - | see Regions | - | `VoyageKit.CoverBox`, `Picture` |
| title, line | the words | Light | 62 / 25 | 18 between | - | `VoyageKit.Text` |
| button "Back" | quiet, B | `VoyageKit.Quiet` | button 18 | 180 x 56 | 10 | `VoyageKit.Quiet` |

## States

| State | Looks like | Rule |
|---|---|---|
| rest | the quay, with the button | `VoyageBoard.ShowPage` (the HyperSea step only) |
| pressed | the screen opens, Back focused | `VoyageBoard.OpenEpisodes` |
| back | Back or B returns to the quay, the button focused; B again closes the window | `ModalWindowManager.BackInside` |
| disabled | no button: `show` off, no words asset, or the browser Toybox | `EpisodesRules.Shows` |

## Text

All `UpcomingEpisodesSO` fields. No price, no date and no link to a store. The next episode's name has a field
(`nextEpisode`), empty until there is one.

## Icons

None. The keycap is the kit's.

## Motion

The Ark flies in from the far right over 2.8 s, slowing as it nears, then drifts by up to 16 units. The words fade in on
its way. The sea grows and shrinks by 3% over 40 s. All unscaled.

## Devices

- PC: the layout above, fitted evenly to other sizes.
- Phone: upright, the Ark over the words, the words larger (76 / 36).
- iPad: as PC, or as the phone when held upright.
- Gamepad: focus reaches the button, A opens it, B goes back. LB / RB do not slide the hub while it is open.

## Literals

None: every colour is a token of the kit or the picture's own.

## Questions

None open.

## Build map

| Change | File | Kind | Shared? |
|---|---|---|---|
| the button, opening and closing | `VoyageBoard.cs` | code | Menu_Main only |
| the screen | `VoyageEpisodesPage.cs`, `EpisodesRules.cs` | code | Menu_Main only |
| B inside a window | `ModalWindowManager.BackInside` | code | every window; unset everywhere else |
| words and pictures | `UpcomingEpisodesSO.cs`, `UpcomingEpisodes.asset`, `ark_arriving.png` | data | - |
| tests | `EpisodesRulesTests.cs` | edit-mode | - |

## Differs from the board

The board draws A over Home and passing through a match; both are left out on Shombith's word. The Ark is a still
rendered from the game's round Ark model (`ArkRound.fbx`), so it moves as a picture and its parts do not turn.
