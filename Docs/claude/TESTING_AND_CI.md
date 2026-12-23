# Testing, CI and Unity verification (moved verbatim from CLAUDE.md, 2026-12-03)

## Testing

### Test Infrastructure

- **Framework**: Unity Test Framework 1.6.0 (NUnit-based)
- **Edit-mode tests**: `Assets/_Scripts/Tests/Editor/` — 373 C# files (2026-11-01, `find Assets/_Scripts/Tests/Editor -name '*.cs' | wc -l`; 397 under any `Tests/` folder in `Assets/_Scripts`) covering enums, data SOs, geometry utils, party data, resource collection, disposable groups, camera settings, etc.
- **Bootstrap tests**: `Assets/_Scripts/System/Bootstrap/Tests/Editor/` — `AppManagerBootstrapTests` (file: `BootstrapControllerTests.cs`), `BootstrapConfigSOTests`, `SceneTransitionManagerTests`, `ApplicationLifecycleManagerTests`, `ApplicationStateMachineTests`, `SceneFlowIntegrationTests`
- **Multiplayer tests**: `Assets/_Scripts/Controller/Multiplayer/Tests/Editor/`
- **SOAP tests**: `Assets/_Scripts/Tests/Editor/SoapCoreTests.cs` (behaviour) and `SoapFormatTests.cs` (the asset format our SOAP shares with the Obvious plugin it replaced on 2026-11-06; `Docs/claude/ARCHITECTURE_CORE.md` § SOAP)
- **Test scenes**: `Assets/_Scenes/TestInput/`, `Assets/_Scenes/Game_TestDesign/`

### Headless: one command, no Unity editor (2026-12-13)

**`python3 Tools/Build/headless_check.py`** (fast tier, every commit) and **`--full`** (before a merge) run every
headless layer and print one table: the `/ship` gates and the reference compile, every discovered
`Tools/Build/*_harness`, and, in the full tier, **every EditMode test file executed on Amoebius and judged against the
merge base** (`Tools/Build/editmode_headless/run.py`: 7,071 tests ran on 2026-12-13, where none ran headless before).
A layer that could not run is never reported as passed. `bash Tools/Build/ensure_dotnet.sh [--sdk]` installs the .NET
roots a cloud session lacks (27 s). The measured inventory, what each layer proves and does not, the gap ranking and
the next upgrades: [`Docs/Testing/HEADLESS.md`](../Testing/HEADLESS.md). It does not replace the verify rule below or
the real editor.

### Arcade and arena cards: one headless command (2026-12-13)

`python3 Tools/Build/arcade_fidelity.py` (or `bash Tools/Build/arcade_fidelity_harness/run.sh`) checks every card on
the Arcade and Arena rosters with no Unity and no per-game code, so a new card is covered the moment it is listed:

- **contract** (about 3 s): the card has the standard architecture, launch panel, spawner, scoreboard, results, domains
  (`check_arcade_contract.py`, `Docs/Reports/ARCADE_CONTRACT.md`).
- **matrix** (about 100 s for 91 cards, 25 s of it the tests and the rest the build; about 3 minutes for the first
  build after a merge): the card is opened on the real configure modal on
  the engine port, a player's presses (or none) are made, Start is pressed, and what was PRESSED = what the panel
  SHOWED = what its pedestals DREW = what was LAUNCHED = what was SEATED = what the scoreboard REPORTS; Play Again
  must seat the same match, and the card opened again must show what was last launched
  (`ArcadeLaunchFidelityMatrixTests`, `Docs/Reports/ARCADE_LAUNCH_FIDELITY.md`).
