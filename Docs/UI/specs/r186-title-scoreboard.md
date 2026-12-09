# Spec r186-title-scoreboard: every pilot's title card on the end-of-match scoreboard

Board: R186Score.dc.html ("Rev 186 - 3 Scoreboard: each pilot's card turns to their match title", Frogma v2, Profile Cards tab), version 186
Status: built for review (Rev 186 was published 2026-12-09 "awaiting approval"; Shombith then asked for one thread per screen, read as the go to build each). The PR is the approval; Q1-Q5 open, the build follows each "Meanwhile"
Allowed overrides: 0
Generators: Tools/Build/author_ingame_hud.py
Extracted with: frogma_to_unity.py extract, finished by hand from the board and its generator (`Docs/MenuRedesignB/rounds/r186_title_screens.py` b_score)

Built: the arcade and arena scoreboard (GameCanvas's Scoreboard, `ScoreboardPanel.prefab`) shows every pilot's title
card in finishing order, the winner's bigger, each flipping in to the title the pilot earned this match, with the place
and score above and what earned it and how often under it. It replaces the ladder (and the versus layout and the stats
row) whenever the match decided titles; any other match keeps the ladder exactly as before.

## Target

- `Assets/_Prefabs/UI Elements/In Game/ScoreboardPanel.prefab` (new `Titles` layer) and the new
  `ScoreboardTitleColumn.prefab`, both written by `Tools/Build/author_ingame_hud.py`.
- `GameCanvas.prefab`: one new field on the Scoreboard (`titleCards`), wired by the same generator. GameCanvas is in
  every mode; the layer only shows when `MatchTitles` has this match's awards (arcade and arena), so other modes are
  unchanged.
- **Not here**: the card itself (`TitleCardView`, the "Design match titles system" thread), the title pick
  (`MatchTitles`), TITLE_DATA, the streak reward.

## Regions

Top to bottom, unchanged above and below: the mode line, the banner ("Ruby victory"), its rule; then the Titles layer
(1800 x 774, from 186 under the top to just above the lowered buttons) holding one column per pilot; then the buttons (Main menu
on Y, Play again on A), which move down 190 units while the cards show (top 974) so the cards get the board's size.

## Components

| Board | Unity | Notes |
|---|---|---|
| "1st  2:41.07  +0.00" above a card | `ScoreboardTitleColumn.placeText`, `.scoreText` | place in the pilot's team colour (Label), score in Data; 30 for the winner, 24 for the rest |
| the card, turned to the match title | `TitleCardView` on `ScoreboardTitleColumn.cardHost` | shared card from the titles thread; Banner = the award's title, Trackers = this match's numbers |
| "Longest drift, 6.9 s" | `ScoreboardTitleColumn.reasonText` | Body, TextLight |
| "12th time: Rare" / "First time" | `ScoreboardTitleColumn.countText` | BodySmall, NeutralLightest; authored `countLine` / `firstTimeLine` |
| the row (winner 400, others 340) | `ScoreboardTitleCards` | sizes at run time: winner 1.18x, aspect 1.62, 36 gap, max 340; fits 1 to 9 pilots |
| Main menu (Y), Play again (A) | existing `Sb/MainMenu`, `Sb/PlayAgain` | unchanged; the generator now writes Main menu / Leave lobby on Y as PR 2532 left the prefab (it had drifted) |

## States

- No titles for this match (or any pilot on the board missing one): the layer is hidden, the ladder / versus show.
- Titles decided after the board opened (a guest's report lands late): the row is drawn then (`MatchTitles.Decided`).
- The local pilot: the card's own "You" mark (`TitleCardData.IsYou`).
- An AI pilot: the card's AI tag (`TitleCardData.IsAI`); its count line is "First time" or empty (AI titles are never saved).

## Text

All authored on `ScoreboardTitleCards` in the prefab: `places` (1st ... 9th), `ordinalEndings` (th st nd rd),
`firstTimeLine` ("First time"), `countLine` ("{ordinal} time: {rarity}"), `rarityNames` (Common Rare Epic Legendary).
The reason line comes from the title's own authored template in the title catalog.

## Icons

None new; the card draws its own.

## Motion

Each card turns from edge-on (90 degrees about y) to face-on over 0.7 s, OutQuint, the winner first at 1.05 s, then
one every 0.25 s in finishing order (the board's `flipin`, .8 s + rank x .25 s). No sound slot added.

## Devices

- PC: 1920x1080, the layer 1800 x 774; four pilots get the board's 401 / 340 cards; six get 309 / 262.
- Phone: the PC UI scaled by the canvas (match-height). Nine pilots shrink to about 165 units, under the card's
  170-unit small form (the card draws it).
- iPad: the PC UI scaled by the canvas. No tablet layout.
- Gamepad: no new selectable; the buttons keep their order and pad keys.

## Literals

| Literal | Count | Token |
|---|---|---|
| #E6E9FF | - | TextLight (score, reason) |
| #B9C0EE | - | Q1: no token; NeutralLightest meanwhile (count line) |
| team colours | - | the worn colour set's domain UI colour (`ThemeManagerData.GetDomainUIColor`), the place |
| every card colour | - | the card's own (titles thread) |

## Questions

- **Q1.** The count line's tint. Board: #B9C0EE, which has no token. Meanwhile: NeutralLightest.
- **Q2.** The gap to the winner. Board: "+7.83" beside the score. The scoring rule does not hand the scoreboard a gap. Meanwhile:
  no gap; the score alone.
- **Q3.** Arena (teams). Board: only a free-for-all Skim Race is drawn. Meanwhile: one row in finishing order, the place
  in the team's colour; no team heads.
- **Q4.** The count line for other players. Board: "88th time: Epic" under every card, but their TITLE_DATA is not readable from this client. Meanwhile: whatever
  count the award carries; empty when it carries none.
- **Q5.** The pick. Board: Rev 186 was published "awaiting approval". Meanwhile: built as drawn; the PR waits for the yes.

## Build map

| Change | File | Where | Shared? |
|---|---|---|---|
| `ScoreboardTitleCards` (layer, layout, words) | `Assets/_Scripts/UI/ScoreboardTitleCards.cs` (+ `.Card.cs`) | code | - |
| `ScoreboardTitleColumn` (one pilot, the flip) | `Assets/_Scripts/UI/ScoreboardTitleColumn.cs` | code | - |
| `Scoreboard.titleCards`, shown after the results, hidden with the board | `Assets/_Scripts/UI/Scoreboard.cs` | code | every mode's scoreboard |
| `Titles` layer (lowers `Buttons` while shown), `ScoreboardTitleColumn.prefab`, the Scoreboard's field, Main menu / Leave lobby on Y | `Tools/Build/author_ingame_hud.py` -> `ScoreboardPanel.prefab`, `ScoreboardTitleColumn.prefab`, `GameCanvas.prefab` | generator | GameCanvas (every mode) |
| tests | `Assets/_Scripts/Tests/Editor/ScoreboardTitleCardsTests.cs` | code | - |

## Differs from the board

- **The header stays the game's** (mode line, banner, rule at the top, centred); the board's left-aligned "Kestrel wins"
  and its line under it are not built. The buttons sit centred, lowered to 974, not at the board's right edge.
- **No gap to the winner** (Q2).
- **The banner** keeps the game's "{domain} victory" line, not the board's "Kestrel wins".
- **The sea art** behind the board (the mode's card art) is not drawn; the scoreboard keeps its own lattice sea.
