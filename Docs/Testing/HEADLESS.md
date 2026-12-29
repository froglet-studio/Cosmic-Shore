# Headless testing: what a branch can prove with no Unity editor

Yash, 2026-12-13: "we should focus more and more on headless testing, for faster automated testing, and bug free
branch merging." This file is the measured answer: what the repo has, what state each piece is in **when it is run**
(not what its docs say), where the holes are, and the one command that runs all of it.

Everything below was measured on 2026-12-13 in a cloud session (4 cores, 15 GB, no Unity, no dotnet at the start),
on branch `claude/headless-bug-hunt`, which is `claude/gracious-johnson-apjdmy` (the ecology-sync change,
`Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md` §0.1) plus the tools described here. Its merge base with `bleeding-edge` is
`8e1c680a9a`. A number without a date is from that day.

> **On the integration branch `claude/gracious-johnson-apjdmy` (2026-12-19, Yash: "merge tools only").** The tools and
> this file were brought over from `claude/headless-bug-hunt`; two parts were left on that branch until Shombith says
> yes, because they are his: the Amoebius repair under `Port/` (§4.4) and `.github/workflows/headless-check.yml`
> (§4.5, which would run on every pull request to `bleeding-edge` the moment it is in one). **Without the `Port/`
> repair the game does not compile on Amoebius, so the `editmode` and `engine` layers report `COULD NOT RUN` here**;
> the gates, the reference compile, the self-tests and the harnesses run. Every number in this file was measured on
> `claude/headless-bug-hunt`, which has both parts.
> Two changes made here and not yet on that branch: `ensure_dotnet.sh` accepts an installed .NET SDK (8.0 or newer) as
> the compiler root, the way `unity_refcompile/build.py` finds one (before, a machine with a real SDK was called
> rootless and the compile and every harness read `COULD NOT RUN`); and `ecology_sync_harness` is recorded (10.6 s),
> so the fast tier runs it. Fast tier measured here on 2026-12-19 at `b8d3346bf4` plus these files: 446 s; gates 176
> ok, 4 failed, 0 introduced by the branch; reference compile green; 35 harnesses green before that record.

## 1. The one command

```bash
python3 Tools/Build/headless_check.py            # fast tier: every commit
python3 Tools/Build/headless_check.py --full     # full tier: before a merge
python3 Tools/Build/headless_check.py --list     # the layers and every discovered harness
bash Tools/Build/headless_check.sh --full        # the same
```

It installs dotnet if the machine has none (`Tools/Build/ensure_dotnet.sh`, 27 s from nothing), runs every layer in
order, and prints one table. Measured on this branch: **fast tier 420 s, full tier 1,923 s** (§4.3).

| result | meaning | exit code |
|---|---|---|
| `PASS` | it ran and nothing failed | 0 |
| `FAIL` | it ran and something failed | 1 |
| `COULD NOT RUN` | it needs something this machine lacks, and says what | 0 (2 with `--strict`) |
| `NOT RUN` | outside this tier or its time budget, and says which | never counted as a pass |

A layer that ran zero checks is `COULD NOT RUN`. A run in which nothing passed exits 2. When a static gate fails,
the failing gates (only those) are run again on the merge base, and the row says which ones **this branch
introduced** and which were already red on `bleeding-edge`; the verdict stays red either way.

| layer | fast tier | full tier |
|---|---|---|
| `dotnet` | compiler root + .NET 8 SDK | + .NET 10 SDK |
| `gates` | the `/ship` gates whose inputs the branch changed (`ship_gates.py --changed`) and the reference compile | all 177 gates and the reference compile |
| `selftests` | the headless tools' own self-tests (each plants a defect) | the same |
| `harness` | the recorded-green `*_harness` folders, quickest first, inside 75 s | every discovered harness |
| `editmode` | not run | every EditMode test file, on Amoebius, against the merge base |
| `engine` | not run | Amoebius's own tests, when the branch touches `Port/` |
| `party` | refused | refused unless `HEADLESS_ALLOW_LIVE_UGS=1 --only party`: it signs in to live UGS (§4.4b) |
| `unity` | always a row | the real editor, when the machine has one: `--only unity` |

## 2. The inventory, measured

State: **green** = ran and passed; **red** = ran and failed; **dead** = cannot start. Owner per `Docs/TEAM.json`:
Shombith heads tooling, Amoebius and CI; Yash owns multiplayer; a harness belongs to whoever owns the system it tests.

