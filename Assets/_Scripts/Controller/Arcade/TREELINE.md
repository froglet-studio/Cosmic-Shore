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
| Metric | the volume books, `VolumeLedger` (VC + VD). The rule's serialized metric is `VolumeRemaining` (12), which only names the element (Mass) for the standard ladder; see "How the score reaches every peer" |
| Score keeping | the platform's: `StatsManager` books every lay, steal and loss into `gameData.VolumeLedger`. The mode adds nothing |
| Rule | `TreelineScoringRuleSO`: timed, highest wins, `IsObjectiveReached` never fires; every line an authored template |
| Turn monitor | `TreelineTimeTurnMonitor : NetworkTimeBasedTurnMonitor` |
| Round length | `EndConditionOverridesSO.treelineRoundSeconds` (**90**) |
| Comeback | a quarter of a reference domain score (a third of the I2 field, 46,250) behind buys 1.5 element levels (the generator asserts >= 1) |
| Arena | four `Treeline Cell Config`s (IntensityWise): the standard 1,200 u cell with Barren's nucleus (~392 u), no environment, no flora |
| Omni crystals | the scene's `NetworkCrystalManager` (4 / 3 / 3 / 2), respawning inside the nucleus; the Squirrel's omni bursts into a ring of shielded blocks, which is mass on the books |
| Objective arrow | none yet: the `MiniGameHUD` row (Rampage's provider, the nearest omni crystal) is held, see "Held for a swim-lane decision" |
| Toasts | none yet: the config (210 `TreelineHint`, 130 lead change, 30 comeback) is held, see "Held for a swim-lane decision". The controller already samples the lead change |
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
  stands 8 u from the bore's centre line, the Boost Ring's own radius, so the rail's inner face is 5.5 u out: inside the
  resting skimmer with 2 u to spare, and the hull (about 4 u across) has an 11 u bore to fly.
- **Skim boost (Time, free).** Every stolen prism is also a skim, so a pass through 74 to 148 prisms is the fastest
  boost in the cell. Leaving an avenue fast is how you reach the next one first.
- **Boost Ring (Mass).** One ring is 8 prisms of 64 volume, 512 on the books, every 20 s at rest (15 s at Mass 5, and
  two rings a press with Twin Rings). The ring is danger prisms: a rival can steal it by skimming it, and loses their
  boost if they clip it.
- **Raiding.** A stolen prism of a rival pilot counts in both books: +125 built for you, +125 taken for you, and it
  leaves their standing volume. A neutral rail prism is +125 built only.
- **Iron Grip (Space 5).** A shielded prism is taken whole and keeps its shell, which the books count as 3.5 more boxes:
  a shielded rail prism is 562.5. Without Iron Grip a pass only strips the shield.

## The intensity ladder

On top of the standard element ladder (`Docs/ElementalLoop/PLAYBOOK.md` step 2):

| | Name | Avenues | Rails | Shape | Shielded avenues | Prisms | Volume on the books | Elements | Platform adds |
|---|---|---:|---:|---|---:|---:|---:|---|---|
| I1 | Orchard | 8 | 2 | straight | 0 | 592 | 74,000 | at rest | |
| I2 | Grove | 10 | 3 | straight | 0 | 1,110 | 138,750 | Mass 5 and Space 5 | |
| I3 | Ironwood | 12 | 4 | straight | 6 | 1,776 | 610,500 | Mass 5 and Space 5 | team Mass crystals |
| I4 | Wildwood | 14 | 4 | 360 u bend | 10 | 2,072 | 906,500 | Mass 5 and Space 5 | team Mass crystals, Mass fauna |

- An avenue is 252 u long, 37 prisms a rail, a 5 u cube every 7 u.
- **The card authors its own `StartingElements`** (rows for I2, I3 and I4: Mass 0.5 and Space 0.5). The platform default
  would raise the game's one named element (Mass) alone; a Mass-Space game raises both, and the shielded avenues of I3
  and I4 are taken whole only with Space 5.
- **I3 and I4's team crystals and fauna are the platform's** (`ElementLadderCrystals`, the cell's ladder fauna): the
  rule's metric names Mass, so they are Mass crystals and Mass fauna. Nothing in the mode lays them.
- Avenue centres sit on a golden-angle spiral 665 to 786 u from the centre, each in the plane tangent to the cell
  there; the generator fails if two avenues pass within 150 u or one reaches the spawn ring or the membrane.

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
- `EndConditionOverridesSO.treelineRoundSeconds` (+ `Build` twin, getter, `LiveMatchesBuild` / `Apply` / `Capture` rows)
  and the window's field, label and build-summary rows.
- `author_preview_spawns.SCENE_FOR_MODE` 128.

## Held for a swim-lane decision (2026-12-01)

`approvals.py check` reported a COLLISION: the in-game HUD and scoreboard lane is occupied by Shombith
(`claude/project-thread-jyvyv6`, PR #2448, which changes `Scoreboard.cs` only). The lane is matched by name, and four
of this game's files carry its names, so they were left out until Yash decides or talks to Shombith:

- `GameToastSituation.TreelineHint = 210` and the controller's one-time hint post;
- `GameToastConfig_Treeline.asset` and its row in `GameToastLibrary.asset` (the generator's `TOASTS` switch);
- the `MiniGameHUD.CreateObjectiveProviderForGameMode` row (Treeline -> `RampageObjectiveProvider`).

None of them touches a file PR #2448 changes. The game plays without them: no hint, no lead-change or comeback
toast, no objective arrow. The ready patch is `treeline-hud-lane.patch` in the sessions' shared notes folder;
after applying it, set `TOASTS = True` in the generator (the patch does) and re-run it.

## Verification status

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
- **One comeback rate for four field sizes.** The I4 field is worth 12 times the I1 field, so the same deficit rate is
  strong at I3 and I4. If the trailing team's elements max out too early there, the card needs a per-intensity rate.
- **A Boost Ring laid inside a bore** stands at the rails' radius and can overlap a rail prism. It changes no score.
- **A client's steals** reach the books through the platform's client round-trip, as in every mode.
- **No offline model.** The mode has no simulator, so no AI can be searched for it until one exists.
