# Amoebius roadmap: checkpoints, timeline, prompts

Written 2026-10-05; updated 2026-10-06 with the architecture review
(`ARCHITECTURE_REVIEW_2026-10-06.md`: what was checked, decided and done for each of its 20
items). Owner: Froglet Inc. Read this before planning engine work. Agents: the launcher's PARITY
CHECK and `/amoebius` read the open lists here.

## The two milestones

| | Milestone | Done when | Target |
|---|---|---|---|
| **M1** | **Gameplay parity.** Playing Cosmic Shore in Amoebius is indistinguishable from the Unity build. | A blind test passes (C9) and every row of the parity matrix is green on Windows, with phones close behind. | **Q2 2027** (~30 weeks) |
| **M2** | **Unity-free development.** Developers stop opening Unity. The engine's own tools do every Unity job Cosmic Shore needs, and nothing more. | One full release cycle (3 weeks) is shipped with Unity never opened (E9). | **Q1 2028** (~22 more weeks) |

M2 depends on M1: nobody gives up the editor for a runtime that still looks different. Some
M2 groundwork can start early (see the timeline).

**Scope rule for both: only what Cosmic Shore and Froglet's next games use.** Every checkpoint
starts by measuring use in `Assets/`, and anything the game doesn't touch stays unbuilt.

## Where the engine stands (measured 2026-10-05)

| Area | State | Evidence |
|---|---|---|
| Game code | All 2,090 `Assets/_Scripts` files compile and run unmodified | `CosmicShore.Live`; 0 compile errors |
| Boot / menus / arcade launch | Bootstrap -> Authentication -> Menu_Main -> a match, 0 errors | `engine_smoke`; PROGRESS_2026-09-29 |
| Scenes | 36 build scenes load from Unity YAML | `cs-build` player data |
| Rendering | GL 3.3 / GLES 3.0; MSAA, ACES, bloom, Panini, skybox, skinning, ECS prism mass, LOD-free culling | `docs/ARCHITECTURE.md` §7 |
| Shaders | **19 of 81** Shader Graph / `.shader` assets have a dedicated translation; the rest render through generic material-family fallbacks. The graphs use 85 node types and 30 custom HLSL functions, so a compiler covers them (C2) | name scan of `Port/src` vs `Assets`; node census in the review response (D10) |
| Particles / VFX | **Not drawn.** 26 prefabs carry a ParticleSystem; 2 VFX Graphs; 1 Timeline. The swarm/substrate fauna's member hearts (procedural instancing from GPU buffers) are not drawn either | §13 known gaps |
| Physics | Triggers and queries over spheres, oriented boxes and capsules; a contact pass for dynamic spheres (the Astro League ball) fires `OnCollision*`. **No general solver** and no physics library: the census needs none | ARCHITECTURE §13.1 (census, C3) |
| Animation | Animator, blend trees, FBX takes; **Animation Rigging is data only** | |
| Audio | FMOD Studio runtime, real banks, buses, VCAs | |
| Networking | Netcode model over Froglet's own UDP transport (reliable stream plus an unreliable channel; TCP one switch away) through UGS Relay (Unity Relay's protocol), with UGS Lobby for sessions: the launcher's START ONLINE plays the way the Unity build does; START is offline. No LAN or local play (removed 2026-10-14). Built-in test tools: network simulator, stats, session faults. **Live UGS check waits for the owner** | `MULTIPLAYER.md` §6.10; ARCHITECTURE §8; `NetStackTests`, `UgsMultiplayerTests` |
| Performance | Heavy Bloomrush: collect 22-26 ms (was ~150 ms). Not yet at Unity's level on the GTX 1060 floor | PROGRESS §2 |
| Platforms | Windows and Linux desktop; Android APK builds (no device run yet); iOS Xcode project export and a signed .ipa on a Mac (the GitHub CI + Sideloadly route was retired 2026-10-13) | |
| Tooling | Launcher (play, phone builds, Project Settings, Claude, tracks, board, milestones), `cs-asset` (scene/prefab writes, `serialization-audit`), `cs-build`, MCP server, session reports with CPU/GC per phase, `engine_smoke` | `docs/LAUNCHER.md` |
| Tests | ~1,590 engine tests + 352 ported Unity EditMode tests | `dotnet test` |
| Unity editor surface we'd replace | 300 editor scripts, 44 EditorWindows, 23 custom inspectors/drawers, **91 FrogletTools menu items** | scan of `Assets/**/Editor` |

## What the engine lacks, and what would make it better (for Froglet, not in general)

1. **A parity harness.** There's no objective "same as Unity" check yet; it's done by eye. This
   is the single most important missing piece (C1): deterministic input replays that both
   engines run, golden captures from Unity, and image, score and audio-event diffs.
2. **Determinism and replays.** A recorded input stream plus a seed that reproduces a match
   exactly. It powers the parity harness, bug reports ("send the replay"), AI training and
   netcode debugging. The Unity build gains the same feature for free if it lives in game code.
3. **Particles.** 26 prefabs (impacts, crystals, trails) are invisible today. This is the most
   visible gap.
4. **The remaining 62 shaders.** Each one is a visible difference waiting to be noticed.
5. **Contact physics,** limited to what the 17 Rigidbody scripts use. No general-purpose solver.
6. **Online play at launch scale.** START ONLINE (2026-10-14) puts Amoebius on UGS as the Unity build
   is: sign-in, UGS Lobby for parties and sessions, UGS Relay for the match over UDP (`MULTIPLAYER.md`
   §6.10); LAN and local play were removed. What it is not yet: proven live (the owner creates the
   `amoebius` UGS environment and plays two PCs), and Gate G2 still decides UGS or Steam lobbies +
   Datagram Relay for the Steam build. The netcode still lacks delta compression (NetworkVariable
   writes dominate measured traffic).
