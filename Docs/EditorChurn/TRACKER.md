# Editor Churn: the tracker

The source of truth for where the Editor Churn project stands. The plan (`EDITOR_CHURN_PLAN.md`) says *what* to do;
this file says *where it stands*. When the two disagree, this file wins, and the thread that finds the difference
records it under Decisions.

**Done when** a fresh clone of `bleeding-edge`, opened in Unity once and then twice, leaves `git status` clean on
Windows and macOS, and gates stop a new case at commit time.

**Statuses** keep to what was really checked: `suspected` (inferred from code or history), `seen` (a person's list,
a diff or a harness run showed it change), `root-caused` (the writer is proven), `fixed` (cause removed AND a gate
holds it), `verified-in-Unity` (a real Unity open after the fix left it clean). Never mark a row further than the
evidence.

**Tools.** `python3 Tools/Build/editor_churn.py classify` sorts a checkout's churn (or a person's
`churn-status.txt` + `churn.patch`) into categories with the likely writer; `... measure --project <clean clone>` is
the harness (open in Unity once, then twice, capture each). `--self-test` holds both. `--md` prints rows in this
table's shape.

## How the project's branches work (Caleb, 2026-11-26)

The project has one long-lived integration branch, **`claude/editor-churn-integration`**. It is the project's source
of truth: this tracker is current there, and it is what merges into `bleeding-edge` when the project is done.

- **Start a thread** from the integration branch: `git fetch origin claude/editor-churn-integration`, branch
  `claude/editor-churn-<workstream>` from it, and read this file there (not on `bleeding-edge`, where it lags).
- **End a thread** with a PR whose base is `claude/editor-churn-integration`, not `bleeding-edge`. `/ship` targets
  `bleeding-edge` by default, so set the base by hand. Merging into the integration branch still waits for Caleb's GO.