- **real play** (`--realplay`, minutes): the game is started headless on Amoebius and plays the card from the menu to
  the end screen, reading the panel's widgets, the vessels in the scene and the scoreboard's text
  (`Tools/Launch/realplay_amoebius.py`, `Docs/LAUNCH/SMOKE_TEST.md` "The fidelity run",
  `Docs/Reports/ARCADE_REALPLAY_FIDELITY.md`). A played setup is a MISMATCH, UNFINISHED (a stage was never read, most
  often because the player stopped: not a pass) or clean; errors a match logged are listed and do not change the
  verdict. A match that has not ended by itself within its budget is ended through the game's own turn-end event, so
  its end screen is still read and judged; those matches are counted, not failed. A race (a gate race, Skim Race) is
  never ended that way, because a turn end nobody finished restarts it: it keeps the full budget to finish by itself.
  `--match-seconds 90` makes a sweep of every card fast on that basis, and `--share K/N` splits that sweep over N
  machines. The same run in Unity:
  `FrogletTools > Build > Mode Smoke Test > Run Fidelity Quick Set`, and `--only realplay --played <its -smokeOut
  folder>` judges that run with the same rules.

**Inside the full headless check.** `headless_check.py --full` (the section above) finds
`Tools/Build/arcade_fidelity_harness` and runs it with the other harnesses (contract and matrix; 135 s on 2026-12-19
beside three others), and its EditMode layer runs the matrix's test class among every other test file (120 cases).
`python3 Tools/Build/headless_check.py --harness arcade_fidelity` runs the harness alone. It is in the full tier
only: the fast tier takes recorded harnesses quickest first inside a 75 s budget, which is spent before this one.
Real play and the mutation audit are in neither tier.

**Does the matrix notice a broken game?** `python3 Tools/Build/arcade_fidelity_mutations.py --jobs 2` (about 48
minutes; not part of the one command) breaks the game's launch chain one line at a time, 44 breaks, runs the
matrix on each and fails when a break leaves every card green (`Docs/Reports/ARCADE_FIDELITY_MUTATIONS.md`). Run it
after a change to the matrix, the rig or the launch chain, and add a mutation with every new line that carries a
launch term (a new setting on the panel). `--list` says whether each mutation still applies to the code;
`--only <id>` runs one, in about two minutes.

