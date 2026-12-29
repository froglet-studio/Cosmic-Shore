# Arcade fidelity mutation audit: does the launch matrix notice a broken game? (report for Yash)

**From:** a Claude Code session for Yash, 2026-12-13. **Branch:** `claude/gifted-lovelace-i8i86f` (written on
`claude/arcade-fidelity-s6-mutations`, merged there); pull request 2973 into `bleeding-edge` was opened on 2026-12-19
(of the audit, only the one break added with the review fix was run for it: "What was and was not run" below).
**Status:** run on the
no-Unity runner (the engine port) and, for two mutations, on the Amoebius real-play run. **Nothing here ran in the
Unity editor or on a device.**

Yash, 2026-12-13: "Whatever is there in the config panel should come in the game ... especially focusing on the
automated headless testing for this type of thing. So in future, whenever we make another 100 arcade mini games, we
should be able to get fast testing results, headless."

## What this is, and why

`python3 Tools/Build/arcade_fidelity.py` runs the launch matrix: every Arcade and Arena card (91) is opened on the real
configure modal, pressed, started, and SHOWN (panel) = LAUNCHED (GameDataSO) = SEATED (spawn) = REPORTED (scoreboard)
must hold. The matrix's own `Control_*` cases prove the comparison fires. They do not prove that the setups reach
every line of the game's launch chain: deleting the launch-time intensity write (a card shown on 4 that flew 1, Yash's
own example) left all 91 cards green.

The audit measures that. It breaks the GAME code one line at a time (44 small breaks: at the launch, at the spawn, on
the panel, in what the pedestals draw, at the end screen, in the remembered setup, in the intensity lock), runs the
matrix on each, and records whether a card turned red. A break no card notices is a hole: a bug of that shape can ship
green.

## The one command

    python3 Tools/Build/arcade_fidelity_mutations.py --jobs 2            # all 44 (the first 43 took 48 minutes)
    python3 Tools/Build/arcade_fidelity_mutations.py --only spawn.       # one group
    python3 Tools/Build/arcade_fidelity_mutations.py --list              # the mutations, and whether each still applies
    python3 Tools/Build/arcade_fidelity_mutations.py --markdown --json out.json

Needs the .NET 10 SDK, like the matrix. One mutation alone is about 2 minutes (a build, then about 30 s of tests);
`--jobs N` runs N at a time, each in its own temporary worktree of HEAD (so it tests the committed tree). Without
`--jobs` it mutates the working tree in place, restores it whatever happens, and refuses to start on a modified file.
Exit 0: every mutation is caught or is a listed known hole. 1: one is unexpectedly not caught. 2: a mutation is STALE
(the game code moved and its old text no longer matches exactly once; fix the entry), or a run could not start.

**When to run it:** after changing the matrix, the rig or the launch chain; not on every commit. When a new line
starts carrying a launch term (a new setting on the panel), add a mutation for it: an entry is the file, the old text,
the new text, and one line on what a player would see.

## Result (2026-12-13, branch head, default setups and seed)

**43 of 43 caught. 41 by the matrix's cards, 1 by a test of the matrix run that runs every scoring rule, 1 by real
play only.** The unmutated matrix is green: 91 cards, 1,915 setups, 2,399 launches.

**A 44th break was added on 2026-12-19** with the fix it measures (the review of pull request 2973: a remembered AI
on a team the card does not seat), and run alone on that day's tree: caught, by the named test that opens Astro League
on a lineup an older build saved. It is the table's last row. So 44 of 44 are caught: 43 measured on 2026-12-13 and
not run since, 1 measured on 2026-12-19.

