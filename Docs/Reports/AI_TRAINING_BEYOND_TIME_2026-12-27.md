# AI training beyond Time: where it stands and what blocks it (2026-12-27)

**For:** Garrett. **From:** Yash (AI owner), written by his session. **Branch:** `claude/funny-mayer-bv1bl5`, cut from
`Ys-work` at `f22242819f`. Not on `bleeding-edge`. Counts are from `Docs/ElementalLoop/STATUS.md` (the loop board) and
the Vessel AI status page of the same day (https://claude.ai/artifact/NyjpoghhAEKwHudTFB8nsc). Nothing here was flown
in the Unity editor.

## 1. In one paragraph

The Time AIs are mostly trained (14 of 23 vessels built, 3 in work). Outside Time almost nothing is: Charge has 2 of
23, Mass 5, Space 6. Today's attempt to train the others found the reason no real-game training ran this week, and by
the end of the hour a way through it. **The headless player (Amoebius, the judge every AI search races in) ran out of
memory while loading the menu**, then waited for a menu that never came. It parses the whole fauna and cell catalogue
at menu load, and that catalogue grew from 261 lifeform assets on December 19 to 3,337 today, with 24,748 fauna mesh
files (2.2 GB of text). One player now holds about 10 GB. **Three .NET memory settings, now in the shared judge, get it
to the menu in about 150 seconds, and matches fly again**: one at a time on a 16 GB machine, about 3 minutes a match.
The first Charge matches outside Sentry flew today (Undertow, Bullrush, Jackstraw and Pod Hunt, shipped AIs,
baselines only). No AI number
was changed. What is left is machine time, not a missing tool: about 44 AIs at one match at a time, with Froglet
Compute paused. The loader's cost (10 GB and a 150 s boot for every match) is still Shombith's engine meeting the
December creature and cell growth, and fixing it would make every search about three times faster.

## 2. Step 3 (an AI on I1-I4) per element, from the loop board

| Element | Built | In work | To do | No game or excused | Built are |
|---|---:|---:|---:|---:|---|
| Time | 14 | 3 | 6 | 1 | Angler, Dolphin, Goby, Jacks, Meerkat, Rhino, Serpent, Shrike, Sparrow, Squirrel, Stoat, Swordfish, Thresher, Wrasse |
| Charge | 2 | 0 | 21 | 1 | Meerkat (Sentry, trained), Swordfish (Riposte, judged) |
| Mass | 5 | 0 | 11 | 8 | Goby, Meerkat, Shrike, Swordfish, TigerMoth |
| Space | 6 | 0 | 12 (+1 redo, Grizzly) | 5 | Dolphin, Goby, Meerkat, Shrike, Swordfish, TigerMoth |

No step is `done`: every "built" still waits for a person's check in Unity. 44 AIs are to do outside Time.

## 3. What blocks it, biggest first

| # | Blocker | Measured or read | Whose | What unblocks it |
|---|---|---|---|---|
| 1 | **One headless player holds 10 GB and takes 150 s to reach the menu** (it did not boot at all until the fix below) | 2026-12-27, `Ys-work`, 4 cores and 16 GB. With .NET's default heap limit: `OutOfMemoryException` while loading `Menu_Main`, the menu reached after 600 to 890 s of wall time or never, every match `scene-not-ready` (seven tries across five sessions). The file trace shows the menu load reading every `Assets/_SO_Assets/Lifeforms/* Fauna <Element>.asset`, its prefab and its meshes (about 2 minutes), then every cell config and its part meshes. The menu reaches them through `Toy_SpawnMatrix.asset` (Toybox and Codex, 3,389 references) and each game scene through `EcologySpeciesCatalog.asset` (4,645 references). On 2026-12-13 three players ran side by side on this machine size; today one does, and a second match in the same process ran out of memory | The loader is Amoebius (Shombith). The catalogue growth is the creature and cell work merged 2026-12-24 to 27 (Garrett's lane) | **Worked round today**: `regatta_judge.py` sets `DOTNET_GCHeapHardLimitPercent=5A`, `DOTNET_GCConserveMemory=7`, `DOTNET_gcConcurrent=0` and runs as many players as memory holds (one on 16 GB). The real fix is still open: catalogue references loaded on first use, not at scene load (engine), or catalogues that hold names and load a species when a cell sows it (game) |
| 2 | **Froglet Compute is paused** (Shombith, 2026-11-06) | Every search since has been a hand search in one session on one machine, and that machine now flies one match at a time. The Sentry search was about 21 candidates | Shombith | His call. This is now the biggest limit on how many AIs get trained |
| 3 | The judge knew only five combat games (Broadside, Pod Hunt, Jackstraw, Riposte, Sentry) | Read from `RaceJudge.cs` | Yash's tooling, in Shombith's engine | **Done today on this branch** (section 4): any game scored on combat points can be judged. One Undertow match flown on it |
| 4 | Seven Charge games need more than numbers | The Bends, Snap, Dog Fight and Railrush have no settings asset with AI numbers; Joust, Dustup and Hood are not scored on combat points | Yash (each game's AI) | One session a game: give the AI its numbers in a settings asset, or a judge for its own score |
| 5 | Decisions that are Garrett's | What the Mass and Space skills are (`AI_PLAN.md` section 7.3); nine vessels flagged for redesign (Angler, Honeyguide, Jacks, Manta, Meerkat, Orca, Serpent, Tiger Moth, Wrasse); Grizzly Charge needs a different ending before it can train; whether Charge is scored on petals or the game's points while a Charge 0 start cannot lose a whole petal (Sentry used points) | Garrett | His answers |
| 6 | The order of the loop | Steps 1 and 2 (fun, the I1-I4 ladder) come before step 3. Twelve fun passes wait for a person to fly them and answer the fun card | Any of the core four | A flight and a card each |
| 7 | Not checked in Unity | The per-attacker petal count (built 2026-11-23) the Charge score reads | Yash, in the editor | One Charge match watched with the count on screen |

## 4. What was done on 2026-12-27

- **Found, measured and worked round blocker 1.** A stack sample and a file trace of the stuck player gave the cause
  of the memory; the Bullrush session found the three .NET settings that let it boot; they are now in the shared judge
  (`Tools/Compute/evaluators/regatta_judge.py`), so every judge script gets them, with a worker count that follows
  free memory.
- **The judge takes any combat-point game** (`Port/src/CosmicShore.Player/RaceJudge.cs`, spec `"combat": true`): the
  scene's own controller, combat points, the mode's own target or the time limit. The player builds with it (0
  errors); `unity_refcompile` RESULT OK. **Flown once**: Undertow, four Scarabs 2v2, Legendary, I2, seed 1200. The
  match ended at 28.6 s of game time on the game's own 12-point target (Ruby 3 and 9, Jade 0 and 0; 4 petals taken,
  all by Ruby), 184 s of wall time, no exception.
