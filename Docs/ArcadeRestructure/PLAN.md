# The arcade restructure: Mass-Space games and Party (Garrett, 2026-11-17)

The full plan is the Claude Doc **"Arcade restructure: cell duels and party games"**
(https://claude.ai/artifact/Qr8FMCmj3rUA7RnxReUc4Y). This page is the repo's copy of what is decided and what has
landed, so a session can find it without the doc.

## Garrett's words (2026-11-17)

"lets combine all mass games and space games into one filtered category in the arcade. systematically work your way
through vessels that have one and turn it into a duel for the cell match where players try to get fauna to spawn in
their domain. thus every mass-space game becomes the perfect training for brood rush. every charge game is training
for broadside, and every time game is training for regatta. then the remaining arcade games are not fixed to an
element (or two) they are labeled "party". scurry is the first that can be moved over. [...] creation and destruction
simply form a pair that should be scored and trained together, so it is fine if a vessel is poor at one as long as
they are great at the other."

## Garrett's direction for every vessel's arcade kit (2026-12-01, relayed by Yash)

Garrett said this to Yash in person on the evening of 2026-12-01. The quotes are **Yash's notes of Garrett's words**,
word for word as Yash wrote them. Garrett did not write this block: it is in his `/approve` queue so he can correct it.

- **The kit.** "every vessel's arcade game need to be charge time mass-space and party game. party games are games
  that dont teach anything, rather something fun that players can do with the vessels. But other game modes actually
  teach the vessels respective ability."
- **Party.** "Scurry is a party game, as it's about getting shit tones of crystals, as we can line up and collect
  multiple crystals. It should be relatable to player's own knowledge, no need to teach anything... Collecting crystals
  of scurry is not following the fundamental rules of hypersea, which is only one crystal in nucleus of the cell."
- **Priority.** "Mass - Space (1 game), Time and Charge games are first priorities, and party game can be developed
  later."
- **Time, and how Regatta is made.** "If racing game of a vessel is not fun (maybe time game), then we understand the
  movement of the vessel to be fun. We make the time game to ensure that. Then we train the AIs to move effectively,
  then we have AIs in regatta, by bringing the vessel to regatta, and thats how regatta will be made."
- **Time, per vessel.** "time -> fast movement good maneauver, squirrel can skim prisms and move faster, so we add
  tracks in squirrel, but dolphin can kinda slingshot with drifting, so it needs the target placed in good places so
  its fun to drift and race faster."
- **Mass-Space.** "mass-space -> creator or destroyer, but usually a kit stays either creator or destroyer."
- **Charge.** "charge -> when hitting a vessel with charge, the vessel looses its charge and space abilities
  momentarily. for squirrel, when jousted / hit by another vessel or it's charge / space abilities, then the squirrel
  looses it's stealing ability (space), but keeps skimming (time). For dolphin it stops the blast ability of dolphin
  (space-charge)."
- **The squad and the AIs.** "One of our three squad slots, we choose pilot, element, and vessel. We train AIs on 3
  core arcade game (mass-space, time, charge)."
- **Order of work.** "We need to restructure our 3 arcade games for each vessels, maybe go with Dolphin, Squirrel, and
  Swordfish first."
- **An idea, not a ruling.** "also we might need to collect omni crystals to upgrade L5"

### What it rules

| Ruling (Garrett, 2026-12-01, relayed by Yash) |
|---|
| Every vessel's arcade kit is four games: a Time game, a Charge game, ONE Mass-Space game and a Party game. |
| The Time, Charge and Mass-Space games teach the vessel's abilities. A Party game teaches nothing: it is something fun to do with the vessel that a player understands from what they already know. |
| The Time, Charge and Mass-Space games come first. A vessel's Party game can be made later. |
| Scurry is Party because collecting many crystals breaks the HyperSea's fundamental rule of one crystal, in the cell's nucleus. |
| A vessel's Time game is built around what makes that vessel's movement fun (tracks to skim for the Squirrel, targets placed where a drift slingshot is fun for the Dolphin). The AIs are trained there, then the vessel is brought to Regatta: Regatta is made from the vessels, in that order. |
| A vessel's Mass-Space kit is a creator or a destroyer, and usually stays one of the two. |
| A Charge hit takes the victim's Charge and Space abilities for a moment and leaves Time alone (the Squirrel loses its steal and keeps skimming; the Dolphin's blast stops). This is the silence rule as it stands (`Docs/ElementalAbilitySystem/SILENCE.md`). |
| The AIs are trained on the three core games (Mass-Space, Time, Charge). A squad slot is a pilot, an element and a vessel. |
| Each vessel's three core games are restructured to this, "maybe" the Dolphin, Squirrel and Swordfish first. |

