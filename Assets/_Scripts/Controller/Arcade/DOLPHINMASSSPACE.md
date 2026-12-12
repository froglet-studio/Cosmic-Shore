# Dolphin Mass-Space (prototype)

**NOT COMPILED IN UNITY, NOT TESTED, NOT PLAYED.** Unreleased. `GameModes.DolphinMassSpace = 130`, intensity 1 only.
"Dolphin Mass-Space (prototype)" is a working title. **Do not make a player build from a branch that has this mode**
(see Merge blockers).

It exists to answer one question: with today's Dolphin, can teams claim, lose and retake the nucleus? Dolphins lay
trail in the nucleus to hold it and blast rival trail out of it. The Dolphin is unchanged. No wave has been seen
scoring in this mode.

## Rules

The rules are Brood Rush's, with no changes to its code (`BROODRUSH.md`; `Docs/ArcadeRestructure/PLAN.md` row 2). The team
with the most counted volume in the nucleus holds it. A wave scores one brood for that team if it hatches in the team's
colour and the team holds the nucleus when the event is checked. Reaching the shared target ends the match. Each pilot's
own score is their volume created plus destroyed (VC + VD), separate from the win.

**Reused unchanged:** `BroodRushController`, `BroodRushWaveTurnMonitor`, `BroodRushScoringRuleSO`, `VolumeLedger`,
`StatsManager`, `Cell`, the spawners, the nucleus arrow (`BroodRushObjectiveProvider`) and toast situation 40. There is
no new runtime class. The scene has one controller, so it has one wave listener.

**Its own:** the scene, cell config, spawn profile, species, scoring rule asset, card, toasts and preview.

## Where each number comes from

| Value | Source |
|---|---|
| 2-9 players, 2-3 teams | `ArcadeGameBroodRush.asset`. Teams of up to 3 come from `SO_ArcadeGame.MaxPerTeam` |
| Intensity 1 to 1, Dolphin only, arena rules off | this prototype's scope. Arena rules would allow only one Dolphin per match |
| Target: 3 broods | `EndConditionOverrides.nucleusRushWaveTarget`, shared with Brood Rush. **The two-team target is open** |
| Comeback: 1 level a brood | `SO_ArcadeGame`'s default, which Brood Rush's card uses. **Copied, not tuned** |
| First wave after 30 s, then a nominal 30 s wait | `Nucleus Rush Spawn Profile.asset` |
| 6 tadpoles a wave, 24 alive at most, no births, 90 s starvation, no band | `Nucleus Rush Tadpole Fauna Config Data.asset`, copied unchanged |
| Membrane, nucleus, cytoplasm, sense radius 1000, phase thresholds | `Nucleus Rush Cell Config.asset` |
| Four Dolphin AI templates (vessel class 2) | `MinigameBroodRush.unity` has four; its Squirrels (6) became Dolphins |
| Crystals and spawn ring (40 u outside the nucleus) | `MinigameBroodRush.unity`, unchanged |
| Preview metric: Goals (4), 60 s | `ModePreview_BroodRush.asset` |
| Toast and card icons | `GameToastConfig_BroodRush.asset`, `ArcadeGameBroodRush.asset` |

The scene was cloned once from `MinigameBroodRush.unity`. Only its rule, cell config, AI hulls and network hashes were
changed. Copying a value does not mean anyone has judged it fun here.

**Why this cell:** only the Random spawner raises the wave event, and it raises one for each species. Restarting it at
GO also repeats the first flora batch. So the cell is Random, with one config, one species and no flora. With no
environment or modifiers, it has **no authored prisms** in or near the nucleus. The shared membrane, nucleus and
cytoplasm prefabs have none either.

**Genre:** a Goals preview alone would make this a Time game. Its `ModeGenre` row makes it Mass and Space.

**AI:** no AI setting was changed and nothing was trained. Because this is a Mass-Space game, AI Dolphins should read the
existing Dolphin row in `AIMassSpacePlan.asset`. Brood Rush has its own Dolphin boost policy; this mode has none, so
the default is expected. Neither was tested.

## Skeletons and the claim

A starved creature leaves its body prism behind as a skeleton. This is locked ecology (`Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md`),
and this mode does not turn it off or remove skeletons.

- By the code, a coloured skeleton in the nucleus counts toward the claim. It can hold an otherwise empty nucleus, even
  for a team with no pilots.
- Unfed tadpoles starve after 90 s, and the first hatch is about 30 s after the cell starts. GO does not clear creatures
  or skeletons. So **after a wait of about 2 minutes or more, a skeleton may already be in the nucleus at GO.**

**The first flight must record:** how long it waited before GO; what was in the nucleus at GO; when each claim changed;
and any skeletons seen. Volume by colour is not shown on screen. Write "not visible" unless an approved existing tool
can measure it. Do not add a tool for this.

**If an unowned prism may have given or blocked a claim, mark that result "unclear"** and have it reviewed. It is not
evidence that the layout works. If a skeleton cannot be told apart from a pilot's trail, say so. Do not choose a fix from
one flight. A spawn band, or a shared rule for unowned prisms, would each need its own review.

## Merge blockers

1. **The scene is in `EditorBuildSettings`,** so a player build would include it. Removing only that row would not keep it out:
   `BuildSceneListReconciler` adds any card's missing scene after scripts reload. Before a PR, either make the game ready
   to release or agree another way to keep it out.
2. **The master list, `OrganicRematchGames`, reaches other screens and code.** The card is on neither grid, but:
   - `LeaderboardsMenu` (in `Menu_Main`) builds its game list from it. That screen has no backend.
   - `ArcadeLoadoutView` can cycle through every game on it. If a player changes a setting, the choice is saved locally;
     Play launches it. It is in four prefabs, and no scene use was found.
   - The old `ArcadeScreen` prefab can draw it.
   - Launch config sync, AI seating, replays, the game cards and the weekly-challenge panels look up a mode in it.
     Replays can therefore show a recorded prototype match.
   - No random game choice was found.
3. **Always-unlocked:** `GameModeProgressionService` treats this mode as unlocked. Reading that setting saves nothing.
4. **Playing it can save or send data:** mode stats, analytics, replays, launch preferences, first-time play records and
   session or lobby data. In the editor, flight records and errors can be sent to public branches after Play. Decide how
   to handle these before any flight. No write of this mode just from opening the editor was found.
5. **No approved way to fly it:** no existing launch tool found lets a person fly this card for a full match without
   changing a shared file. A safe way must be chosen first.
6. **Card art:** the card still uses the placeholder, so card-art checks may fail.
7. The final name.
8. How skeletons affect the claim (above).
9. The two-team target.
10. No Unity import, compile, EditMode tests or flight. No AI, fairness, performance or two-machine result. A match
    between teams has not been tested.
11. Check every branch, GitHub included, for ID 130 again before any push.

## Checks

`Tools/Build/author_dolphin_mass_space_assets.py` writes the assets. `--check` compares them with the files on disk and
writes nothing. `--self-test` breaks each check to prove it fails. Once the scene exists, the script never opens the donor.

`DolphinMassSpaceTests` (EditMode, **not run**) checks authored content only. It cannot show that a wave scores, that the
claim changes hands, or that no unowned prism appears during play.