- **Safety fixes also go to `bleeding-edge` straight away**, as small PRs of their own, so the team is protected now
  and Shombith reviews them one at a time rather than in one large PR at the end. A safety fix is: a row whose harm
  is **damage** (a forked GUID, a nulled reference), a gate or hook (W7, Shombith's queue), or anything else a
  teammate's checkout needs to stop corrupting files. Branch it from `bleeding-edge`, keep `TRACKER.md` out of it
  (the tracker changes only on the integration branch, so the two never conflict there), and record it here in the
  same thread. Noise fixes (harmless churn) wait on the integration branch.
- **Keep it in step with `bleeding-edge` by merging, never by rebasing**: `git merge origin/bleeding-edge` into the
  integration branch, at least weekly and after each safety fix lands. Thread branches are cut from it, so a
  rebase would rewrite history under them.
- **Before the final merge**, re-run the clean-open check on the merged result: a fresh clone of the integration
  branch (just after merging `bleeding-edge` in), opened in Unity twice, on Windows and macOS, recorded under
  Measurements. Only then a PR to `bleeding-edge`, on Caleb's GO.
- This branch is an exception to `GIT_RULES.md` §1.2 (agent branches are short-lived). It is not a `main` branch,
  which §1.1 forbids, and it is deleted once it merges.

## File table

Categories are `editor_churn.py`'s: missing-meta, generator-yaml, package-settings, version-skew, line-endings,
per-machine, editor-on-load, unknown. "Writer" is the classifier's candidate list unless it says proven.

| # | path | category | writer | trigger | harm | fix | gate | status | commit |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `Assets/_Scripts/Controller/Arcade/Regatta/RegattaCourseFeatures.cs.meta` | missing-meta | Unity asset import; the `.cs` was committed by a session with no Unity running | first import on each machine | **damage**: each machine invents its own random GUID | `.meta` committed upstream by #2169 (2026-11-17) with its own GUID; W2's deterministic copy was dropped at the merge so the upstream GUID stands. The upstream file is the two-line form (`fileFormatVersion` + `guid`, no `MonoImporter` block): suspected that Unity expands it on first import (row 20) | `check_meta_files.py` (built; not yet in `gates.sh`, W7) | root-caused | #2169 |
| 2 | `Assets/_Scripts/Controller/Vessel/IJacksRaceCoach.cs.meta` | missing-meta | as row 1 | as row 1 | **damage**: as row 1 | as row 1 | as row 1 | root-caused | #2169 |
| 3 | `Assets/_Scripts/Controller/Vessel/JacksRacePlan.cs.meta` | missing-meta | as row 1 | as row 1 | **damage**: as row 1 | as row 1 | as row 1 | root-caused | #2169 |
| 4 | `Assets/_Scripts/Tests/Editor/RegattaCourseFeaturesTests.cs.meta` | missing-meta | as row 1 | as row 1 | **damage**: as row 1 | as row 1 | as row 1 | root-caused | #2169 |
| 5 | `Assets/_Scripts/Tests/Editor/SkeinRailSeekTests.cs.meta` | missing-meta | as row 1 | as row 1 | **damage**: as row 1 | as row 1 | as row 1 | root-caused | #2169 |
| 6 | `Assets/_Prefabs/ArcadeGameConfigureModal.prefab` | generator-yaml | `author_ai_difficulty_row.py`, `author_menu_configure.py`, `fix_domain_picker_wiring.py` | Unity re-serializes on open or save (unproven) | unknown until a diff is seen; this prefab carried the nulled-reference domain-picker bug (`CLAUDE.md` § Shared prefabs) | W3 | W3 | seen | |
| 7 | `Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureArenaView.prefab` | generator-yaml | `author_menu_configure.py` (the plan also names `author_arena_launch_panel_layout.py`; the classifier does not find it naming this file) | as row 6 | unknown until a diff is seen | W3 | W3 | seen | |
| 8 | `Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureMaelstromView.prefab` | generator-yaml | `author_menu_configure.py` | as row 6 | unknown until a diff is seen | W3 | W3 | seen | |
| 9 | `Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureView.prefab` | generator-yaml | `author_ai_difficulty_row.py`, `author_menu_configure.py`, `author_menu_toyconfigure.py`, `author_ui_lattice.py` | as row 6 | unknown until a diff is seen | W3 | W3 | seen | |
| 10 | `ProjectSettings/EditorBuildSettings.asset` | line-endings (measured) | **proven** (harness, caleb-windows 2026-11-19): the only change a plain open made was row 21's CRLF stat-only churn. The 19 scripts that name it are not the cause: about 60 generators use `arcade_mode_lib.register_build_scene` and 13 hand-roll the same insert, and all 14 forms are byte-for-byte the three-line entry Unity keeps (all 113 `author_*_assets.py --check` pass, and the committed file opens clean). `BuildSceneListReconciler` (editor, on load) writes it only when the open Editor holds a stale list | first open on Windows | noise | #2274 (row 21) | the attribute | verified-in-Unity (Windows) | #2274 |
| 11 | `Assets/Resources/SwitchbackPathRay.mat` | editor-on-load | **proven** (harness, caleb-windows 2026-11-19): URP's material upgrader. The committed file had no `AssetVersion` sub-asset, so the first import added one (`version: 10`) and re-sorted `m_Floats`. Open 2 left it alone. aradia1's `Charles-Land` (#1770, merged 2026-11-19) carried the same upgrade from another machine, with a different random sub-asset fileID, so this is not one PC's quirk. It is the only one of the 244 tracked materials on a URP shader without that stamp (187 have it). The Play-mode `WorldColorTrace.Paint` suspicion was not needed to explain it. | first import (no Play mode) | noise | commit the upgraded form Unity writes: landed with #1770 (same content as the measured file except the sub-asset's random fileID, which Unity keeps once committed) | `check_material_versions.py` (built: fails on any material URP 17.3 versions on import that lacks the stamp, from the upgrader's own filter; not yet in `gates.sh`, W7) | verified-in-Unity (Windows, 2026-11-19 caleb-windows-verify) | #1770 |
| 12 | `Assets/Plugins/Android/mainTemplate.gradle` | package-settings | EDM4U Android resolver | auto-resolve on open or on a platform switch (unproven) | noise unless a dependency changes | W4: commit the settled output once, resolve on demand | W4 | seen | |
| 13 | `Assets/Plugins/Android/settingsTemplate.gradle` | package-settings | EDM4U Android resolver | as row 12 | as row 12 | W4 | W4 | seen | |
| 14 | `ProjectSettings/GvhProjectSettings.xml` | package-settings | EDM4U settings (last committed in #1656, Shombith, 2026-10-31, per the plan) | as row 12 | noise | W4 | W4 | seen | |
| 15 | `ProjectSettings/Packages/com.unity.services.vivox/Settings.json` | package-settings | Vivox package settings; committed as `{"m_Dictionary": {"m_DictionaryValues": []}}` (checked at `26c275a19`) | Vivox settings provider on open (unproven) | noise | W4 | W4 | seen | |
| 16 | `ProjectSettings/URPProjectSettings.asset` | package-settings | URP material upgrader; committed with `m_LastMaterialVersion: 10` (checked at `26c275a19`) | URP upgrade pass on open (unproven) | noise | W4 | W4 | seen | |
| 17 | `Assets/.DS_Store`, `Assets/_Scripts/Controller/.DS_Store` | per-machine | macOS Finder; both are **tracked** at `26c275a19` | Finder opens the folder on a Mac | noise | stop tracking (`git rm --cached` + `.gitignore`) after the build check | W7 | suspected | |
| 18 | `Assets/StreamingAssets.meta` | missing-meta (orphan) | Unity's asset database: the folder holds no tracked file, so git never creates it and a fresh clone has the `.meta` with no folder | first open of a fresh clone: Unity deletes an orphaned `.meta`, or recreates it with a new GUID if something makes the folder (inferred, not seen) | **damage** if anything references the folder's GUID; noise otherwise | commit a `.gitkeep` in the folder (Unity ignores dotfiles) once a real open confirms the churn | `check_meta_files.py` (orphan) | suspected | |
| 19 | `Assets/Plugins/FMOD/Cache/Editor.meta` | missing-meta (orphan) | as row 18; FMOD writes `FMODStudioCache.asset` (gitignored) into this folder on open, so the folder reappears | as row 18 | as row 18 | as row 18 (FMOD's folder; the cache asset stays ignored) | `check_meta_files.py` (orphan) | suspected | |
| 20 | the five `.cs.meta` of rows 1-5, as committed by #2169 | missing-meta | Unity asset import rewriting a two-line `.meta` into the full `MonoImporter` form | first import on each machine | probably none: 753 tracked `.cs.meta` already have the short form and none is in Caleb's 16-file list, so Unity 6 seems to leave it alone | nothing until a real open shows it change | `check_meta_files.py` does not yet flag the short form | suspected | |
| 21 | `ProjectSettings/EditorBuildSettings.asset`, `ProjectSettings/ShaderGraphSettings.asset` (and row 11's file) | line-endings | **proven** (harness, caleb-windows): Git for Windows' system `core.autocrlf=true` plus `* text=auto` checks these out as CRLF, and Unity re-saves them as LF with the same content | first open on Windows | noise: shows modified with no diff | `text eol=lf` for every Unity YAML extension in `.gitattributes` (Caleb's decision 2026-11-19), so the checkout already is what Unity writes. Shown in a scratch repo: under `core.autocrlf=true` the old rules check an `.asset` out as CRLF and the new ones as LF. Safe because the project is Force Text and every such file is LF in the index (`git add --renormalize .` changes nothing). Verified on caleb-windows-verify: a fresh clone stayed clean through two opens | the attribute itself; a Windows measurement after this lands confirms it | verified-in-Unity (Windows) | #2274 |
| 22 | `Assets/_Scripts/Controller/Arcade/Maelstrom/MaelstromCatchUp.cs.meta`, `Assets/_Scripts/Tests/Editor/MaelstromCatchUpTests.cs.meta` (from 498c58203, 2026-12-08), `Assets/_Scripts/Tests/Editor/MassSpaceBooksTests.cs.meta`, `Assets/_Scripts/Tests/Editor/MassSpaceWildlifeStandardTests.cs.meta` (from 6e364f2c6, 2026-12-09) | missing-meta | Unity asset import; the `.cs` files were committed by sessions with no Unity running (the same shape as rows 1-5) | first import on each machine | **damage**: each machine invents its own random GUID (Charles's Mac made `57f59ba7…`, `8c550f94…`, `17e2d2ce…`, `d5ebce20…`; GitHub code search finds none of them referenced). A static class and three NUnit fixtures, so nothing serialized can point at them yet | the four `.meta` with `check_meta_files.py --fix`'s deterministic GUIDs: safety PR #2865 to `bleeding-edge` (opened 2026-12-11 from another thread of Caleb's; this thread's `--fix` wrote byte-identical files, so no second PR) | `check_meta_files.py --tracked` flags all four; not in `gates.sh` yet (W7), which is how they landed | seen | #2865 (open) |
| 23 | `Assets/_Graphics/Video/Ark/*.mp4.meta` (7 files: `bench_Nocturne_{held,loop,pickup,putdown}`, `converter_Nocturne_{convert,done,loop}`) | generator-yaml (the classifier said unknown: the generator builds the names, so no script names the files) | **proven**: `Tools/Build/author_ark_backdrop_assets.py` `video_meta()` (Shombith's Ark rework, Rev 99 C, b05773d9d, 2026-11-13) wrote `userData:`, `assetBundleName:` and `assetBundleVariant:` with no trailing space. Unity writes `key: ` with one; the other 46 tracked `.mp4.meta` all have it, and these 7 are the only ones without | first import on macOS (Charles, warm Library). The Windows fresh clone at `5991aaa3f` (which already had these files) left them alone, so Unity on Windows reads the short form without re-saving | noise: whitespace only, same importer settings | commit Unity's form: the template now writes the trailing spaces and the 7 files are Charles's open-1 output byte for byte (`author_ark_backdrop_assets.py --check` passes; before the files were updated it reported DRIFT on all 7, the negative control) | `author_ark_backdrop_assets.py --check` | root-caused | this PR |

**Tracked `Assets/` files with no `.meta`, measured at `26c275a19`: 22** (the plan said 23 at `4d580c31`):
the five scripts in rows 1-5; the two `.DS_Store` in row 17; 12 files inside FMOD's macOS `.bundle` folders and 2 in
`DeviceLogAndroid~/`, which Unity never imports (legitimate, to be allow-listed by rule in W2); and
`Assets/Samples/Shader Graph/12.1.6/Procedural Patterns/.sample.json`, a dotfile Unity ignores (legitimate).

## Workstreams

| W | what | status | branch | PR | next |
|---|---|---|---|---|---|
| W1 | Reproduce and measure: `editor_churn.py` (classify + measure harness) | merged 2026-11-16; run against a real Unity on Windows 2026-11-19 (#2273, #2278: clean after two opens) | `claude/editor-churn-w1-harness` | #2027 | macOS measured 2026-12-17 on Charles's M1 (warm Library, rows 22-23). Next: a Mac run on a **fresh clone with no Library** after #2865 and this PR land |
| W2 | Missing and forked `.meta` files | merged 2026-11-19: `check_meta_files.py` built (`--self-test`, `--fix`); rows 1-5 landed upstream in #2169 first (W2's copies dropped); rows 18-19 and 20 found, left for a real Unity open | `claude/editor-churn-w2-meta` | #2268 | wire `check_meta_files.py --tracked` into `gates.sh` (W7, Shombith's queue); confirm rows 18-19 in a real open, then `.gitkeep` them |
| W3 | Generators write canonical YAML | merged 2026-11-20: measured, nothing to fix for a plain open (all 113 `author_*_assets.py --check` pass; row 10 was row 21's CRLF); stale and erroring generators listed under Measurements | `claude/editor-churn-w3-build-settings` | #2287 | rows 6-9: need the diff Caleb saw, or the trigger that made it |
| W4 | Package auto-writers (EDM4U, Vivox, URP) | not started | | | rows 12-16 |
| W5 | Version skew and line endings | row 21 merged as #2274 (`text eol=lf` for Unity YAML) and verified on caleb-windows-verify | `claude/editor-churn-w4-eol` (named W4 by mistake) | #2274 | macOS |
| W6 | Editor code that writes on load | merged 2026-11-20: row 11: `check_material_versions.py` (URP's MaterialPostprocessor filter: the 11 hand-written URP shaders and every URP Shader Graph; `--self-test` with a history control: the pre-#1770 file fails); `editor_churn.py` now names that writer | `claude/editor-churn-w6-material-version` | #2279 | wire into `gates.sh` (W7) |
| W7 | Gates | not started | | | Shombith's `/approve` |
| W8 | The ruleset `Docs/claude/EDITOR_CHURN.md` | not started | | | |
| W9 | The hand test (Windows + macOS) | not started | | | one checklist entry, `/handoff-for-test` on a yes |

## Measurements

| date | machine | OS | Unity | commit | Library | dirty after open 1 | dirty after last open | changed by open 2 | source |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-12 | Caleb's | ? | 6000.3.17f1 (pinned; not confirmed) | `4d580c31` | ? | 16 | n/a | n/a | hand list (no patch) |
| 2026-11-19 | caleb-windows | Windows 11 | 6000.3.17f1 | `f160af0f7` | fresh (no Library) | 3 | 3 | 0 | harness |
| 2026-11-19 | caleb-windows-2 | Windows 11 | 6000.3.17f1 | `f160af0f7` | fresh (Library deleted) | 3 (all left from run 1: `--allow-dirty`, dirty base) | 3 | 0 | harness; open 1 and open 2 each changed nothing, and the `.mat` came out byte-identical again (sha256 `fef4b185`) |
| 2026-11-19 | caleb-windows-verify | Windows 11 | 6000.3.17f1 | `5991aaa3f` | fresh (no Library) | 0 | 0 | 0 | harness; exit 0, after #1770 and #2274; clone 26 min, both opens 10.5 min |
| 2026-12-17 | charles-m1 | macOS 15.5 (Darwin 24.5.0), Apple M1 Pro | 6000.3.17f1 | `b19ac667b` (bleeding-edge tip) | **warm** (his existing checkout, not a fresh clone) | 11 | 11 | 0 | harness, exit 1; both opens compiled. 4 missing `.cs.meta` (row 22) + 7 Ark video `.meta` (row 23). Logs: Charles's `churn-logs-mac.zip` (project files upload, 2026-12-17). Disk was 99% full (17 GB free) |

First harness run against a real Unity: 2026-11-19 on caleb-windows (rows 11 and 21). Both opens compiled; open 2 changed nothing, so nothing on this machine fails to settle. A second run with the Library deleted wrote nothing new on top, so the upgraded `.mat` is stable and committing it should hold. After #1770 and #2274 landed, a third run on a fresh clone of `5991aaa3f` came out clean (exit 0): **the goal holds on Windows for a plain open**. The triggers a plain open does not pull (generator runs, Play mode, package resolve) are still unmeasured. **macOS, 2026-12-17 (Charles):** 11 files after open 1, nothing more after open 2, so nothing fails to settle on a Mac either. All 11 are new since the Windows run or Mac-only: rows 22 (damage, landed upstream 2026-12-08/09 after the Windows verify) and 23 (noise; Windows reads the same files without re-saving). None of the earlier rows moved: the short-form `.cs.meta` (row 20), the orphan folder metas (rows 18-19), the tracked `.DS_Store` (row 17) and the `eol=lf` files (row 21) stayed clean. The run used a warm Library in an existing checkout, so assets the Library already held were not re-imported: it cannot stand in for the fresh-clone check the goal needs. Of the hand list's 16 files, only rows 10 and 11 showed up; the rest need a trigger a plain open does not pull (a generator run, Play mode, a package resolve) or a Mac. Before that, the cloud container that built W1 had no Unity. The harness was checked with
stand-in editors (one writing churn shaped like row 1, 12 and 14, one writing nothing): it found 4 dirty after open
1 and 1 file changed again by open 2 (the never-settling writer), exit 1; and 0 and 0, exit 0, for the quiet one.

### Generators (W3), 2026-11-20, cloud

Every `Tools/Build/author_*.py` and `fix_*.py` with a `--check` was run against bleeding-edge `ca504fb4c`. A generator whose output equals the committed file writes what Unity keeps, because those files open clean (caleb-windows-verify).

- 220 of 241 pass, including all 113 `author_*_assets.py`.
- 14 drift. Their output is not a Unity format difference but older content: run, each one reverts later work (sampled: `author_menu_arcade` rewrites the Arcade card text and element filter, `author_disconnect_notice` an alpha, `author_touch_profiles` a renamed field, `author_voyage_board` adds 35 lines). Not editor churn, but running one is a hazard: `author_butterfly_dust`, `author_chakra_petch_semibold`, `author_disconnect_notice`, `author_hangar_card_art`, `author_manta_icon_placeholders`, `author_menu_arcade`, `author_menu_hangar`, `author_omni_crystal_triangles`, `author_starling_icons`, `author_swarm_fauna`, `author_swordfish_sword_combos`, `author_touch_profiles`, `author_urchin_hud`, `author_voyage_board`.
- 7 stop with an error before checking: `author_card_backgrounds`, `author_flora_populations`, `author_intro_cameras` (Gorge and Marionette have no intro family), `author_menu_configure` (an assertion on the Maelstrom launch row: rows 7-9's generator checks nothing past it), `author_training_scenarios`, `author_ui_kit_sprites`, `fix_ark_nav_wiring` (a spent one-shot: no `ArkLink`).

## Intake log

| date | whose | OS / Unity | what was brought | rows |
|---|---|---|---|---|
| 2026-11-12 | Caleb | ? / ? | a list of 16 file names (no `churn.patch`) | 1-16 (17 found while measuring missing metas) |
| 2026-11-19 | Caleb (harness on his PC) | Windows 11 / 6000.3.17f1 | `editor_churn.py measure`, 2 opens, fresh clone at `f160af0f7`; logs kept on his PC | 10, 11, 21 |
| 2026-12-17 | Charles (Caleb's collaborator), via Caleb | macOS 15.5, M1 Pro / 6000.3.17f1 | `churn-logs-mac.zip` from the runbook (`editor_churn.py measure`, 2 opens, `b19ac667b`, warm Library): `machine.txt`, `summary.json`, per-open `status.txt`, `churn.patch`, `classified.txt`, compile logs | 22, 23 |

## Decisions and open questions

- **2026-11-13 (W1 thread, Claude for Caleb):** the classifier keeps the plan's eight categories. When nothing else
  names a file, it adds a hint, not a category: runtime C# that names the asset ("runtime code?"), for the
  Play-mode write shape row 11 suggests.
- **2026-11-13 (W1):** `measure` snapshots the working tree into git tree objects through a private index
  (`GIT_INDEX_FILE`), so it reports what each open changed on top of the last without touching the checkout's index
  or files. It refuses a dirty checkout unless `--allow-dirty`.
- **Open:** the "editor churn / repo hygiene" lane is not in `.claude/skills/swimlanes/lanes.json` yet. Editing it
  collides with Shombith's occupied "Claude skills, hooks and editor tools" lane (PR #1916, still open on
  2026-11-13). Add it once #1916 lands.
- **Open:** `verify_unity.sh` (which `measure` runs) finds the editor at `/opt/unity/<ver>/Editor/Unity` (Linux) and
  uses `timeout` and `pgrep`. On macOS set `UNITY=/Applications/Unity/Hub/Editor/6000.3.17f1/Unity.app/Contents/MacOS/Unity`
  and install coreutils' `timeout`; on Windows run it from Git Bash with `UNITY=".../Editor/Unity.exe"`. Not tried on
  either yet.
- **Open:** which OS and Unity version Caleb's 2026-11-12 list came from.
- **2026-11-16 (W2 thread, Claude for Caleb):** `--fix` writes a `.meta` only where the form is exact (folders,
  `.cs`, `.asmdef`, `.asmref`), with GUID = md5("cosmic-shore:" + path), so two sessions fixing the same file write
  the same GUID. The five scripts of rows 1-5 are an enum/struct/plain-class file, an interface, a struct and two
  NUnit fixtures: nothing serialized can reference them, so no existing GUID had to be kept (checked: no tracked
  file names any of the five new GUIDs, and no branch fetched 2026-11-13 carries a `.meta` for them).
- **2026-11-16 (W2):** the hidden-asset rules (`.`-prefixed, `~`-suffixed, `cvs`, `.tmp`, bundle contents) cover
  every other tracked `Assets/` file without a `.meta`; the two tracked `.DS_Store` (row 17) are hidden by rule and
  stay a separate per-machine row.
- **Open:** `check_meta_files.py --tracked` is red on rows 18-19 until they are fixed, so wiring it into `gates.sh`
  waits for them (or for an allow-list Shombith agrees to).
- **Open:** the plan counted 23 tracked `Assets/` files without a `.meta` at `4d580c31`; 22 at `26c275a19`.
- **2026-11-26 (reorient thread, Claude for Caleb; Caleb approved):** the project gets one long-lived integration
  branch, `claude/editor-churn-integration`, cut from `bleeding-edge` at `8f172a91`. Threads branch from it and merge
  into it; it merges into `bleeding-edge` at the end. Caleb's first idea was to send everything through it; he
  adopted the middle ground the coordinator raised: safety fixes (damage rows, gates, hooks) also go to
  `bleeding-edge` in small PRs as they land, because they protect the team only once they are there. Named
  `-integration`, not `main`, because `GIT_RULES.md` §1.1 says this repository has no `main` branch. Kept in step by
  merging `bleeding-edge` in, not rebasing, since thread branches hang off it. The clean-open check is re-run on the
  merged result before the final merge. Rules: § How the project's branches work.
- **2026-11-26 (reorient):** the workstream table had drifted: W2, W3 and W6 had no PR numbers and W3 read "not
  started", and the W3 row had been pasted into file-table row 6's cells. Both fixed from the merged PRs (#2268,
  #2287, #2279).
- **2026-12-17 (Mac run thread, Claude for Caleb):** Charles's run was on his existing checkout with a warm Library,
  not the fresh `--depth 1` clone the runbook asked for (`summary.json`: `library_before: true`). It counts as the
  first macOS measurement, but the done-check still needs a Mac fresh clone opened twice. Row 22's four metas were
  already in Caleb's safety PR #2865 with the same deterministic GUIDs, so this thread opened no second safety PR.
  Row 23 is noise, so its fix rides the integration branch (Affects: Shombith's Ark backdrop generator; queued for
  his `/approve`). This thread's branch merges `bleeding-edge` at `b19ac667b` into the integration branch, which was
  1,882 commits behind.
