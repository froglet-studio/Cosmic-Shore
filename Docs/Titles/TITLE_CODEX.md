# The Title Codex

Match titles, lifetime titles and the 10-in-a-row reward (Shombith, 2026-12-08). **Design only: nothing is built.**
The codex page: **Title Codex**, https://claude.ai/artifact/UgBjNkBR18Cp4sKYKbUi5m (built by `Docs/Titles/build_codex.py`
from `Docs/Titles/titles.json` and `codex_page.html`). The screens that use titles are Frogma v2 Rev 175-179 (`Docs/MENU_REDESIGN_B.md` section 268). Data:
`Docs/Titles/titles.json`, written with the boards by `Docs/MenuRedesignB/rounds/r174_titles.py` (edit the generator,
not this table, and regenerate both).

## The rules

- **Every pilot leaves every arcade and arena match with one match title.** The winner is MVP (a team game: the best
  score on the winning team). Then each title goes to the pilot who led its stat by the widest margin over the match's
  average, one title per pilot. A pilot who led nothing takes a Spirit title (Scenic Route, Never Quit, Wingman, Busy
  Hands, First Flight), so the worst performer still gets one.
- **The host picks once** and every player sees the same titles. The host already sends every score in the match end
  report (`MatchReporter`, Cloud Code `Tools/UGS/CloudCode/match-report.js`); the titles ride in the same report, and
  the server compares players' reports as it does for scores.
- **A match title's frame grows with how often you earned it:** once Common, 10 times Rare, 50 times Epic.
- **Ten finished matches running with the same title** make it **Unbroken &lt;title&gt;** (Legendary) and pay
  **5 omni crystals**, shown in the reward cards (Rev 173 C, PR 2649, `RewardCardsQueue.Enqueue`). The server pays
  (economy.js), never the game: it is currency. It pays **once per title** (Shombith, 2026-12-09).
