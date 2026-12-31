# Caleb's arena project log

Project branch: `claude/caleb-arena`. Start each thread from it and read
[`GARRETT_HANDOFF_2026-11-25.md`](GARRETT_HANDOFF_2026-11-25.md) first. Newest entry on top.

## 2026-12-31: reorient onto bleeding-edge (merge only, nothing tuned)

Merged `claude/caleb-arena` `4a17dd487e` with bleeding-edge `874b2ce7dc` on `claude/project-thread-5azpa5`. No conflicts. Yash's
Grizzly work and ours are both in `Grizzly.prefab`; the one-block trail (0.5 x 5 x 3, every 9, min 7.6, Gap 0) is intact.

What changed upstream that matters here:
- **Grizzly plant and pop** (Yash, 2026-12-30): a tap plants a bomb at the nose, the next pull pops it; a clean pop gives
  powder back, a pop mid-Rush throws along the nose, and Space level 5 is now Wide Pop. The AI plants its bombs too.
  Every earlier Grizzly number (Regatta, Broadside, Brood Rush, and the flights that settled the one-block trail) predates it.
- **Rhino**: an AI can set the throttle, but only Bullrush's hunters do. Regatta and the arena AIs still fly it flat out.
- **8,319 waiting cells** moved from `Assets/` to `Parked/`. Brood Rush's and Regatta's cell configs did not change.
- Brood Rush's 1,500-volume Frenzy line is unchanged, so the 2026-12-29 question below is still open.

Checks: `check_meta_files.py --tracked` clean; refcompile 33 errors, 0 in changed files (Unity packages this container
cannot download), and no `.cs` differs from bleeding-edge; gates: one failure, `cell.py --check` (no scipy here), so the
cell check did not run. Not run in Unity.

Noted, not acted on (cleanup rows):
- The Grizzly's retired charged cannon is still wired: no asset references `GrizzlyChargedShotAction.asset`
  (`git grep -l <its guid> -- Assets` finds only its own `.meta`), while the executor is still on `Grizzly.prefab` and
  `GrizzlyHUDController` still subscribes to it. Yash's / Garrett's Grizzly lane.
- `Docs/UNITY_VERIFICATION_CHECKLIST.md` (the 2026-11-17 guest entry) still names `IdleGuestAutopilot`, renamed
  `IdlePilotAutopilot` on 2026-12-30 (`grep -n IdleGuestAutopilot`). Yash's.

## 2026-12-29: reorient onto bleeding-edge (merge only, nothing tuned)

Merged bleeding-edge `8c817a6c97` with `claude/caleb-arena` `8b7cd390cb` on `claude/project-thread-n8zj5u`. One conflict,
`Docs/UNITY_VERIFICATION_CHECKLIST.md`: both sides kept. `Grizzly.prefab` merged cleanly (upstream changed its HUD, we
changed its trail); the one-block trail (0.5 x 5 x 3, every 9, min 7.6, Gap 0) and the Sky Burst's 1.95 x 1.95 x 10 are intact.

**Brood Rush's old numbers no longer describe the game.** What changed upstream since 2026-12-14:
- **Frenzy now stops trails** (Garrett, 2026-12-17/19, `FrenzyVesselRules`, no cell or mode opts out): in a Frenzy
  vessels lay no trail, steals destroy, and weapons hit your own prisms. Brood Rush's cell enters Frenzy at 1,500 volume
  (`Nucleus Rush Cell Config`) and leaves at 1,275, while single pilots booked 2,000 to 50,000 in Caleb's December
  runs. Read from code and config, not seen running: the cell should sit in Frenzy for most of a match, with nobody
  laying trail. Regatta is not exposed the same way: the four course lines read run from about 1.0 to 2.7 million.
  Broadside's line was not checked. The Frenzy rule is Garrett's; what Brood Rush's line should be is a question for Garrett.