- **One Charge judge and one Charge search for eleven games** (`Tools/Compute/evaluators/charge_judge.py`,
  `charge_ai_search.py`): Shockfront (Stoat), Undertow (Scarab), Corona (Manta), Kelpwood (Angler), Flatline (Brittle
  Star), Standoff (Grizzly), Flitstrike (Honeyguide), Stingherd (Jacks), Marionette (Jewel Wasp), Larder (Shrike),
  Cleaner Ram (Wrasse). Mirror matches, 2v2, the game's own AI, I1-I4 scored together (mean plus half the worst rung),
  grown from the shipped numbers, confirmed against the untouched asset on fresh seeds, written only by `write`.
  **The judge has flown its first baseline** (`charge_judge.py --game Undertow`; the search script has not run):

  | Undertow, shipped Scarab AI, Legendary, 60 s, one seed | Points a seat a minute | Petals taken a seat a minute | Ended |
  |---|---:|---:|---|
  | I1 | 0.75 | 0 | time limit |
  | I2 (the hand-flown match above) | 6.29 | 2.10 | 12-point target at 28.6 s |
  | I3 | 3.00 | 1.00 | time limit |
  | I4 | 3.75 | 1.25 | time limit |

  One seed a rung is a floor, not a score: I2 against I3 shows how far one seed swings. A search needs two seeds or
  more a rung and 180 s matches. I1 starts at Charge 0, where a strike cannot take a whole petal (blocker 5).
