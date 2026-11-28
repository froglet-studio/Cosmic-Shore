# Menu Redesign B - the mockup board, in git

Every board of the **Menu Redesign B** canvas (https://claude.ai/artifact/W8DBZaW6pu3L28egCjrKo2), every round,
copied here so a parallel session can read the designs from the repo.
The live canvas stays the source: new rounds are published there first, and this copy is refreshed by re-reading the
canvas's `project/` files (Artifact read) into this folder.

- **What a board is:** a `.dc.html` file for the claude.ai Design canvas. It renders inside the canvas (it loads the
  canvas runtime `./support.js`), so open the link above to SEE a board; read the file here to see its layout, words,
  sizes and colours. `canvas.json` is the canvas layout: every board's page (round), position and title.
- **Images are not in this copy.** Boards point at `/_blob/<id>` images in the canvas's asset store (vessel renders,
  card art, avatars, icons). A Claude session on the same account reads one with the Artifact tool
  (`action: read`, the canvas url, `path: <id>`).
- **What was decided:** `Docs/MENU_REDESIGN_B.md` records each round, which option was picked and what was built.
  The pick for a round is the board the doc names, not the last one on its page.

<!-- frogma.py readme: generated below, edit the text above -->

Copied on 2026-11-28 from canvas version `1795908614-5acb` of **Frogma (archive)**: Rev 41 to Rev 148, 479 boards on 18 tabs. The canvas opens on the tab `voyages`. Refresh with `python3 .claude/skills/frogma/frogma.py pull --src <dir the Artifact read saved> --version <v>`.

## Tabs, rounds and boards (newest first)

### Tab: Style Guide  (`style-guide`)

#### Frogma style guide - the rules every screen, board, deck and page follows