- **Stoat Mass rebalanced** (Yash, 2026-12-19): stones hold about 1/11 of their old volume, the hole no longer levels
  Mass. This answers Caleb's huge-stones reports. Yash (2026-12-27) uses Brood Rush as the Stoat's Mass-Space game.
- **Rhino reworked** (Garrett, #2924): new throttle, Plow and Braker Maker trail. The **Grizzly** AI aims its bomb
  launch (Regatta judge 250 to 180 s) and has a new HUD. The **Stoat** lays one trail.

Noted, not acted on (cleanup rows):
- `FrenzyExitVolume` is authored in 9,023 cell config assets but overwritten in play (`WithUniformFrenzyRules`).
  Measured: `grep -rl 'FrenzyExitVolume:' "Assets/_SO_Assets/Cell Configs" --include=*.asset | wc -l`.
- PR #2865 (four missing `.meta` files) looks obsolete: `check_meta_files.py --tracked` is clean on this merge.

Where it stopped: next is one Brood Rush match (Unity or judge) to see how long the cell is in Frenzy, before any re-measure.

## 2026-12-17: Grizzly trail thickness sweep (judge only, nothing written)

Caleb's Unity runs: a human Grizzly takes ~2.6x a fair share once the Stoat is set aside. Its trail volume knob is at
its floor, so the judge tried shorter, flatter blocks (BaseScale y = z 5 to 4.2 / 3.54 / 3.0 / 2.5, length kept), 40 matches
each: 3.54 (half the volume a block) reads 1.00 ± 0.09, from 2.22. Report:
[`BROODRUSH_GRIZZLY_THICKNESS_SWEEP_2026-12-17.md`](BROODRUSH_GRIZZLY_THICKNESS_SWEEP_2026-12-17.md).
Where it stopped: Caleb to fly 3.54 before anything is written; Broadside (Grizzly already weak there) not re-judged.
Later the same day: Gap 17 found wider than the 10-wide slab (two 0.5-wide slivers, an oversight); Caleb decided the
Grizzly lays ONE trail. His shape (0.5 x 5 x 3, Gap 0) laid every 8 reads 1.24 ± 0.13, every 9 reads 1.30 ± 0.12 (no
change within noise). On this thread's branch as a test (c09f86a3), not on caleb-arena. Grizzly trail shaper:
https://claude.ai/artifact/URa4fEUT326WyweE1g8Y1a.

## 2026-12-15: does the element remap explain Brood Rush? No (measure only)

Caleb's ask after talking to Garrett: keep the remap, put element settings back toward the prior mapping where an
ability's element moved, judge, then decide Grizzly and Stoat. Finding: Brood Rush is played at rest (every hull's four
elements sit at the same low level, about 0.3-0.9, from the comeback bonus; almost no elemental crystals are taken), so
which element owns an ability changes nothing there, and swapping starting levels can't either. Judged the current field
against a local copy with the remap's game changes reverted (Urchin and Stoat untouched), 60 matches each: same shape,
6 of 17 in the bar both ways; Grizzly 1.92 / 2.22, Thresher 0.35 / 0.37. Report:
[`BROODRUSH_REMAP_CHECK_2026-12-15.md`](BROODRUSH_REMAP_CHECK_2026-12-15.md). Nothing re-tuned.
Where it stopped: Grizzly and Stoat options went to Caleb (Grizzly's lead is trail it lays and holds; Stoat is Yash's
lane and reads opposite in Caleb's playtests).

## 2026-12-11: reorient onto bleeding-edge, Brood Rush and Broadside re-checked (measure only)

Merged bleeding-edge ce530747a (709 commits) into the project branch; two conflicts (a Port shim comment, the
verification checklist: both kept). Dropped #2659's Mesh shims (bleeding-edge has its own now; the copies broke the
judge build). Refcompile and the clean-open check match plain bleeding-edge. Brood Rush with the thinner Sky Burst and
Garrett's nucleus scoring: 5 of 17 inside the bar at 60 fps, 3 at 30 (13 / 13 before). Grizzly (2.2) and Urchin (1.6)
now far ahead; Thresher (0.4), Manta (0.6), Stoat and Squirrel (0.7) behind; Sparrow 0.99 / 0.81. Broadside: Stoat 1.8
and Jacks 1.25 ahead, 2 of 8 inside. Both shifts follow upstream vessel commits (element canon pass, Urchin rework,
trail round, Stoat); the scoring change could not be split out. Nothing tuned. Results in
`ARENA_RECHECK_AFTER_REORIENT_2026-12-11.md`.