| tool | what it proves | state on 2026-12-13 (command, time) | owner | what blocks it |
|---|---|---|---|---|
| `Tools/Build/unity_refcompile/run.sh` | The game's C# compiles against real Unity 6 reference assemblies, player and (approximately) editor config. It **runs nothing**: the references have no method bodies. It does not see asset wiring, serialization, or anything a test asserts. | **green**. 291 s cold (fetch + 92 assemblies), about 30 s warm per its README. `RESULT: OK`. | Shombith | A machine with no dotnet: `ship_gates.py` printed `SKIP refcompile` and went on. Now installed by `ensure_dotnet.sh`. |
| `.claude/skills/ship/gates.sh` = `Tools/Build/ship_gates.py` | 177 gates: static checks over C# and YAML, every generator's `--check`, tool self-tests, then the reference compile. | **red on bleeding-edge itself**: 172 ok, **5 failed**, 233 s without the compile (4 at a time, machine shared with a test run). All five also fail on the merge base: `doc_summaries` (StoatSlingExecutor.cs:217), `card_short_lines` (ArcadeGameFulmen), `colour_trace` (SwarmFauna.cs colour literals), `colour_grade` (stale json), `pilot_art/author.py --check` (portrait drift). **Green since 2026-12-19** (`GATES: ALL OK`, 185 ok, with the .NET 8 root and with only the .NET 10 SDK): `doc_summaries` was fixed on trunk first; the other four, and the ecology sync harness stopping on a missing `ref/net8.0`, on `claude/intelligent-gates-9ysn6z`. | Shombith | The trunk is red, so every branch's gate run is red and a branch's own breakage hides behind it. `headless_check` now says whose each failure is. A `/trunk-doctor` job. |
| `Tools/Build/prisma_edit_mode_tests/run.sh` | 48 hand-listed EditMode test files run on Amoebius. | **dead, then repaired**. It stopped at the first compile error: 20 errors in 2 files (`FaunaStreamWire.cs`, `FaunaPopulationSync.cs`), all one engine gap, `FastBufferWriter` / `FastBufferReader`. Not the "102 missing APIs" the multiplayer skill records: on this base the whole block was those 20. 210 s to that failure (68 s once nuget is warm). Fixed in `Port/` (commit `423bca67`). | Shombith (Amoebius) | It reads the committed `Port/` through a `git worktree`, so an uncommitted engine fix is invisible to it. Superseded by `editmode_headless` (below), which reads the working tree and takes every file. |
| **`Tools/Build/editmode_headless/run.py`** (new) | **Every** EditMode test file run on Amoebius, judged against the merge base on the same engine. | **works**: see §4.2. 699 test files, 638 compile on Amoebius, **7,071 tests execute, 6,879 pass, 0 regress against the base**. 353 s for the branch and 312 s for the base on 4 cores. | Yash built it; Shombith's lane (tooling) | 61 files need editor-only API (§7). 192 tests fail on both sides and are untriaged. One simulation suite is unstable in time. |
| `Tools/Build/prisma_party_scenarios/run.sh` | Five Amoebius processes play 14 party scenarios (invite, join races, leave, kick, ready gate, AI hand-over, spectator, host kill). The only layer that runs the real party and netcode C# across processes. | **red: 0 of 14**, twice (641 s sharing the machine, 531 s alone). The player builds (with the `Port/` fix) and all five instances boot; T1 (invite, accept) times out with the host back at 1/4 after a `403 Forbidden: lobby is private`. **It signs in to the live UGS project** (environment `amoebius`), which its README does not say (§4.4b). | Yash (scenarios), Shombith (engine) | It is a live-backend test: it needs the owner's go-ahead each time. Its first row fails. |
| `Tools/Build/net_scenarios.py` | The owner's hand tests (rows 2 to 5) as data, and a judge for a recorded timeline. | `--self-test` **green** (0.2 s), `--list` green (4 scenarios), `--plan <id>` green. `--run` is still unverified: it drives the same five-process player, so it stands or falls with the row above. | Yash | The party harness. |
| `Tools/Build/mp_auto.py` | Launches BUILT development players (a host and joiners) and reads each one's result file. | `--self-test` **green** (0.0 s). `run` is **dead here**: it needs a built player, and it signs in to whatever UGS project the build points at. Not run, by rule (no live UGS). | Yash | A built player; a development UGS environment. |
| `Tools/Build/net_logs.py` | Merges every player's net log into one timeline. | `--self-test` **green** (0.4 s). | Yash | Nothing. |
| `Tools/Build/verify_unity.sh` | The real editor in batchmode: a true compile and the EditMode suite. The last word. | **dead in a cloud session**: no Unity install (`/opt/unity` absent), no licence. Last recorded run: 2026-11-02, 4,917 of 4,952 passed (`Docs/Multiplayer/TESTS.md`). | Shombith | A Unity licence a container may use, and a 10+ GB editor install per session. A person's decision (§8). |
| `Tools/Build/*_harness` (70 folders) | Shipped pure C# (a course generator, a solver, a wire format) compiled with small Unity stubs and run; many carry mutation self-tests. | **39 green, 27 red, 4 with no entry point**. 739 s for all 66 runnable ones, four at a time (1,271 s two at a time). Before today: **2 of 70 were wired into anything** (`substrate`, `swarm_core`, in `perf_hunt.py`); none into the `/ship` gates or CI. All 27 red ones are also red on the merge base (§3). | each system's owner | 14 of the 27 are one cause each shared by several harnesses (a new file the game code needs was never added to the harness's file list). |
| `Tools/Build/perf_hunt.py` | `gates`: static allocation gates. `collect`: every editor capture a collaborator sent. `amoebius`: the game's ProfilerMarkers measured with no Unity. | `--self-test` green. `gates` **red on bleeding-edge**: `mathf params alloc`, 1 failure, on the merge base too. `Docs/perf/status.json` (sweep 2026-12-12 02:19Z) says "Gates: all OK", so the gate went red after the last sweep, or the sweep does not see it. `collect` and `amoebius` not run here (they report, they do not judge a branch). | Yash | The daily sweep runs on bleeding-edge once a day, not on a branch. |
| `Tools/Build/bug_ledger.py` | Reads the console errors collaborators send from the editor after a play test. | Runs, but **`list` in a fresh checkout shows 2 issues and exits 0**: no `origin/bugledger/*` ref is fetched in a cloud clone (the status hook says 337 open). It needs `git fetch origin 'refs/heads/bugledger/*:refs/remotes/origin/bugledger/*'` first and does not say so. | Yash | Catches what already reached an editor; by design it prevents nothing. |
| `.github/workflows/bleeding-edge-guard.yml` | On a pull request: the `validate` job (static gates). On a push to `bleeding-edge`: `validate`, then a compile job that is the real editor when the `unity-ci` environment holds a licence and the reference compile otherwise. | Last 8 push runs: 3 success, 5 cancelled (superseded). Latest: `Static validation` success, `Unity compile` success. Whether that compile was Unity or the fallback is in the run's own warning; not checked here. | Shombith | Nothing executes a test on a pull request. |
| `.github/workflows/amoebius-parity-ci.yml` | On a pull request that touches scripts: a live compile of the PR and its base on Amoebius, **warning only**. Nightly: build, engine tests, scene smoke, parity. | Pull-request runs are green by construction (warning only), so the 20-error break above was never a red check. | Shombith | Warning-only cannot stop a merge. |
| `.github/workflows/unity-ci.yml` | compile / mono / il2cpp tiers. | No runner attached since 2026-10-13; only the static tier does work. | Shombith | A runner. |
| `.github/workflows/perf-daily.yml` | The daily perf gates and Amoebius allocations. | Not run here. | Yash, Shombith | - |

