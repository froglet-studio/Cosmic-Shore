# Treeline (`GameModes.Treeline = 128`)

The Squirrel's **MASS-SPACE** game: a timed team race on the volume books. It completes the Squirrel's kit beside Skim
Race (Time) and Joust (Charge). Yash's working decision of 2026-12-01: the Squirrel gets ONE Mass-Space game on the
pattern of `Docs/ArcadeRestructure/PLAN.md` (team play, scored by the volume books), not a Mass-only game. Garrett hears
of it through his `/approve` queue.

Avenues of loose neutral prisms stand round the core. An avenue is two to four rails round an open bore. **Fly down the
middle and the skimmer steals every rail it reaches** (Steal, the Squirrel's Space verb) and pays skim boost for each
prism, so a clean pass leaves the avenue in your colour and you faster than you entered. **Lay Boost Rings** (the Mass
verb) for mass of your own anywhere. A pilot's score is the volume they added to their own domain plus the volume they
took from the others, so a rival's claimed avenue is worth twice a neutral one. Most volume built and taken when the
clock runs out wins.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameTreeline.unity` (cloned from `MinigameHaul.unity`: identity, monitor, cells and the four AI hulls swapped) |
| Controller | `TreelineController : MultiplayerDomainGamesController` (lays the field on every peer; posts the books as the live score; lead sampler; steering-only AI; end snapshot with the books) |
| Field | `TreelineGrove`: the ladder and the avenue geometry, pure |
| Data | one `[Treeline] record` line a match on the ArcadeMatch log channel: laid against stolen per pilot, the books, how the rails ended, the AIs' passes (see "What to measure in a flight") |
| Metric | the volume books, `VolumeLedger` (VC + VD). The rule's serialized metric is `VolumeRemaining` (12), which only names the element (Mass) for the standard ladder; see "How the score reaches every peer" |
| Score keeping | the platform's: `StatsManager` books every lay, steal and loss into `gameData.VolumeLedger`. The mode adds nothing |
| Rule | `TreelineScoringRuleSO`: timed, highest wins, `IsObjectiveReached` never fires; every line an authored template |
| Turn monitor | `TreelineTimeTurnMonitor : NetworkTimeBasedTurnMonitor` |
| Round length | `EndConditionOverridesSO.treelineRoundSeconds` (**90**) |
| Comeback | a quarter of a reference domain score (a third of the I2 field, 266,400) behind buys 1.5 element levels (the generator asserts >= 1) |
| Arena | four `Treeline Cell Config`s (IntensityWise): the standard 1,200 u cell with Barren's nucleus (~392 u), no environment, no flora |
| Omni crystals | the scene's `NetworkCrystalManager` (4 / 3 / 3 / 2), respawning inside the nucleus; the Squirrel's omni bursts into a ring of shielded blocks, which is mass on the books |
| Objective arrow | `RampageObjectiveProvider`: the nearest omni crystal |
| Toasts | 210 `TreelineHint` (new), 130 lead change (the controller's own sampler), 30 comeback |
| Sounds | none added. The mode plays no sound of its own, so it has no slot to wire |
| Generator | `Tools/Build/author_treeline_assets.py` (`--check`) |
| Card art | **not rendered yet**: `/cardart` needs the .NET harness, which does not run on this Windows machine. The card wears the placeholder until it is rendered |
| Tests | `Assets/_Scripts/Tests/Editor/TreelineTests.cs` (geometry and rule; they compile, not yet run in Unity) |

## Design brief: Treeline, 2026-12-01, claude/squirrel-games-192f41

```
The fundamental it serves      Mass and Space as one pair: volume a Domain adds, and volume it takes from the others
The principles it obeys        the mode changes nothing about the vessel (LOCKED); the Cell is the environment (a bare
                               nucleus cell and the field the mode lays); 90 s; a team race, never a per-player winner
The one it comes closest to    ecology present: the cell is bare at I1-I3 and gets the standard ladder's fauna at I4.
                               Fauna that eat mass move nobody's score here (the books credit only what pilots do)
What it changes for a player   the Squirrel's two quiet verbs become a game: the line down an avenue is the Steal, the
                               ring is the build, and a rival's avenue is the prize
The cheapest prototype         none: built straight in Unity, because the steal, the ring and the books all exist
Who judges it, and where       Yash, in the editor; Garrett through /approve
The retire condition           in a playtest the avenues do not matter (trail and rings alone decide), or a pilot
                               cannot hold the bore at boost speed and the pass is luck
```

## The loop, in the Squirrel's terms

- **Steal (Space).** Any prism the skimmer touches that is not your colour becomes yours
  (`SkimmerStealPrismEffectSO`). The resting skimmer is a sphere 15 u across; Space grows it to 30 u at level 10. A rail
  prism is a FIN: 8 u across, 15 u outward, 6 u along, with its inner face 5.5 u from the bore's centre line. That is
  inside the resting skimmer with 2 u to spare, just inside the Boost Ring's own bore (6 u), and the hull (about 4 u
  across) has an 11 u bore to fly.
- **Skim boost (Time, free).** Every stolen prism is also a skim, so a pass through 74 to 148 prisms is the fastest
  boost in the cell. Leaving an avenue fast is how you reach the next one first.
- **Boost Ring (Mass).** One ring is 8 prisms of 64 volume, 512 on the books, every 20 s at rest (15 s at Mass 5, and
  two rings a press with Twin Rings). The ring is danger prisms: a rival can steal it by skimming it, and loses their
  boost if they clip it. On the books a ring is small (see the numbers); what it buys is boost.
- **Raiding.** A stolen prism of a rival pilot counts in both books: +720 built for you, +720 taken for you, and it
  leaves their standing volume. A neutral fin is +720 built only.
- **Iron Grip (Space 5).** A shielded prism is taken whole and keeps its shell, which the books count as 3.5 more boxes:
  a shielded fin is 3,240. Without Iron Grip a pass only strips the shield.

## The intensity ladder

On top of the standard element ladder (`Docs/ElementalLoop/PLAYBOOK.md` step 2):

| | Name | Avenues | Rails | Shape | Shielded avenues | Prisms | Volume on the books | Elements | Platform adds |
|---|---|---:|---:|---|---:|---:|---:|---|---|
| I1 | Orchard | 8 | 2 | straight | 0 | 592 | 426,240 | at rest | |
| I2 | Grove | 10 | 3 | straight | 0 | 1,110 | 799,200 | Mass 5 and Space 5 | |
| I3 | Ironwood | 12 | 4 | straight | 3 | 1,776 | 2,397,600 | Mass 5 and Space 5 | team Mass crystals |
| I4 | Wildwood | 14 | 4 | 360 u bend | 5 | 2,072 | 3,356,640 | Mass 5 and Space 5 | team Mass crystals, Mass fauna |

- An avenue is 252 u long, 37 fins a rail, one every 7 u.
- **The card authors its own `StartingElements`** (rows for I2, I3 and I4: Mass 0.5 and Space 0.5). The platform default
  would raise the game's one named element (Mass) alone; a Mass-Space game raises both, and the shielded avenues of I3
  and I4 are taken whole only with Space 5.
- **I3 and I4's team crystals and fauna are the platform's** (`ElementLadderCrystals`, the cell's ladder fauna): the
  rule's metric names Mass, so they are Mass crystals and Mass fauna. Nothing in the mode lays them.
- Avenue centres sit on a golden-angle spiral 665 to 786 u from the centre, each in the plane tangent to the cell
  there; the generator fails if two avenues pass within 150 u or one reaches the spawn ring or the membrane.

## The numbers behind the choices (2026-12-01)

Everything here is computed from authored values. **Nothing is a measurement of play**: no match has been run.

| Quantity | Value | From |
|---|---:|---|
| Trail a Squirrel lays | 82.5 volume every 7 u flown | `Squirrel.prefab` `BaseScale` 20 x 0.75 x 5.5, `initialWavelength` 7 |
| The same, a second | 707 at cruise (60 u/s), 1,414 at 120 u/s | |
| The same, a whole round | 63,643 at cruise, 127,286 at 120 u/s | 90 s |
| One fin | 720 | 8 x 15 x 6 |
| One plain avenue, one pass | 53,280 (I1) / 79,920 (I2) / 106,560 (I3, I4) | rails x 37 x 720 |
| A rival's plain avenue | twice that | built + taken |
| One shielded avenue with Iron Grip | 479,520 | 4 x 37 x 3,240 |
| Time in an avenue | 4.2 s at cruise, 2.1 s at 120 u/s | 252 u |
| Score a second inside an I1 avenue | 12,686 at cruise, 18 times the trail's 707 | |
| Boost Rings in a round | 2,048 (I1: 4 rings) / 6,144 (I2-I4: 6 presses of 2) | 512 a ring |
| Field against four pilots' cruise trail | 1.7 x (I1), 3.1 x (I2), 9.4 x (I3), 13.2 x (I4) | 254,571 for four pilots |
| Comeback | 0.000023 levels a point behind: 1.5 levels at 66,600 behind | a quarter of a third of the I2 field |

**The choice these numbers made.** The first field used 5 u cubes (125 volume). The whole I1 field was then 74,000,
about ONE pilot's cruise trail for a round, so with four pilots the trail would have been three quarters of every
score and the avenues would not have decided a match: the retire condition, met on paper. The rails became fins
(720) the same day, with the bore unchanged. The generator now fails if any rung's field is worth less than one and a
half times four pilots' whole-round cruise trail. Shielded avenues were cut from 6 and 10 to 3 and 5, because at 4.5
times a plain one they would otherwise be the only avenues worth flying at I3 and I4.

**Still guesses, in the order I trust them least:**

1. The trail's real volume in play. The prefab's 82.5 is the base block; the trail's own scalers and Mass may change it.
   If the real trail is twice that, I1's field is 0.8 x four pilots' trail and the fins need to grow again.
2. How long the neutral field lasts. With avenues about 500 u apart, a pass plus the flight to the next is about 9 s,
   so four pilots clear I1's eight avenues in about 20 s and the other 70 s are raids on each other's avenues. If that
   feels like a different, worse game, the lever is more avenues or a regrowing field.
3. Whether a person holds the bore. 2 u of skimmer overlap and 3.5 u of hull clearance each side came from the Boost
   Ring's own bore, which the hull is built to thread; the I4 bend (360 u) is unflown.
4. The comeback rate at I3 and I4, where one shielded avenue (479,520) is worth 11 levels of deficit by itself.
5. The Boost Ring is under 1% of a round's score at every rung. If building should weigh more on the books, that is
   a vessel number (the ring's prism size), not the mode's.
6. The AI ladders. All three are first guesses.

## What to measure in a flight

Turn on the **ArcadeMatch** log channel (FrogletTools > Toolbox > Logging) before the match. At the whistle the server
logs one line, `[Treeline] record: ...`, with the numbers below. Copy it into this doc under a dated heading.

| Question | Read from the record | The number that says it works |
|---|---|---|
| Do the avenues decide, or the trail? | each pilot's `laid` against `stolen` | `stolen` is over half of `built` for the pilots who flew avenues |
| Is the field too small? | `still neutral` at the end; by eye, the second the last neutral avenue goes | neutral rails last past 30 s at I1 with four pilots |
| Is anything destroying rails? | `gone` | 0, or close (fauna at I4 may eat some) |
| Do the books balance? | `built` less `lost` against `standing` | within 0.1% |
| Does an AI hold a bore? | each AI's passes `finished` against `given up` | at least 6 finished and under a quarter given up, at Hard |
| Is raiding worth it? | `taken` against `built` | the winner's `taken` is not 0 |
| Is the comeback too strong? | by eye: the trailing team's element bars | not all four at 10 before the last 20 s |

By eye, with no number yet: boost resets inside a bore (a wing clipped a fin), and whether the I4 bend can be held at
boost speed.

## How the score reaches every peer

The books live on the server. `TreelineController` posts each pilot's VC + VD into their replicated `RoundStats.Score`
every `booksSampleSeconds` (0.5 s), and `TreelineScoringRuleSO.DomainValue` folds a domain as the sum of those. The HUD's
domain boxes, the winner, the placement order and the comeback all read `DomainValue`, so they agree on every peer. At
the end the server counts the live field (`VolumeLedger.CountLive`), assigns the final scores from the books and sends
them with each pilot's five book numbers, Brood Rush's snapshot shape, so a client's scoreboard shows the breakdown.

The books are cleared at the whistle (`VolumeLedger.Clear`), so the round counts only what was built and taken in it.

## AI: steering only

`TreelineController` arms every AI Squirrel with `AIPilot.SetExternalTargetProvider` and presses nothing.

1. **Choose** the avenue worth most for the flight it costs: prisms it can still take (a rival's weighted by the
   level's `aiRivalPrismWeight`) over the distance to the nearer mouth. An avenue another AI is flying is left to it.
2. **Line up** `aiRunUp` (140 u) short of the mouth, then fly the bore point by point (`aiBoreSamples`, 6) and out the
   far end. A pass it has not finished in `aiAvenueTimeoutSeconds` is dropped.
3. **Rings** come from the hull's own boost policy (`SquirrelAIBoostPolicy`, which a new mode gets by default): it lays
   the Boost Ring on a dead-straight leg while its boost is low. The run-up is such a leg.

| Ladder (Easy, Medium, Hard, Legendary) | |
|---|---|
| `aiRivalPrismWeight` | 0.5, 1, 1.5, 2 |
| `aiMinPrismsWorthAPass` | 30, 20, 12, 6 |
| `aiAvenueTimeoutSeconds` | 22, 18, 15, 12 |

Hand-set. Nothing is trained and Froglet Compute is paused, so no search was queued. Plan step: `mass-arcade`.

## Reused, and what the mode owns

- **Reused as it is:** the volume books and their end count (`VolumeLedger`, `StatsManager`), Brood Rush's snapshot
  shape and its `FormatVolume`, Haul's scene, clock and field-laying pattern (`PrismTrailBuilder.LayOne` on every peer),
  the standard element ladder, the omni crystal manager, Rampage's objective provider, the shared lead-change toast.
  No Brood Rush wave code is used or changed.
- **Owned:** the avenue geometry, the controller, the rule's fold, the settings, four bare cell configs.

## Platform changes

- `GameModes.Treeline = 128`, `EnumIntegrityTests` 120 -> 121.
- `GameToastSituation.TreelineHint = 210`.
- `MiniGameHUD.CreateObjectiveProviderForGameMode`: Treeline -> `RampageObjectiveProvider`.
- `EndConditionOverridesSO.treelineRoundSeconds` (+ `Build` twin, getter, `LiveMatchesBuild` / `Apply` / `Capture` rows)
  and the window's field, label and build-summary rows.
- `author_preview_spawns.SCENE_FOR_MODE` 128.

## Verification status

The toast rows and the `MiniGameHUD` row (the `TreelineHint` enum member, the controller's hint post, the HUD
`case`) were added after the type check below, on Yash's go: `approvals.py check` had reported a by-name COLLISION
with the in-game HUD and scoreboard lane (Shombith, PR #2448, which changes `Scoreboard.cs` only). Those lines are
the same shape as Haul's and have not been compiled.

The fin geometry, the match record and the AI's pass counters were also added after that type check (the same evening, while compiler runs were on hold for low memory) and have not been compiled.

**Authored headless, not yet run in Unity.** The C# was type-checked on 2026-12-01 with the editor's own compiler and the open project's references, reading this branch's sources (`csc` on a copy of `Assembly-CSharp.rsp`): the runtime assembly builds with 0 errors; the editor assembly (the tests, the End Game Conditions window) has one error, `GameModes.Treeline` in `EnumIntegrityTests`, expected because the enum is in `CosmicShore.Data`, which that check does not rebuild. It is not an in-editor compile and no test ran. What else ran: the generator and its
`--check`, and the static gates listed in the commit. The editor steps are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

What only the editor can judge:

- whether a hull holds the 11 u bore at boost speed, on a straight and on the I4 bend;
- whether a pass feels like one move: the steal, the boost and the exit;
- whether the avenues or the trail decide a match (the retire condition);
- whether an AI flies the bore cleanly or scrapes the rails, and whether its rings land on the run-up.

## Known limitations

- **The per-pilot HUD column** reads the rule's serialized metric (standing volume), while the domain boxes read the
  books. If the two side by side confuse, the fix is a HUD row for this mode, not a change to the score.
- **One comeback rate for four field sizes.** The I4 field is worth 8 times the I1 field, so the same deficit rate is
  strong at I3 and I4. If the trailing team's elements max out too early there, the card needs a per-intensity rate.
- **A Boost Ring laid inside a bore** stands at the rails' radius and can overlap a rail prism. It changes no score.
- **A client's steals** reach the books through the platform's client round-trip, as in every mode.
- **No offline model.** The mode has no simulator, so no AI can be searched for it until one exists.

## The kit slot: creator or destroyer (2026-12-01)

**Slot: Mass-Space**, the Squirrel's one game for both elements (Yash's core game rule, 2026-12-02,
`Docs/ArcadeRestructure/PLAN.md`). In Yash's account of 2026-12-01 (not confirmed by Garrett), a kit is usually either a
creator or a destroyer.

**The Squirrel is a creator.** Nothing in its kit removes volume from the cell:

| Ability | What it does to the books |
|---|---|
| Boost Ring (Mass) | adds 512 volume in the pilot's colour (VC) |
| The trail | adds 82.5 volume every 7 u (VC) |
| Steal (Space) | changes a prism's owner: VC for the thief, VD against the rival it came from, and the cell's total volume does not move |

Its one "against the rival" verb is theft, which is still creation in its own colour. **Treeline is built on that:**
every point is volume that ends a pass in the pilot's colour, no rule pays for a prism destroyed, and the match
record's `gone` should read 0.

**What it teaches today, measured on paper (no match has run):**

| Ability | Taught? | The number |
|---|---|---|
| Steal (Space) | yes | fins are 98.5% or more of what a round can book at every rung |
| Iron Grip (Space 5) | yes, from I3 | a shielded avenue is 479,520 taken whole, against 106,560 for a plain one |
| Boost Ring (Mass), Twin Rings | weakly | a round's rings are 2,048 to 6,144 on the books, under 1.5% of the field; the ring's use here is boost |

So as built this is the Squirrel's Space game with Mass along for the ride. The lever that keeps the vessel untouched
is the environment (for example, fewer and farther avenues, so the boost a ring gives decides who reaches the next
avenue first). It is not built: it needs a flight or a model first to show it changes who wins.

**Silence in Treeline** (`JOUST.md`, the same date). A jousted pilot cannot steal for 3.2 s: rival AND neutral fins
deflect. At cruise that is 192 u, 27 of an avenue's 37 fins a rail, so one joust at an avenue's mouth saves about three
quarters of it. Every hull starts at Charge 0 on every rung, so the joust needs 90 u/s.

**Where this differs from the restructure plan.** `Docs/ArcadeRestructure/PLAN.md` ruling 2 says a Mass-Space game
uses Brood Rush's rule (fauna born under your nucleus claim score your team), with the volume books as the personal
measure (ruling 12). Treeline is won on the books themselves and has no broods; that was this game's brief
(2026-12-01, before the kit direction in Yash's account of that day). Whether Treeline moves to the brood rule is Garrett's and Yash's call. It
would be a change to the win rule and the end screen, with the field and the AI kept.

**Omni crystals.** The mode lays none. If level 5 were earned by collecting omni crystals (an idea in Yash's account of 2026-12-01, not a ruling), I2's
"start at Mass 5 and Space 5" row would go and the field would need omni crystals to collect: see the plan note in
`SKIMRACE.md`.