## 2026-12-11: Sparrow Sky Burst written (thinner prisms)

Caleb shaped it in the Sky Burst shaper artifact: same 72 shielded prisms on the same cone, each 0.65 as thick
(`AOEConicSkyBurst.prefab` `baseBlockScale` 1.95 x 1.95 x 10). Judge, 60 matches a rate: Sparrow 0.97 / 1.02 (was
1.49 / 1.52). Approvals entry for Garrett; Unity hand test queued. Results in `BROODRUSH_SPARROW_SKYBURST_SWEEP_2026-12-10.md`.

## 2026-12-10: Sparrow Sky Burst sweep (judge only, nothing written)

Caleb picked a Sky Burst ray sweep. 5 rays instead of 12 (rays still shielded, `AOEConicSkyBurst.prefab`
`numberOfRays`) reads 1.06 ± 0.07 at 60 fps and 0.98 ± 0.07 at 30, over 60 matches each; 15 of 17 hulls are inside the
bar at 60 fps. 6 rays read 1.13, unshielded 12 rays 0.91. Not written: it waits for Caleb's yes and needs an approvals
entry for Garrett. It reaches every mode the Sparrow flies. Report: `BROODRUSH_SPARROW_SKYBURST_SWEEP_2026-12-10.md`.

## 2026-12-09: Sparrow's Brood Rush jump traced (nothing re-tuned)

The Sparrow's ~1.5 is real; Garrett's 0.99 / 1.04 was a judge artifact. On his tree the Sky Burst missile's pool broke
at every round end (`SkyBurstProjectile.prefab` round-end listener bound Until Destroy, fixed by Yash 2026-12-01 in
`1ad3e1bd8`), so in every match after the first in a judge process the Sparrow laid no Sky Burst rays and read ~0.4.
Same roster, one process: Garrett's tree 1.50 then 0.36 / 0.44 / 0.35; today 1.42 / 0.68 / 2.05 / 1.65. About half
the Sparrow's VC is the rays' shield shells, which its trail lever does not reach. Next: Caleb decides between a
Sparrow lever (Sky Burst rays) and a REDESIGN flag. Report: `BROODRUSH_SPARROW_TRACE_2026-12-09.md`.

## 2026-12-18: three Brood Rush runs, no Stoat, Caleb on Grizzly (Unity)

Teams each run: Jade Urchin, Orca, Squirrel; Ruby Grizzly (Caleb), Rhino, Thresher; Gold Honeyguide, TigerMoth,
Sparrow. Jade won all three. Share of the match mean per seat:
- Urchin (AI) 3.2 / 4.0 / 2.9: by far the strongest; carried Jade every time.
- Grizzly (Caleb) 1.12 / 1.18 / 1.22: 3rd-4th each run. Caleb's call: good, not crushing; leave it for now.
- Orca about 1.0-1.3, Honeyguide 0.6-1.3, Sparrow 0.2-2.0, TigerMoth 0.1-1.2, Squirrel 0.04-0.76 (swingy).
- Rhino (AI) 0.13 / 0.14 / 0.66 and Thresher (AI) 0.03 / 0.38 / 0.22: lowest.
Caleb, 2026-12-18: the Urchin is mid-rework (Garrett, navigation remake) and Garrett knows its state; leave it out of
Brood Rush and Broadside measurements and playtests until the rework lands. Thresher waits on the omni crystal change.