## 3. The harnesses

`python3 Tools/Build/headless_check.py --list` prints the live table. `Tools/Build/headless_check.harnesses.json`
holds each harness's last measured time and, for the red ones, `known_red` with the first error and where it was
measured.

- **Green (39)**: run by the fast tier inside its budget, all 39 by the full tier.
- **No entry point (4)**: `flora_heart_harness`, `skein_course_harness`, `static_skybox_harness`, `waystation_harness`
  have source but no `run.sh` / `run.py` / `run_tests.sh`, so nothing can run them. Reported as `COULD NOT RUN`.
- **Known red (27)**: every one fails on the merge base too, so none is this branch's doing and none is counted
  against it. They still run in the full tier; one that starts passing fails the run until its `known_red` entry is
  removed. By cause:

| cause | harnesses |
|---|---|
| `RaceStartGrid` / `RaceStartGridTests` not in the harness's file list (the courses gained a shared start grid) | `breach`, `card_art`, `decoy_run`, `perch_run`, `slip_line` |
| another new dependency missing from the file list or the stubs (`Domains`, `MentorPetalTip`, `Color`, `Quaternion`, `Vector3.Angle`, `RegattaCourseFeatures`, `ShrikeExecutor`, `ServerRpcParams`, `PrismMeshRendererStamps`) | `drill`, `elemental_transfer`, `meerkat_kit`, `touch_controls`, `thresher_chain`, `race_course_source`, `shrike`, `peer_press`, `threat_flora` |
| the harness runs and one of its own bars fails | `builders` (2 bars, 304 s), `serpent_time_course` (1 of 13), `thornline_course` (1 of 31), `nested_gyroid` (reach graph), `voyage_depth` |
| needs an argument: there is no no-argument run | `flora_form`, `mandelbulb_surface`, `scarab_icon` |
| build or parse failure | `omni_turns`, `shield_shell_box`, `regatta_genome`, `skimrace_sim` (aborts), `showcase_cell` (a vector it cannot parse) |

**Two of these break in a new way on the ecology-sync branch.** `threat_flora_harness` and `nested_gyroid_harness`
were already red, but on the branch they now stop earlier, at a stub gap the branch introduced:
`PhysarumSclerotium.OnReplicatedOffspring()` and `SnapTrapFlora.OnReplicatedOffspring()` have nothing to override, and
`NestedGyroidFlora` calls `TryGetPlantRotationOverride`, neither of which is in the harness's `GlueStubs.cs`. The
game code is not wrong; the harness stubs need the two new base members.