- **Four parallel sessions** for the games that already had a judge. Section 6 records what each returned.

No AI number was changed. No loop step was marked.

## 5. What to do next, one session each, in this order

Every command needs the player built first (`.claude/skills/vessel-ai/SKILL.md`). One session, one game, one match at
a time on a 16 GB machine.

1. **Charge, the PC vessels first:** `charge_ai_search.py run --game Undertow --out DIR`, then `confirm`, then
   `write` (Scarab); the same for Shockfront (Stoat) and Corona (Manta).
2. **Charge, the games with a judge and a search script already on a branch:** Bullrush (Rhino), Jackstraw
   (Thresher), Pod Hunt (Orca): fly the search from section 6's branches.
3. **Charge, the other eight games on the list** in section 4, one session a game.
4. **The seven Charge games of blocker 4**, one session a game, The Bends and Joust first (PC vessels).
5. **Mass and Space:** `massspace_ai_search.py run --hull <hull>` for the hulls it lists and the board marks to do
   (Scarab, Sparrow, Urchin, Honeyguide, Wrasse); then add the hulls it lacks (Squirrel in Treeline, Rhino, Thresher,
   Orca, Angler, Brittle Star, Jacks, Jewel Wasp, Manta).
6. **Time, the six to do:** Brittle Star, Grizzly, Jewel Wasp, Orca, Scarab, Tiger Moth (`time_ai_search.py`).
7. **Make the player light again** (blocker 1's real fix; Shombith's engine, with whoever owns the catalogues). Not
   needed to start, but it turns one match at a time into three and removes the 150 s boot's memory risk.