## 2026-12-17: Brood Rush rerun of match 1's teams (Caleb, Unity)

Same teams as 12-14 match 1, Stoat fix not yet made (Yash out). Gold won. Stoat (AI, Jade) 167k (166k VC),
TigerMoth 80k, Rhino (Caleb) 39k, Sparrow 28k, Grizzly 28k, Orca 28k, Urchin 11k, Honeyguide 10k, Thresher 9.5k.
The Stoat ran away again with the Urchin on its team, but the Urchin itself scored low, which again points at the
Stoat's own Mass 10 stones rather than the Urchin.

## 2026-12-14: Caleb's Brood Rush playtests in Unity (Medium, 3 teams of 3, Pick)

Match 1: Jade won. Stoat (AI, Jade) 427k (423k VC), Grizzly 53k, Urchin (AI, Jade) 53k, Rhino (Caleb) 52k,
TigerMoth 43k, Sparrow 43k, Thresher 25k, Honeyguide 23k, Orca 3k. Caleb saw MASSIVE super-shielded Jade prisms.
Match 2 (Stoat and Urchin on different teams): Jade won. Urchin 37k, Sparrow 34k, Grizzly (Caleb) 23k, TigerMoth 14k,
Orca 10k, Manta 9k, Stoat 7k, Rhino 7k, Thresher 2k.

