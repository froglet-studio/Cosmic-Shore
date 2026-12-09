# Match titles in Unity: the foundation API

The shared layer every title screen builds on (Docs/MENU_REDESIGN_B.md 268.12). Design: `TITLE_CODEX.md`, `titles.json`.
The screens (Customize, match intro, scoreboard, Friends and factions, rewards, Home card) live in their own branches
and only call what is listed here.

## Data (`CosmicShore.Titles`, `Assets/_Scripts/Game/Titles/`)

| Type | What it is |
|---|---|
| `TitleRarity` | Common 0, Rare 1, Epic 2, Legendary 3 |
| `TitleFamily` | Victory 0, Flight 1, Combat 2, Builder 3, Collector 4, Spirit 5 |
| `TitleRef { Key, Rarity }` | one title at one rarity. Keys: match titles `"mvp"`, `"jouster"`; ladders `"ladder.joust"`; per-vessel ladders `"ladder.hull.Manta"`. `ToString()` / `Parse()` give `"mvp@2"` |
| `TitleCatalogSO.Load()` | `Assets/Resources/Titles/TitleCatalog.asset`, written by `Tools/Build/author_title_catalog.py` from `titles.json` (it keeps words someone edited in the asset). `Describe(TitleRef)` gives the name at that rarity (Legendary match titles are "Unbroken ..."), the family, `IsLadder`, the rarity's name. `Count` = 33 titles to earn |
| `MatchTitles.Decided` / `.Last` | every pilot's title at the end of an arcade or arena match, on every peer (`MatchTitleAward { PlayerName, UgsPlayerId, IsAI, Domain, Rank, Title, Value, IsMvp, TimesEarned }`). The local player's award carries its rarity and times earned with this match counted; others show Common and 0 (unknown). `TryGetFor(name)` |
| `MatchTitlePicker.Pick` | the rules, pure: MVP; Photo Finish; the widest lead over the match's average above each floor, one per pilot, ties to the higher place; then Scenic Route, Wingman, First Flight, Never Quit, Busy Hands |
| `TitleDataService` | `Current` (TITLE_DATA as the server answered), `Earned` (every held title once at its best rarity: match titles and ladders), `Held(key)`, `Changed`, `NewlyEarned` (what a match newly earned: rarity steps, Unbroken, omni paid), `RefreshAsync()`, `Recompute()` |
| `TitleProgress` | the rarity rules, pure (1 / 10 / 50 / Unbroken), ladder values from HANGAR_DATA, PLAYER_PROFILE and TITLE_DATA |

Not yet fed to the picker: Long Drifter, Afterburner, Clean Line (vessel telemetry is not synced), Never Quit (no mode
keeps a score at the half), First Flight for other players.

## Storage

- **TITLE_DATA** (Cloud Save, protected, written only by `Tools/UGS/CloudCode/titles.js`): counts per match title, the
  ten-in-a-row run, Unbroken, the omni the streak paid. The streak pays 5 omni once per title into economy.js's wallet
  under reward id `title-unbroken:<key>`. **Not deployed**: `TitleReportGate.Enabled = false` until Shombith approves the
  backend; titles are still picked and shown on every peer meanwhile.
- **PLAYER_PROFILE.Identity.Display** (`ProfileDisplay { Banner, Badges, Theme, Trackers }`, title keys, at most 3 badges
  and 3 trackers; `Theme` a family name in lower case, empty = the banner's family). Write with
  `PlayerDataService.SetTitleDisplay(display)`.
- **In a match**: `Player.NetTitleCard` (owner-written, the compact card); read with `player.TryGetTitleCard(out card)`.

## Card (`CosmicShore.UI`, `Assets/_Scripts/UI/Titles/`)

| Type | Use |
|---|---|
| `TitleCardData` | what a card shows: `PilotId, Callsign, PilotName, AvatarId, Domain, Vessel, Banner, Badges[<=3], Trackers[<=3] (TitleTracker Label/Value), HasTheme/Theme, IsYou, IsAI`, optional `Avatar`/`Hull` sprites. `ForLocalPlayer()`, `ForLocalPlayer(ProfileDisplay draft)` (unsaved picks), `Plain(name, domain, vessel, isAI)`, `ToCompact()` / `TryFromCompact()` (at most 480 bytes, for presence and the match) |
| `TitleCardView` | card A on the Depth ground. Add to any RectTransform; `Show(in TitleCardData)`, `Clear()`. Under 170 px wide it is the small card |
| `TitleCardFrame` | the frame alone (halo, rarity band, Depth ground and rarity effect) at any rect, landscape too: `Show(rarity, haloFamily)`, `SetShape(halo, cut, band, textTop)` |
| `TitleBadgeView` | one title as a badge: `Show(TitleRef)` (monogram until titles have glyphs) |
| `TitleLineView` | one-line title in its family's type and colour, fitted: `Show(TitleRef)` |
| `TitleCardStyleSO` | `Resources/Titles/TitleCardStyle`: material (`CosmicShore/UI/TitleCard`), fonts, family types, art lists, words |
| `TitleCardColors` | rim, face, tip and halo colours, all from the worn colour set |