- [`SGReadMe.dc.html`](SGReadMe.dc.html) - Style Guide - start here: one look for everything Froglet makes
- [`SGColour.dc.html`](SGColour.dc.html) - Style Guide 1 - Colour: the six families (Garrett's colour chart)
- [`SGChart.dc.html`](SGChart.dc.html) - Style Guide 1b - The colour chart: the wheel, the forbidden band, the shades to choose from
- [`SGThemes.dc.html`](SGThemes.dc.html) - Style Guide 2 - Themes: Deep Sea and Shore, domains as one accent
- [`SGType.dc.html`](SGType.dc.html) - Style Guide 3 - Type and numbers
- [`SGShape.dc.html`](SGShape.dc.html) - Style Guide 4 - Shape, space, layers and the safe area
- [`SGButtons.dc.html`](SGButtons.dc.html) - Style Guide 5 - Buttons and their states
- [`SGWindows.dc.html`](SGWindows.dc.html) - Style Guide 6 - Cards, windows and toasts
- [`SGMotion.dc.html`](SGMotion.dc.html) - Style Guide 7 - Motion
- [`SGChecklist.dc.html`](SGChecklist.dc.html) - Style Guide 9 - The UI checklist and the five screens to fix

#### Play / Ready built in Unity: KitButton Commit, Maelstrom READY + PLAY AGAIN - in PR #1919 (2026-11-12, /frogma-to-unity)

- [`SGDoDont.dc.html`](SGDoDont.dc.html) - Style Guide 8 - Do and don't, from our own screens

### Tab: Menu Redesign  (`menu-redesign`)

#### Start flow

- [`StartSplash.dc.html`](StartSplash.dc.html) - Start - Bootstrap splash
- [`StartRetry.dc.html`](StartRetry.dc.html) - Start - Connection lost (retry)
- [`StartSignIn.dc.html`](StartSignIn.dc.html) - Start - Sign in
- [`StartSignInFailed.dc.html`](StartSignInFailed.dc.html) - Start - Sign-in failed / offline
- [`StartName.dc.html`](StartName.dc.html) - Start - Pilot name
- [`StartNameTaken.dc.html`](StartNameTaken.dc.html) - Start - Pilot name taken
- [`StartAgeGate.dc.html`](StartAgeGate.dc.html) - Start - Privacy: age gate
- [`StartConsent.dc.html`](StartConsent.dc.html) - Start - Privacy: consent
- [`StartLoading.dc.html`](StartLoading.dc.html) - Start - Boot world loading (built)
- [`StartNotes.dc.html`](StartNotes.dc.html) - Start - Notes

#### Item 12 - Ready, pause, connecting

- [`HudReady.dc.html`](HudReady.dc.html) - Item 12 - Ready and countdown - interactive
- [`HudPause.dc.html`](HudPause.dc.html) - Item 12 - Pause
- [`HudConnecting.dc.html`](HudConnecting.dc.html) - Item 12 - Connecting, building the arena

#### Item 12 - Match HUD

- [`HudMatch.dc.html`](HudMatch.dc.html) - Item 12 - Match HUD - interactive (press the feed for a toast, a score to punch it)
- [`HudCardStates.dc.html`](HudCardStates.dc.html) - Item 12 - Ability card states at 2x
- [`HudNotes.dc.html`](HudNotes.dc.html) - Item 12 - In-game HUD - what changes
- [`ArcadeNotes.dc.html`](ArcadeNotes.dc.html) - Item 3 · Arcade · what changes

#### Item 12 - Every vessel's HUD

- [`HudSquirrel.dc.html`](HudSquirrel.dc.html) - Item 12 - Squirrel HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudSparrow.dc.html`](HudSparrow.dc.html) - Item 12 - Sparrow HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudDolphin.dc.html`](HudDolphin.dc.html) - Item 12 - Dolphin HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudScarab.dc.html`](HudScarab.dc.html) - Item 12 - Scarab HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudUrchin.dc.html`](HudUrchin.dc.html) - Item 12 - Urchin HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudManta.dc.html`](HudManta.dc.html) - Item 12 - Manta HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudRhino.dc.html`](HudRhino.dc.html) - Item 12 - Rhino HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudSerpent.dc.html`](HudSerpent.dc.html) - Item 12 - Serpent HUD (its own icons, style-B chrome; 1.5x annotation)
- [`HudButterfly.dc.html`](HudButterfly.dc.html) - Item 12 - Butterfly HUD (its own icons, style-B chrome; 1.5x annotation)

#### Item 12 - End of match, spectating

- [`HudEndReveal.dc.html`](HudEndReveal.dc.html) - Item 12 - Match end reveal
- [`HudScoreboard.dc.html`](HudScoreboard.dc.html) - Item 12 - Scoreboard - interactive (vote to play again)
- [`HudSpectator.dc.html`](HudSpectator.dc.html) - Item 12 - Spectating
- [`MaelstromHub.dc.html`](MaelstromHub.dc.html) - Maelstrom - Hub between rounds
- [`MaelstromStats.dc.html`](MaelstromStats.dc.html) - Maelstrom - Stats (tournament decided)
- [`MaelstromSummary.dc.html`](MaelstromSummary.dc.html) - Maelstrom - Summary
- [`WeeklyLeaderboard.dc.html`](WeeklyLeaderboard.dc.html) - Item 4 · Weekly leaderboard · interactive, revision 2 (podium, live countdown, tabs)
- [`ConfigureNotes.dc.html`](ConfigureNotes.dc.html) - Item 4 · Configure · what changes

#### Item 0 · Component kit

- [`MenuKit.dc.html`](MenuKit.dc.html) - Item 0 · Component kit (approved; reference copy)

#### Menu

- [`HangarNotes.dc.html`](HangarNotes.dc.html) - Item 2 · Hangar · what changes
- [`HomeNotes.dc.html`](HomeNotes.dc.html) - Item 6 · Home · what changes
- [`ProfileNotes.dc.html`](ProfileNotes.dc.html) - Item 5 · Profile · what changes

#### Item 1 · Top nav

- [`Main.dc.html`](Main.dc.html) - Item 1 · Top nav · interactive (click tabs, LT / RT)
- [`TopNavHover.dc.html`](TopNavHover.dc.html) - Item 1 · Top nav · HANGAR active, pointer over ARK
- [`TopNavLocked.dc.html`](TopNavLocked.dc.html) - Item 1 · Top nav · PORT pressed: locked, refused
- [`LeaderboardEmpty.dc.html`](LeaderboardEmpty.dc.html) - Item 4 · Weekly leaderboard · no times yet

#### Item 2 · Hangar

- [`Hangar.dc.html`](Hangar.dc.html) - Item 2 · Hangar · interactive (pick a vessel, unlock, confirm / cancel)
- [`HangarLocked.dc.html`](HangarLocked.dc.html) - Item 2 · Hangar · locked Manta, gamepad focus on its tile
- [`HangarSpend.dc.html`](HangarSpend.dc.html) - Item 2 · Hangar · spend crystals (enough)
- [`HangarShort.dc.html`](HangarShort.dc.html) - Item 2 · Hangar · spend crystals (not enough)
- [`HangarNoArt.dc.html`](HangarNoArt.dc.html) - Item 2 · Hangar · vessel with no preview art or abilities (Scarab)
- [`ArkNotes.dc.html`](ArkNotes.dc.html) - Item 7 · Ark · what changes

#### Item 3 · Arcade + party panel

- [`Arcade.dc.html`](Arcade.dc.html) - Item 3 · Arcade · interactive (party: accept, invite, kick, leave; games: star, pick)
- [`ArcadeSolo.dc.html`](ArcadeSolo.dc.html) - Item 3 · Arcade · solo, friends online, gamepad focus on a card
- [`ArcadeNoFriends.dc.html`](ArcadeNoFriends.dc.html) - Item 3 · Arcade · solo, no friends online
- [`ArcadePicks.dc.html`](ArcadePicks.dc.html) - Item 3 · Arcade · favourites, party picks, locked look (illustration)
- [`ModesNotes.dc.html`](ModesNotes.dc.html) - Item 8 · Arena, Toy Box, Mission, Toy configure · what changes

#### Item 4 · Game configure + weekly leaderboard

- [`Configure.dc.html`](Configure.dc.html) - Item 4 · Configure · interactive, revision 2 (fuller tree, motion: intensity, domain, + AI, fly the preview, Start)
- [`ConfigureArena.dc.html`](ConfigureArena.dc.html) - Item 4 · Configure · Arena card, picking a hull (Manta taken)
- [`ConfigureMaelstrom.dc.html`](ConfigureMaelstrom.dc.html) - Item 4 · Configure · Maelstrom: pool and format
- [`ConfigureWeekly.dc.html`](ConfigureWeekly.dc.html) - Item 4 · Configure · weekly challenge
- [`ConfigureWeeklySpent.dc.html`](ConfigureWeeklySpent.dc.html) - Item 4 · Configure · weekly challenge, already played today
- [`ConfigureGuest.dc.html`](ConfigureGuest.dc.html) - Item 4 · Configure · party guest after Ready
- [`ConfigureLocked.dc.html`](ConfigureLocked.dc.html) - Item 4 · Configure · Joust, Add AI armed, locked intensity pressed
- [`SystemNotes.dc.html`](SystemNotes.dc.html) - Items 9, 10, 11 · what changes

#### Item 5 · Profile + profile window

- [`Profile.dc.html`](Profile.dc.html) - Item 5 · Profile · interactive, revision 2 (record, quest goals, claim ceremony, Episodes refuses)
- [`ProfileFresh.dc.html`](ProfileFresh.dc.html) - Item 5 · Profile · new pilot, first quest in progress
- [`ProfileModal.dc.html`](ProfileModal.dc.html) - Item 5 · Profile window · interactive, revision 2 (preview column, pick an avatar, type a name)
- [`ProfileName.dc.html`](ProfileName.dc.html) - Item 5 · Profile window · display name, valid
- [`ProfileNameError.dc.html`](ProfileNameError.dc.html) - Item 5 · Profile window · display name, invalid
- [`ProfileNameTaken.dc.html`](ProfileNameTaken.dc.html) - Item 5 · Profile window · display name taken

#### Item 6 · Home

- [`Home.dc.html`](Home.dc.html) - Item 6 · Home · interactive, revision 2 (Up next cards, hub icons, lamp asks to go offline)
- [`HomeInvite.dc.html`](HomeInvite.dc.html) - Item 6 · Home · party invite arriving
- [`HomeFocus.dc.html`](HomeFocus.dc.html) - Item 6 · Home · gamepad focus on Arena
- [`HomeOffline.dc.html`](HomeOffline.dc.html) - Item 6 · Home · offline, asking to go online

#### Item 7 · Ark (Elemental Converter)

- [`Ark.dc.html`](Ark.dc.html) - Item 7 · Ark · interactive, revision 2 (recipe panel, Convert runs the sequence)
- [`ArkConverting.dc.html`](ArkConverting.dc.html) - Item 7 · Ark · converting (Mass merging)
- [`ArkDone.dc.html`](ArkDone.dc.html) - Item 7 · Ark · converted

#### Item 8 · Arena, Toy Box, Mission, Toy configure

- [`ToyBox.dc.html`](ToyBox.dc.html) - Item 8 · Toy Box · interactive, revision 2 (live activity clock, shuffle rolls, toys)
- [`ToyBoxClaimed.dc.html`](ToyBoxClaimed.dc.html) - Item 8 · Toy Box · activity claimed, last shuffle, Wander unavailable
- [`ArenaWindow.dc.html`](ArenaWindow.dc.html) - Item 8 · Arena · gamepad focus on Broadside
- [`MissionWindow.dc.html`](MissionWindow.dc.html) - Item 8 · Missions (hub entry still Unavailable)
- [`ToyConfigure.dc.html`](ToyConfigure.dc.html) - Item 8 · Toy configure · interactive, revision 2 (Vessel Changer)
- [`ToyConfigurePaint.dc.html`](ToyConfigurePaint.dc.html) - Item 8 · Toy configure · Connect the Dots, paused painting picked
- [`ToyConfigureSpawn.dc.html`](ToyConfigureSpawn.dc.html) - Item 8 · Toy configure · Spawn Matrix, inside Fauna / Shark
- [`ToyConfigureDomain.dc.html`](ToyConfigureDomain.dc.html) - Item 8 · Toy configure · Domain Changer (tap applies, no commit)

#### Item 9 · Settings + Credits

- [`Settings.dc.html`](Settings.dc.html) - Item 9 · Settings · interactive, revision 2 (descriptions, tabs, toggles, dropdowns cycle)
- [`SettingsDisplay.dc.html`](SettingsDisplay.dc.html) - Item 9 · Settings · Display
- [`SettingsPerformance.dc.html`](SettingsPerformance.dc.html) - Item 9 · Settings · Performance after a hand change (Custom, restart notice)
- [`SettingsOther.dc.html`](SettingsOther.dc.html) - Item 9 · Settings · Other
- [`Credits.dc.html`](Credits.dc.html) - Item 9 · Credits
- [`MaelstromNotes.dc.html`](MaelstromNotes.dc.html) - Maelstrom - Notes

#### Items 10 + 11 · Closed surfaces, toasts

- [`ClosedSurfaces.dc.html`](ClosedSurfaces.dc.html) - Item 10 · Closed surfaces as a player meets them
- [`PurchaseConfirm.dc.html`](PurchaseConfirm.dc.html) - Item 10 · Purchase confirmation (blind, unreachable today)
- [`Toasts.dc.html`](Toasts.dc.html) - Item 11 · Menu toasts · interactive, revision 2 (raise any message; lifetime drains)

### Tab: Compute Console  (`compute-console`)

#### Compute Console

- [`R41Runs.dc.html`](R41Runs.dc.html) - Rev 41 Runs - Runs: a sent run shows at once as Starting, with a live bar and why a waiting run waits
- [`R41NewRun.dc.html`](R41NewRun.dc.html) - Rev 41 NewRun - New run: Where defaults to the best live PC and the button says what happens
- [`R41Computers.dc.html`](R41Computers.dc.html) - Rev 41 Computers - Computers: Starting is a status, never Working with nothing running
- [`R41Notes.dc.html`](R41Notes.dc.html) - Rev 41 - notes: what was wrong on the live console and what each fix changes
- [`R42Compare.dc.html`](R42Compare.dc.html) - Rev 42 - the Home page's top (the four tiles and the Needs you list) in A, B and C side by side
- [`R42A.dc.html`](R42A.dc.html) - Rev 42 A - Marquee: each view opens on a full-width film still with the title set in it, the lists below (recommended)
- [`R42B.dc.html`](R42B.dc.html) - Rev 42 B - Poster cards: every card wears its own still as a header band, bolder poster type
- [`R42C.dc.html`](R42C.dc.html) - Rev 42 C - Ledger: the light edition, paper grey, stills as thin bands, dense rows
- [`R42Notes.dc.html`](R42Notes.dc.html) - Rev 42 - notes: what each look changes against the built page, and what stays

### Tab: Menu Redesign A  (`menu-redesign-c`)

#### Rev 147 - Maelstrom: pick which games it deals - Time, Mass-Space, Charge, all, or the curated squad

- `R147Compare.dc.html` (not copied yet) - Rev 147 - the three game pickers side by side, and how many games each choice deals at I1-I4
- `R147A.dc.html` (not copied yet) - Rev 147 A - Games row above Intensity, the dealt set shown with Deal again (recommended) - interactive
- `R147B.dc.html` (not copied yet) - Rev 147 B - Category tabs on the game pool, the dealt games lit in the full list - interactive
- `R147C.dc.html` (not copied yet) - Rev 147 C - One Games selector turned with LB / RB, curated squad as a test switch - interactive
- `R147Notes.dc.html` (not copied yet) - Rev 147 - notes: what was asked, the reading, the counts, and what Garrett decides

#### Rev 127 - Avatar borders that sit on the domain halo: six animated rings

- [`R127Compare.dc.html`](R127Compare.dc.html) - Rev 127 - today's square avatar over its round halo, then all six rings side by side in Jade, Ruby and Gold
- [`R127A.dc.html`](R127A.dc.html) - Rev 127 A - Breath: one ring on the avatar's edge that breathes with the halo (recommended) - interactive
- [`R127B.dc.html`](R127B.dc.html) - Rev 127 B - Orbit: a hairline ring with one bright arc circling it - interactive
- [`R127C.dc.html`](R127C.dc.html) - Rev 127 C - Dial: two counter-turning segmented rings - interactive
- [`R127D.dc.html`](R127D.dc.html) - Rev 127 D - Ripple: a ring that sends a wave out to the halo's edge - interactive
- [`R127E.dc.html`](R127E.dc.html) - Rev 127 E - Current: a turning gradient ring with its own glow - interactive
- [`R127F.dc.html`](R127F.dc.html) - Rev 127 F - Corona: an eclipse rim, a crescent of light that slowly turns - interactive
- [`R127Notes.dc.html`](R127Notes.dc.html) - Rev 127 - notes: the shared geometry, what each option changes in Unity, the pick

#### Rev 112 - Colour sets for a growing catalog: a world preview, one scrolling list, Free and Premium apart, no empty middle

- [`R112Compare.dc.html`](R112Compare.dc.html) - Rev 112 - the four layouts side by side, and how a Free and a Premium row read in each
- [`R112A.dc.html`](R112A.dc.html) - Rev 112 A - Stage and list: a scrolling list on the left, Free then Premium; the set's world and what it repaints fill the right (recommended) - interactive
- [`R112B.dc.html`](R112B.dc.html) - Rev 112 B - Wall: the world and what it repaints across the top; every set as a tile below, a wall that scrolls, Free and Premium as two shelves - interactive
- [`R112C.dc.html`](R112C.dc.html) - Rev 112 C - Two shelves: Free down the left, Premium down the right, the world and what it repaints between them - interactive
- [`R112D.dc.html`](R112D.dc.html) - Rev 112 D - The real cell: the world is the whole screen; a docked list on the right with Free / Premium filters, what it repaints along the foot - interactive
- [`R112Notes.dc.html`](R112Notes.dc.html) - Rev 112 - notes: what was asked, the four, Free vs Premium, how it maps to the built Showroom, decisions

#### Rev 54 - Colour sets in the Profile, more modern: the set's world leads

- [`R54Compare.dc.html`](R54Compare.dc.html) - Rev 54 - the three sets in the new scene drawn in depth, and the four ways to pick one
- [`R54A.dc.html`](R54A.dc.html) - Rev 54 A - Showroom: the picked set's world fills the page under a big name, a rail of sets along its foot (recommended) - interactive
- [`R54B.dc.html`](R54B.dc.html) - Rev 54 B - Paint chips: every set as a tall chip of its rim-over-face pairs, the picked one opens wide - interactive
- [`R54C.dc.html`](R54C.dc.html) - Rev 54 C - Plinth: one domain's three prism tiers large on a plinth, sets left, domain and pigments right - interactive
- [`R54D.dc.html`](R54D.dc.html) - Rev 54 D - Before / after: drag a divider across one world between the set you wear and the one you try - interactive
- [`R54Notes.dc.html`](R54Notes.dc.html) - Rev 54 - notes: what changed from Rev 51, the four, how it maps to Unity, decisions

#### Rev 51 - Colour sets in the Profile: pick Photic, Nocturne or Dart Frog, and the repaint between them

- [`R51Compare.dc.html`](R51Compare.dc.html) - Rev 51 - every colour set's card in each state it can show (equipped, owned; and later, when quests give sets, quest in
- [`R51A.dc.html`](R51A.dc.html) - Rev 51 A - Profile tabs: Record | Colour sets | Audio Studio on LB / RB; the set cards beside a big live preview (recomm - interactive
- [`R51B.dc.html`](R51B.dc.html) - Rev 51 B - Pilot card chip: the colour set sits on the pilot card and opens a Colour sets window - interactive
- [`R51C.dc.html`](R51C.dc.html) - Rev 51 C - Shelf: a full-width row of large set cards under the pilot card, the record below it
- [`R51Locked.dc.html`](R51Locked.dc.html) - Rev 51 Locked - Later, once quests are planned: a set its quest has not given yet - which quest, how far you are, where
- [`R51Unlock.dc.html`](R51Unlock.dc.html) - Rev 51 Unlock - Later, once quests are planned: the quest claim in the Voyage window hands over the colour set
- [`R51Loading.dc.html`](R51Loading.dc.html) - Rev 51 Loading - Changing colour set: the cell-change loading screen, repainting the HyperSea
- [`R51Applied.dc.html`](R51Applied.dc.html) - Rev 51 Applied - Applied: back in the Profile, every prism, vessel and trail in the new set, the cell behind it repainte
- [`R51Notes.dc.html`](R51Notes.dc.html) - Rev 51 - notes: what each option changes, every set unlocked for now and quests later, what the repaint does in Unity, d

### Tab: Fleet Codex  (`fleet-codex`)

#### Rev 84 - Flight certificate and element tiers for the solo vessels: how ready each vessel is, and how good it is in each element's game

- [`R84A.dc.html`](R84A.dc.html) - Rev 84 A - On the vessel page: the certificate in the briefing, a tier beside each element game (recommended) - interactive
- [`R84B.dc.html`](R84B.dc.html) - Rev 84 B - The whole fleet, sorted and filtered by completion and by tier, each on its own - interactive
- [`R84C.dc.html`](R84C.dc.html) - Rev 84 C - Tier lists: one element at a time, S to C, with each vessel's certificate under its hull - interactive
- [`R84Notes.dc.html`](R84Notes.dc.html) - Rev 84 - notes: the scoring rule, the names, the tier sheet to confirm

#### Rev 69 - Fleet Codex vessel page, C in full: one vessel with every detail, calm - the desktop page and the phone

- [`R69Desktop.dc.html`](R69Desktop.dc.html) - Rev 69 Desktop - C's flight-deck window, then abilities with their numbers and level 5, missions with filters, flight an - interactive
- [`R69Phone.dc.html`](R69Phone.dc.html) - Rev 69 Phone - the same page at 390, the move under the ability row - interactive

#### Rev 68 - Fleet Codex for the website: four looks, each the whole fleet and one vessel window, the controls playing beside each ability

- [`R68A.dc.html`](R68A.dc.html) - Rev 68 A - Showroom: the fleet as lit hull cards; the vessel in the middle, its five abilities beside it, the picked one - interactive
- [`R68B.dc.html`](R68B.dc.html) - Rev 68 B - Trading cards: the fleet as a deck of collectible cards; every ability a card whose face plays its own contro - interactive
- [`R68C.dc.html`](R68C.dc.html) - Rev 68 C - Flight deck: the vessel window as the game's HUD - the hull flying on the sea lines, the four-icon row, the c - interactive
- [`R68D.dc.html`](R68D.dc.html) - Rev 68 D - Editorial: the fleet as a big-type index; the vessel as a magazine spread, each ability a line with its contr - interactive
- [`R68Notes.dc.html`](R68Notes.dc.html) - Rev 68 - notes: what Shombith asked, the four type pairings, what each look changes in the live codex

### Tab: Froglet Analytics  (`froglet-analytics`)

#### Rev 66 - Froglet Analytics, more ideas: chart switches, live now, alerts, funnels, release and player compare

- [`R66Switches.dc.html`](R66Switches.dc.html) - Rev 66 Switches - Chart switches close up: one chart as Business, Marketing and Analysis set its form, measure and split
- [`R66Live.dc.html`](R66Live.dc.html) - Rev 66 Live - Live now: who is online and in a match right now, the modes, the countries, the event ticker
- [`R66Alerts.dc.html`](R66Alerts.dc.html) - Rev 66 Alerts - Alerts: Claude watches the numbers and raises a card with its chart and why; admins set thresholds
- [`R66Funnel.dc.html`](R66Funnel.dc.html) - Rev 66 Funnel - Funnel builder: any events in order, conversion and drop-off, split by any dimension
- [`R66Releases.dc.html`](R66Releases.dc.html) - Rev 66 Releases - Release compare: build A against build B - finish rate, exceptions, launch time, retention
- [`R66PlayerCompare.dc.html`](R66PlayerCompare.dc.html) - Rev 66 PlayerCompare - Player compare: two or three players side by side, and players like this one
- [`R66Notes.dc.html`](R66Notes.dc.html) - Rev 66 - notes: what each idea adds, what the server has, what is new

#### Rev 65 - Froglet Analytics, the full tool: filters, charts, cohorts, eras and admin queries

- [`R65Players.dc.html`](R65Players.dc.html) - Rev 65 Players - Players: filter bar, sortable columns, each player's play mix and lifespan
- [`R65Profile.dc.html`](R65Profile.dc.html) - Rev 65 Profile - Player profile: charts, not lists (play-type donut, ranked modes and vessels, match timeline, crystals)
- [`R65Lifespans.dc.html`](R65Lifespans.dc.html) - Rev 65 Lifespans - Cohorts: every player's lifespan as a Gantt, and return by cohort
- [`R65Eras.dc.html`](R65Eras.dc.html) - Rev 65 Eras - Eras: the plan chart - Old PostHog data, Pre-beta editor testing, the betas ahead - and the eras compared
- [`R65PlayTypes.dc.html`](R65PlayTypes.dc.html) - Rev 65 PlayTypes - Solo vs AI, Solo, Multiplayer side by side, and the Play filter
- [`R65Query.dc.html`](R65Query.dc.html) - Rev 65 Query - Query Studio (admins): build a query, save it as a table, chart it
- [`R65Dashboards.dc.html`](R65Dashboards.dc.html) - Rev 65 Dashboards - Dashboards (admins): pin saved queries into your own boards
- [`R65Notes.dc.html`](R65Notes.dc.html) - Rev 65 - notes: what each board adds, what the server already answers, what is new

#### Rev 50 - Froglet Analytics dashboard: our own backend replaces PostHog, three ways to read it

- [`R50Compare.dc.html`](R50Compare.dc.html) - Rev 50 - the top of each option side by side: the overnight read, the console rail, the ask bar
- [`R50A.dc.html`](R50A.dc.html) - Rev 50 A - Morning read: Claude's overnight read on top, then the numbers and charts on one page (recommended) - interac - interactive
- [`R50B.dc.html`](R50B.dc.html) - Rev 50 B - Console: a left rail of pages (Overview, Retention, Matches, Data health, Ask, Erasure), dense overview
- [`R50C.dc.html`](R50C.dc.html) - Rev 50 C - Ask first: one question box on top, Claude's answer with its query, pinned charts below - interactive
- [`R50Notes.dc.html`](R50Notes.dc.html) - Rev 50 - notes: where the numbers come from, what each option costs, the open colour question

### Tab: Portrait  (`phone`)

#### Rev 78 - The UI moves with the phone: every piece travels to its upright place as the phone turns

- [`R78Follow.dc.html`](R78Follow.dc.html) - Rev 78 Follow - Follow the turn (recommended): the pieces travel with the phone and stay level - interactive
- [`R78Glide.dc.html`](R78Glide.dc.html) - Rev 78 Glide - Turn, then glide: the pieces turn with the phone, then glide into place - interactive
- [`R78Notes.dc.html`](R78Notes.dc.html) - Rev 78 - notes: Follow vs Glide, and what only a device shows

#### Rev 76 - The turn: five transitions, each on the menu and on the Goby turning into the Pistol

- `R76Compare.dc.html` (not copied yet) - Rev 76 - the five transitions side by side, in time: the menu row and the Goby row
- [`R76A.dc.html`](R76A.dc.html) - Rev 76 A - Fade through (built) - interactive
- [`R76B.dc.html`](R76B.dc.html) - Rev 76 B - Hold steady: the UI stays level while the phone turns; the Goby's camera swings to the side - interactive
- `R76C.dc.html` (not copied yet) - Rev 76 C - Re-form (recommended): the UI re-forms in three bands; the Pistol's square grows to fill the screen - interactive
- `R76D.dc.html` (not copied yet) - Rev 76 D - Sliver wipe: a cut-corner slab sweeps across on the turn - interactive
- `R76E.dc.html` (not copied yet) - Rev 76 E - Focus pull: the world softens through the turn and sharpens with the UI - interactive
- `R76Notes.dc.html` (not copied yet) - Rev 76 - notes: the recommendation and the cost of each

#### Rev 72 - The turn, drawn: the menu fades through a turn, the Goby turns into the Pistol, every other vessel stays landscape (a storyboard, not the build)

- [`R72Menu.dc.html`](R72Menu.dc.html) - Rev 72 Menu - The menu turn: the UI goes out on the switch, two frames held, fades back in (0.28 s); plays on a loop - i - interactive
- [`R72Goby.dc.html`](R72Goby.dc.html) - Rev 72 Goby - The Goby turns into the Pistol: upright takes the Pistol's view, landscape the Goby; plays on a loop - int - interactive
- [`R72Other.dc.html`](R72Other.dc.html) - Rev 72 Other - Every other vessel: the phone turns, the game does not - interactive
- [`R72Notes.dc.html`](R72Notes.dc.html) - Rev 72 - notes: the timings, the rules, what only the editor can show

#### Rev 63 - Portrait menus: the same PC UI with the phone held upright (menus only; matches stay landscape)

- [`R63A.dc.html`](R63A.dc.html) - Rev 63 A - Scale to width: the PC layout as it is, shrunk to the phone's width
- [`R63B.dc.html`](R63B.dc.html) - Rev 63 B - Re-flow, band on top: the same PC pieces laid out on a tall 1080-wide canvas (recommended)
- [`R63C.dc.html`](R63C.dc.html) - Rev 63 C - Re-flow, band at the bottom: as B, the nav band a tab bar under the thumb
- `R63Notes.dc.html` (not copied yet) - Rev 63 - notes: what each costs to build and how big the words are

### Tab: Launch Console  (`launch-console`)

#### Rev 117 - Launch Console, the release tool: six pages in one board - Mission, Pipeline, Builds, Release, Signals, Theme

- `R117Console.dc.html` (not copied yet) - Rev 117 Console - Console: Mission, Pipeline, Builds, Release, Signals and Theme; the rail switches pages, the swatches switch the theme - interactive
- `R117Notes.dc.html` (not copied yet) - Rev 117 - notes: what each page reads, what is sample data, the open questions

#### Rev 58 - Launch Console in the Unity editor: the window docked, narrow, and what it reads

- `R58Docked.dc.html` (not copied yet) - Rev 58 Docked - Docked at a typical size: go/no-go header, the platform panel, quality gates, Needs a human - interactiv - interactive
- `R58Narrow.dc.html` (not copied yet) - Rev 58 Narrow - Narrow, beside the Inspector: the same answers stacked - interactive
- `R58Notes.dc.html` (not copied yet) - Rev 58 - notes: what the window reads, the pill rule, where it departs from the artifact

### Tab: Ark  (`ark`)

#### Rev 141 - The Squads tab started again: the vessels in the room and on screen, press the vessel itself, a slim foot

- `R141Compare.dc.html` (not copied yet) - Rev 141 - one seat picked in A, B and C beside the build
- `R141A.dc.html` (not copied yet) - Rev 141 A - Line abreast: the three hulls stand side by side across the floor; press one and the view walks up to it (recommended) - interactive
- `R141B.dc.html` (not copied yet) - Rev 141 B - The holo table: the vessels as holograms over one table in the middle of the room - interactive
- `R141C.dc.html` (not copied yet) - Rev 141 C - One bay: one vessel at a time, big on the centre pad, the other two seats beside it - interactive
- `R141Notes.dc.html` (not copied yet) - Rev 141 - notes: what was broken, what each option changes, the recommendation

#### Rev 140 - The Artifacts tab: touch the artifacts in the room, four ways

- `R140Compare.dc.html` (not copied yet) - Rev 140 - Compare: what happens when you touch Hydra, in each option
- `R140A.dc.html` (not copied yet) - Rev 140 A - Lit where it stands: touch it, its pedestal lights, the words hang beside it - interactive
- `R140B.dc.html` (not copied yet) - Rev 140 B - Step up to it: touch it and the view walks in to its pedestal - interactive
- `R140C.dc.html` (not copied yet) - Rev 140 C - Written on the floor: the words lie on the deck in front of it - interactive
- `R140D.dc.html` (not copied yet) - Rev 140 D - The column shows it: touch it and the light column plays what it does (recommended) - interactive
- `R140Notes.dc.html` (not copied yet) - Rev 140 - Notes: what changes, what stays, what each costs to build

#### Rev 139 - The Converter redrawn: the pier stays, the UI starts again, and CONVERT plays at once

- `R139Compare.dc.html` (not copied yet) - Rev 139 - the convert moment of A, B and C side by side, frame by frame
- `R139A.dc.html` (not copied yet) - Rev 139 A - Light paths: the five readings in one quiet line at the foot; on CONVERT each crystal's path lights up to the pad - interactive
- `R139B.dc.html` (not copied yet) - Rev 139 B - Glass orb: the converter as a small glass sphere at the foot, the four inside fuse into the omni - interactive
- `R139C.dc.html` (not copied yet) - Rev 139 C - The pad is the button: press the pier's own ring; the counts are one line at the foot (recommended) - interactive
- `R139Notes.dc.html` (not copied yet) - Rev 139 - notes: why nothing seemed to happen on CONVERT, what each option changes in the build

#### Rev 110 - The Squads tab, option B with every setting; the vessels in the hangar as real models

- `R110B.dc.html` (not copied yet) - Rev 110 B - The holo table with every setting: the seat, its four lists, an open seat, the squads, the light, Make, Join - interactive
- `R110Notes.dc.html` (not copied yet) - Rev 110 - the vessels in the hangar: real models over an empty-pad video, checked

#### Rev 109 - The crew PDA itself, redesigned: three devices from the Ark for the hangar bench

- `R109Compare.dc.html` (not copied yet) - Rev 109 - the three devices lying on the bench and held up, beside the built slab
- `R109A.dc.html` (not copied yet) - Rev 109 A - The tidestone: a slab of clear crystal, the crew glowing inside, brass claws (recommended) - interactive
- `R109B.dc.html` (not copied yet) - Rev 109 B - The nautilus: a chambered shell whose pearl throws the crew up as light - interactive
- `R109C.dc.html` (not copied yet) - Rev 109 C - The light scroll: the crew stretched between two long prisms - interactive
- `R109Notes.dc.html` (not copied yet) - Rev 109 - notes: what was asked, the three devices, the recommendation, what the build changes

#### Rev 106 - The Squads tab in levels: the hangar first, one seat at a time, lit like the captains' bridges

- `R106Compare.dc.html` (not copied yet) - Rev 106 - one seat at rest and open, in the build and in A, B and C
- `R106A.dc.html` (not copied yet) - Rev 106 A - Levels: tags over the vessels, a seat opens, one choice at a time (recommended) - interactive
- `R106B.dc.html` (not copied yet) - Rev 106 B - The holo table: the squad on a bridge console, its seat projected up - interactive
- `R106C.dc.html` (not copied yet) - Rev 106 C - Seat by seat: one seat in type over the hangar, no panels - interactive
- `R106Notes.dc.html` (not copied yet) - Rev 106 - notes: what was asked, the cues from the captains' bridges, words on screen

#### Rev 105 - The Artifacts tab without cards: three levels (the hoard, one artifact, feeding it), the words on the room

- `R105A.dc.html` (not copied yet) - Rev 105 A - In the room: each artifact's words hang beside it, no box - interactive
- `R105B.dc.html` (not copied yet) - Rev 105 B - The lens: a hologram of what it does, its tracks round the rim (recommended) - interactive
- `R105C.dc.html` (not copied yet) - Rev 105 C - One at a time: the artifact large in the room, a caption under it - interactive
- `R105Notes.dc.html` (not copied yet) - Rev 105 - notes: no cards, three levels, real artifacts, the recommendation

#### Rev 104 - Elemental Converter without the cards: the player's real crystal balances, inside the Ark

- `R104A.dc.html` (not copied yet) - Rev 104 A - Ledger on the deck: the four balances and the omni stand in one row at the foot of the pier, no panels (recommended) - interactive
- `R104B.dc.html` (not copied yet) - Rev 104 B - Holo dais: a projection rises from the pier's edge like the bridge tables in the pilot scenes, the four round the omni - interactive
- `R104C.dc.html` (not copied yet) - Rev 104 C - Wall gauges: each balance mounted on the pier's tiled walls, two a side, the omni count on the lintel - interactive

#### Rev 99 - The Pilots tab as a crew PDA lying in the Ark: each pilot's file and story read on it

- `R99Compare.dc.html` (not copied yet) - Rev 99 - The PDA's three screens flat, and the three places it lies
- `R99A.dc.html` (not copied yet) - Rev 99 A - The chart room: the PDA on the chart table under the Ark's great window (recommended) - interactive
- `R99B.dc.html` (not copied yet) - Rev 99 B - The captain's cabin: the PDA on the desk under a porthole, one warm lamp - interactive
- `R99C.dc.html` (not copied yet) - Rev 99 C - The hangar bench: the PDA on a workbench, the hangar running out to the cell - interactive
- `R99Notes.dc.html` (not copied yet) - Rev 99 - notes: what was asked, what Garrett's tab has, what changes, the recommendation

#### Rev 86 - The Artifacts room, A and B as one - the Reliquary's platform in the Gallery's hall

- `R86ArtifactsAB.dc.html` (not copied yet) - Rev 86 ArtifactsAB - A + B - the Reliquary platform in the Gallery

#### Rev 85 - The Artifacts room, three still mockups - A Reliquary, B Gallery, C Orrery

- `R85ArtifactsA.dc.html` (not copied yet) - Rev 85 ArtifactsA - A - The Reliquary
- `R85ArtifactsB.dc.html` (not copied yet) - Rev 85 ArtifactsB - B - The Gallery
- `R85ArtifactsC.dc.html` (not copied yet) - Rev 85 ArtifactsC - C - The Orrery

#### Rev 67 - The Ark screen inside the Ark: every tab its own room, animated, in every colour set (Rev 61 C's style)

- [`R67Ark.dc.html`](R67Ark.dc.html) - Rev 67 Ark - The Ark screen - Converter, Squads, Artifacts, Decor (live) - interactive

#### Rev 64 - The Ark's lobby as a live scene: the hangar moving (the cell drifting, rims pulsing, haze, the doors), a separate mockup

- `R64Live.dc.html` (not copied yet) - Rev 64 Live - Live scene (animated) - interactive

#### Rev 62 - The Ark's lobby by the game's own light: C and E's style, portholes onto the cell, no vessels

- `R62A.dc.html` (not copied yet) - Rev 62 A - The pads (recommended) - interactive
- `R62B.dc.html` (not copied yet) - Rev 62 B - The map wall - interactive
- `R62C.dc.html` (not copied yet) - Rev 62 C - Down the bay - interactive
- `R62D.dc.html` (not copied yet) - Rev 62 D - The porthole row - interactive
- `R62E.dc.html` (not copied yet) - Rev 62 E - Across the bay - interactive
- `R62F.dc.html` (not copied yet) - Rev 62 F - At a porthole - interactive

#### Rev 61 - The Ark's lobby, filmed: the real Ark and the squad's real vessels, beside it and inside (Rev 59 read as a cartoon)

- `R61C.dc.html` (not copied yet) - Rev 61 C - On the pads - interactive
- `R61E.dc.html` (not copied yet) - Rev 61 E - The map wall - interactive

### Tab: Voyages  (`voyages`)

#### Rev 148 - Voyages: choosing a seat's vessel, its pilot, and the archetypes, drawn new - four ways

- [`R148Compare.dc.html`](R148Compare.dc.html) - Rev 148 - the focused vessel in each option, and what each screen does
- [`R148Notes.dc.html`](R148Notes.dc.html) - Rev 148 - notes: what is broken today, the recommendation
- [`R148AVessels.dc.html`](R148AVessels.dc.html) - Rev 148 AVessels - A Stage and strip: Vessels
- [`R148APilots.dc.html`](R148APilots.dc.html) - Rev 148 APilots - A Stage and strip: Pilots
- [`R148AArchetypes.dc.html`](R148AArchetypes.dc.html) - Rev 148 AArchetypes - A Stage and strip: Archetypes
- [`R148BVessels.dc.html`](R148BVessels.dc.html) - Rev 148 BVessels - B Cards and detail (recommended): Vessels
- [`R148BPilots.dc.html`](R148BPilots.dc.html) - Rev 148 BPilots - B Cards and detail (recommended): Pilots
- [`R148BArchetypes.dc.html`](R148BArchetypes.dc.html) - Rev 148 BArchetypes - B Cards and detail (recommended): Archetypes
- [`R148CVessels.dc.html`](R148CVessels.dc.html) - Rev 148 CVessels - C List and stage: Vessels
- [`R148CPilots.dc.html`](R148CPilots.dc.html) - Rev 148 CPilots - C List and stage: Pilots
- [`R148CArchetypes.dc.html`](R148CArchetypes.dc.html) - Rev 148 CArchetypes - C List and stage: Archetypes
- [`R148DVessels.dc.html`](R148DVessels.dc.html) - Rev 148 DVessels - D Side by side: Vessels
- [`R148DPilots.dc.html`](R148DPilots.dc.html) - Rev 148 DPilots - D Side by side: Pilots
- [`R148DArchetypes.dc.html`](R148DArchetypes.dc.html) - Rev 148 DArchetypes - D Side by side: fleet chart

#### Rev 146 - Voyages: roles and archetypes on the quay, Your Ark and Vessels, three ways

- [`R146A.dc.html`](R146A.dc.html) - Rev 146 A - Seat asks: three archetypes with a reason each, each seat shows the ask it fills (recommended)
- [`R146B.dc.html`](R146B.dc.html) - Rev 146 B - Know the crew: the rival crew's archetypes and their counters, a counter wheel in Vessels
- [`R146C.dc.html`](R146C.dc.html) - Rev 146 C - Plain words: the ask as a sentence, archetypes as words, Vessels as a grouped list

#### Rev 138 - Voyages: the final app shell, every screen and what you press

- [`R138Flow.dc.html`](R138Flow.dc.html) - Rev 138 Flow - Flow: every screen, every press
- [`R138Board.dc.html`](R138Board.dc.html) - Rev 138 Board - The quay, five jobs
- [`R138Full.dc.html`](R138Full.dc.html) - Rev 138 Full - HyperSea full screen
- [`R138Seats.dc.html`](R138Seats.dc.html) - Rev 138 Seats - Your Ark
- [`R138Vessels.dc.html`](R138Vessels.dc.html) - Rev 138 Vessels - Vessels E with hangar previews
- [`R138Pilots.dc.html`](R138Pilots.dc.html) - Rev 138 Pilots - Pilots
- [`R138Party.dc.html`](R138Party.dc.html) - Rev 138 Party - Party
- [`R138Notes.dc.html`](R138Notes.dc.html) - Rev 138 - notes: the final shell

#### Rev 137 - Voyages: rival Arks and runaway crews, and how you beat them

- [`R137Chart.dc.html`](R137Chart.dc.html) - Rev 137 Chart - Pause: a rival Ark and a runaway crew
- [`R137ArkMeet.dc.html`](R137ArkMeet.dc.html) - Rev 137 ArkMeet - A rival Ark arrives
- [`R137ArkOpen.dc.html`](R137ArkOpen.dc.html) - Rev 137 ArkOpen - Escorts silenced, her hull open
- [`R137ArkBreak.dc.html`](R137ArkBreak.dc.html) - Rev 137 ArkBreak - Her hold bursts
- [`R137Runaway.dc.html`](R137Runaway.dc.html) - Rev 137 Runaway - A runaway crew raids
- [`R137Rout.dc.html`](R137Rout.dc.html) - Rev 137 Rout - They break and run
- [`R137Fall.dc.html`](R137Fall.dc.html) - Rev 137 Fall - The end board: who you beat
- [`R137Notes.dc.html`](R137Notes.dc.html) - Rev 137 - notes: rivals

#### Rev 136 - Voyages: Vessels, a section of Your Ark in Rev 134's look (two ways)

- [`R136EVessels.dc.html`](R136EVessels.dc.html) - Rev 136 EVessels - E One class on the floor
- [`R136ESeat.dc.html`](R136ESeat.dc.html) - Rev 136 ESeat - E opened from Seat 3
- [`R136FVessels.dc.html`](R136FVessels.dc.html) - Rev 136 FVessels - F The wanted three on the floor
- [`R136FSeat.dc.html`](R136FSeat.dc.html) - Rev 136 FSeat - F opened from Seat 3
- [`R136Notes.dc.html`](R136Notes.dc.html) - Rev 136 - notes: Vessels in Rev 134's look

#### Rev 135 - Voyages: the full-screen HyperSea stays, and the vessel classes screen

- [`R135BoardFull.dc.html`](R135BoardFull.dc.html) - Rev 135 BoardFull - The quay board with its Full screen control kept
- [`R135FullScreen.dc.html`](R135FullScreen.dc.html) - Rev 135 FullScreen - The HyperSea full screen: zoom inside the map, back from full screen, the givers on the right, the voyage along the foot
- [`R135ClassesA.dc.html`](R135ClassesA.dc.html) - Rev 135 ClassesA - Classes A: the fleet by class, how each class fares in every voyage
- [`R135ClassesB.dc.html`](R135ClassesB.dc.html) - Rev 135 ClassesB - Classes B: this voyage's shelf, every vessel by how well it fits (recommended)
- [`R135ClassesPick.dc.html`](R135ClassesPick.dc.html) - Rev 135 ClassesPick - Classes B in the seat picker: swapping a hull, fit and pay change live
- [`R135Notes.dc.html`](R135Notes.dc.html) - Rev 135 - notes: the classes screen, effectiveness and where it opens

#### Rev 134 - The picked Milestone 2 Voyages UI on every screen and state (Board B, Seats A+B, Pause A, Vote B, Awards A), and how the world reads

- [`R134Board.dc.html`](R134Board.dc.html) - Rev 134 Board - The quay: the givers ask, your crew answers
- [`R134BoardRefuse.dc.html`](R134BoardRefuse.dc.html) - Rev 134 BoardRefuse - A pilot refuses the job
- [`R134Seats.dc.html`](R134Seats.dc.html) - Rev 134 Seats - Your Ark: A's line-up, B's pilots speaking
- [`R134SeatsRefuse.dc.html`](R134SeatsRefuse.dc.html) - Rev 134 SeatsRefuse - A refusing pilot holds Set sail
- [`R134Pilots.dc.html`](R134Pilots.dc.html) - Rev 134 Pilots - The pilot picker: mood for this job, rank
- [`R134Party.dc.html`](R134Party.dc.html) - Rev 134 Party - A friend still choosing
- [`R134Intro.dc.html`](R134Intro.dc.html) - Rev 134 Intro - The intro card: the voyage's name
- [`R134Crossing.dc.html`](R134Crossing.dc.html) - Rev 134 Crossing - Through a membrane: the cell named
- [`R134Event.dc.html`](R134Event.dc.html) - Rev 134 Event - An event lights next door
- [`R134Vote.dc.html`](R134Vote.dc.html) - Rev 134 Vote - The vote: the pilot who saw it asks
- [`R134VoteTie.dc.html`](R134VoteTie.dc.html) - Rev 134 VoteTie - A tie: the host's vote wins
- [`R134VoteSolo.dc.html`](R134VoteSolo.dc.html) - Rev 134 VoteSolo - Solo: your call
- [`R134Detour.dc.html`](R134Detour.dc.html) - Rev 134 Detour - The detour: one cell over
- [`R134Rival.dc.html`](R134Rival.dc.html) - Rev 134 Rival - A rival crew arrives, racing
- [`R134Hostile.dc.html`](R134Hostile.dc.html) - Rev 134 Hostile - A rival attacks the Ark
- [`R134Joins.dc.html`](R134Joins.dc.html) - Rev 134 Joins - A friend joins at the next cell
- [`R134Pause.dc.html`](R134Pause.dc.html) - Rev 134 Pause - Pause: the chart on your lane
- [`R134Dock.dc.html`](R134Dock.dc.html) - Rev 134 Dock - Docking: the hold banks
- [`R134Awards.dc.html`](R134Awards.dc.html) - Rev 134 Awards - The end board: one award per seat
- [`R134Lost.dc.html`](R134Lost.dc.html) - Rev 134 Lost - The Ark lost
- [`R134WorldEvents.dc.html`](R134WorldEvents.dc.html) - Rev 134 WorldEvents - The world: the five events next door
- [`R134WorldSea.dc.html`](R134WorldSea.dc.html) - Rev 134 WorldSea - The world: zones, cells, danger
- [`R134Notes.dc.html`](R134Notes.dc.html) - Rev 134 - notes: the picked mix on every screen

#### Rev 133 - Milestone 2 Voyages UI, three ways: A The Chart (recommended), B The Quay, C The Ledger - the job board, seats, pause map, detour vote, role awards

- [`R133ABoard.dc.html`](R133ABoard.dc.html) - Rev 133 ABoard - The Chart: jobs as giver pins on the HyperSea (recommended)
- [`R133ASeats.dc.html`](R133ASeats.dc.html) - Rev 133 ASeats - The Chart: seats with class, mood and rank
- [`R133APause.dc.html`](R133APause.dc.html) - Rev 133 APause - The Chart: pause is the chart on your lane
- [`R133AVote.dc.html`](R133AVote.dc.html) - Rev 133 AVote - The Chart: the detour vote
- [`R133AAwards.dc.html`](R133AAwards.dc.html) - Rev 133 AAwards - The Chart: role awards
- [`R133BBoard.dc.html`](R133BBoard.dc.html) - Rev 133 BBoard - The Quay: the givers on the quay
- [`R133BSeats.dc.html`](R133BSeats.dc.html) - Rev 133 BSeats - The Quay: pilot cards
- [`R133BPause.dc.html`](R133BPause.dc.html) - Rev 133 BPause - The Quay: the lane as a column
- [`R133BVote.dc.html`](R133BVote.dc.html) - Rev 133 BVote - The Quay: the pilot asks
- [`R133BAwards.dc.html`](R133BAwards.dc.html) - Rev 133 BAwards - The Quay: role awards
- [`R133CBoard.dc.html`](R133CBoard.dc.html) - Rev 133 CBoard - The Ledger: the job list
- [`R133CSeats.dc.html`](R133CSeats.dc.html) - Rev 133 CSeats - The Ledger: seats as rows
- [`R133CPause.dc.html`](R133CPause.dc.html) - Rev 133 CPause - The Ledger: the course strip
- [`R133CVote.dc.html`](R133CVote.dc.html) - Rev 133 CVote - The Ledger: the vote in the chip
- [`R133CAwards.dc.html`](R133CAwards.dc.html) - Rev 133 CAwards - The Ledger: role awards
- [`R133Notes.dc.html`](R133Notes.dc.html) - Rev 133 - notes: what each direction answers

### Tab: Game Mode Codex  (`game-mode-codex`)

#### Rev 75 - Game Mode Codex, A and C as one: enter an element, open a game, its level in 3D; and the same level inside the builder

- `R75Codex.dc.html` (not copied yet) - Rev 75 Codex - Codex: element doors and game cards (A) around a large 3D level (C), the intensities and the prompt besid
- `R75Builder.dc.html` (not copied yet) - Rev 75 Builder - Builder: the same game opened in the builder, its I1-I4 ladder, the dials, saved layouts and the layout
- `R75Notes.dc.html` (not copied yet) - Rev 75 - notes: what was mixed from A and C, what the builder adds, Rev 73 removed

### Tab: Loading Screens  (`loading-screens`)

#### Rev 94 - The boot splash: the crew before the domains (C, liked)

- [`R94C.dc.html`](R94C.dc.html) - Rev 94 C - The crew before the domains, in the game's own art: the new captain busts, silver hulls, Omni crystals, a real cell, fauna and flora; the colour set changing
- [`R94Notes.dc.html`](R94Notes.dc.html) - Rev 94 - notes: what is now the game's own art, the far background, what was kept

#### Rev 91 - Loading screens: a smooth moving sea, one honest progress bar, and a part of the game on show

- [`R91Compare.dc.html`](R91Compare.dc.html) - Rev 91 - The progress bar on its own: live, and held at each step, a slow patch and done
- [`R91A.dc.html`](R91A.dc.html) - Rev 91 A - Squad: your three seats arrive one by one as the load moves on
- [`R91B.dc.html`](R91B.dc.html) - Rev 91 B - The Ark: the ship drifts across the sea, its four rooms lit in turn
- [`R91C.dc.html`](R91C.dc.html) - Rev 91 C - Pilots: one pilot stands large, the roster beside
- [`R91D.dc.html`](R91D.dc.html) - Rev 91 D - Vessels: one hull at a time, large, the fleet beside
- [`R91E.dc.html`](R91E.dc.html) - Rev 91 E - Toy Box: the Vessel Changer cycling hulls, the seven toys lit in turn
- [`R91F.dc.html`](R91F.dc.html) - Rev 91 F - The tour: Squad, Ark, Pilots, Vessels and Toy Box in turn while the bar fills (recommended)
- [`R91Notes.dc.html`](R91Notes.dc.html) - Rev 91 - notes: what is shared, what each option shows, the bar's rules, what differs from the build

### Tab: Quests  (`quests`)

#### Rev 107 - Quests: B and C mixed, a colour set as each quest's reward, no episode

- [`R107Compare.dc.html`](R107Compare.dc.html) - Rev 107 - the colour set reward, drawn three ways
- [`R107D.dc.html`](R107D.dc.html) - Rev 107 D - Route on top: the course across, the quest, its reward and Claim side by side below (recommended) - interactive
- [`R107E.dc.html`](R107E.dc.html) - Rev 107 E - Route as the list: the course down the left, the quest and its checkpoints in the middle, the reward beside Claim - interactive
- [`R107Notes.dc.html`](R107Notes.dc.html) - Rev 107 - notes: the two mixes, the proposed reward per quest, what changed from Rev 101

#### Rev 101 - Quests as a screen of its own: the episode's five quests, each one's goals, claim and what it opens

- [`R101Compare.dc.html`](R101Compare.dc.html) - Rev 101 - one quest's goals and its claim, as each option draws them
- [`R101A.dc.html`](R101A.dc.html) - Rev 101 A - Star chart: the five quests as stars on the HyperSea, joined by the current that opens them (recommended) - interactive
- [`R101B.dc.html`](R101B.dc.html) - Rev 101 B - Quest log: a calm list on the left, the open quest's goals as a ladder in the middle - interactive
- [`R101C.dc.html`](R101C.dc.html) - Rev 101 C - The route: the quests as stations along one course across the screen - interactive
- [`R101Notes.dc.html`](R101Notes.dc.html) - Rev 101 - notes: where the screen opens from, what each option changes, what is real data

### Tab: Voyages playtest  (`voyages-playtest`)

#### Rev 120 - B On the Ark on every in-game voyage screen

- [`R120Intro.dc.html`](R120Intro.dc.html) - Rev 120 Intro - The intro: course title and objective, no HUD
- [`R120SetOff.dc.html`](R120SetOff.dc.html) - Rev 120 SetOff - Setting off: the plate lights, the goal toast
- [`R120Raid.dc.html`](R120Raid.dc.html) - Rev 120 Raid - Raiding a hostile cell: the plate over the Ark, the chip
- [`R120Pickup.dc.html`](R120Pickup.dc.html) - Rev 120 Pickup - A crystal picked up: +1 toast, the plate's to-bank line
- [`R120Banked.dc.html`](R120Banked.dc.html) - Rev 120 Banked - Banked at the Ark: the plate counts up, the split in the toast
- [`R120Attack.dc.html`](R120Attack.dc.html) - Rev 120 Attack - The Ark under attack: the plate turns red
- [`R120Leak.dc.html`](R120Leak.dc.html) - Rev 120 Leak - The hold leaking: hull under 30%
- [`R120Sail.dc.html`](R120Sail.dc.html) - Rev 120 Sail - The raid countdown on the plate
- [`R120Kaiju.dc.html`](R120Kaiju.dc.html) - Rev 120 Kaiju - Between cells: a kaiju in open water
- [`R120Stray.dc.html`](R120Stray.dc.html) - Rev 120 Stray - Too far from the Ark: the plate small and far, the chip outlined
- [`R120Goal.dc.html`](R120Goal.dc.html) - Rev 120 Goal - Goal met: the plate turns lime
- [`R120Pause.dc.html`](R120Pause.dc.html) - Rev 120 Pause - Pause, goal met: Complete and set sail
- [`R120Home.dc.html`](R120Home.dc.html) - Rev 120 Home - Sailing home: what is aboard
- [`R120Escort.dc.html`](R120Escort.dc.html) - Rev 120 Escort - Escort the Ark: the hull is the score
- [`R120Score.dc.html`](R120Score.dc.html) - Rev 120 Score - The end board: Finish here, Sail home, Venture further
- [`R120Lost.dc.html`](R120Lost.dc.html) - Rev 120 Lost - The Ark lost
- [`R120Notes.dc.html`](R120Notes.dc.html) - Rev 120 - notes: what each option changes, what is shared, what differs from the build

#### Rev 116 - The in-game voyage UI, six ways: flight HUD, the Ark under attack, the toast spot, the raid countdown, pause, the scoreboard

- [`R116A_Hud.dc.html`](R116A_Hud.dc.html) - 116A Marquee (recommended) - In flight
- [`R116A_Attack.dc.html`](R116A_Attack.dc.html) - 116A Marquee (recommended) - The Ark under attack
- [`R116A_Toasts.dc.html`](R116A_Toasts.dc.html) - 116A Marquee (recommended) - The toast spot
- [`R116A_Sail.dc.html`](R116A_Sail.dc.html) - 116A Marquee (recommended) - The raid countdown
- [`R116A_Pause.dc.html`](R116A_Pause.dc.html) - 116A Marquee (recommended) - Pause, goal met
- [`R116A_Score.dc.html`](R116A_Score.dc.html) - 116A Marquee (recommended) - The end scoreboard
- [`R116B_Hud.dc.html`](R116B_Hud.dc.html) - 116B Rail - In flight
- [`R116B_Attack.dc.html`](R116B_Attack.dc.html) - 116B Rail - The Ark under attack
- [`R116B_Toasts.dc.html`](R116B_Toasts.dc.html) - 116B Rail - The toast spot
- [`R116B_Sail.dc.html`](R116B_Sail.dc.html) - 116B Rail - The raid countdown
- [`R116B_Pause.dc.html`](R116B_Pause.dc.html) - 116B Rail - Pause, goal met
- [`R116B_Score.dc.html`](R116B_Score.dc.html) - 116B Rail - The end scoreboard
- [`R116C_Hud.dc.html`](R116C_Hud.dc.html) - 116C Console - In flight
- [`R116C_Attack.dc.html`](R116C_Attack.dc.html) - 116C Console - The Ark under attack
- [`R116C_Toasts.dc.html`](R116C_Toasts.dc.html) - 116C Console - The toast spot
- [`R116C_Sail.dc.html`](R116C_Sail.dc.html) - 116C Console - The raid countdown
- [`R116C_Pause.dc.html`](R116C_Pause.dc.html) - 116C Console - Pause, goal met
- [`R116C_Score.dc.html`](R116C_Score.dc.html) - 116C Console - The end scoreboard
- [`R116D_Hud.dc.html`](R116D_Hud.dc.html) - 116D Corners - In flight
- [`R116D_Attack.dc.html`](R116D_Attack.dc.html) - 116D Corners - The Ark under attack
- [`R116D_Toasts.dc.html`](R116D_Toasts.dc.html) - 116D Corners - The toast spot
- [`R116D_Sail.dc.html`](R116D_Sail.dc.html) - 116D Corners - The raid countdown
- [`R116D_Pause.dc.html`](R116D_Pause.dc.html) - 116D Corners - Pause, goal met
- [`R116D_Score.dc.html`](R116D_Score.dc.html) - 116D Corners - The end scoreboard
- [`R116E_Hud.dc.html`](R116E_Hud.dc.html) - 116E Edges - In flight
- [`R116E_Attack.dc.html`](R116E_Attack.dc.html) - 116E Edges - The Ark under attack
- [`R116E_Toasts.dc.html`](R116E_Toasts.dc.html) - 116E Edges - The toast spot
- [`R116E_Sail.dc.html`](R116E_Sail.dc.html) - 116E Edges - The raid countdown
- [`R116E_Pause.dc.html`](R116E_Pause.dc.html) - 116E Edges - Pause, goal met
- [`R116E_Score.dc.html`](R116E_Score.dc.html) - 116E Edges - The end scoreboard
- [`R116F_Hud.dc.html`](R116F_Hud.dc.html) - 116F Blocks - In flight
- [`R116F_Attack.dc.html`](R116F_Attack.dc.html) - 116F Blocks - The Ark under attack
- [`R116F_Toasts.dc.html`](R116F_Toasts.dc.html) - 116F Blocks - The toast spot
- [`R116F_Sail.dc.html`](R116F_Sail.dc.html) - 116F Blocks - The raid countdown
- [`R116F_Pause.dc.html`](R116F_Pause.dc.html) - 116F Blocks - Pause, goal met
- [`R116F_Score.dc.html`](R116F_Score.dc.html) - 116F Blocks - The end scoreboard

#### Rev 115 - Your Ark and the seat picker, five ways: hangar line-up, your seat first, pilot cards, formation, garage list

- [`R115A.dc.html`](R115A.dc.html) - Rev 115 A - Ark A: Hangar line-up; the picker slides in from the right (recommended)

### Tab: What's New  (`what-s-new`)

#### Rev 121 - What's new: the pop-up after an update and from Settings, four ways, featuring Voyages

- [`R121A.dc.html`](R121A.dc.html) - Rev 121 A - Poster: one window, the Ark over the HyperSea, three lines and Set sail (recommended) - interactive
- [`R121B.dc.html`](R121B.dc.html) - Rev 121 B - Pages: one feature a page, paged with LB / RB, Set sail on the last - interactive
- [`R121C.dc.html`](R121C.dc.html) - Rev 121 C - Changelog: the updates listed on the left, the picked one on the right - interactive
- [`R121D.dc.html`](R121D.dc.html) - Rev 121 D - Card: a small card slides in over Home and opens into the window - interactive
- [`R121Settings.dc.html`](R121Settings.dc.html) - Rev 121 Settings - Settings: the What's new row under Other opens the same window - interactive
- [`R121Notes.dc.html`](R121Notes.dc.html) - Rev 121 - notes: what each option does, where it opens from, what the build needs

### Tab: Frogma Website  (`frogma-website`)

#### Rev 126: calmer, made of the HyperSea - sky, cells, galaxy, flora and fauna; the galaxy map on Voyages; Tumult's storm hero

- `R126A.dc.html` (not copied yet) - Rev 126 A - Home - interactive
- `R126B.dc.html` (not copied yet) - Rev 126 B - Vessels - interactive
- `R126C.dc.html` (not copied yet) - Rev 126 C - Arcade - interactive
- `R126D.dc.html` (not copied yet) - Rev 126 D - Arena - interactive
- `R126E.dc.html` (not copied yet) - Rev 126 E - Voyages - interactive
- `R126F.dc.html` (not copied yet) - Rev 126 F - Pilots - interactive
- `R126G.dc.html` (not copied yet) - Rev 126 G - Studio - interactive
- `R126Notes.dc.html` (not copied yet) - Rev 126 notes

#### Rev 125: E as a site of pages, with the Fleet Codex, the Pilot Codex and a moving background

- `R125A.dc.html` (not copied yet) - Rev 125 A - Home: hero, story, four ways to play, fleet teaser, Press Start, get the game, latest news - interactive
- `R125B.dc.html` (not copied yet) - Rev 125 B - Vessels: the racing lane; every card and the button open the Fleet Codex full screen - interactive
- `R125C.dc.html` (not copied yet) - Rev 125 C - Arcade: all 49 arcade games in the Fleet Codex look, filtered and sorted by element - interactive
- `R125D.dc.html` (not copied yet) - Rev 125 D - Arena: its own page, the four arena games and how a match works - interactive
- `R125E.dc.html` (not copied yet) - Rev 125 E - Voyages: the story of the HyperSea, the squad and one Ark (in development) - interactive
- `R125F.dc.html` (not copied yet) - Rev 125 F - Pilots: the Pilot Codex, all 18 callsigns filtered by what they see - interactive
- `R125G.dc.html` (not copied yet) - Rev 125 G - Studio: blog, the team and contact - interactive
- `R125Notes.dc.html` (not copied yet) - Rev 125 - notes: the seven pages, Tumult, the moving background and how the codex stays current

#### Frogma Website

- `R123H.dc.html` (not copied yet) - Rev 123 H - Arcade Poster: the one Shombith picked to grow from (2026-11-22) - interactive

### Tab: Game Cards  (`game-cards`)

#### Rev 132 - Real frames with the vessel acting

- `R132Compare.dc.html` (not copied yet) - Rev 132 - Compare
- `R132M1.dc.html` (not copied yet) - Rev 132 M1 - M1 Frame + Light trail - interactive
- `R132M2.dc.html` (not copied yet) - Rev 132 M2 - M2 Frame + Hero shot - interactive
- `R132M3.dc.html` (not copied yet) - Rev 132 M3 - M3 Frame + Diorama - interactive
- `R132M4.dc.html` (not copied yet) - Rev 132 M4 - M4 Frame + Chase cam - interactive
- `R132Notes.dc.html` (not copied yet) - Rev 132 - notes: what each option changes, what is shared, what differs from the build

#### Rev 131 - Symbolic, three new ways

- `R131Compare.dc.html` (not copied yet) - Rev 131 - Compare
- `R131Y5.dc.html` (not copied yet) - Rev 131 Y5 - Y5 Light trail - interactive
- `R131Y6.dc.html` (not copied yet) - Rev 131 Y6 - Y6 Chase cam - interactive
- `R131Y7.dc.html` (not copied yet) - Rev 131 Y7 - Y7 Hero shot - interactive
- `R131Notes.dc.html` (not copied yet) - Rev 131 - notes: what each option changes, what is shared, what differs from the build

#### Rev 130 - The card's picture, eight more ways: real frames and signs of the play; the short line

- `R130Compare.dc.html` (not copied yet) - Rev 130 - Compare
- `R130S1.dc.html` (not copied yet) - Rev 130 S1 - S1 Frame - interactive
- `R130S2.dc.html` (not copied yet) - Rev 130 S2 - S2 Night grade - interactive
- `R130S3.dc.html` (not copied yet) - Rev 130 S3 - S3 Reel - interactive
- `R130S4.dc.html` (not copied yet) - Rev 130 S4 - S4 Window - interactive
- `R130Y1.dc.html` (not copied yet) - Rev 130 Y1 - Y1 Pictogram - interactive
- `R130Y2.dc.html` (not copied yet) - Rev 130 Y2 - Y2 Playbook - interactive
- `R130Y3.dc.html` (not copied yet) - Rev 130 Y3 - Y3 Diorama - interactive
- `R130Y4.dc.html` (not copied yet) - Rev 130 Y4 - Y4 Crest - interactive
- `R130Notes.dc.html` (not copied yet) - Rev 130 - Notes

#### Rev 129 - The Poster card in our font; Skim Race's picture made to look like the cell

- [`R129Compare.dc.html`](R129Compare.dc.html) - Rev 129 - Compare: the Poster card in our font, Skim Race in four pictures, at rest and hovered
- [`R129Row.dc.html`](R129Row.dc.html) - Rev 129 Row - Row: the Arcade with Skim Race inside the cell, and every state - interactive
- [`R129Notes.dc.html`](R129Notes.dc.html) - Rev 129 - notes: why the pictures miss the cell, the touch-ups, what a pick changes

#### Rev 128 - Game cards, six ways: Skim Race's arcade card beside the card we ship - look, motion and hover, light on performance

- [`R128Compare.dc.html`](R128Compare.dc.html) - Rev 128 - Compare: the shipped card and the six new ones side by side, hover each
- [`R128A.dc.html`](R128A.dc.html) - Rev 128 A - Depth: the picture in three planes that tilt with the pointer - interactive
- [`R128B.dc.html`](R128B.dc.html) - Rev 128 B - Racing line: a light runs the course through the rings; on hover the Squirrel flies it (recommended) - interactive
- [`R128C.dc.html`](R128C.dc.html) - Rev 128 C - Hero hull: the Squirrel breaks out of the frame and surges on hover - interactive
- [`R128D.dc.html`](R128D.dc.html) - Rev 128 D - Silver foil: a collectible card, foil that catches the light as it tilts - interactive
- [`R128E.dc.html`](R128E.dc.html) - Rev 128 E - Poster: the picture full bleed under a big title; the card slides open on hover - interactive
- [`R128F.dc.html`](R128F.dc.html) - Rev 128 F - Live loop: a still at rest, the game playing in the card on hover - interactive
- [`R128Notes.dc.html`](R128Notes.dc.html) - Rev 128 - notes: what each one moves, what it costs in Unity, the recommendation

### Tab: Toy Box  (`toy-box`)

#### Rev 144 G, picked: the variation panel and Today's activity, three ways

- [`R145H.dc.html`](R145H.dc.html) - Rev 145 H - Shelf tiles in Configure; Today as a banner - interactive
- [`R145I.dc.html`](R145I.dc.html) - Rev 145 I - Slide-open list in Configure; Today with a clock ring - interactive
- [`R145J.dc.html`](R145J.dc.html) - Rev 145 J - Pedestal and chips in Configure; Today as a live strip - interactive

#### Rev 144 - The Toy Box mix with Garrett's 2D toy glyphs: flat, and with depth

- [`R144F.dc.html`](R144F.dc.html) - Rev 144 F - the 2D toy glyphs, flat as drawn - interactive
- [`R144G.dc.html`](R144G.dc.html) - Rev 144 G - the same 2D glyphs baked with depth: extruded, bevelled, tilting on hover - interactive

#### Rev 143 - The Toy Box mix: D's lens cards with A's Configure, on the menu's gradient and sea lines

- [`R143E.dc.html`](R143E.dc.html) - Rev 143 E - D's Toy Box, A's Configure inside, gradient and sea lines behind, dark glass cards - interactive

#### Rev 142 - The Toy Box with motion: open, switch, spawn, and Navigate into the preview, four ways

- [`R142Compare.dc.html`](R142Compare.dc.html) - Rev 142 - the toy card four ways, the same toy, at rest and pointed at
- [`R142A.dc.html`](R142A.dc.html) - Rev 142 A - Portal: tall cards dealt in a row; the card grows into the preview; you fly through the toy's ring - interactive
- [`R142B.dc.html`](R142B.dc.html) - Rev 142 B - Orbit: the toys on a ring around you; the card flips to Configure; warp, and a vessel built from prisms - interactive
- [`R142C.dc.html`](R142C.dc.html) - Rev 142 C - Slide open: strips that slide open; the window splits into slats as you leave - interactive
- [`R142D.dc.html`](R142D.dc.html) - Rev 142 D - Lens: the lens irises into a round preview with a dial; you dive through it and rise out of a ripple (recommended) - interactive
- [`R142Notes.dc.html`](R142Notes.dc.html) - Rev 142 - notes: what was asked, the four, and what each costs in Unity

<!-- frogma.py readme: end -->