Finding (Caleb's idea, backed by the code, not yet seen frame by frame): the Urchin grows every prism of its own team
it rides (URCHIN_TRAIL_RIDER.md: "your own grows" is the team's domain), and `StatsManager.PrismVolumeModified`
credits growth to the prism's OWNER. Riding a team-mate Stoat's super-shielded stones balloons them and books all of
it to the Stoat at the super-shield volume. Split apart, the Stoat fell to near last, as the judge had it (0.59), and Caleb saw no massive Gold (Stoat) prisms: the stones alone stay normal-sized.
Match 3 (Stoat with Grizzly and Rhino, Urchin on Gold): Jade won. Grizzly 45k, Stoat 44k, Sparrow 27k, Thresher
(Caleb) 21k, TigerMoth 19k, Urchin 18k, Orca 15k, Squirrel 14k, Rhino 13k. Caleb again saw a couple of massive
super-shielded Jade prisms, source unclear. Only the Urchin grows existing prisms (`GunVesselTransformer`); the Grizzly
does not, so these were likely the Stoat's own super stones (Mass 5 or omni crystal), which count about 12x their box
in the books. Without the Urchin the Stoat scored 7k and 44k, never the 427k of match 1.
Toybox follow-up (Caleb): the Stoat's black holes in a dense cell (Yggdra) leave very large shielded and super-shielded
stones; in a sparse one (Garland) only slightly oversized ones. From `StoatSlingExecutor` / `StoatSlingConfig`: every 10
rival or neutral prisms a hole swallows gives the Stoat a Mass petal (`prismsPerFeedLevel`), and each Mass petal makes
the next stone 0.305x a trail prism bigger per side (1.5x at Mass 0, cap 5.6x). Dense space feeds Mass fast, so stones
(and the hole's pull) climb quickly. Below Mass 5 a stone is shielded; from Mass 5 it is super-shielded and then
shrunk to 40% (`superStoneScale`), which is why a super stone can be smaller than a shielded one.
Confirmed by Caleb in the Toybox (Yggdra, dense patches): at Mass 10 the Stoat's stones are huge on their own. Match 1
(dense nucleus by mid-match) is explained by Mass 10 stones without the Urchin; the judge's 90 matches show no
Stoat gain with the Urchin as team-mate (0.60 together, n=9, vs 0.59 apart, n=39). Whether the Urchin adds on top is
untested (fly it over a fresh stone). Lead question for Yash: the stone's size at high Mass in dense space.
Questions for Garrett and Yash: should growing a team-mate's prism credit the grower, and should super-shielded
prisms grow at all? Urchin top in both matches and Thresher bottom in both agree with the judge.

## 2026-12-14: Brood Rush and Broadside re-measured on the new Stoat

Tables: [`ARENA_REMEASURE_2026-12-14.md`](ARENA_REMEASURE_2026-12-14.md) (ffc14444, 90 Brood Rush and 45 Broadside
matches). Brood Rush: 4 of 17 inside the bar, everything reshuffled by Garrett's 12-09 nucleus-only scoring (Grizzly
2.08, Urchin 1.58, Thresher 0.36, Stoat 0.59). Broadside: the new Stoat scores 1.93, which pushes Meerkat, Orca and
Grizzly under the bar. PR #2659 closed (same fix landed as fa66192e3). Nothing re-tuned.

## 2026-12-10: Broadside re-measured without the Thresher

Table: [`BROADSIDE_REMEASURE_2026-12-10.md`](BROADSIDE_REMEASURE_2026-12-10.md). 45 matches, 4v4, rest start, the six
card hulls plus Orca and Grizzly. 4 of 8 inside 0.9-1.1. Too strong: Brittle Star 1.22, Jacks 1.17. Too weak: Scarab
0.83, Grizzly 0.72. Orca's November 1.33 is now 1.03. Nothing re-tuned. Next: the same run with the Thresher once
Garrett's omni crystal change lands.

## 2026-12-10: Thresher Broadside reach rejected (Garrett's open call 8)

- Caleb said no to raising the Thresher's `vesselHitRadius` (4 to 20-22) to seat it in Broadside: hits that far out
  would look false, and growing the ball to match would crowd the screen or need dithering. Don't propose it again.
- The Thresher stays off the Broadside card. The fix path is a change to its omni crystal ability (the windmill),
  which Caleb and Garrett discussed and Garrett is likely implementing. Re-measure Broadside once that lands.

## 2026-12-09: Brood Rush re-measured (measure only)

Full table and setup: [`BROODRUSH_REMEASURE_2026-12-09.md`](BROODRUSH_REMEASURE_2026-12-09.md). Judge, Medium, 3 teams
of 3, the 17-hull card, 90 matches at 60 fps and 60 at 30 fps, on `claude/caleb-arena` 711f3337.

- Inside 0.9-1.1: 12 of 17 at 60 fps (Garrett had 15), 10 at 30 fps (Garrett 11), 9 at both.
- New: the Sparrow reads about 1.5 at both rates (Garrett 0.99 / 1.04). Its lever hasn't changed; cause not traced.
  It now matches Unity's November 1.54.
- The Orca fell to 0.83 / 0.86 because trunk keeps its held lever at 0.8 (open call 1).
- The reworked Stoat (0.93 / 0.92) and Meerkat (0.96 / 1.01) are inside the bar.
- Still out as before: TigerMoth about 1.24 and Urchin about 0.75 (caps, open call 3), Dolphin 1.39 at 30 fps,
  Scarab 0.69 at 30 fps.
- The judge's player no longer built on bleeding-edge (Yash's Stoat reticle and lobby reconnect call three Unity
  functions Amoebius lacked). Fixed in PR #2659 to bleeding-edge (Port only, Shombith's review); the same commit is
  on this branch so the judges build here. #2659's one red check, `author_stoat_assets.py --check`, also fails on
  plain bleeding-edge (Yash's Stoat lane).
- Nothing re-tuned. Not run in Unity or at Legendary.

## 2026-12-08: Mass-Space AI hand test item 4, partial

- Caleb, in the Unity editor with a client connected: a Sparrow's guns were seen firing on the client in the Toybox,
  and probably in the Sparrow's Charge game too. Item 4 asks for an AI Sparrow in Brood Rush, which was not tried, so
  the item stays open with this note in `Docs/UNITY_VERIFICATION_CHECKLIST.md` § Mass-Space AI rows.

## 2026-12-08: bleeding-edge merged in (reorient)

- `claude/caleb-arena` was 1,212 commits behind bleeding-edge (last merge 2026-11-26). Merged bleeding-edge
  `82e00ab6` on `claude/project-thread-gia69k`: no conflicts. The result differs from bleeding-edge only in this log
  and the Mass-Space AI hand-test notes in `Docs/UNITY_VERIFICATION_CHECKLIST.md`, so every check equals plain
  bleeding-edge: `check_meta_files.py --tracked` the same 2 orphans; refcompile not re-run (no code differs).
- Upstream since 2026-11-26 that moves arena baselines (re-measure before trusting the hand-off's numbers):
  Stoat "Mass is the hole's weight, Time 5 is Chain" (`8c440f63`) and "a black hole per trigger" (`050300c5`);
  Meerkat's Warren and Cave-in merged into one Mass-Space game, Undermine (`2e258059`); arena intros, no-currency
  scoring, lobby seat cards. Garrett is back and committing (25 commits since 2026-11-26).
- Stale here: checklist item 3 and line 17 above still name Warren and Cave-in (now Undermine). Left as is: Yash's
  Arcade lane owns that item.

## 2026-11-30: Editor hand tests of the Mass-Space AI rows (Caleb)

Against the six-item test list (1 Brood Rush AI rows, 2 Regatta regression, 3 those hulls' games at I1/I4,
4 multiplayer host sees AI Sparrow guns, 5 plain Brood Rush playtest, 6 Regatta / Broadside balance against the bars).

- **1 Brood Rush AI rows: passed by hand.** Sparrow AI went stationary and fired between stretches of flying; Stoat AI
  slung (space-warp visual in pairs); Meerkat AI made solitons. Ticked in `Docs/UNITY_VERIFICATION_CHECKLIST.md`
  § Mass-Space AI rows. Console errors were not reported either way.
- **2 Regatta regression: open.** Caleb was just handed the project and has no record of how these AIs flew before,
  so the check is narrowed to: the Sparrow, Stoat and Meerkat AIs race Regatta normally, with no console errors and no
  soliton, sling or stationary presses.
- **3 Warren, Cave-in, Salvo, Wildlife Liberation, Fulmen, Hijack at I1/I4: out of this project.** Caleb left it to
  Yash's Arcade swim lane, which he is already working in.
- **4-6: not yet tested.** Results to follow.

## 2026-11-26: #2332 landed (learned Mass-Space AI rows)

Caleb went ahead on Yash's AIPilot lane, expecting his yes; Garrett's hand-off says to merge #2332 first, and it is
not one of his 11 open calls.

- Merged bleeding-edge into `claude/project-thread-d1elkw` with a merge commit (`46849fdc`). Three conflicts:
  `PackageComponents.cs` (both sides had made `Shadow` a `UIBehaviour`; took bleeding-edge's), `BroodJudge.cs` (kept
  bleeding-edge's elemental-crystal count and held-by-trail; `presses` and `pilot` were already on both) and the
  verification checklist (kept both sections). Bleeding-edge had retired the Stoat dipole actions meanwhile; every
  ability guid in `AIMassSpacePlan.asset` still resolves (Sling, Sparrow guns, Meerkat soliton, Dolphin drift).
- `approvals.py check --me Caleb`: exit 2, a collision with Garrett's own Urchin / Froglet Compute lanes on that same
  branch (this PR). Went ahead as the hand-off asks; the commit says "Affects", and Garrett has a queue entry.
  Yash's AIPilot entry came with the PR.
- Checks on the merged result: refcompile 0 errors in changed files (the same 30 elsewhere as plain bleeding-edge,
  all from packages this container can't download); `check_meta_files.py --tracked` the same 2 orphans as
  bleeding-edge (`Assets/Plugins/FMOD/Cache/Editor.meta`, `Assets/StreamingAssets.meta`); `gates.sh` the same 4
  failures as bleeding-edge (doc_summaries in VoyageRules.cs, maelstrom_tiers, colour_grade, a pilot portrait
  drift); `massspace_ai_plan.py --check` ok. GitHub CI green (pr-compile, Static validation, checklist, large-files).
- Took #2332 out of draft and merged it into bleeding-edge as `8b2e12f3`. No approving review was needed.
- Merged bleeding-edge `8b2e12f3` into `claude/caleb-arena`: no conflicts; the clean-open check and refcompile on the
  result match bleeding-edge exactly (2 orphans, 30 package errors, 0 in changed files).
- Not run in the Unity editor. The hand test is in `Docs/UNITY_VERIFICATION_CHECKLIST.md` § Mass-Space AI rows.
- #2346 left alone (Garrett's open call 11).

## 2026-11-26: project branch created

- Created `claude/caleb-arena` from bleeding-edge `e9b0c4c7` (#2407) and merged `claude/sleepy-ride-r3wozq`
  (the hand-off doc, Caleb's Regatta / Broadside / Brood Rush lane claims, and the `element_ability_table` JSON
  reader fix for swimlanes, fleet codex and mode chart). The merge had no conflicts and touched no `.meta`,
  settings or scene file, so no clean-open check or refcompile was needed.
- `approvals.py check --me Caleb`: no collision. Heads-up only (Shombith: fleet_codex, swimlanes; Yash:
  vessel_mode_chart). Their queue entries came with the merged branch.
- The tool fix is also open on its own for bleeding-edge as #2408 (Shombith's review).

### PRs #2332 and #2346 (checked 2026-11-26, neither merged)

| PR | What | State | Why it can't merge now |
|---|---|---|---|
| #2332 | Learned Mass-Space AI rows (`AIMassSpacePlanSO`, `AIPilot` hook) for Meerkat, Sparrow, Stoat, Urchin | Draft, merge conflicts with bleeding-edge, no reviews | Garrett's draft in Yash's AIPilot lane (queued for Yash's `/approve`) and Shombith's judge. Needs the conflicts resolved, marked ready, and Yash's yes. |
| #2346 | Grizzly Time AI retrain | Open, mergeable, blocked by branch protection, no reviews | Body says "Do not merge without Garrett's go". It is Garrett's open call 11, collides with Yash's Grizzly lane, and was trained before the grizzly-v3 kit (#2358, #2385), so it likely needs a re-run first. |

Does the project need them?
- **#2332: yes, for Brood Rush.** The hand-off says Brood Rush on bleeding-edge is missing it and the judge's
  numbers and Unity runs were on a tree with it. Regatta and Broadside don't depend on it.
- **#2346: no.** It only moves Regatta's Grizzly 246 to 242 s (still flagged) and is Garrett's call. Not needed to
  start.

## Where work stopped

2026-12-09: Sparrow traced (entry above): its ~1.5 is real, Garrett's 0.99 was a broken Sky Burst in the judge.
2026-12-11: Sparrow Sky Burst written (thinner prisms, entry above); needs a Unity look and Garrett's approval. Next:
Garrett's open calls 1 and 3, not more measuring. 2026-11-30: Mass-Space AI hand test item 1 passed; items 2, 4, 5 and 6 still to test (item 4 partly seen 2026-12-08: client sees Sparrow guns in the Toybox, not yet an AI Sparrow in Brood Rush); item 3 moved to Yash's Arcade
lane. Earlier: branch pushed and ready for Caleb's Unity playtest. Regatta and Broadside can start now. Brood Rush can start now too: #2332 is on bleeding-edge and
this branch.

- 2026-12-18: Caleb's three Brood Rush runs with the one-block Grizzly (every 9): good, not crushing. Caleb's GO: the
  one-block trail (0.5 x 5 x 3, every 9, Gap 0) is the Grizzly's real trail on caleb-arena. Approvals entry for Garrett.