## 4. What was built, and what it measured

### 4.1 `Tools/Build/ensure_dotnet.sh` (bootstrap)

The missing-dotnet failure cost every cloud session time and, worse, turned the compile into a `SKIP`. One script
now builds both roots the tools use: `$HOME/.dotnet` (the compiler root from seven nuget.org packages, then the real
.NET 8 SDK laid over it, because eight harnesses call `dotnet run`) and `$HOME/.dotnet10` (the .NET 10 SDK Amoebius
builds with). Measured from empty folders: **27 s**. `--check` installs nothing; `--self-test` plants an empty root
and a host with no SDK and proves both are refused. Where `dot.net` is refused by a proxy the compiler root still
builds from nuget.org and the script says which layers cannot run.

The environment's setup script is proposed separately (§8): it is the person's to approve.

### 4.2 `Tools/Build/editmode_headless/` (the EditMode tests, executing)

**Before: 0 EditMode tests executed headless** (the only runner did not build). **Now: 7,071 execute.**

| | first run | final run |
|---|---|---|
| test files under an `Assets/**/Tests/**` folder | 699 | 699 |
| compile on Amoebius and run | 621 | **638** (91%) |
| do not compile on Amoebius (named, with the first error, never counted as passed) | 78 | 61 |
| tests listed in the built assembly | 6,875 | 7,076 |
| tests that produced a result | 6,870 | **7,071** (the other 5 are `[Ignore]`d) |
| passed | 6,649 | **6,879** (97.3%) |
| failed | 221 | 192, every one on the base too |
| wall time, one side, 4 cores | 1,787 s (4 shards, machine shared) | **353 s** (16 shards, machine to itself) |

The first run is the runner as first built; the final run is after the shim grew (`FindAssets`, GUID lookups,
`SerializedProperty` arrays), the engine gained `Write/ReadNetworkSerializable`, the working directory and repo files
were staged so tests that read `Docs/` or `Tools/` find them, and the shards were balanced.

How it differs from the runner it replaces:

1. **Every test file**, discovered, not a list of 48.
2. **A file that does not compile is dropped and named; the rest run.** The build repeats until it passes (three
   rounds here: 1, 25 and 52 files). One unported API costs one file instead of the whole suite.
3. **It reads the working tree**, `Port/` included, so an engine fix can be tried before it is committed.
4. **Its own NUnit driver** (`Runner.cs`), sharded across processes. `dotnet test` gives one verdict per process: on
   the first attempt one slow test tripped the hang detector at test 2,001 and the other 4,870 were lost. Now each
   shard writes a line per test; a shard that goes quiet for 300 s or dies is restarted without the test it was in,
   that test is recorded as failing with the reason, and a fixture that hangs twice is not asked a third time (its
   remaining tests are `NOT RUN`, counted).
5. **It judges against the base.** Amoebius is not Unity, so some tests fail there for reasons that are not bugs.
   The base is built and run the same way with the same engine, and the verdict is by difference:
   `REGRESSED` (passes on base, fails on branch), `NEW FAILING` (a test the branch adds, failing), `STALE` (a listed
   divergence that passes), `LOST` / `NOT RUN` (coverage that disappeared; exit 3, never a pass). The base result is
   cached by base commit and engine, so the second run of a session pays for one side.

`--self-test` plants defects in the judge and the shard reader (a regression, a new failing test, a stale
divergence, lost coverage, an empty run, a dead shard) and fails unless each is caught.

**The branch against its base** (the final run, inside `headless_check --full`; 353 s for the branch, 312 s for
the base):

| | branch | base `8e1c680a9a` |
|---|---|---|
| test files that compile on Amoebius | 638 of 699 | 633 of 694 |
| tests that ran | 7,071 | 7,010 |
| passed | 6,879 | |
| **regressed** (pass on base, fail on branch) | **0** | |
| **new failing** (added by the branch, failing) | **0** | |
| tests the branch adds | 61, all passing | |
| failing on both (not judged: an engine divergence or a red trunk test) | 192 | |

The 192 that fail on both sides, by what the failure says: 44 log an unexpected `NullReferenceException` (28 of them
in `PrismSpatialIndexTests`), 35 are value assertions, 19 need a file a checkout without the models lacks
(`ArkRoundModelTests`, `ArkModelTests`), 8 look for a prefab component the engine's loader does not return, 2 expect
the editor's "Destroy may not be called from edit mode" log, and 84 are other assertions. **Nobody has triaged them**: each is either Amoebius not being Unity or
a test that is red in the editor too (the last editor run, 2026-11-02, had 35 failing). They are counted every run and
a branch is never blamed for them, which is what makes the other 6,879 usable as a gate.

