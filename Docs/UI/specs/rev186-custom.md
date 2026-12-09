# Spec rev186-custom: Rev 186 Custom - Profile > Customize, the title card and its picks

Board: R186Custom.dc.html on Frogma (https://claude.ai/artifact/BBY7FtynauUCWruasaYcCq), tab Profile Cards, read 2026-12-09 (repo copy on branch claude/project-thread-7shmu9)
Status: draft, built in PR (the card is Rev 182 A with Rev 184 A and Rev 185 B, picked by Shombith 2026-12-09; Rev 186 is the screens round built from it, Docs/MENU_REDESIGN_B.md section 268.11)
Allowed overrides: 0
Generators: Tools/Build/author_menu_profile.py

## Target

`ProfileView.prefab` (Assets/_Prefabs/UI Elements/Main Menu Screens/Profile/), written by `author_menu_profile.py`: a third
header tab, CUSTOMIZE, beside RECORD and COLOUR SETS, and its page `Customise`. Code: `ProfileCustomisePanel` (the page),
`ProfileTitleRowView` (a list row), `ProfileCardDraft` (the picks being edited, plain C#, tested),
`ProfileCustomiseSource` (every call into the title foundation), `ProfileColorSetsPanel` (owns the three tabs now: a
`Page` enum in place of its bool), `ProfileRecordWindow.OpenPilotPicker` (the pilot slot's target). The card and the
title lines are the title foundation's `TitleCardView` and `TitleLineView` (Docs/Titles/UNITY_API.md, PR #2655); this
build never draws a second card.

## Regions

1. Header (existing): Profile / Your pilot, the tabs with LB / RB, now three: Record, Colour sets, Customize.
2. The card, left: the player's title card at 400 x 648 (`CardMount`, a TitleCardView), and under it "This is what
   Friends, your faction and the match intro see".
3. The slots, middle: five KitTiles, 620 x 84 on a 96 pitch: Banner title, Badges, Theme, Pilot and vessel, Trackers;
   each with its word, its value and CHANGE. A line under them on the trackers. RESET and SAVE at the foot.
4. Your titles, right: the heading, "{earned} of {total} earned  ·  {hint}", All / Common / Rare / Epic / Legendary
   filters with counts, and the scrolling list, rarest first.

## Components

| Component | Role | Token(s) | Type role | Spacing | Sliver | Unity |
|---|---|---|---|---|---|---|
| Customize tab | third header tab | NeutralLightest / ControlActive underline | button | after Colour sets, +36 | no | KitTextTab Tabs/CustomiseTab |
| card | the player's card | the colour set's (foundation) | - | 400 x 648 at 58,176 page | - | TitleCardView on CardMount |
| slot | a pick | SurfaceVeryDark fill, SurfaceDark border, ControlActive selected | label word, CHANGE | 620 x 84, pitch 96 | 10 | KitTile Slot{Banner,Badges,Theme,Pilot,Trackers} |
| banner value | a title in its type | the foundation's | - | 160 in, 48 tall | - | TitleLineView on Line |
| badges value | up to three badges | the foundation's | - | 52 square, gap 18 | - | TitleBadgeView on Badge0-2 |
| theme value | the halo family's name | TextLight | body | 160 in | - | TMP themeText |
| pilot value | pilot and vessel | TextLight | body | 160 in | - | TMP, pilotTemplate |
| tracker chip | label and number | SurfaceBlack fill, SurfaceDark line, NeutralLightest label, TextLight value | label, data | 112 x 60, gap 8 | 10 | Chip0-2 |
| RESET | put the saved picks back | kit Default, outline | button | left of SAVE, 16 gap | kit | KitButton CustomiseReset |
| SAVE | write the picks | kit Cta | button | 260 wide | kit | KitButton CustomiseSave |
| filter | rarity filter with count | NeutralLightest / ControlActive underline | label | width of "LEGENDARY 99", gap 8 | no | KitTextTab Filter{All,...} |
| title row | an earned title | KitTile; pips NeutralLightest line, TextLight lit | title line, label | 540 x 64, gap 8 | 10 | ProfileTitleRowView template: TitleBadgeView 44, TitleLineView |

## States

- Rest: slots and rows framed; the open slot (Banner on opening) selected (ControlActive ring).
- Hover / focus: the kit's focus ring on every slot, row, filter, tab and button.
- Pressed: a slot opens (its ring moves, the list's hint changes); a row picks for the open slot and shows "On the card".
- Disabled: RESET and SAVE while the draft equals the saved picks.
- A tracker chip with no tracker hides; a badge or line with no title hides.

## Text

Every word is a serialized field or authored in the prefab: the five slot words, CHANGE, the seen line, the trackers
line, Your titles, the sub template, the five hints, filter names and template, rarity names, Lifetime / Match title,
the rarity line template, "On the card", the pilot template. Titles' names are the Title Codex's (foundation).

## Icons

None of the page's own. Badges in the slot and on every row are the foundation's TitleBadgeView (a monogram until titles have glyphs).

## Motion

The card mount rises with the page (KitEntrance Rise). The card's own motion (rarity effects) is the foundation's.

## Devices

- PC: 1920 x 1080 as drawn; mouse on every slot, row, filter and button.
- Phone: the canvas's match-height scale; the list scrolls; nothing under 44 px to press (rows 64, slots 84).
- iPad: as PC, scaled.
- Gamepad: LB / RB step Record, Colour sets, Customize; opening the page selects the Banner slot; pressing a slot moves
  focus to the first title; automatic navigation over slots, filters, rows and the buttons.

## Literals

| Literal | Count | Token |
|---|---|---|
| #E6E9FF | - | TextLight (web text) |
| #747BAD | - | NeutralLightest (web text-soft) |
| #434C89 | - | SurfaceLight / SurfaceDark lines (kit frame) |
| #00041F | - | SurfaceVeryDark (web ground) |
| #00010A | - | SurfaceBlack (web ground-deep) |
| #00D4FF | - | ControlActive (web control, selection) |
| #99FF80 | - | Cta (web cta) |

The card's colours (the rarity faces, grounds, glows and family halos) are the colour set's, drawn by the foundation's
TitleCardView, not by this page.

## Questions

Q1. What does CHANGE on Badges, Theme and Trackers open?
Board: every slot says CHANGE; only the banner's behaviour is drawn ("press one to set it as the banner").
Meanwhile: one list does every pick: the pressed slot becomes the open slot, the hint says what a press does, and a
press sets the banner or the theme, or adds or takes off a badge or a tracker (three each, a full row drops its oldest).

Q2. Badge glyphs.
Board: an icon in each badge square.
Meanwhile: the foundation's TitleBadgeView draws a monogram until titles have glyphs.

Q3. The theme swatches.
Board: a theme name ("Lance") and six family swatches.
Meanwhile: the theme is a family (ProfileDisplay.Theme, lower case); pressing a title in the Theme slot wears its
family, and the slot shows the family's name. No swatches.

Q4. Pilot and vessel.
Board: "Delmira · Squirrel" with CHANGE.
Meanwhile: CHANGE goes to the Record tab and opens the favourite-pilot picker that already owns that choice.

Q5. The header.
Board: "Profile / Kestrel" and a BACK at the right.
Meanwhile: the built header is kept ("Your pilot", BACK and MY REPLAYS); only the third tab is added.

## Build map

| Change | File | Kind | Shared? |
|---|---|---|---|
| third tab, the Customise page, its rows | Tools/Build/author_menu_profile.py -> ProfileView.prefab | prefab | Profile only (Menu_Main's one instance) |
| three pages instead of two | Assets/_Scripts/UI/Views/ProfileColorSetsPanel.cs | code | Profile only |
| the page | ProfileCustomisePanel.cs, ProfileTitleRowView.cs, ProfileCardDraft.cs, ProfileCustomiseSource.cs | code | new |
| pilot picker from outside | ProfileRecordWindow.cs (OpenPilotPicker) | code | Profile only |
| sweep_node restored | Tools/Build/author_menu_configure.py | generator | profile and ark generators called a deleted helper |

## Differs from the board

- The header keeps the built Profile's words and buttons (Q5).
- x is the board's less 32 (the Profile's 40 margin against the board's 72); y is the board's less 84 (page-local).
- Badges are monograms; no theme swatches (Q2, Q3).
- The list scrolls; the board shows ten rows.
- The sheet `Docs/Look/rev186-custom_2026-12-09.jpg` is an offline simulation drawn from the generator's rects with the
  board's sample data, not a Unity render; the card there is cropped from the board (in the game it is TitleCardView).