`--card <Mode>` checks one card and lists what each played setup's panel showed at Start (`[r1, seed 20349214] I1,
4 seats: Jade (you, AI Medium, AI Medium); Ruby (AI Medium)`); a mismatch prints the card, the setup, its seed and
the field, and the same arguments reproduce it. Exit 0 clean, 1 a finding or mismatch, 2 a layer could not run or a
played setup did not finish. A pass on the engine port is not a Unity pass.

### Build & CI

Workflows in `.github/workflows/` (2026-10-29):

- `unity-ci.yml` (Unity CI): compile / mono / il2cpp / static tiers. **No Unity runner has been attached since 2026-10-13**, so the `unity` job is skipped while `UNITY_RUNNER_LABEL` is unset; only the static tier does real work. A green run here is not a Unity compile.
- `amoebius-parity-ci.yml` (Amoebius parity CI): nightly (11:17 UTC, on bleeding-edge) and by hand from the Actions tab, compiles the port, runs the engine tests and smoke-runs scenes. It stopped running on every bleeding-edge push on 2026-11-13 (Shombith): it had never passed and mailed every merger a failure.
- `bleeding-edge-guard.yml` (Bleeding-edge guard): verifies every commit landing on `bleeding-edge` / `development` and attempts a repair. **Its compile job runs on every push that touches code (since 2026-11-01)**, on GitHub-hosted runners in GameCI's Unity image (no self-hosted runner), and fails on any `error CS`. It is a real Unity compile plus the edit-mode suite once the `unity-ci` environment holds a Unity licence; until then it runs `Tools/Build/unity_refcompile`, which catches `error CS` in project code but is not a Unity compile; the run says which (`Docs/BUILD_AND_DELIVERY.md` §10.1).
- `build-branch-ci.yml` (Build branch CI): verifies `build/android` and `build/windows`.
- `ios-testflight.yml` (iOS TestFlight): Xcode sign + upload, no Unity step.
- `perf-daily.yml` (perf-daily): daily perf gates plus Amoebius allocations.
- `sync-build-branches.yml` (Promote test build): every third Wednesday, `development` → build branches.
- `tag-internal-build.yml` (Tag internal build): Friday tag of `bleeding-edge`.
- `toybox-publish.yml` (Publish browser Toybox): manual, publishes WebGL to R2.

Player builds themselves are still made by hand from the build profiles in `Assets/Settings/Build Profiles/`.

### Shombith tests everything before it ships (Shombith, 2026-12-23)

"I test everything. I just don't report it back to Claude." Shombith play-tests every build on Windows before letting
it out, and does not answer the session that built it. So on Shombith's work:

- Write what THIS SESSION ran and did not run ("not run by this session: Windows"). Never write "untested" or "not
  tested": the session cannot know that.
- A "not run" line in one of Shombith's PRs is a note from the session that wrote it. Never count it as evidence that
  Shombith skipped testing, in a report, a QA backlog or a summary.
- Do not ask Shombith to confirm that a build was tested.
- The verify rule below is unchanged: sessions still run their own checks and never claim one that did not run.

### Unity CLI verification — the verify rule gates every C# commit (LOCKED rule)

The repo carries **`com.unity.pipeline`** (`0.5.0-exp.1`, experimental) so a session can drive the
**open** Unity Editor from the terminal via the standalone `unity` binary — real compiles, Play
mode, in-editor verification, no human alt-tabbing and no copy-pasted console errors. Setup +
troubleshooting: `Docs/unity-cli-setup.md`. The CLI is experimental and changes often; **`unity
--help` for the installed version is authoritative** — never assume a command or flag from memory
or from another machine.

- **The verify rule (Shombith's decision, 2026-10-29): every C# commit passes `Tools/Build/unity_refcompile` (`bash Tools/Build/unity_refcompile/run.sh`) plus whatever `/ship` already gates on (`bash .claude/skills/ship/gates.sh`). When a Unity editor is open, also run the `unity` CLI. If neither ran, say so in the commit/PR and add an entry to `Docs/UNITY_VERIFICATION_CHECKLIST.md`.** Never claim a verification that didn't run. `/verify-unity` is not required until that skill merges.
- **Headless real-editor check: `bash Tools/Build/verify_unity.sh --project <full worktree> [--commit <sha>]`** compiles with the real Unity editor in batchmode and runs the EditMode tests; it prints compile errors as `file:line` and exits non-zero (1 compile, 2 tests, 3 setup, 4 no verdict). This is the runnable `/verify-unity` until that skill merges. It needs a full (non-sparse, imported) checkout, refuses when another Unity has the project open, and restores the previous HEAD after `--commit`. `--no-tests` compiles only; `--filter` narrows the tests.
- **Never run `eval` in a loop against the open editor** (measured 2026-11-26): each call compiles on the editor's main
  thread and freezes it 1.2 to 1.6 s with 114 MB of garbage, so a probe polled every 2 s is a stuck picture every 3.6 s
  for the person playing. Install a probe once and read its file, wait with `editor_status`, and never switch the
  Profiler on from an `eval` in Play (it ended the editor). `Docs/unity-cli-setup.md` § "`eval` freezes the editor".
- **`[CliCommand]` wrappers** are the editor methods exposed to the CLI's `unity command` surface —
  the sanctioned way to give the CLI a repo-specific operation. They are editor tooling: they live
  under an `Editor/` folder (Assembly-CSharp-Editor), never in runtime code.
  <!-- TODO: no [CliCommand] wrappers exist in-repo yet; when the first one lands, record its
       location and the naming convention here. -->
- **The runtime component never ships.** `UnityPipelineReleaseGuard`
  (`Assets/_Scripts/Editor/Build/`) is an `IPreprocessBuildWithReport` that throws
  `BuildFailedException` on any **non-development** build whose shipped content (build scenes,
  prefabs they instantiate, Resources, preloaded assets) would include the `com.unity.pipeline`
  runtime component. Development builds are exempt — that is the sanctioned way to debug the CLI
  integration in a player. Do not weaken or bypass this guard: release builds go to paying Steam
  customers.