### What it changes (the recording session's reading, not Garrett's words)

- **The Sparrow needs one Mass-Space game.** Earlier on 2026-12-01 Yash had decided provisionally, in Garrett's place,
  that the Sparrow gets no new game. That call is overturned.
- **The Squirrel's one Mass-Space team game stands** (built that day as "Treeline" on `claude/squirrel-games-192f41`,
  not merged).
- **An excused Mass or Space element no longer leaves a vessel without the pair.** `Docs/Reports/SIX_VESSEL_MATRIX.md`
  lists the Squirrel's Space and the Dolphin's Mass as excused; under this ruling each of them gets the one Mass-Space
  game. The same reading applies to the `no_game_ok` excuses in `Docs/ElementalLoop/GAME_KIT_ROSTER.md`; Garrett has
  not said so in those words.
- **A vessel flagged for a Time redesign because it does not fit the Regatta field** (the Tiger Moth and the Manta,
  `Docs/ElementalLoop/REDESIGN.md`) is now read the other way round: its Time game is made fun for its own movement
  first and Regatta is built from the trained vessels. Garrett did not name either vessel.

### The twelve questions Yash put to Garrett that evening

Asked by Yash on 2026-12-01 about the six Beta Phase 1 vessels (Squirrel, Sparrow, Dolphin, Swordfish, Thresher, Tiger
Moth). Only what the direction above answers is marked settled; the rest wait for Garrett's own answers.