Two things the comparison caught about the tool itself, both fixed: the first base run extracted the scripts without
their `.meta` files, so no asset resolved its components there and 311 tests looked "fixed by the branch"; and one
simulation suite (`HeadlongDebrisTests`) finishes in seconds in some runs and outlasts the 300 s limit in others on
the same code, so a test that hangs on either side is now `UNSTABLE` (not compared, run incomplete) and never a
regression.

### 4.3 `Tools/Build/headless_check.py` (the entry point)

§1. Its `--self-test` builds a planted tree (a green harness, a red one, one with no entry point, a known-red one
that still fails, a known-red one that passes) and proves: the red one fails the layer, the healed one fails it as a
stale entry, the still-red one is reported apart and never as a pass, the empty one is `COULD NOT RUN`, a run of
nothing but skips exits 2, and `--strict` turns a layer that could not run into exit 2.

**The two tiers on this branch** (4 cores):

| layer | fast tier | full tier |
|---|---|---|
| `dotnet` | PASS, 0 s (already installed) | PASS, 1 s |
| static gates | FAIL, 172 ok, 5 failed; **0 introduced by this branch, 5 already failing on the merge base** | the same, 236 s |
| reference compile | PASS (player, editor, generated assets; timed with the gates: 214 s together) | PASS |
| tool self-tests | PASS, 6 of 6, 1 s | PASS |
| harnesses | PASS, 35 of 35 recorded-green ones, 81 s; 31 named `NOT RUN` | 39 ok; `builders_harness` failed (since recorded as known red: it fails on the base); 739 s |
| harnesses, known red | - | COULD NOT RUN, 26 still failing, named |
| harnesses, no entry point | COULD NOT RUN, 4, named | the same |
| EditMode tests on Amoebius | NOT RUN (full tier) | **PASS, 7,071 ran, 6,879 passed, 0 regressed**, 665 s for both sides |
| Amoebius engine tests | NOT RUN | FAIL, 1,994 passed, 9 failed (§4.4), 150 s |
| party scenarios | COULD NOT RUN (live UGS) | the same |
| Unity editor | COULD NOT RUN (no editor here) | the same |
| **verdict** | `FAILED - 4 passed, 1 failed, 3 could not run, 3 not run`, **420 s** | `FAILED - 4 passed, 3 failed, 4 could not run`, **1,923 s** |

Both are red, and both are right to be: the five gates are red on `bleeding-edge` and the nine engine tests fail.
What the table adds is the line under it: *"Failing gates introduced by this branch: 0"*.

**The fast tier is not under three minutes.** 214 s of the 420 are the existing 177 gates and the warm reference
compile (on this branch `ship_gates.py --changed` selects all 177, because the branch is 437 files wide; a small
branch runs fewer), about 120 s are the re-run of the five red gates on the merge base, and 81 s are the harnesses.
With a green trunk it is about 5 minutes; under 3 needs the gates themselves to get faster, which is `ship_gates`
work, not this tool's.

### 4.4 The Amoebius repair (`Port/`, Port-only commits `423bca67` and `ba92271b`)

`FastBufferWriter` and `FastBufferReader` now follow Netcode's contract as far as the game uses it: any unmanaged
value at its own width, a copied struct sharing its buffer and read position (the game passes both by value),
`OverflowException` past a fixed size or past the end, `Truncate`, `GetWriteSize`, `WriteBytesSafe` /
`ReadBytesSafe`, `SendNamedMessage` to a list of clients, and (second commit, `ba92271b`)
`WriteNetworkSerializable` / `ReadNetworkSerializable`. Written from the documented behaviour; no Netcode source
was copied. Six engine tests pin it (`Port/tests/CosmicShore.Tests/FastBufferTests.cs`). With it the game compiles
on Amoebius again, which unblocked three layers at once: the EditMode tests, the party scenarios' player, and the
pull-request live compile.

Amoebius's own suite on this branch: **1,994 passed, 9 failed** (150 s). None of the nine is in the changed file:
`ModelPrefabTests` x4, `UnreliableDeltasPrefabTests` x3, `ShaderGraphCompilerTests`, `PrefabInstanceEditingTests`.
The three `UnreliableDeltasPrefabTests` assert on fauna prefabs the ecology-sync change rewrote (§6).

### 4.4b The party scenarios: not a local test, and not to be run without a go-ahead

Run a second time with the machine to itself (531 s), `prisma_party_scenarios` failed the same way: **0 of 14**, T1
timed out with the host at 1/4. The host's log shows the guest joining (2/4) and then
`Party session gone server-side (SessionException): Not in session ...: lobby GET ...: 403 Forbidden: lobby is
private - auto-recovering to solo session`, after which the host is alone again.