| Mutation | Where | What a player would see | Result | Caught by | Cards red | First mismatch |
|---|---|---|---|---|---|---|
| `launch.card-not-synced` | launch | Start loads whatever game was launched before (or none): another scene, another mode, another hull list. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED mode: AstroLeague -> Random` |
| `launch.intensity-not-written` | launch | A card re-opened on its remembered Intensity 4 and started untouched flies Intensity 1 (the menu re-seeded the shared field while the card was open). | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [the menu's seed lands before Start, seed 0] SHOWN -> LAUNCHED intensity: 2 -> 1` |
| `launch.intensity-off-by-one` | launch | Every match flies one intensity above the one the row lights. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED intensity: 2 -> 3` |
| `launch.seat-count-off-by-one` | launch | One more AI flies than the lineup shows. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED seatCount: 2 -> 3` |
| `launch.ai-count-one-short` | launch | The last AI on the lineup never spawns: a 1 v 1 v 1 flies as 1 v 1. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED ai.Count: 1 -> 0` |
| `launch.ai-domains-reversed` | launch | The AI seats fly each other's teams: the AI shown on Gold flies Ruby and the one shown on Ruby flies Gold. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] SHOWN -> LAUNCHED ai[0].domain: Jade -> Ruby` |
| `launch.ai-domain-dropped` | launch | The last AI's team is not sent: it is re-drawn balanced, so a teammate placed on Gold can turn up on Ruby. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED ai[0].domain: Ruby -> Blue` |
| `launch.ai-own-level-not-written` | launch | An AI whose pedestal says Hard flies the match's level like every other AI. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] SHOWN -> LAUNCHED ai[0].level: Legendary -> Hard` |
| `launch.match-level-not-written` | launch | The difficulty row says Hard and every AI flies Medium. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [launch, menu, launch untouched, seed 0] first launch: SHOWN -> LAUNCHED ai[0].level: Hard -> Medium` |
| `launch.ai-hulls-not-written` | launch | The hull picked for an ally AI on an arena card is ignored: it flies a drawn hull. | CAUGHT | matrix cards | 4 of 91 | `ArcadeGameAstroLeague [a hull picked for each AI, seed 0] SHOWN -> SEATED ai[0].hull: Scarab -> Swordfish` |
| `launch.domains-not-held` | launch | Nothing pins the pilots to the team their chip showed at Start: a late write between Start and the spawn (the 2026-12 Slingshot bug) moves a pilot and the match keeps it. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [a pilot moved after Start, seed 0] LAUNCHED -> SEATED humans[0].domain: Ruby -> Jade` |
| `launch.human-held-on-jade` | launch | A pilot who picked Ruby or Gold flies Jade. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [domain after the bots were drawn, seed 0] SHOWN -> LAUNCHED humans[0].domain: Ruby -> Jade` |
| `launch.domain-count-one-short` | launch | A three-team match is set up for two teams: the third team's scoring and territory are missing. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED domainCount: 2 -> 1` |
| `launch.domain-count-not-written` | launch | The match keeps the domain count of the launch before it (or the default). | CAUGHT | matrix cards | 88 of 91 | `ArcadeGameBends [seat count after placing AI, seed 0] SHOWN -> LAUNCHED domainCount: 3 -> 2` |
| `launch.hull-not-committed` | launch | On a card with no SELECT VESSEL step, a hull written before the pilot's Player existed is never written again: the pilot flies the hull of their last match. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [the menu's seed lands before Start, seed 0] SHOWN -> LAUNCHED humans[0].hull: Swordfish -> Squirrel` |
| `launch.hull-always-dolphin` | launch | Whatever hull the strip shows, the pilot's own hull is sent as Dolphin. | CAUGHT | matrix cards | 88 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED humans[0].hull: Squirrel -> Dolphin` |
| `launch.shared-hull-not-written` | launch | On an arena card a pilot who claimed a Dolphin flies the menu's Squirrel when the menu's seed lands between the claim and Start. | CAUGHT | matrix cards | 6 of 91 | `ArcadeGameAstroLeague [the menu's seed lands before Start, seed 0] LAUNCHED -> SEATED humans[0].hull: Swordfish -> Squirrel` |
| `lock.remembered-level-above-the-ceiling` | lock | A card remembered on Intensity 4 opens lit on 4, and launches 4, for a player who has unlocked 2. | CAUGHT | matrix cards | 4 of 91 | `ArcadeGameGlasshouse [random 3, seed 1711002291] launch 2 of 2: SHOWN intensity: the row lights 0 (0 = no button), the card holds 4` |
| `lock.locked-level-pressable` | lock | Every level of a card is drawn unlocked and can be picked and flown, earned or not. | CAUGHT | matrix cards | 16 of 91 | `ArcadeGameBlastline [random 10, seed -96718640] launch 1 of 2: a press on locked level 4 moved the row: lit 1 -> 4, held 1 -> 4` |
| `spawn.placed-domain-ignored` | spawn | Every AI is re-balanced by the match: two AI placed on Ruby fly one on Ruby and one on Gold. | CAUGHT | matrix cards | 90 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] LAUNCHED -> SEATED ai[1].domain: Ruby -> Jade` |
| `spawn.placed-domain-reversed` | spawn | AI seat i flies the team placed for the seat at the other end of the list. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] LAUNCHED -> SEATED ai[0].domain: Jade -> Ruby` |
| `spawn.human-moved-while-counting` | spawn | The match counts each pilot on another team while it sizes the match and balances the AI: the domain count widens for a team nobody picked and unplaced AI balance against the wrong side. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] logged an error: [ArcadeLaunch] Host pressed Start on Jade and was moved to Ruby by:` |
| `spawn.human-seated-on-another-team` | spawn | Every pilot is seated on another team than the one their chip showed at Start. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] LAUNCHED -> SEATED humans[0].domain: Jade -> Ruby` |
| `spawn.humans-not-reseated` | spawn | A pilot moved between Start and the spawn stays where the late write put them (the launch lock is never applied). | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [a pilot moved after Start, seed 0] LAUNCHED -> SEATED humans[0].domain: Ruby -> Jade` |
| `spawn.pick-does-not-widen` | spawn | A pilot on Gold in a match set to two teams does not get a third team: Gold is outside the active set and is not scored. | CAUGHT | matrix cards | 86 of 91 | `ArcadeGameBends [domain after the bots were drawn, seed 0] LAUNCHED -> SEATED domainCount: 3 -> 2` |
| `spawn.ai-hull-pick-ignored` | spawn | The hull picked for an AI seat is ignored by the match: it flies the template's or a drawn one. | CAUGHT | matrix cards | 4 of 91 | `ArcadeGameAstroLeague [random 11, seed -1704777069] launch 1 of 2: LAUNCHED -> SEATED ai[0].hull: Squirrel -> Scarab` |
| `spawn.seat-level-ignored` | spawn | Every AI flies the match's level: an AI set to Legendary on its own pedestal flies Medium. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] SHOWN -> LAUNCHED ai[0].level: Legendary -> Hard` |
| `spawn.for-seat-rule-ignores-seat` | spawn | The one rule for 'a seat's own level, else the card's' returns the card's for every seat, on the panel and in the match alike: picking a level with an AI selected changes nothing anywhere. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] PRESSED -> SHOWN ai[0].level: Legendary -> Hard` |
| `loop.ai-level-from-the-match` | spawn (instance loop) | Inside the spawner's own loop every AI pilot is configured with the match's level, not its seat's. | CAUGHT (by real play only) | real play | 0 of 91 | ` [real play: CAUGHT on SkimRace (2 setups): [r1, seed 20294214] SHOWN -> SEATED ai{domain,level,hull}: Gold/Legendary/Squirrel -> Gold/Medium/Squirrel]` |
| `panel.intensity-row-lights-another` | panel | The card opens with another intensity button lit than the one it will fly. | CAUGHT | matrix cards | 87 of 91 | `ArcadeGameBends [default, seed 0] SHOWN intensity: the row lights 2 (0 = no button), the card holds 1` |
| `panel.intensity-press-not-drawn` | panel | Pressing an intensity changes the match but the row keeps the old button lit. | CAUGHT | matrix cards | 87 of 91 | `ArcadeGameBends [launch, menu, launch untouched, seed 0] first launch: SHOWN intensity: the row lights 1 (0 = no button), the card holds 4` |
| `panel.human-seat-on-another-team` | panel | A pilot's seat on the lineup is handed another team than the one they stand on. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED humans[0].domain: Ruby -> Jade` |
| `panel.ai-seat-on-another-team` | panel | An AI's seat on the lineup is handed another team than its config entry. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> LAUNCHED ai[0].domain: Jade -> Ruby` |
| `panel.ai-seat-level-of-seat-0` | panel | Every AI's seat is handed the first AI's level. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] PRESSED -> SHOWN ai[1].level: Easy -> Legendary` |
| `panel.ai-seat-hull-of-seat-0` | panel | Every AI's seat is handed the hull picked for the first AI. | CAUGHT | matrix cards | 4 of 91 | `ArcadeGameAstroLeague [a hull picked for each AI, seed 0] SHOWN -> LAUNCHED ai[1].hull: Scarab -> Swordfish` |
| `view.pedestal-drawn-on-another-team` | panel (drawn) | Every pedestal is drawn in another team's colour than its seat: 'I chose one Gold, one Jade, one Ruby' looks like another roster on the panel itself. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SHOWN -> DRAWN humans[0].domain: Jade -> Ruby` |
| `view.ai-level-label-is-the-cards` | panel (drawn) | Every AI pedestal's label names the match's level, also the AI that was set to its own. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [what was pressed is what is shown, seed 0] SHOWN -> DRAWN ai[0].level: Legendary -> Hard` |
| `view.hull-icon-of-seat-0` | panel (drawn) | Every pedestal draws the first seat's hull icon. | CAUGHT | matrix cards | 6 of 91 | `ArcadeGameAstroLeague [a hull picked for each AI, seed 0] SHOWN -> DRAWN ai[0].hull: Scarab -> Squirrel` |
| `end.result-under-the-first-rows-team` | end screen | Every pilot's result carries the first pilot's team: the end screen shows one team. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [default, seed 0] SEATED -> REPORTED ai[0].domain: Ruby -> Jade` |
| `end.ladder-row-under-the-first-header` | end screen | On a team scoreboard every pilot's row is coloured as the first team's. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [seat count after placing AI, seed 0] SEATED -> REPORTED ai[0].domain: Ruby -> Blue` |
| `rule.skim-race-row-team` | end screen (a mode's scoring rule) | Skim Race's own scoring rule builds every pilot's row under the first pilot's team. | CAUGHT (by its own test) | a test of the matrix run and real play | 0 (EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam) | `EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam: a scoring rule builds a pilot's row under another team: [real play: CAUGHT on SkimRace (2 setups): [r1, seed 20294214] SHOWN -> REPORTED domainCount: 2 -> 1]` |
| `remembered.intensity-one-lower` | remembered | A card launched on Intensity 4 re-opens on 3. | CAUGHT | matrix cards | 87 of 91 | `ArcadeGameBends [launch, menu, launch untouched, seed 0] LAUNCHED -> RE-OPENED intensity: 4 -> 3` |
| `remembered.pilot-on-another-team` | remembered | A pilot who launched on Gold finds themselves on Jade the next time the card opens. | CAUGHT | matrix cards | 91 of 91 | `ArcadeGameAstroLeague [launch, menu, launch untouched, seed 0] LAUNCHED -> RE-OPENED humans[0].domain: Ruby -> Jade` |
| `remembered.ai-on-a-team-the-card-cannot-seat` (2026-12-19) | remembered | A lineup an older build saved with an AI on Gold re-opens Astro League, a two-team card, with that AI still on Gold: it is launched and flown on a team the match never scores. | CAUGHT (by its own test) | a test of the matrix run | 0 (AstroLeague_ARememberedAiOnATeamTheCardCannotSeat_ComesBackOnATeamItSeats) | `AstroLeague_ARememberedAiOnATeamTheCardCannotSeat_ComesBackOnATeamItSeats: the panel shows an AI on a team it does not offer` |