7. **Parity CI.** The port should compile against the new `Assets/` and smoke-run every mode
   headless on a Linux runner. `amoebius-parity-ci.yml` does this nightly on bleeding-edge and by
   hand from the Actions tab; it ran on every push until 2026-11-13, when Shombith moved it off
   the push trigger because it had never passed and mailed every merger a failure. Since 2026-11-13 its live compile
   passes again, and a pull request into bleeding-edge that changes the game's scripts gets a warning-only `pr-compile`
   job: it compiles the PR and its base in the port and warns about each live-compile error the PR adds (usually a
   Unity type the port lacks), so the author sees a break before the merge. It never blocks a merge.
8. **Cooked content.** The player parses Unity YAML at load time. A binary cooked format built
   by `cs-build` would cut load times (Steam DoD #5 wants a load-time target) and make phone
   builds smaller.
9. **Graphics API future.** OpenGL is deprecated on Apple platforms and GLES on iOS is frozen.
   A Metal (or Vulkan + MoltenVK) backend is needed before Apple removes GL. The renderer's
   material families are the right seam for it.
10. **Engine and game separated.** Some renderer families are keyed to Cosmic Shore's graph
    names. Moving them behind a data-driven material system lets Froglet's next game reuse the
    engine without forking it.
11. **Crash and session telemetry.** Session reports now exist locally (`--session-report`).
    The next step is an opt-in upload from testers' machines, so Claude can triage a week of
    play tests at once.
12. **Editor.** Everything in M2, scoped by the 2026-10-08 decision below: FrogletTools, data
    sets and models first; scene and hierarchy editing stay with the agent. The launcher's Dear
    ImGui shell (its EDITOR page) is where it grows.
13. **Amoebius in the browser (WebAssembly) — FUTURE TO-DO, not scheduled** (the owner, 2026-10-10). .NET compiles to
    WebAssembly and OpenGL ES 3.0 maps onto WebGL 2, so the real game (its C#, its assets, its graphics) could run in a
    browser tab, and the web Vessel Studio would then run the SAME code as the game instead of a JavaScript model of
    it. Large: file access, threads, audio, input and load size each need work. Scope it as its own milestone before
    any work starts. Until then the JavaScript studio is the browser path, kept honest by parameter export and
    mechanics parity tests (`Docs/Studios/VESSEL_STUDIO_PLAN.md` §4a).
14. **What the Amoebius studio needs from the renderer** (`VESSEL_STUDIO_PLAN.md` §4a, measured 2026-10-10 on the
    Stoat): `Graphics.RenderMeshInstanced` is RECORDED but never drawn (`Graphics.InstancedSubmissions` has no
    consumer), so the Stoat's 3D path dots and the capsule membrane are invisible; and `CosmicShore/BlackHoleLens`
    has no translation, so the holes draw nothing like the game. Since 2026-10-10 that shader IS the Vessel Studio's
    lens (one full-screen pass for every hole, `Docs/BLACK_HOLE.md` §5.1): `BlackHoleLensPass` records a colour copy
    and one `RasterCommandBuffer.DrawProcedural` (recorded, not drawn, here), so the translation is the studio's own
    GLSL (`lensMat` in `Docs/Studios/StoatFlightStudio.html`) fed by `BlackHoleLens.ScreenWells`. Both must land
    before the studio can be judged by eye in Amoebius.
15. **UI parity loose ends (2026-10-13 pass).** The menus now follow uGUI's rules (layout
    messages, dimension changes, ScrollRect/Slider/Scrollbar ports, clone anchors, canvas text).
    Still open:
    - The Profile quest track opens on its last card. `QuestTrackView` snaps once, a frame after
      load, while progression briefly reads every mode as unlocked. That is game-side timing to
      compare with Unity's.
    - There is no manual layout editing. Hierarchy edits go through the agent and `cs-asset`
      (item 12).
    - The Live compile defines no `UNITY_STANDALONE`/`UNITY_ANDROID`/`UNITY_IOS`
      (`docs/ARCHITECTURE.md` §13). Defining them per target would bring the game's platform
      branches in; check first what `MultiMouseService` (Win32 raw input) needs.
    - `RectTransformUtility.ScreenPointToLocalPointInRectangle` divides the offset from the pivot
      by `lossyScale` and ignores rotation and the camera (`UI/RectTransformUtility.cs`). Unity
      raycasts the point onto the rect's plane, then `InverseTransformPoint`s it. ScrollRect,
      Slider and Scrollbar drags now go through it, so a rotated or world-space panel would drag
      wrongly. The menus have neither today.

## External factors (and what each one changes)

| Factor | Effect | Plan |
|---|---|---|
| **The game keeps moving in Unity.** Every day new scripts, Shader Graphs and packages land on bleeding-edge. | Parity is a moving target; the port can break on any push. | Parity CI (C1.3) nightly on bleeding-edge (per push until 2026-11-13); a "port breakers" list reviewed weekly; new Unity APIs get engine support within a week. |
| **The Steam Early Access release runs on Unity** (`Docs/STEAM_RELEASE_TASKS.md`; 3-week test cadence) | The engine is never on the launch's critical path. | The port never changes `Assets/` (`check_unity_isolation.py`). Engine work never blocks a Unity release. Switching the shipped build to the engine is a separate decision after M1. |
| **Team capacity:** one developer plus Claude sessions | Throughput is bounded by review time, not typing. Claude plan usage limits cap long agent runs. | Parallel Claude sessions per checkpoint (one per row of the parity matrix); the launcher's session reports and `engine_smoke` keep each loop short. Assume ~2 checkpoint-weeks of output per calendar week. |
| **Hardware access:** no Mac, no Android test phone yet, GTX 1060 is the floor | Phones and low-end performance go unverified. | iOS needs a Mac (the GitHub macOS runner + Sideloadly route was retired 2026-10-13; TestFlight is the game's only iOS route). Buy one mid-range Android phone (~$200). Profile on a GTX 1060 machine at each performance checkpoint (Steam task H8). |
| **Unity Gaming Services** (Auth, Cloud Save, Leaderboards, Lobby, Relay) | The port uses local stand-ins. UGS has REST APIs, but Relay speaks Unity Transport. | **Decision gate G2 (by 2026-12-15):** (a) UGS over REST plus our own Relay-compatible transport, or (b) Steam networking (Steamworks.NET, MIT) plus our own small backend. Recommendation: (b) for PC, because Steam is the launch platform; revisit phones later. |
| **Steamworks** (3 scripts use it) | Achievements, overlay and authentication must work in the engine for a Steam build. | Steamworks.NET runs on any .NET. Wire it in C6. |
| **FMOD licensing** | The engine ships FMOD's runtime. The license is per title, not per engine, so it carries over, but confirm. | Check the FMOD indie/commercial terms before any engine build ships (G3). |
| **Legal provenance** | Engine code must not copy Unity source; two spots are queued for clean rewrites (`docs/LEGAL_REVIEW.md`). Every Unity package the game uses (Mathematics, Collections, Netcode, Transport, Entities, Burst, Cinemachine, Timeline, Rigging, Input System) is under the Unity Companion License, which covers Unity-dependent projects only, so their source can never be vendored; only UniTask is MIT (license table in the review response, B4). | Finish those rewrites before M1 sign-off. Have counsel review before shipping a commercial build on the engine (G3), including whether the engine may declare Unity's namespaces (review A1). |
| **Apple** | Free Apple ID signatures last 7 days (3 apps); TestFlight and the App Store need the $99/yr program; GL deprecation. | The program is needed only when phones go to testers. The Metal backend is tracked as a later checkpoint (C8.4). |
| **.NET 10 LTS** | Supported until Nov 2028. | Move to the next LTS in 2028. |
| **GitHub Actions** | macOS minutes are free on a public repo; artifacts are public while kept. | Fine for now. If the repo goes private, budget macOS minutes (~$0.08/min, ~5 min per build). |
| **Claude models / CLI** | The agent bridge depends on Claude Code's CLI flags and the MCP protocol. | Keep the launcher on documented flags only. The MCP server has no dependencies, so it is easy to keep current. |

## Timeline

```
2026  Oct        Nov        Dec        2027 Jan   Feb        Mar        Apr        May        Jun  ...  2027 Q3-Q4 ........ 2028 Q1
C0 foundations (done Oct 6)
      |C1 parity harness|C1b bisect|
                 |C2 particles + shaders (rolling) ------------------------------|
                 |C3 physics|
                            |C5 UI + text|
                       G2 backend decision (Dec 15)
                            |C6 online + Steam --------------|
                                       |C7 performance --------------|
                                               G6 |C8 platforms (Win/Android/iOS/Deck)|
                                                                        |C9 blind test| = M1
      |E1 Froglet tools ---------|   (started Oct 8, beside M1)
      |E2 data sets ----|
      |E3 models ---|
                                                                                   |E4-E8 editor ---------------------|
                                                                                                                  |E9 cut-over| = M2
```

### M1 checkpoints

| # | Checkpoint | Exit criterion (measurable) | Weeks | Depends on |
|---|---|---|---|---|
| **C0** | **Foundations** (done 2026-10-06) | `#line` maps errors to `Assets/`; incremental sync; RPCs the sync cannot intercept are warned (`AMOEBIUS001`); execution order from `.meta` and the attribute in every phase; Unity's serialization rules with `cs-asset serialization-audit` at 0 dropped / 0 extra; CPU, allocation and GC per phase in session reports; acceptance criteria on the board; budgets and fallback for milestone sessions; GL kept behind the render boundary (test) | - | - |
| **C1** | **Parity harness** | (1) An input recorder/replayer in game code (`Assets/_Scripts/Utility`, its own Unity PR) that both engines run. (2) A Unity-side capture command producing golden frames, scores and audio events for a replay, plus `Random` sequences for a set of seeds. (3) `engine_parity` in the MCP server: replay in the engine and diff against the goldens using the per-channel tolerances in the review response (C9): exact state, RNG and event order; transforms within 1e-4 relative for 10 s; SSIM per frame. (4) GitHub CI: build the port and run `engine_smoke` for every mode on bleeding-edge (each push until 2026-11-13, nightly since). (5) A generated parity scoreboard (`docs/PARITY.md` + JSON): every subsystem and shader Faithful / Approximate / Missing with its covering test | 4 | C0 |
| **C1b** | **Bisect** (done 2026-10-08: found a planted regression in 3 steps) | `amoebius_bisect(good, bad, check)` in the MCP server: `git bisect run` over commits touching `Port/`, each built in a scratch worktree and checked by a replay diff or an `engine_smoke` error signature; finds a planted regression in under 15 steps | 1 | C1 |
| **C2** | **Visual completeness** | A Shader Graph compiler (the 85 node types the project uses) with the 30 custom functions ported once and families keyed by guid; the 38 `.shader` files hand-translated by on-screen use; an unknown shader warns once; ParticleSystem (the modules the 26 prefabs use) and both VFX Graphs draw (VFX Graph as Approximate); the Timeline plays; SSIM >= 0.97 against goldens in every mode's first 60 s | 14 (rolling) | C1 |
| **C3** | **Physics parity** | Contact resolution for the 17 Rigidbody users, plus oriented boxes; OnCollision* fires; replays end with identical scores. Rule: never a general solver in-house; bind BepuPhysics v2 for contacts only if the census needs mesh contacts or PhysX-like friction | 3 | C1 |
| **C4** | **Audio parity** | Every replay's FMOD event sequence matches Unity's, including mixer snapshots | 1 | C1 |
| **C5** | **UI + text parity** | Every screen at 16:9, 21:9 and 4:3 matches Unity (SSIM >= 0.98). TMP rendering rewritten clean (legal) | 4 | C1 |
| **C6** | **Online parity** | An `INetTransport` seam with TCP as its first transport (can start before G2); then 4 players over the internet in each multiplayer mode; Steam auth and achievements; cloud save and leaderboards on the chosen backend | 8 | G2 |
| **C7** | **Performance parity** | On the GTX 1060: every mode at every intensity within 10% of Unity's frame time, and load times within the R7 target. Includes GPU timer queries in the session report, the `tasks` phase's allocations (279-728 KB/frame in Menu_Main, steady GC up to 1.9 ms/frame), jobs moved to `Parallel.For` only where a profile shows them, and a `SustainedLowLatency` A/B | 8 | C2 |
| **C8** | **Platforms** | (1) Windows real-machine pass. (2) Android device pass. (3) iOS device pass (a Mac-signed build). (4) The backend plan for gate G6 (thin RHI with Metal, or wgpu-native) approved. (5) Steam Deck native Linux build | 6 | C2, C7, G6 |
| **C9** | **Blind test (= M1)** | 10 players play both builds in random order; detection no better than chance (<= 60% correct) | 2 | all |

### M2 checkpoints

Strategy: **keep Unity's file formats** (YAML scenes, prefabs, `.meta` guids) as the on-disk
format throughout. Then Unity and the Froglet editor can edit the same project during the
transition, and the cut-over is a decision, not a migration.

**Scope decision (2026-10-08, the developer).** Most of Cosmic Shore's content already exists, so
the editor starts where daily work happens - the tools, the data and the models - and **builds no
hierarchy, scene inspector, prefab-override UI or asset browser**. Scene and prefab structure is
the agent's job: `cs-asset` already creates, deletes, reparents and adds components, writes prefab
overrides and applies them (byte-stable), and the `asset-surgery` skill covers the rest; Amoebius
shows the result in the running game. Measured that day: **95 FrogletTools** menu items (66 with
`[FrogletTool]` metadata), **1,313 ScriptableObject data files** in **363 script types**, **66 FBX
models**. E1-E3 do not depend on M1 and run beside it.

| # | Checkpoint | Exit criterion | Weeks |
|---|---|---|---|
| **E1** | **Froglet tools** (started 2026-10-08) | EDITOR > TOOLS lists every FrogletTools tool from its source (category, importance, description, docs) and hands any of them to the agent with that source; the top 20 by importance are either native in Amoebius (a cs-asset command plus a card action) or a tested agent recipe in `docs/FROGLET_TOOLS.md`; every other tool is marked recipe, Unity-only (with the reason) or retired | 6 |
| **E2** | **Data sets** (started 2026-10-08) | EDITOR > DATA shows every ScriptableObject data file with Unity's labels, headers, tooltips and ranges; edits every field kind the data uses (values, enums, vectors, colours, references picked from the project, list items added and removed) through `cs-asset set`, byte-stable; creates a new data file of a type with the script's defaults | 4 |
| **E3** | **Models** (started 2026-10-08) | EDITOR > MODELS shows every FBX as Unity imports it (meshes, materials, blend shapes, bones, takes, import settings) with a preview; importing a new FBX writes its `.meta` with the settings the game's models use and a stable GUID, and the engine loads it in a prefab like the others | 4 |
| **E4** | **Play mode** | Play from the editor with an incremental script recompile (< 5 s); data-set edits apply to the running game live | 4 |
| **E5** | **Shaders** | Shader Graph JSON edited by a node editor (or by Claude via `asset-surgery`) and translated live; no Unity needed to add a material | 6 |
| **E6** | **Textures and audio** | Import textures and audio with `.meta` generation and the import settings the game uses; GUIDs stable | 3 |
| **E7** | **Animation + UI check** | Animator controllers and RectTransform layouts shown and checked against the game (anchors, overlaps at 3 aspect ratios); the agent edits them through cs-asset - no layout editor | 3 |
| **E8** | **Profiler, tests, release** | Frame profiler, EditMode test runner, Steam upload (steamcmd), Android/iOS from the editor | 4 |
| **E9** | **Cut-over (= M2)** | One 3-week cycle shipped without opening Unity; Unity kept read-only as the reference until M2 + 1 cycle | 3 |

Dropped with the scope decision: the read-only hierarchy/inspector/asset-browser shell (old E1)
and the edit-and-save UI for scenes and prefabs (old E2). If a scene job turns out to need eyes and
hands, it comes back as a narrow tool for that job, not a general hierarchy.

### Decision gates

| Gate | When | Question |
|---|---|---|
| **G1** | end of C1 (~Nov 2) | Does the harness catch known differences? (Seed 3 deliberate ones and check that it reports all 3.) |
| **G2** | 2026-12-15 | Online backend: UGS-over-REST or Steam + own backend |
| **G3** | before any engine build ships to players | FMOD license, legal review, provenance rewrites done |
| **G4** | after C9 | Ship the Steam build on the engine, or keep Unity for the runtime and start M2 anyway |
| **G5** | after E3 | Do TOOLS, DATA and MODELS replace Unity for the developer's daily content work, with the agent doing scene edits? If not, fix that before E4-E8 |
| **G6** | before C8 (~Mar 2027) | Graphics backend: a thin RHI (GL now, Metal later) or wgpu-native (Metal, Vulkan, D3D12 and GLES from one API; a new native dependency). Either way only `CosmicShore.Render` changes: `RenderBoundaryTests` keeps GL there |

## How to run each checkpoint (prompts)

Milestones are worked in Claude Code at the repository root (Amoebius's MILESTONES page was retired
on 2026-10-08): paste a prompt below; the session updates `docs/milestones.json` as it moves the
checkpoint. Each one assumes `Port/CLAUDE.md` and this file. Every checkpoint ends with:
`engine_test` green, `engine_smoke` PASS, `unity_isolation_check` ok, docs updated, and this
file's row marked done with the date and the measurement.

**C1 - Parity harness**
> Plan checkpoint C1 of Port/docs/ROADMAP.md. Design an input recorder/replayer that lives in the game's own code (a separate Unity PR - list exactly what it adds under Assets/_Scripts/Utility and why it cannot live in Port/), a Unity-side capture step that writes golden frames, scores, FMOD events and `Random` sequences for a set of seeds, and an `engine_parity` MCP tool that replays in Amoebius and diffs against those goldens with the per-channel tolerances in docs/ARCHITECTURE_REVIEW_2026-10-06.md (C9). Include the GitHub Actions job that builds the port and runs engine_smoke for every build scene on each bleeding-edge push, and a generator for the parity scoreboard (docs/PARITY.md + JSON). Measure first: how input reaches the game today (InputScript, Input System devices) and which RNG sources make a match nondeterministic.

**C1b - Bisect**
> Add `amoebius_bisect(good, bad, check)` to the MCP server: run `git bisect run` over commits that touch Port/ only, build each candidate in a scratch git worktree, and judge it with a replay diff (engine_parity) or an engine_smoke error signature. Prove it by planting a regression three commits back and finding it.

Built 2026-10-08: `amoebius_bisect` (`src/CosmicShore.Mcp/Bisect.cs`, verdicts in `src/Shared/Bisect.cs`, `BisectTests`); proof `python Port/tools/bisect_demo.py --check smoke|parity`. Evidence in docs/milestones.json.

**C2 - Visual completeness**
> First session: plan the Shader Graph compiler for CosmicShore.Render - parse the .shadergraph/.shadersubgraph JSON, emit GLSL for the node types the project uses (census in docs/ARCHITECTURE_REVIEW_2026-10-06.md, D10), port the 30 custom HLSL functions once as a GLSL library, key material families by shader guid, and warn once for an unknown shader. Later sessions (repeat per item): the next hand-written .shader, ParticleSystem module or VFX Graph, ranked by how many on-screen objects use it in the 19 Steam modes; prove each with game_screenshot before/after and the parity diff. Record each item in this file.

C2 items (each: what, where, proof).

| Date | Item | Where | Proof |
|---|---|---|---|
| 2026-10-08 | Shader Graph reader: v2+ object streams and v1 (`JSONnodeData`) files, sub-graphs resolved by guid | `src/CosmicShore.Content/Shaders/ShaderGraphAsset.cs`, `ShaderGraphCatalog.cs` | `ShaderGraphCompilerTests`: all 56 graphs + 31 sub-graphs parse |
| 2026-10-08 | Graph-to-GLSL compiler: 99 node types (2,810 instances), sub-graphs inlined, custom functions called into the library | `ShaderGraphCompiler.cs`, `ShaderGraphNodes.cs` (formulas from com.unity.shadergraph 17.3) | every graph compiles; `CosmicShore --check-shaders`: 56 of 56 link as GLSL 3.30 and GLSL ES 3.00 (RTX 5060) |
| 2026-10-08 | The 30 custom HLSL functions ported once | `src/CosmicShore.Render/Glsl/ShaderGraphLibrary.glsl` (embedded) | coverage test: every Custom Function call is defined |
| 2026-10-08 | Families keyed by shader guid; unknown shader warns once; compiled graphs draw | `MaterialFamilies.cs`, `GraphProgramCache.cs`, `SceneRenderer.Classify` | `RenamedShader_KeepsItsFamily`, `UnknownShader_WarnsOnce_BuiltinsNever`; `--shader-gallery` before/after: the 38 non-family graphs went from flat Lit/Unlit to their graphs; SkimRace replay frames 1100/1500 byte-identical before/after (no regression) |
| 2026-10-08 | Ranking input and coverage report | session report `render.shaders` (scene, shader, route, avg/peak instances); `cs-asset shadergraph-census` → `parity/shaders.json` → scoreboard | scoreboard shaders 10/67 → 54 Approximate / 23 Missing |

| 2026-10-12 | Graphics parity with the Unity build ("the engine looks dark"): URP 17.3 bloom (gamma threshold/knee, clamp, URP's pyramid depth, 9/5-tap blur, scatter, luminance-normalised tint, HQ bicubic; Panini first), Unity's linear colour-space rules on every path (`ColorSpaceRules`: plain colour linearised, [HDR] as stored, property-block colour linearised, particle/trail/line vertex colours linearised; `GammaToLinearSpace` pow 2.2 above 1), `Material.color`/`mainTexture` on the shader's [MainColor]/[MainTexture], a material's queue from its shader | `PostPass.cs`, `ColorSpaceRules.cs`, `Material.cs`, `MaterialPropertyBlock.cs`, `ShaderPropertyCatalog.cs` (HDR, main colour, queue tags) | `RenderParityTests` (13); before/after SkimRace + menu screenshots |
| 2026-10-12 | Every prism-free material draws from its own source: the crystal family moved to its graphs/hand shaders (OmniCrystalFresnel's morph on TEXCOORD2/3, new OmniChargeEdges and ChargeCrystal with depth `Offset`), Cage/Snow/Spindle/Vessel to their graphs; Unity's built-in shaders by name (family 9: Particles/Standard Unlit — the vessel jets' flares were drawn untextured at 1x, Unity draws `_MainTex` x `_Color` 4 = 21x linear —, legacy particles, Sprites/Default, URP Unlit and Particles/Unlit); Default-Line/Default-Particle on the legacy premultiply shader | `SceneRenderer.Classify`/`ApplyBuiltinState`, `Hand/*.glsl`, `GraphProgramCache.BindGraphUv23` | session report `render.shaders`: no `fallback` route left in Menu_Main or SkimRace; `--check-shaders` 67 of 67 link (desktop and ES) |
| 2026-10-12 | URP Lit lighting: the BRDF (metallic workflow, GGX), the ambient probe from the scene's ambient mode (Skybox: the HyperSea sky captured into a 128 cubemap and projected onto L2 SH x intensity; Flat; Trilight) and the default reflection (that cubemap, URP's roughness-to-mip); no invented key light (gameplay scenes have no light, as in Unity) | `UrpLitGlsl.cs`, `EnvironmentLighting.cs`, `SkyboxPass.DrawSky` | `--view-model` Dolphin: black silhouette → shaded with highlights |
| 2026-10-12 | The HUD's team-volume gauge (`VolumeDisplayShader`, the one custom UI material) and the Butterfly fold's `Wormhole` translated; URP's `beginCameraRendering`/`endCameraRendering` now raised around every camera (WormholeView needs them) | `UiCustomShaders.cs`, `Hand/Wormhole.glsl`, `PlayerWindow.BeginCamera` | `--check-shaders`; HUD screenshot |
| 2026-12-14 | Render parity audit ("identical to Unity", Shombith): the five spindle graphs compile again (`SpindleGrownSway_float` ported); the baked sky `CosmicShore/StaticSkyPanorama` draws (GraphicsCuts swaps it in on the bakedSky presets, Very Low to Medium, where Amoebius drew the camera's background colour) | `Glsl/ShaderGraphLibrary.glsl`, `SkyboxPass.cs` | `--check-shaders` 70 of 70 (was 65); `RenderParityTests.SkyPass_*`; Menu_Main before/after screenshots |
| 2026-12-14 | The style-B menu's UI shaders: SeaLines (22 screens; drew as a white quad on the login screen), CardDrift (vertex drift applied on the CPU), ElementRim and Bond (uv1 in the SDF slot), HullLit, Presence; every UI shader now sees `_Time`, `_Color`, `_MainTex` (+ texel size), canvas-space position and uv1. Not yet: ArkPass (its resting picture draws through UI/Default) | `UiCustomShaders.cs`, `UguiRenderer.cs` | `--check-shaders` 7 of 7 UI shaders, desktop and ES; `RenderParityTests.TranslatedUiShaders_*` (negative control: a renamed property fails it); login and Arcade screenshots |
| 2026-12-14 | The crystals' hand shaders: `CrystalChargeArcsShader` (the Charge bolts and lit faces; was a flat Unlit fallback) and `OmniDepthPrismShader` (the depth prisms; was a property heuristic), its ARRIVING pass only (the leaving pass's dissolve partner is listed as an approximation). Meshes now upload TEXCOORD0 at full width (`sg_Uv0.zw` carries a Vector4 `SetUVs(0, ...)`) | `Hand/CrystalChargeArcsShader.glsl`, `Hand/OmniDepthPrismShader.glsl`, `SceneRenderer.Upload`, `GraphProgramCache` | `--check-shaders` 72 of 72; Menu_Main session report: both on the `hand` route; menu screenshot |
| 2026-12-14 | The prism collision burst (destruction, steal, consumption) draws through the game's own `PrismCollisionBurst.hlsl`, translated as the engine loads it (`// @include` in a hand translation; was a property heuristic); render entities' `[MaterialProperty]` overrides now reach compiled graphs and hand translations, and entities with `_SliceTiming` are never frustum-culled. Also: CloakGhost (Serpent), ThresherBall/ChainFresnel, SoftSpark, EchoSightHalo (with `ZTest Always`: ShaderLab and graph ZTest now reach the draw), BallTrail, and the ArkPass UI room transition (UI defs can bind extra textures). Not yet: PilotSightMark (instanced arrays), StoatRipple and BlackHoleLens (injected passes) | `HandShaders.cs`, `Hand/*.glsl`, `SceneRenderer.cs`, `UiCustomShaders.cs`, `UguiRenderer.cs` | `--check-shaders` 79 of 79 and 8 of 8 UI, desktop and ES; `RenderParityTests.HandShaders_*`, `HlslInclude_*`, `CollisionBurst_*` (negative control: swapped guids fail); Menu_Main report: no heuristic or fallback route; burst screenshot |
| 2026-12-14 | `Graphics.RenderMesh` / `RenderMeshInstanced` now DRAW (they only recorded before): 17 game systems were invisible, among them SpindleLodSystem's far and mid spindles (about 1,600 instances in Menu_Main), SnowChanger's snow (about 1,100), CapsuleMembrane, crystal hearts, the black hole glow, prism burn, Theater playback and the crew views. Each submission is captured for its frame (matrices and property block copied at the call, `startInstance` honoured, `RenderParams.camera` and layer obeyed) and drawn as one entity per instance through the normal graph, hand and family routes; a block's float and vector arrays become each instance's own values (`MaterialPropertyBlock.CopyInstance`). PilotSightMark is translated on that. The colour grade of non-Photic colour sets (`COSMIC_COLOR_GRADE`, the `_CosmicGradeUI` / `_CosmicGradeWorld` 3D LUTs) now applies to UI GradedDefault, CardDrift, HullLit and the baked sky panorama (`Texture3D` uploads). Not yet: particles, StoatRipple and BlackHoleLens (injected passes), SilhouetteHolo UI | `Graphics.cs`, `MaterialPropertyBlock.cs`, `SceneRenderer.cs`, `ColorGradeGlsl.cs`, `Gl.cs`, `UguiRenderer.cs`, `UiCustomShaders.cs`, `SkyboxPass.cs`, `Hand/PilotSightMark.glsl` | `--check-shaders` 80 of 80, 8 of 8 UI, 2 of 2 renderer passes, desktop and ES; `RenderParityTests.InstancedArrays_*`, `RenderMeshInstanced_*` (negative control: ignoring startInstance fails it); Menu_Main report lists SnowGraph and SpindleLodFar/Mid at their real counts; Dart Frog grade off/on screenshot |
| 2026-12-14 | Particles: the trails module draws (per-particle trails and ribbons, in the renderer's trail material, the second material slot; width, colour over trail and lifetime, inherit particle colour, size affects width and lifetime, min vertex distance, world-space trails), the noise module moves particles (fractal gradient noise, frequency, scroll, octaves, separate axes; Unity's own noise texture is not reproduced, its scale and range are), inherit velocity (initial and current), lifetime by emitter speed, size by speed and colour by speed. Audit of the game's 56 serialized systems: none uses texture-sheet animation or sub-emitters; collision (3, bubbles and lightning) is not simulated yet. Also the SilhouetteHolo UI shader (vessel silhouette HUD icon) | `ParticleSystem.cs`, `ParticleNoise.cs`, `ParticleSystemReader.cs`, `SceneRenderer.cs`, `UiCustomShaders.cs` | `ParticleSystemTests` (trails, ribbons, inherit velocity, noise, the crackle prefab's trail settings); `--check-shaders` 80 of 80 and 9 of 9 UI, desktop and ES; FX_skimmer_ribbons in the viewer |
| 2026-12-14 | Injected render passes: the game's own URP passes (`ScriptableRenderPass.RecordRenderGraph`, queued from `beginCameraRendering`) now run. `RenderGraph` records each raster pass (targets, depth, globals after the pass, render function); `RenderGraphPasses` replays them after the scene: camera copies (`Blit` with no material), full-screen `DrawProcedural` with block, material and global uniforms (vectors, arrays, matrices, textures, `_ScreenParams`, `_ZBufferParams`, `_Time`), the scene depth as `_CameraDepthTexture`. The passes' `.shader` files are translated from HLSL at load (`ScreenPassShaders`: SubShader `HLSLINCLUDE`, local includes, C casts, `static` globals, `mul`, `[loop]`, ints beside floats for GLSL ES). All 7 full-screen passes link: StoatRipple, BlackHoleLens (lens and wave light), VortexRingLens, SolitonTunnel, SilencePerimeter warp and edge. Not yet: `DrawMesh` inside a pass (SilencePerimeter shards, BrittleStarRingSmear, StoatSwingReticle), `Blit` through a material, passes after post-processing (the wave light is skipped with a warning); no live frame of these effects was captured (they need gameplay: a Stoat ripple, a black hole with SpaceWarp, a Goby vortex) | `ScriptableRenderPasses.cs`, `ShaderGraphProgram.cs`, `ScreenPassShaders.cs`, `ShaderGraphCatalog.cs`, `ContentRuntime.cs`, `RenderGraphPasses.cs`, `Gl.cs`, `PlayerWindow.cs`, `ShaderCheck.cs`, `MaterialPropertyBlock.cs` | `--check-shaders` 80 of 80, 9 of 9 UI, 2 of 2 renderer passes, 7 of 7 full-screen pass shaders (1 mesh pass not translated), desktop and ES; `InjectedRenderPassTests` (recording, every game pass translates, the translation rules); engine suite only the 7 baseline failures; Menu_Main boots and draws as before |

Route order in `Classify`: the prism graphs, the slice and the forcefield (hand-tuned families, instanced with the clock block) → the compiled graph or hand translation → Unity's built-in shaders by name → the old family approximations when a compile fails → the property heuristics → generic fallback (warns). Not drawn yet: soft particles (no scene depth texture), texture arrays (the wormhole panorama), additional lights and shadows, texture-driven metallic/smoothness, GGX-convolved reflection mips (box-filtered), script-injected URP passes (a `ScriptableRenderPass` enqueued on a camera's renderer is kept in `ScriptableRenderer.QueuedPasses` but its `RecordRenderGraph` never runs, so the black hole's lens is not drawn) and executed command buffers (`Graphics.ExecuteCommandBuffer` records into `CommandBuffer.Commands` and calls `ExecuteCommandBufferHook`, which no backend installs yet, so the lens's sky faces are not rendered). The black hole's spaghettification (`PrismGravityWarp.hlsl`) is drawn: on the prism family in `SceneRenderer` and in the graph library.

Next items, by on-screen use (rank with `render.shaders` from each mode's report): the 14 hand-written `.shader` files still without a translation are unreachable from shipped prefabs and scenes (census `missing`: demo, editor and retired assets) — take one only when a mode's report shows it; then a scene depth texture (soft particles, SceneColor/SceneDepth nodes), VFX Graph, Timeline.

**C3 - Physics**
> Measure every Rigidbody and OnCollision* use in Assets/_Scripts (17 + 1 at last count). For each, say what contact behaviour it needs. Implement only that in CosmicShore.Engine physics, plus oriented boxes, with tests, and verify with replays that scores match Unity. Never write a general solver: if AstroLeague's ball needs mesh contacts or PhysX-like friction, propose binding BepuPhysics v2 for contacts only behind the trigger/query API, and flag the dependency before adding it.

**C5 - UI and text**
> For every screen in Menu_Main and the in-game HUD, capture the engine at 1920x1080, 2560x1080 and 1024x768, then list layout differences against the Unity goldens with game_ui_at / game_dump_ui evidence. Fix in the engine's RectTransform/layout/TMP code. Separately, plan the clean-room TMP SDF rewrite from docs/LEGAL_REVIEW.md.

**C6 - Online**
> Done before G2 (2026-10-13): the `INetTransport` seam, and Amoebius's own online server - lobby + relay, LAN discovery, `CosmicShore --server`, the launcher's SETTINGS > ONLINE - proven by two games on separate profiles completing the party invite and a Bloomrush match through it (ARCHITECTURE §8).
> 2026-10-14: that online server, LAN discovery and local play were removed; START ONLINE is UGS Lobby + Relay (`MULTIPLAYER.md` §6.10).
> Before G2: put an `INetTransport` seam between NetDriver and NetSocket (TCP stays the first implementation) with tests. After G2: implement the chosen backend from the boundary table in docs/ARCHITECTURE_REVIEW_2026-10-06.md (F14): transport over the internet with relay, Steam auth/achievements via Steamworks.NET, cloud save and leaderboards. Prove it with two machines in different networks (or two GitHub runners) completing a Bloomrush match.

**C7 - Performance**
> Profile the heaviest mode at intensity 4 from its session report (cpu.phaseAvgMs, memory.phaseAvgKB, steady GC) and dotnet-trace; add GPU timer queries to the report on desktop GL. Rank the top 5 costs against the GTX 1060 budget (16.6 ms). Fix the largest one per session, proving each with before/after numbers from the same replay. Known leads: the async `tasks` phase allocates 279-728 KB/frame in Menu_Main (steady GC up to 1.9 ms/frame); loading allocates ~2.5 GB.

**C8 - Platforms**
> Produce the Windows, Android and iOS builds from the launcher, run the platform checklist (boot, a full match, audio, input, suspend/resume) and log every failure as a session report. For gate G6, compare a thin RHI with a Metal backend against wgpu-native: what the renderer's GL calls map to, what changes in shaders, the effort, and the new dependency.

**E1 - Froglet tools**
> Continue checkpoint E1. The TOOLS page (`src/CosmicShore.Launcher/LauncherApp.Editor.cs`) lists the FrogletTools that `cs-asset tools` reads from source (`src/CosmicShore.AssetTool/EditorData.cs`; MCP `asset_froglet_tools`). Take the next of the top 20 by importance that is not yet native or a recipe: read its source under Assets/, then either (a) port a reader as a cs-asset command plus a card action and prove it by comparing its output with what the Unity tool reports on the same files, (b) write a tested agent recipe for a writer in `docs/FROGLET_TOOLS.md` (cs-asset steps, what to check), or (c) mark it Unity-only with the reason. Never change Assets/.

**E2 - Data sets**
> Continue checkpoint E2. Measure with `asset_datasets` / `asset_dataset` which field kinds the 363 data types use that the DATA page cannot edit yet (references, list items, nested objects, flag enums, AnimationCurve, Gradient), rank them by how many files use them, and add editing for the top ones through `cs-asset set`: references picked from the project's assets of the field's type, list items added and removed. Then "new data file of this type" from the script's defaults (cs-asset already builds defaults from the C# type). Every write must round-trip byte-stable (`cs-asset roundtrip`).

**E3 - Models**
> Continue checkpoint E3. MODELS shows each model (FBX, and .blend/.ma/.mb through the installed Blender/Maya, `DccModelConverter`) through `cs-asset model` / `model-preview` (MCP `asset_model`, `asset_model_preview`), in the game's material colours (`ModelMaterialUsage`: the prefabs that draw it), with a drag turntable and VIEW IN ENGINE (`--view-model`). Next: blend-shape sliders in the preview and the viewer, then importing a new FBX - measure the ModelImporter settings across the 66 existing metas, write a new model's `.meta` with those and a stable GUID, and prove the engine loads it in a prefab like the others.

**Session triage (any time)**
> LAST SESSION (launcher chip) - or: "Read every session report in <sessions folder> from this week, group the problems by engine area, rank them by how often players hit them, and propose the top 5 fixes."

## Working rhythm

- **Daily:** play a branch from the launcher, close the game, press LAST SESSION. Fix what it ranks first.
- **Weekly:** rerun PARITY CHECK on a new system; update this file's status table; prune the port-breakers list.
- **Every 3 weeks** (the Unity test-build cadence): tag an engine build, publish the launcher
  version (the launcher's UPDATE button picks it up), and record the parity matrix.
- **At each gate:** an explicit yes/no in this file with the evidence.

## Status

| Checkpoint | State | Date | Evidence |
|---|---|---|---|
| M0 - runs the real game, builds, tooling, Claude bridge | done | 2026-10-05 | PR #959 |
| C0 - foundations (architecture review) | done | 2026-10-06 | `ARCHITECTURE_REVIEW_2026-10-06.md` |
| C1 - parity harness | in progress | 2026-10-08 | engine side done: `engine_parity` diffs state, Random, events (`fmod`, `game`, `contact`), transforms and frames; 5 planted differences caught; `amoebius-parity-ci.yml` (36 build scenes); `PARITY.md`. Waiting on the Unity replay/capture PR (board T-3, spec `Port/parity/README.md`) for goldens and on CI's first GitHub run; the engine's self-diff drifts on the Authentication load time (B-1) |