What it costs today: one 60 s match is about 3 minutes (2.5 of them the boot). But the Jackstraw candidate above
shows 60 to 120 s matches on one or two seeds cannot rank candidates: a lead of twice the shipped score vanished on a
fresh seed. A search needs matches of 300 s (or to the game's target) and three seeds or more a candidate. That is
about 20 minutes a candidate a seed on I1-I4, an hour a candidate, and about a day for one game's search of 20
candidates on one 16 GB machine. Forty-four AIs are then about six machine-weeks one after another; six sessions side
by side bring that to about a week. With Compute running, or the loader fixed, it is a few nights.

## 6. What the parallel sessions returned

All four first met the boot wall (blocker 1 before the fix); all four flew a shipped baseline once they had the three settings. No AI number was changed by any of them.

| Session | Branch (pushed, no PR) | What it has | Matches flown |
|---|---|---|---|
| Rhino, Bullrush (Charge) | `claude/ai-train-bullrush-1227` | `bullrush_judge.py`, `bullrush_search.py` (Bullrush launches through the Jackstraw path with its own card, no C# change), a write-up in `BULLRUSH.md`. **Found the three .NET settings** | **Shipped baseline, Legendary, 60 s, one seed a rung: I1 0.25, I2 0.50, I3 0.25, I4 0.50 gores a seat a minute, composite 0.50. No petal taken in any match.** One gore moves a rung by 0.25, so it is a floor, not a score to compare candidates on |
| Thresher, Jackstraw (Charge) | `claude/ai-train-jackstraw-1227` | `jackstraw_judge.py`, `jackstraw_search.py` with a 28-candidate one-gene sweep, a write-up in `JACKSTRAW.md` | None before the fix (menu at 890 s, `scene-not-ready`, 13 out-of-memory exceptions). **With it, the shipped baseline, Legendary, 120 s, one seed: I1 0.37, I2 0.50, I3 0.37, I4 0.75 strikes a seat a minute (petals 0, 0.25, 0.12, 0.50), composite 0.687.** Three shipped seeds: composite 0.687, 0.812, 0.656. **One candidate flown, `aiRunOutDistance` 80 (shipped 200): 1.366 on seed 1, then 0.562 on a fresh seed, below shipped on that seed. Not confirmed, nothing written.** The lead was seed luck: a 120 s match holds 2 to 8 strikes and a rung moves by up to 0.72 between seeds. 20 matches scored |
| Orca, Pod Hunt (Charge) | `claude/ai-train-podhunt-1227` | `podhunt_search.py`, `podhunt_judge.py` takes the AI level, a write-up in `PODHUNT.md`, two candidates to fly first (`aiScanRange` 2000, `aiStandoff` 120, from reading the helm, not measured) | None before the fix (three matches, out of memory each time). **With it, the shipped baseline, Legendary, 120 s, one seed: I1 0.125, I2 0.875, I3 0.5, I4 0.125 blasts a seat a minute, composite 0.469. No petal taken on any seat**, and no match near its 15-blast target |
| Scarab, Tollway and Wrecking Ball (Mass-Space) | `claude/ai-train-scarab-massspace-1227` | Write-ups in `TOLLWAY.md` and `WRECKING_BALL.md`. Two findings: the earlier search in `Docs/AI_SYSTEM/massspace_ai.json` marks the Scarab `"ship": false` because timing, aggression and throttle do not move either game, so the Scarab needs different genes; and `massspace_ai_search.py` records a baseline with no rates when a match times out and carries on | None before the fix (menu at 608 s, no seats). **With it, the shipped baseline, I1-I4, one seed, 200 s, eight matches: Tollway 290 to 292 and Wrecking Ball 290 to 297 volume a second a seat on every rung, all within 2.4%.** Volume destroyed is 0 to 149 a seat against 58,000 or more created, and Wrecking Ball's AI pressed nothing: both are trail only at every rung, so the rungs and the AI change nothing the score reads. Tollway I2-I4 is 1,205 to 1,381 in the earlier search file; today's matches do not show it, not explained |

The zero petals matter: the plan scores Charge on petals taken. Bullrush's gores took none in four matches and Pod
Hunt's blasts none in four, while Jackstraw took a few and Undertow's one I2 match took four. Bullrush also scored a
gore at I1 with Charge 0, which `BULLRUSH.md` says should not happen. Which score each game is trained on is one of Garrett's open
decisions (blocker 5).

### After the hour: the searches Yash approved (final state, 2026-12-29 13:15 UTC; every session has stopped)

Four searches, one session each, 300 s matches (or to the target), three seeds a candidate, a winner confirmed
against shipped on three fresh seeds. Numbers as each session reported them; none re-flown by the parent session.

| Game | Shipped baseline (composite) and its seed swing | State |
|---|---|---|
| Undertow (Scarab) | 7.38 points a seat a minute, swing 1.92 | **Confirmed and written on `claude/ai-train-undertow-1227` (971c3f67db), through `author_undertow_assets.py`:** `aiDashRange` 60 to 120, `aiInterceptLeadSeconds` 0.6 to 1.8. Fresh seeds: shipped 6.77, new 17.20, gap 10.43 against a bar of 4.42, no rung lost, petals about 2.5 times shipped on I2-I4. 168 matches. Mirror matches: it shows more plate dashes land, not a better opponent for a person. Matches now end in about 21 s (52 s shipped), so the score is near its ceiling. Not merged, not signed off, not flown in Unity |
| Jackstraw (Thresher) | 0.747 strikes a seat a minute, swing 0.210 | **Confirmed and written on `claude/ai-train-jackstraw-1227` (1aaf559279), through `author_jackstraw_assets.py` and the matching initializer in `JackstrawSettingsSO.cs`:** Legendary `aiLeadSeconds` 0.45 to 2; Easy, Medium and Hard unchanged. Fresh seeds: shipped 0.709, new 4.220, above shipped on every rung on every seed, petals about 6 times shipped, 11 of 12 matches reach the target. Of 27 one-gene values only the lead time cleared the bar. `unity_refcompile` OK. Open: 2.0 is the edge of what was flown; the ladder now jumps from Hard 0.3 to Legendary 2; no person has felt five times the strikes. Not merged, not signed off, not flown in Unity |
| Pod Hunt (Orca) | 0.983 blasts a seat a minute, swing 0.40 | **Confirmed and written on `claude/ai-train-podhunt-1227` (bb15fb4a6c8, 3d8397eefce) as a per-level ladder, Yash's choice:** `aiRefuelBelowMissiles` is now four numbers, 1, 1, 1, 2 for Pod Hunt; Depth Charge and Ice Shelf keep 1 on every level (their assets change shape only). Legendary confirm on fresh seeds: shipped 0.790, new 2.711, every rung higher. With 2 on every level the order broke (Easy 1.35 against shipped Legendary 0.85), which is why it is a ladder. Level order from the real asset: Easy 0.38, Medium 0.43, Hard 0.66, Legendary 1.80 (mean of I2 and I4, two seeds). `unity_refcompile` OK; the three Orca generators' checks OK; `gates.sh` fails on the same five checks with and without the change. The search queue is finished (406c44841e3): no other setting moved the score. Open: 3 at Legendary scored 4.021 on fresh seeds, not level-checked, not written. Petals are rare by the game's own rule: every hull starts with none. Not merged, not signed off, not flown in Unity |
| Bullrush (Rhino) | 0.03 gores a seat a minute, swing 0.04 | **Searched, nothing confirmed, nothing written** (`claude/ai-train-bullrush-1227`, b16b60d0e1, docs only). 236 matches: 14 one-gene sweeps and a 6-step walk; the best (`aiRetargetSeconds` 0.25) scored 0.07 against shipped 0.04 on fresh seeds, inside the swing, and lost two rungs. **The settings are not the lever:** 204 of 214 gores landed in the first 30 s of a match (the straight run from the spawn); after that four Legendary hunters gore about once a match between them, whatever the numbers. No match reached the 5-gore target; petals were taken in 9 of 236 matches. A gore scored at I1 (Charge 0) in 45 of 59 I1 matches, which `BULLRUSH.md` says should not happen. What needs work is the hunter's flying (`JackstrawHunter`, shared with the Thresher) or the gore rule; neither was investigated. A 300 s match needed a 12 GB swap file as well as the heap settings. **Diagnosed 2026-12-28 (`claude/ai-bullrush-hunter-1228`):** since the Rhino rework the vessel pins every AI at full throttle (`RhinoVesselTransformer.cs:146-150`), 1,400 u/s in a heap 680 u across; of 258 charges none came within 30 u of its prey, and two hulls at the same top speed can never meet the faster-than-victim rule. The Charge 0 gore is not a bug: the rework removed the speed floor and the doc is stale. A reverted prototype with an AI throttle ended two matches on the gore target with gores after second 30. Yash chose to let the AI set the throttle: **pushed and confirmed** (79337ce518f the Rhino, 343bca6178e the hunter, head 3a8cbaa6abd). Fresh seeds, 12 matches each: throttle hunter 1.05 gores a seat a minute (I1 0.73, I2 0.99, I3 0.71, I4 0.67), all 12 ended on the 5-gore target, median 157 s, 70 of 90 gores after second 30; full-throttle control 0.05, none ended, no gore after second 30. Levels (mean of I2 and I4, two seeds): Easy 0.05, Medium 0.15, Hard 0.18, Legendary 0.72; the lower three are not told apart on I2 alone. Throttle values are single numbers (0.2 to turn, 1.0 to charge, 15 degrees), not per-level. An AI seat that writes a throttle on the existing input channel flies it; one that writes none flies full throttle as before; no new networked field. Bullrush's hunter slows to 0.2 to turn and opens to full on the charge, switched on for Bullrush only. The Rhino's Time game (Headlong) reads the same before and after. `unity_refcompile` OK. Approval entry for Garrett. Found on the way: Headlong's shipped Rhino AI passes 8 gates in 9 s and none for 290 s after, and the judge does not repeat a run exactly (up to 0.08 s a gate) |
| Shockfront (Stoat), started 2026-12-28 | 5.53 points a seat a minute, swing 3.65 | **Searched, no winner, nothing changed** (`claude/ai-train-shockfront-1228`, e7d1e0be4f8; 56 search matches and 13 traced). The game has two AI numbers; the best (`aiRetargetSeconds` 0.75) scored 8.57, a gap of 3.04, under the bar, and lost I2. The settings are not the lever: the composite is set by rare deadlocks (3 of 56 matches went dry after two early points), the same seed does not repeat a match (272 s once, 20 s the next), and the fastest matches sit at a ceiling the mode does not set (the Stoat autopilot bites at most once every 2.5 s, a vessel number). What would help: a rule for a Stoat that is being bitten (a design call), finding the deadlock, or the latch cadence. **The petal count cannot see the latch:** `StoatLatchExecutor.ApplyRivalBite` takes petals but never records them, so logged petals come from hull strikes only. Vessel file, reported, not changed |
| Corona (Manta), started 2026-12-28 | As shipped 5.04 points a seat a minute; with the AI armed 0.06, swing 0.02 | **Searched, no winner, nothing written** (`claude/ai-train-corona-1228`, d1c365d1aa5; 75 matches). **The AI was never armed in the shipped game:** the controller looks for the shells in the scene and finds none, because the cell lays them from a prefab that is never instantiated, so no Corona AI number has ever been read and AI Mantas fly the platform's own steering (all 12 shipped matches won on the target in 59 to 145 s). Armed with its shipped numbers it makes about 80 times less combat; sweeps of all 13 numbers (25 candidates) got nothing within a factor of ten of the unarmed game. The cause is the stinger's code, not its numbers: the hunt has no leash and cannot close (all Mantas fly the same speed, seats spend about 80% of the match beyond 600 u from the heart), a plant out there cannot be cashed inside its fuse, the skim line fails the route's own clearance test, and cashing at three bombs is unreachable in a 2v2. The arming fix exists as commit cf0fca6901f and is REVERTED at the tip, so the branch changes no game behaviour; re-apply it with a reworked stinger. `StandoffController` (the Grizzly's Charge game) finds its arena the same way and is very likely unarmed too; not touched, not flown. The Manta is flagged for redesign. **Reworked 2026-12-29 (`claude/ai-corona-stinger-1229`, armed, not merged):** the stinger runs the heart's crystals, grazes only a rival it can meet and cashes on the next crystal; no rule, cell or Manta file changed. Fresh seeds 101-103: 7.47 against 4.51 for the game as it ships, higher on every rung, every match ended on the target. **Open:** petals are level on average (0.61 against 0.60 a seat a minute) but lower on I2 and I3; the level order does not fully hold (Easy 2.21, Medium 4.75, Hard 5.19, Legendary 5.16, I2 and I4, two seeds); Legendary matches end in 33 to 96 s |
| Standoff (Grizzly), checked 2026-12-29 | As shipped 2.16 and 2.79 points a seat a minute (I2, seeds 1 and 2) | **Its AI is unarmed in the shipped game too**, for Corona's reason. Armed as written (scratch change, not committed): 0.60 and 0.25, both matches on the clock. Nothing changed. Needs a rework before it can train |

## 7. Not done, not checked

- **No AI was trained.** Baselines only, on one seed, 60 s matches. Nothing here is a tuned number and no loop step
  moved.
- Nothing was flown or looked at in the Unity editor.
- `charge_ai_search.py` has not run a search: its `run`, `confirm` and `write` are syntax-checked only.
- The open combat path is flown on Undertow only. The other ten games on the list are unflown.
- The boot fix is measured on one machine type (4 cores, 16 GB). The settings trade speed for memory; what they cost
  a match in frame time was not measured. A second match in the same process ran out of memory, so every script
  must keep one seed a process.
- Why the player stalls for minutes after the file reads end, with the default settings, was not found (the stack
  sampler timed out there). With the settings it does not stall.
- The first commit on this branch says the player was stopped "after 480 s and again after 600 s" and that two gate
  failures were seen. The second stop was at about 560 s, and the final count is five failures (next bullet).
- `gates.sh` FAILED on this branch with five failures: `arcade_contract_self_test`, `colour_grade` (a stale
  `colour_grade.json`), `cell.py --check` (no scipy on the machine), `refcompile editor`
  (`Assets/_Scripts/Editor/QuietImportsInPlay.cs`, error CS0117) and `generated_assets`. This work touches none of
  the files they read; they were not re-run on a clean `Ys-work` to prove it.
- `approvals.py check --me Yash` exits 2 (a swim lane collision) on this branch: the Amoebius lane is occupied by
  Garrett's open PR 3684. The work is on the session branch only and is not merged anywhere.