- **Lifetime titles** are ladders the server checks after each match, four steps Common to Legendary, kept for good.
- **Display:** a banner title (it sets the profile card's theme unless you pick another), two badges, a theme, a
  pilot and a vessel, picked in Profile > Customize and saved in `PLAYER_PROFILE.Identity`. Friends, your faction, the
  match intro and the scoreboard read it.
- AI pilots get titles on screen and nothing on the server. A human's matches against AI only count toward the ladders.

## Rarities: how to get each

Every title shows at one of four rarities, told by the frame and pips, never by colour (Shombith, 2026-12-09: "all
common, epic etc classifications and how do I get them"). The codex page lists all 132 title-and-rarity rows with the
exact way to get each.

| Rarity | Frame | A match title | A lifetime title |
|---|---|---|---|
| Common | one thin dim line, one pip | earn it once: lead its stat in a finished arcade or arena match and reach its floor | the ladder's first step (50 jousts) |
| Rare | a brighter, thicker line, two pips | earn the same title 10 times | the second step (250 jousts) |
| Epic | the bright line plus an inner line, three pips | earn it 50 times | the third step (500 jousts) |
| Legendary | white line, inner line, outer ring, slow sheen, four pips | earn it in 10 finished matches running: Unbroken &lt;title&gt;, pays 5 omni crystals once per title | the top step (1,000 jousts: Master Squirrel Jouster) |

Counts: 33 Common, 33 Rare, 33 Epic (25 match titles + 8 ladder steps each), 58 Legendary (8 ladder tops + 25 Unbroken).

## Families: the look

A title is its icon, its background, its text style and its frame. The family decides the first three and the profile
card theme it unlocks; how often (or how high on its ladder) decides the frame. Rarity is told without colour (the
reward cards' frames and pips). The theme glows are palette light steps used as decoration (design feedback queue #21).

| Family | Theme | Background | Text style | Glow |
|---|---|---|---|---|
| Victory | Crown | rays from the crown | Plate | `gold-84` #FFBC5D |
| Flight | Slipstream | long wakes | Slant | `jade-84` #15E8DC |
| Combat | Lance | crossed lances | Stamp | `fire-68` #FE5645 |
| Builder | Lattice | a prism lattice | Outline | `blue-60` #566DFE |
| Collector | Facet | crystal facets | Spaced | `blue-84` #B9C9FA |
| Spirit | Lantern | soft lanterns | Soft | `ruby` #C800C3 |

## Match titles

Counted: **yes** = the stat is counted today; **sync** = counted on each pilot's own machine (`VesselTelemetry`) but not
sent to the host; **new** = counted nowhere yet.

| Title | Family | Earned by | Stat | Counted |
|---|---|---|---|---|
| MVP | Victory | First place. In a team game, the best score on the winning team | `Final scores (the match end report)` | yes |
| Photo Finish | Victory | Second place, within 2% of the winner | `Final scores` | yes |
| Long Drifter | Flight | The longest single drift of the match | `VesselTelemetry.MaxDriftTime` | sync |
| Afterburner | Flight | The longest unbroken boost | `VesselTelemetry.MaxBoostTime` | sync |
| Close Shave | Flight | The most skims past other vessels | `IRoundStats.SkimmerShipCollisions` | yes |
| Needle Threader | Flight | The most switches threaded | `IRoundStats.SwitchesThreaded` | yes |
| Clean Line | Flight | The longest run without a scrape | `SquirrelVesselTelemetry.MaxCleanStreak` | sync |
| Jouster | Combat | The most jousts won | `IRoundStats.JoustCollisions` | yes |
| Sharpshooter | Combat | The most shots and missiles that hit | `BulletHitsLanded + MissileHitsLanded` | yes |
| Petal Taker | Combat | The most petals taken from other pilots | `IRoundStats.PetalsTaken` | yes |
| Wrecker | Combat | The most rival prisms destroyed | `IRoundStats.HostilePrismsDestroyed` | yes |
| Lifeform Hunter | Combat | The most lifeforms taken down | `IRoundStats.LifeformsKilled` | yes |
| Fuse Breaker | Combat | The most fuses beaten | `IRoundStats.FusesBeaten` | yes |
| Architect | Builder | The most volume built | `IRoundStats.VolumeCreated` | yes |
| Prism Thief | Builder | The most prisms stolen | `IRoundStats.PrismStolen` | yes |
| Mender | Builder | The most volume restored | `IRoundStats.VolumeRestored` | yes |
| Goal Getter | Builder | The most goals scored | `IRoundStats.GoalsScored` | yes |
| Crystal Magpie | Collector | The most crystals collected | `IRoundStats.CrystalsCollected` | yes |
| Omni Seeker | Collector | The most omni crystals collected | `IRoundStats.OmniCrystalsCollected` | yes |
| Element Keeper | Collector | The most elemental crystals collected | `IRoundStats.ElementalCrystalsCollected` | yes |
| Scenic Route | Spirit | Last place, and still finished | `Final scores` | yes |
| Never Quit | Spirit | Furthest behind at the half, and still flew to the end | `Score at the half (new)` | new |
| Wingman | Spirit | On the winning team, with no other title | `Final scores` | yes |
| Busy Hands | Spirit | The most time with an ability held | `IRoundStats.*AbilityActiveTime` | yes |
| First Flight | Spirit | Your first match of this game | `MODE_STATS (games played, per mode)` | yes |

## Lifetime ladders

| Counts | Kept in | Counted | Common | Rare | Epic | Legendary |
|---|---|---|---|---|---|---|
| Jousts won in a Squirrel | `HANGAR_DATA Squirrel counter JoustsWon` | yes | Joust Squire (50) | Skilled Jouster (250) | Expert Jouster (500) | Master Squirrel Jouster (1,000) |
| MVP titles earned | `TITLE_DATA (new): earned counts` | new | Contender (10) | Champion (50) | Captain of the Shore (100) | Legend of the Shore (500) |
| Long Drifter titles earned | `TITLE_DATA (new)` | new | Drifter (10) | Slipstreamer (50) | Drift Lord (100) | Drift Sovereign (250) |
| Matches flown in one vessel (each vessel has its own ladder) | `HANGAR_DATA <vessel>.GamesPlayed` | yes | Manta Pilot (25) | Manta Veteran (100) | Manta Ace (250) | Manta Master (500) |
| Prisms damaged, every vessel | `HANGAR_DATA TotalPrismsDamaged (sum)` | yes | Prism Breaker (1,000) | Shatterer (10,000) | Glass Storm (50,000) | Prism Reaper (100,000) |
| Prisms stolen in a Squirrel | `HANGAR_DATA Squirrel counter PrismsStolen` | yes | Pickpocket (100) | Prism Bandit (1,000) | Cat Burglar (5,000) | Master Thief (10,000) |
| Crystals earned, lifetime | `PLAYER_PROFILE Economy.LifetimeCrystalsEarned` | yes | Collector (500) | Hoarder (5,000) | Crystal Baron (25,000) | Crystal Sovereign (100,000) |
| Hours flown, menu flight included | `PLAYER_PROFILE Lifecycle.TotalFlightTimeSeconds` | yes | Cadet (10 hours) | Long Hauler (50 hours) | Deep Sea Voyager (200 hours) | Tide Elder (500 hours) |

The vessel ladder is per vessel (Manta shown; every hull has Pilot 25, Veteran 100, Ace 250, Master 500).

## Storage (proposed)

- **`TITLE_DATA`**, a new Cloud Save record, Authority SERVER (written only by Cloud Code): `Earned` (per title id: count,
  first and last time), `Recent` (the last 10 finished matches' titles), `Streak` (title, count), `Ladders` (step reached
  per ladder), `Unbroken` (titles that reached 10 in a row).
- **`PLAYER_PROFILE.Identity.Display`** (client writes, as it does the name and avatar): `Banner`, `Badges[2]`, `Theme`,
  `Pilot`, `Vessel`.
- Already saved and usable as they are: `HANGAR_DATA` per-vessel `GamesPlayed`, `TotalPrismsDamaged`, counters
  `JoustsWon`, `PrismsStolen`, `PreferredVessel` (most hours flown: the card's default vessel); `PLAYER_PROFILE`
  `Economy.LifetimeCrystalsEarned`, `Lifecycle.TotalFlightTimeSeconds`, `Identity.FavouritePilot`.

Backend work goes through Shombith first (anything POSTED to the live backend).

## Answered (Shombith, 2026-12-09)

1. Matches against AI only count toward the ladders.
2. The ten-in-a-row reward pays once per title; ladders run in big steps (such as 50, 500, 1,000 jousts).
3. Titles come from arcade and arena games only, for now.
4. A title once earned is kept for good.
5. The floors stay as drawn until they are tried in play.