"Cards red" under 91 is not weakness by itself: only the 4 Arena cards let an AI be put in a hull, 4 cards have one
intensity, and so on. Two are thinner than they should be and are worth a named setup: the two `lock.` mutations are
reached by random setups only (4 and 16 cards).

## How it got there: the first audit found ten holes

The first full run (40 mutations, the matrix as of `348b0fa2`) caught 30. The other ten, and what closed each:

| Hole | Why every card stayed green | Closed by |
|---|---|---|
| `launch.intensity-not-written` (Yash's example) | No setup had the menu re-seed the shared intensity while the card was open | S2: the per-card setup "the menu's seed lands before Start" |
| `launch.domains-not-held`, `spawn.humans-not-reseated` | No setup moved a pilot between Start and the spawn, so holding and re-seating had nothing to do | Per-card setup "a pilot moved after Start" |
| `launch.hull-not-committed` | Nothing overwrote the pilot's hull while the card was open, so Start's commit had nothing to repair | S2's menu-seed setup, and the per-card setup "the pilot's hull overwritten while the card is open" |
| `spawn.for-seat-rule-ignores-seat` | The panel and the match read the same rule: SHOWN = LAUNCHED = SEATED on the wrong value | A new stage, PRESSED -> SHOWN: per-card setup "what was pressed is what is shown" |
| `view.pedestal-drawn-on-another-team`, `view.ai-level-label-is-the-cards`, `view.hull-icon-of-seat-0` | SHOWN was read from the modal's seat model, never from what the pedestals draw | A new stage on every launch, SHOWN -> DRAWN: each pedestal's team tint, level line and hull icon |
| `rule.skim-race-row-team` | REPORTED built its own scoreboard rows; no mode's scoring rule ran | `EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam`: all scoring rules, three pilots on three teams; also caught by real play |
| `loop.ai-level-from-the-match` | The line is inside the spawner's instance loop, which needs a loaded scene | Not closable in the matrix. Real play catches it (Skim Race, the random setup that gives an AI its own level) |

Three more were caught on one card and one seed only (an AI hull pick). The per-card setup "a hull picked for each AI"
now reaches them on all four Arena cards.

The new setups and readings are in `Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityHolesTests.cs` (the same partial
class as the matrix). Each card now runs 21 setups.

## What it cannot tell you

- **The spawner's own loop and a mode's own scene.** The matrix's SEATED stage runs the spawner's decision statics, not
  `SpawnAIs` in a loaded scene. A break inside the instance loop is the real-play run's to catch
  (`arcade_fidelity.py --realplay`); the audit plays the two mutations that name a card for it
  (`realplay=`), about 5 minutes each. Real play covers what its random setup happens to press: a different seed could
  miss `loop.ai-level-from-the-match`.
- **Per card, a scoring rule.** The scoring-rule check runs each rule class once on a fresh instance, not each card's
  authored rule asset in its scene.
- **Mutations nobody wrote.** 44 of 44 means these 44. A launch term on a line with no mutation is unmeasured. The
  review of pull request 2973 found such a line on 2026-12-19: the restore of a remembered AI's team. No card could
  have caught a break there, because the bug needed a record that no setup of the matrix started from, and the four
  stages agreed with each other on the wrong team. The matrix now opens a card on such a record and holds every launch
  to the card's own teams (`ARCADE_LAUNCH_FIDELITY.md`, section 5 row 12), and the line has its mutation.
- **A state the current game cannot write.** The matrix starts from a card nobody has launched or from a launch the
  current panel made. What an older build left on disk (a saved lineup, a profile) is covered only where a named test
  writes such a record by hand: today, that one test.
- **A consistent wrong picture.** DRAWN reads the team tint, the level line and the hull icon. A pedestal's name,
  portrait or layout is not read.
- **Unity.** The engine port stands in for the editor. Nothing here was run in Unity.

## What was and was not run

Run: the full audit above (48 min, `--jobs 2`); the merged matrix (green); `unity_refcompile` player and editor (no
errors in project code). Ship gates: only the five failures the trunk already has (doc_summaries, card_short_lines,
colour_trace, colour_grade, the pilot author check). Not run: anything in the Unity editor; real play beyond Skim Race.

**On the parent branch after the merge** (`ebb982a1eb`): `--list` says all 43 mutations still apply to the code, and
four were run again, in place: `launch.intensity-not-written`, `spawn.placed-domain-reversed`,
`view.pedestal-drawn-on-another-team` and `end.result-under-the-first-rows-team`. Each was CAUGHT, on 91 of 91
cards. The other 39 were not run again there.

**For the pull request (2026-12-19, `bleeding-edge` merged in):** `--list` says all 43 mutations still apply to
the merged code, and the matrix is green on it (91 cards, 1,915 setups, 0 mismatches). No mutation was run again.

**After the review fix (2026-12-19, `bleeding-edge` merged in a third time):** `--list` says all 44 apply. The new one,
`remembered.ai-on-a-team-the-card-cannot-seat`, was run in place: CAUGHT by its own test and by no other, 77 s for the
mutated run and 2.6 minutes with the unmutated run first. The other 43 were not run again. The matrix is green on
that tree: 91 cards, 1,915 setups, 2,399 launches, 0 mismatches, 175 of 175 tests.
