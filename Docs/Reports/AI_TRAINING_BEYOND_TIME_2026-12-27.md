# AI training beyond Time: where it stands and what blocks it (2026-12-27)

**For:** Garrett. **From:** Yash (AI owner), written by his session. **Branch:** `claude/funny-mayer-bv1bl5`, cut from
`Ys-work` at `f22242819f`. Not on `bleeding-edge`. Counts are from `Docs/ElementalLoop/STATUS.md` (the loop board) and
the Vessel AI status page of the same day (https://claude.ai/artifact/NyjpoghhAEKwHudTFB8nsc). Nothing here was flown
in the Unity editor.

## 1. In one paragraph

The Time AIs are mostly trained (14 of 23 vessels built, 3 in work). Outside Time almost nothing is: Charge has 2 of
23, Mass 5, Space 6. Today's attempt to train the others found the reason no training ran this week: **the real game
no longer boots outside Unity on a normal machine.** The headless player (Amoebius, the judge every AI search races in)
parses the whole fauna and cell catalogue before it shows the menu. That catalogue grew from 261 lifeform assets on
December 19 to 3,337 today, with 24,748 fauna mesh files (2.2 GB of text). One player process now takes 10.5 GB and
did not reach the menu in 8 minutes of two tries, so no match flew. This is not an AI task and not Yash's: it is the
engine's loader (Shombith's Amoebius) meeting the December creature and cell growth (Garrett's lane). Until it is
fixed, or the paused Froglet Compute is replaced by a machine that can carry it, no AI in any element can be trained in
the real game.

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
| 1 | **The real game does not boot outside Unity today** | 2026-12-27, `Ys-work`, 4 cores and 16 GB: one player 10.5 GB resident, still loading after 480 s (killed by the judge's own timeout) and again after 420 s by hand. The file trace shows it reading every `Assets/_SO_Assets/Lifeforms/* Fauna <Element>.asset`, its prefab and its meshes in alphabetical order (about 2 minutes), then every cell config and its part meshes, then several more minutes with no file read. The menu reaches them through `Toy_SpawnMatrix.asset` (Toybox and Codex, 3,389 references) and each game scene through `EcologySpeciesCatalog.asset` (4,645 references). On 2026-12-13 three players ran side by side on this machine size | The loader is Amoebius (Shombith). The catalogue growth is the creature and cell work merged 2026-12-24 to 27 (Garrett's lane) | Catalogue references loaded on first use, not at scene load (engine); or the catalogues hold names and load a species when a cell sows it (game). Either one. Until then, a machine with far more memory and patience per match |
| 2 | **Froglet Compute is paused** (Shombith, 2026-11-06) | Every search since has been a hand search in one session on one machine. The Sentry search was about 21 candidates | Shombith | His call. With blocker 1 fixed, a 16 GB machine again holds about three players |
| 3 | The judge knew only five combat games (Broadside, Pod Hunt, Jackstraw, Riposte, Sentry) | Read from `RaceJudge.cs` | Yash's tooling, in Shombith's engine | **Done today on this branch** (section 4): any game scored on combat points can be judged. Compiled, no match flown (blocker 1) |
| 4 | Seven Charge games need more than numbers | The Bends, Snap, Dog Fight and Railrush have no settings asset with AI numbers; Joust, Dustup and Hood are not scored on combat points | Yash (each game's AI) | One session a game: give the AI its numbers in a settings asset, or a judge for its own score |
| 5 | Decisions that are Garrett's | What the Mass and Space skills are (`AI_PLAN.md` section 7.3); nine vessels flagged for redesign (Angler, Honeyguide, Jacks, Manta, Meerkat, Orca, Serpent, Tiger Moth, Wrasse); Grizzly Charge needs a different ending before it can train; whether Charge is scored on petals or the game's points while a Charge 0 start cannot lose a whole petal (Sentry used points) | Garrett | His answers |
| 6 | The order of the loop | Steps 1 and 2 (fun, the I1-I4 ladder) come before step 3. Twelve fun passes wait for a person to fly them and answer the fun card | Any of the core four | A flight and a card each |
| 7 | Not checked in Unity | The per-attacker petal count (built 2026-11-23) the Charge score reads | Yash, in the editor | One Charge match watched with the count on screen |

## 4. What was done on 2026-12-27

- **Found and measured blocker 1.** A stack sample and a file trace of the stuck player; the numbers above.
- **The judge takes any combat-point game** (`Port/src/CosmicShore.Player/RaceJudge.cs`, spec `"combat": true`): the
  scene's own controller, combat points, the mode's own target or the time limit. The player builds with it (0 errors).
- **One Charge judge and one Charge search for eleven games** (`Tools/Compute/evaluators/charge_judge.py`,
  `charge_ai_search.py`): Shockfront (Stoat), Undertow (Scarab), Corona (Manta), Kelpwood (Angler), Flatline (Brittle
  Star), Standoff (Grizzly), Flitstrike (Honeyguide), Stingherd (Jacks), Marionette (Jewel Wasp), Larder (Shrike),
  Cleaner Ram (Wrasse). Mirror matches, 2v2, the game's own AI, I1-I4 scored together (mean plus half the worst rung),
  grown from the shipped numbers, confirmed against the untouched asset on fresh seeds, written only by `write`.
  Neither has flown a match.
- **Four parallel sessions** were started for the games that already had a judge: Thresher in Jackstraw, Orca in Pod
  Hunt, Rhino in Bullrush (Charge), and the Scarab in Tollway and Wrecking Ball (Mass-Space). All four meet blocker 1.
  Their branches: `claude/ai-train-jackstraw-1227`, `claude/ai-train-podhunt-1227`, `claude/ai-train-bullrush-1227`,
  `claude/ai-train-scarab-massspace-1227`. Section 6 records what each returned.

No AI number was changed. No loop step was marked.

## 5. What to do next, one session each, in this order

1. **Make the real game boot again** (blocker 1). Shombith's engine, with whoever owns the catalogues. Done when
   `python3 Tools/Compute/evaluators/sentry_judge.py --levels Legendary --intensities 2 --seeds 1 --limit 120` prints a
   match on a 16 GB machine and three run side by side.
2. **Charge, the five PC vessels first:** `charge_ai_search.py run --game Undertow --out DIR`, then `confirm`, then
   `write` (Scarab); the same for Shockfront (Stoat) and Corona (Manta). The first run of each also proves the open
   combat path on that game.
3. **Charge, the games with a judge already:** continue the four parallel sessions' searches from their branches.
4. **Charge, the other eight games on the list** in section 4, one session a game.
5. **The seven Charge games of blocker 4**, one session a game, The Bends and Joust first (PC vessels).
6. **Mass and Space:** `massspace_ai_search.py run --hull <hull>` for the hulls it lists and the board marks to do
   (Scarab, Sparrow, Urchin, Honeyguide, Wrasse); then add the hulls it lacks (Squirrel in Treeline, Rhino, Thresher,
   Orca, Angler, Brittle Star, Jacks, Jewel Wasp, Manta).
7. **Time, the six to do:** Brittle Star, Grizzly, Jewel Wasp, Orca, Scarab, Tiger Moth (`time_ai_search.py`).

With blocker 1 fixed and three players a machine, one game's search (a baseline, about 20 candidates, a confirm; about
200 matches of 3 minutes) is about 4 hours on one machine. Forty-four AIs are about a week of one machine, or a night
of the team's machines if Compute runs again.

## 6. What the parallel sessions returned

Filled in as they report (see the commit that follows this one).

## 7. Not done, not checked

- No match was flown, in Unity or outside it. Every number in sections 1 and 3 is a measurement of the boot, not of an AI.
- The open combat path and both Charge scripts are compiled or syntax-checked only.
- The boot was measured on one machine type (4 cores, 16 GB). A larger machine may reach the menu; how long it takes
  there is not known.
- Where the time goes after the file reads end was not found (the stack sampler timed out twice).