Reading the logs for that turned up something more important than the failure. **The harness is not the local
five-process test its README describes.** Since PR #1089 each player signs in to the real UGS project
(`[online] signed in to UGS (anonymous)`, `UGS project 3030fd69-... - environment amoebius: Lobby and Relay`) and
hosts through a public relay address. This session's instruction was not to test against the live UGS project;
**it ran the harness twice before reading those lines, so up to ten anonymous players were signed in and a handful
of lobbies and relay allocations were made in the `amoebius` environment** (not `production`, not `development`).
Nothing was deleted or deployed. It has not been run since, and `headless_check`'s `party` layer now refuses to
start without `HEADLESS_ALLOW_LIVE_UGS=1`, reporting `COULD NOT RUN` with that reason. The README and the multiplayer
skill should say this in their first line; whether the 403 is the engine's Lobby client or the game's refresh path
(the B31 family) is the multiplayer owner's to look at, on purpose, with the environment in mind.

### 4.5 `.github/workflows/headless-check.yml` (proposed, not agreed)

Two jobs on a pull request to `bleeding-edge`, neither needing a Unity licence or any secret: the recorded-green
harnesses plus the tool self-tests, and the EditMode tests on Amoebius against the merge base. It posts nothing
anywhere. **Workflow files are Shombith's: it is on this branch to be read, and nobody should rely on it before he
says yes.** It has not run on GitHub.

## 5. The gaps, ranked

Sample, 2026-10-13 to 2026-12-13: `Docs/PartySystem/BUGS.md` B30 to B65 (headings and cause lines), all 236 Bug
Ledger issues last seen in the window (classified by title, 11 stack tops read), and the 1,995 open boxes of
`Docs/UNITY_VERIFICATION_CHECKLIST.md` in the window (keyword-classified, about 45 sections read). **The layer
assigned to each class is a judgement from reading; no check was run to confirm any single assignment.**

| class of bug | examples | how it was found | lowest headless layer that could catch it |
|---|---|---|---|
| Party state races (simultaneous joins, rejoin during create, roster, bounce) | B48, B50, B51, B55, B57, B58, B63 | multi-machine play tests | multi-process simulation on Amoebius |
| Our own UGS request storms and rate limits | B31, B54, B56, part of B51 | 2 to 4 machine tests | the same, with a stand-in UGS that rate-limits and counts requests |
| RPC or reference used across a scene exit, NetworkManager restart or vessel swap | B30, B59, B64, four ledger ids | play tests, ledger | multi-process simulation (low confidence) |
| NullReference / MissingReference in UI and gameplay | 24 ledger issues | ledger | about half by EditMode tests run headless, a quarter by an asset audit, the rest editor only |
| StackOverflow recursion | 6 ledger issues (one seen 45 times) | ledger | EditMode tests run headless |
| Broken assets (missing prefab, bad GUID, mesh not readable, scene not in the build list) | about 13 ledger issues | ledger | an asset / YAML audit |
| DI or serialized field missing | 8 ledger issues | ledger, EditMode | EditMode tests or an asset audit |
| FMOD event missing; a script file that names no type | 6 ledger issues | ledger | a static gate |
| NGO internals (config hash, editor-versus-build scene hash, deferred spawn) | B35, B52, B53 | two-machine tests | the real editor, or none |
| Editor Play-stop lifecycle | B33, B34, B38, B61 | ledger | partly EditMode tests, else the real editor |
| A freeze that leads to a Relay drop | B36, B39 to B45, B60 | 4-player session | the real editor, or none |
| Real UGS / Relay / SDK failures | about 50 ledger issues; B32, B37, B62, B65 | ledger, multi-machine tests | **none** |
| Editor and OS noise | about 55 ledger issues | ledger | **none** (not game bugs) |

Three facts from the sample that set the order:

- **No bug from B30 to B65 was found by a harness or an EditMode test.** About 22 came from multi-machine play
  tests. About 45% of them are the kind a multi-process simulation could reach.
- **About 60% of the Bug Ledger is SDK or editor noise**, so raw ledger counts overstate game bugs. Of the rest,
  EditMode-level checks reach about 10% of the ledger, a multi-process simulation about 10%, an asset audit about 6%.
- **The verification checklist is not being worked**: 2,207 open boxes against 88 ticked; in the window 1,995 open
  and 87 ticked (4%). About 6% of the open boxes ask only for "run test X", which is now a command.

Ranked by bugs prevented per unit of effort:

| rank | gap | effort | why here |
|---|---|---|---|
| 1 | **The EditMode tests never executed outside a person's editor.** | done (§4.2) | The tests existed; 7,071 now run on every `--full`. Closes the checklist's "run test X" boxes and the StackOverflow, DI and half the NullReference classes for any path a test covers. |
| 2 | **Nothing ran the harnesses together, so 27 of 66 rotted.** | done for the running; the repairs are open | 39 are a gate today. 14 of the 27 are a one-line file-list fix each (§3). |
| 3 | **The trunk's own gates are red (5 `/ship` gates, 1 perf gate).** | done for the `/ship` gates (2026-12-19); the perf gate is open | A red trunk makes every branch's result unreadable. `headless_check` attributes it; someone has to fix it. The `/ship` gates end `GATES: ALL OK` again: a parked card's short line, review lines that had drifted past the colour trace's 60-line window, a stale colour grade record, a resample whose pass order Pillow 13 changed, and a harness that asked for `ref/net8.0` on a .NET 10 SDK. Still red: `perf_hunt.py gates`, `mathf params alloc` (`ShapeshifterFauna.cs:547`). |
| 4 | **Multiplayer has no machine-run scenario layer.** The five-process harness boots again, but its first row fails and it talks to live UGS (§4.4b). | medium | The largest class of real multiplayer bugs (45% of B30 to B65) is reachable only here. |
| 5 | **No asset / YAML audit of wiring** (null serialized references, unresolvable GUIDs, scenes missing from the build list). | medium, pure Python | About 13 ledger issues, high confidence, and it needs no engine at all. `validate_project.py` covers a part. |
| 6 | **A stand-in UGS that rate-limits and counts requests.** | medium to large | B31, B54, B56: found only with four machines. `prisma_party_scenarios/ugs_auth_standin.py` is a start. |
| 7 | **The real editor in CI.** | a licence decision | Catches the NGO-internals and editor-lifecycle classes nothing else does. |

## 6. What the entry point found in the ecology-sync branch

The test subject was the ecology-sync change (`Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md` §0.1): dozens of EditMode
tests that had been compiled and never executed. Every item below was sent to the "Ecology sync recheck" session
(2026-12-13); none was fixed here, because that session owns the code.

| # | finding | layer that found it | whose |
|---|---|---|---|
| 1 | **No regression.** 0 of the 7,010 tests that run on the base fail only on the branch. | EditMode on Amoebius | - |
| 2 | **The change's own suites pass when executed**: `FaunaStreamWireTests` 15/15, `FaunaStreamAuthorityTests` 7/7, `CellConfigReplicationTests` 17/17, `FloraSlotDataTests` 12/12, `EcologySpeciesCatalogTests` 3/3, `MaelstromArenaHandOverTests` 11/11, `EcologyNetworkAuthorityTests` 4/4, and the 7 tests it adds to `ShapeshifterTests`. On Amoebius's runtime and its `FastBuffer`, not NGO's. | EditMode on Amoebius | - |
| 3 | `ShapeshifterTests.EverySkinIsFiniteAndAChangeEndsOnItsForms` fails: "Crane -> Gull: the change does not end on the form it goes to". It fails on the base too, so it is not the branch's, but it is in the area the branch builds on (18 of the suite's 19 pass on the branch). | EditMode on Amoebius | ecology owner |
| 4 | **The branch stopped the game compiling on Amoebius**: 20 errors in `FaunaStreamWire.cs` and `FaunaPopulationSync.cs` for `FastBuffer` members the engine lacked. The pull-request Amoebius compile is warning-only, so nothing went red. Fixed in `Port/` here. | the Amoebius live compile | Shombith |
| 5 | **Two flora harnesses break in a new way on the branch** (both already red for other reasons): `threat_flora_harness` (`OnReplicatedOffspring` has nothing to override) and `nested_gyroid_harness` (`TryGetPlantRotationOverride` missing), because their `GlueStubs.cs` lack the two new `Flora` base members. A stub gap, not a game defect. | the harness layer, run on branch and base | ecology owner |
| 6 | An Amoebius engine test is stale because of the change: `UnreliableDeltasPrefabTests.Fauna_ThatOptsIn_LoadsUnreliable(TadPoleFauna.prefab)`; the branch removed that prefab's `NetworkTransform`, as designed. | Amoebius's own tests | Shombith |
| 7 | 5 `/ship` gates fail on the branch; all 5 fail on the merge base. One is in the ecology area: `colour_trace`, an untraced colour literal at `FloraAndFauna/Swarm/SwarmFauna.cs:661`. | static gates, with base attribution | trunk |
| 8 | `EcologySpeciesCatalogTests` and `ShapeshifterTests` could not run at all until the shim gained `FindAssets`; the branch had rewritten both to use it. | EditMode on Amoebius (`LOST`) | fixed in the shim here |

**What the entry point could not say about the change**, so nobody reads the table above as more than it is: the
play-mode paths the change is about (a guest joining a cell with fauna alive, a late join, a host leaving, a scene
change) ran nowhere; NGO's real serialization and named-message delivery ran nowhere; the 22 test files that need
the game's own editor code did not run. Those are `Docs/UNITY_VERIFICATION_CHECKLIST.md` work in a real editor with
two clients.

### 6.1 Rerun on the whole change (2026-12-17)

The integration branch moved after the run above (S5, the recheck's fixes and `bleeding-edge` at `75937fa20f` merged in;
head `c3a6504f8e`). It was merged into this branch and the full tier run again (2,342 s):