| # | Question | State after this direction |
|---|---|---|
| 1 | Do the three provisional kit calls stand (Squirrel one Mass-Space game, Sparrow no new game, Tiger Moth's Waystation as it is)? | **Settled in part.** Squirrel: yes. Sparrow: **no, it needs one Mass-Space game.** Tiger Moth: not named. |
| 2 | May Yash sign fun and ladder passes for games his own sessions built? | Open. |
| 3 | How far may Yash change what an ability does without asking first? | Open. |
| 4 | Does each of the six need its merged Mass-Space game, or are separate Mass and Space games enough for now? | **Settled:** one Mass-Space game a vessel, a first priority beside Time and Charge. |
| 5 | Are hand-set AIs acceptable for the beta while Froglet Compute is paused? | Open. The AIs are to be trained on the three core games; whether a hand-set one may ship meanwhile was not said. |
| 6 | What does "done" mean for the six in 48 hours? | Open. An order was given: the Dolphin, Squirrel and Swordfish first. |
| 7 | Swordfish: 4 seats a mode, or 9? | Open. |
| 8 | Swordfish: is Quickdraw allowed in a race? | Open. |
| 9 | Swordfish: when do Palisade and Cleave merge into one Mass-Space game? | **Settled in direction:** with the Swordfish's restructure, which is among the first three; no date was given. |
| 10 | Tiger Moth Time: which way does the redesign go? | **Direction given, vessel not named:** make the Time game fun for the vessel's own movement, train the AIs there, then bring it to Regatta. |
| 11 | Fix the development-build crash on quit now, or after the six? | Open. |
| 12 | The Manta questions (its merge before the Dolphin pilot, "no new Mass or Space game", seats, one AI genome an element or one coupled, Soar and Redline, what I3 and I4 add) | **Settled in part:** one Mass-Space game a vessel; the Dolphin goes first. The rest are open; "train AIs on 3 core arcade game" bears on the genome question (`Docs/ElementalLoop/PLAYBOOK.md` section 9, decision 4) without deciding it. |

## Decided

| # | Ruling (Garrett, 2026-11-17) |
|---|---|
| 1 | Four arcade categories: **Time** (trains for Regatta), **Charge** (Broadside), **Mass-Space** (Brood Rush), **Party** (nothing downstream). `ArcadeCategory`, answered by `ModeGenre.CategoryFor`. |
| 2 | Each vessel's Mass and Space games become ONE Mass-Space game: Brood Rush's rule (fauna born under your nucleus claim score your team) in an environment built for that vessel, learning from its old games' I1-I4 environments. Creation and destruction score as one pair. |
| 3 | **Teams, not duels.** Brood Rush and the Mass-Space games play in teams like the other arena and party games. Every game opens to **9 vessels, at most 3 per team**; multi-seat vessels raise player counts later. |
| 4 | **Party games have no rules or boundaries** (Shombith agrees), but every exception is explicit and, where possible, told to the player in the card's description (`PARTY RULES: ...`). |
| 5 | Party now: **Scurry**, **Scarab Scramble**, **Maelstrom** (`ModeGenre.IsParty`). **Tollway stays** and is a big part of Mass-Space play. |
| 6 | Retired cards and code are **deleted**, not parked; anything of value is flagged first. |
| 7 | First vessels: Dolphin (pilot), Scarab, then the rest of the Regatta ten without Stoat (Sparrow, Urchin, Squirrel, Swordfish, Brittle Star, Serpent, Tiger Moth). Stoat later, after its rework. |

| 8 | I4 in a Mass-Space game: the brood hatches as fierce Mass and Space creatures that graze the exterior and hunt, in the controller's one colour (option A). |
| 9 | Standing rule: every vessel has a parameter and an L5 upgrade for all four elements, plus an omnicrystal ability. |
| 10 | Three teams in a Mass-Space match: the first team to 3 broods wins (2026-11-18). |
| 11 | With 9 vessels an arena hull is still flown once in the WHOLE match, not once per team (2026-11-18). |
| 12 | The Mass-Space end scoreboard: VC (volume a pilot increased in their own domain) + VD (volume they reduced from the opposing domains; a steal counts as both, shield shells and growth are VC, shrinking is lost) = their score, a personal measure independent of the win; summed per team. With two teams the difference of team totals must equal the difference of volume left at the end: a check that results are reported right. Super-shields broken shown too (2026-11-18). |

## Landed

| Date | What |
|---|---|
| 2026-11-17 | Categories: `ArcadeCategory`, `ModeGenre.IsParty` / `CategoryFor`, the arcade filter (All, Time, Charge, Mass-Space, Party), party cards draw no petal, party descriptions say their rules. Party games keep their genre for their intensity ladder and analytics. `elemental_loop.py` no longer counts a Party game in a vessel's kit. |
| 2026-11-18 | Nine vessels, three a team: the lobby carries 8 AI seats (protocol 35), the launch panel caps 9 and 3 a team (`SO_ArcadeGame.MaxPerTeam`, `TeamSeatCap`), 86 cell-ring cards say 9 players, Brood Rush opens to three teams (first to 3 broods). Arena hulls stay unique in the whole match, so an arena card seats at most its hull count. Fixed-spawn scenes and Maelstrom keep their caps. |
| 2026-11-18 | Volume books (`VolumeLedger`): every prism change books VC, VD and loss per pilot; the end count of the field is sent with Brood Rush's results; the scoreboard shows VC, VD and total per pilot, team sums and volume left, and the two-team check (gap shown and logged as a warning). Protocol 36. |
