# Spec episodes-window: Home's Episodes card and the Episodes window

Board: none. Not drawn on Frogma: built in the look of the What's New window (Rev 121 C) and Home's docked cards (RTide C), both picked
Status: in PR, awaiting Shombith's look (asked for 2026-12-22: "a proper way to show the episodes are coming in the game")
Allowed overrides: 0
Generators: Tools/Build/author_menu_home.py

## Target

Menu_Main: a third docked card under the pilot chip (`HomeEpisodesCard` with `HomeDockCard`) and the window it opens
(`EpisodesModal`, modal type `EPISODES = 24`), built in code by `ScreenSwitcher.EnsureEpisodesModal`. Every word and the
picture is `Assets/Resources/UpcomingEpisodes.asset` (`UpcomingEpisodesSO`).

## Regions

The card: 420 x 56 folded, 112 open, under the quest chain. The window: 1500 x 700 at (210, 190) of 1920 x 1080, the
picture on its left (698 wide), the words on its right, Close at the foot right.

## Components

| Component | Role | Token(s) | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| Home card | opens the window | as the Tide card (`dock_card`) | Label, DataSmall, Body, BodySmall | 10 between cards | 14 | `author_menu_home.py` |
| window plate | ground | Popup .96, edge Outline | - | 48 inside | - | `EpisodesModal.Build` |
| part row | what an episode brings | title Light, line Sub, rule Outline | 20 / 16 | 46 tall | - | `EpisodesModal.BuildPart` |
| button "Close" | quiet, B | `VoyageKit.Quiet` | button 18 | 200 x 56 | 10 | `VoyageKit.Quiet` |

## States

| State | Looks like | Rule |
|---|---|---|
| rest | the card folded: "Episodes", "Coming soon" | `HomeDockCard` |
| hover / focus | the card opens, its edge in the Selection token | `HomeDockCard` |
| pressed | the window opens, Close focused | `HomeEpisodesCard.Open` |
| disabled | the card is hidden: `show` off, no words asset, or the browser Toybox | `EpisodesRules.ShowsCard` |
| holding tokens | "You have 3 tokens ready."; holding none shows nothing | `EpisodesRules.Holding` |

## Text

All `UpcomingEpisodesSO` fields. No price, no date and no link to a store: none of the three is this window's to say.
The next episode's name has a field (`nextEpisode`), empty until there is one.

## Icons

None. The keycap is the kit's.

## Motion

The window's own open and the card's fold. No idle motion.

## Devices

- PC: the layout above, fitted evenly to other sizes.
- Phone: upright, the picture stands over the words and the words are 1.4 times larger. A tap on the card opens the window.
- iPad: as PC, or as the phone when held upright.
- Gamepad: Home's focus reaches the card, A opens it, B or A closes the window.

## Literals

None: every colour is a token of the kit.

## Questions

Q1. Which picture? Board: none. Meanwhile: the pilot Jorish's own scene, already in the game (`Resources/Pilots/Scenes`).

## Build map

| Change | File | Kind | Shared? |
|---|---|---|---|
| the card | `Tools/Build/author_menu_home.py`, `Menu_Main.unity`, `HomeEpisodesCard.cs` | generator, scene, code | Menu_Main only |
| the window | `EpisodesModal.cs`, `EpisodesRules.cs`, `ScreenSwitcher.Episodes.cs` | code (built at start) | Menu_Main only |
| the words | `UpcomingEpisodesSO.cs`, `Assets/Resources/UpcomingEpisodes.asset` | data | - |
| tests | `EpisodesRulesTests.cs` | edit-mode | - |

## Differs from the board

There is no board. The tokens held come from `EpisodeTokenService.TokenBalance`; the window never writes them.