- **EditMode on Amoebius: 7,121 ran, 6,928 passed, 0 regressed, 0 new failing, 0 lost**; 193 fail on the base too.
  642 of 703 test files compile. The change now adds **81 tests, all passing**: `VirtualBodyWireTests` 15/15,
  `FaunaStreamWireTests` 15/15, `FaunaStreamAuthorityTests` 10/10, `CellConfigReplicationTests` 17/17,
  `FloraSlotDataTests` 13/13, `EcologySpeciesCatalogTests` 3/3. `ShapeshifterTests` is 23 of 25, the two failures on
  the base as well.
- **Harnesses: 40 green** (the recheck's `ecology_sync_harness` was discovered with no entry by hand), 27 known red,
  4 with no entry point.
- **Static gates: 174 ok, 5 failed, 0 introduced by the branch** (the same five as on `bleeding-edge`). Reference
  compile green.
- Amoebius engine tests unchanged: 1,994 passed, 9 failed.

## 7. Still editor-only, and why

- **23 test files use the game's own editor tooling** (`CosmicShore.Editor.*`: the Bug Ledger, the atlas, build
  stamps, bakes). That code lives in `Editor/` folders, which Amoebius does not compile. These need the real editor.
- **38 test files use `UnityEditor` API the test shim lacks.** This session added `FindAssets`,
  `AssetPathToGUID`, `GUIDToAssetPath` and array / nested / vector `SerializedProperty` access, which brought 17
  files back (78 dropped, then 61). The rest still stop on `MonoScript` (4 files), `LoadAllAssetsAtPath` (3),
  `GetAssetPath` (2), `GetDependencies` (2), `PrefabUtility` (2), `EditorBuildSettings`, `ShaderUtil`, or a second
  missing member behind the first. This is shim work, not engine work (§8, upgrade 1).
- **Play-mode behaviour.** Amoebius has no Edit Mode: `AddComponent` runs `Awake`, `Destroy` destroys. A test that
  expects the editor's refusal fails on both sides and is not blamed on a branch, but it is also not verified.
- **Unity's own runtime**: NGO's internals, Unity Transport, physics, the asset importer, IL2CPP, shaders on a GPU.
  Amoebius re-implements what the game calls; a pass there is the game's C# making the right decision on a different
  engine.
- **Look, feel and devices** (about 19% of the checklist's open boxes), and **real UGS**.

## 8. The next three upgrades, in order

1. **Finish the test shim** (`Tools/Build/prisma_edit_mode_tests/shim/`, over `CosmicShore.Content`'s asset
   reader): `LoadAllAssetsAtPath`, `GetAssetPath`, `GetDependencies`, `MonoScript`, `PrefabUtility`. About 38 more
   test files, the asset-wiring tests among them, which are the ones that catch the ledger's "broken asset" class.
   No engine change. Then triage the 192 tests that fail on both sides into "engine" and "red in the editor too".
2. **Repair the 14 harnesses that are one missing file each**, then the 5 whose own bars fail, and remove their
   `known_red` entries. Each is its owner's; `headless_check --harness <name>` is the loop.
3. **Take the party scenarios off the live backend.** Point the five players at local stand-ins for sign-in,
   Lobby and Relay (`prisma_party_scenarios/ugs_auth_standin.py` and `FrogletRelayServer` exist; Lobby is the missing
   one), get 14 of 14 again, and only then make `--only party` an ordinary layer and `net_scenarios.py --run` a
   verified one. A local Lobby stand-in is also where rank 6 (rate limits, request budgets) lives.

An in-process multiplayer layer (several peers in one process with injected loss, delay and reordering) is **not
reachable without engine work**: Amoebius's `NetDriver` and `NetworkManager.Singleton` are static, one peer per
process. The multi-process form already exists and already has the fault injection (`COSMIC_SHORE_NET_SIM`,
`COSMIC_SHORE_NET_FAULT`, `Port/docs/MULTIPLAYER.md` §6.2 to §6.3), so that is the route: upgrade 3, not a new layer.

## 9. Decisions waiting on a person

- **Shombith**: the `Port/` change (queued in `Docs/Approvals/Shombith/`); whether `headless-check.yml` runs on pull
  requests; whether the pull-request Amoebius compile stays warning-only now that a break there stops three layers.
- **Shombith**: a Unity licence for a container. With one, `verify_unity.sh` becomes the top layer of the same table.
- **Garrett / whoever merges**: the five red `/ship` gates and the red perf gate on `bleeding-edge`.
- **Each harness's owner**: repair or retire the 27 known-red harnesses and the 4 with no entry point.
- **Yash**: the cloud environment's setup script (the dotnet install), proposed from this session.
- **Yash**: the party harness and live UGS (§4.4b): whether the ten anonymous players and the lobbies this session
  made in the `amoebius` environment need cleaning up, and whether that harness may run at all before it is local.
- **A note on `approvals.py check`**: it exits 2 on this branch for the Ecology and Multiplayer netcode lanes. That is
  the base this branch is built on (`claude/gracious-johnson-apjdmy`), not a file this session changed.
