# Vessel Studio — plan and platform map

> **Where this is going:** `VESSEL_STUDIO_VISION.md` (the owner's goal: anyone can make a vessel; the building blocks B1-B9 and their order). This file is how the studio works today.

**Goal.** One studio app: pick a vessel, its studio opens, and you test how it moves, what its abilities
do and how its play-style types feel — from a phone, with no PC needed, and the same studio on a PC when
you want more. The studio **lives in Amoebius** (Froglet's own engine, `Port/`), not inside Unity: Unity only
opens Amoebius on it. A **studio agent** sits inside it, so a change to a studio or a design idea goes
straight to Claude.

Decided by the user on 2026-10-09: web first; platforms now are **Web, Windows (Prisma.exe) and
Android**, iOS later; Squirrel and Stoat first.

---

**Starting or publishing a studio:** the **`/vessel-studio`** skill holds the decisions the Squirrel and Stoat
studios settled (D1-D15), the build order, the artifact build and publish, and the **Sync panel** for two people
on one studio (`VesselStudio/SYNC_PANEL.md`), the page recipe and the gate. It is the only studio skill, and
https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa is the only studio artifact.

## 1. What exists (2026-10-09, branch `vessel-studio`)

| Piece | Where | State |
|---|---|---|
| **Web Vessel Studio** | `Docs/Studios/VesselStudio/` (`index.html` hub, `squirrel.html`, `stoat.html`, `studios.json`, `README.md`); published at https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa (the one artifact) | **Works.** Hub + Squirrel Studio round 2 (AI sim lab) + the Stoat Flight Studio (round 15) + the Sync panel. Phone play on every studio. |
| **Squirrel Studio** (round 2: AI sim lab) | `squirrel.html` | Flight, drift, skimming boost, Boost Ring, steal, overtake petals, six play-style types over four element levels, all on the shipped numbers (each named in the page). Checked headless: Thief run skims 23 prisms, steals 15, boost 1.68× in 8 s; no console errors; fits 400 px. |
| **Goby & Pistol Studio** (duo lab round 1, 2026-10-14) | `goby.html` | The first duo vessel's lab (`/duo-vessel`): both halves together, the Goby in 3D and the Pistol's unrolled 2D world on screen at once, the arena swap on D-pad left / right and 1 / 2, an AI on the half you are not flying. Unroll test + duo scorecard; `check_studio.cjs` and `verify_lab.cjs` PASS. Design only: nothing in the game. |
| **Brittle Star Studio** (round 2: the Unity build, 2026-10-14; round 1 the design studio) | `brittlestar.html`; records `../BRITTLE_STAR.md` (research, studio) and `R_VesselActions/BRITTLE_STAR.md` (the Unity contract); map `Tools/Build/studio_to_unity/brittlestar.json` | The Falcon reintroduced from its design document: three modes, the five-turret gun, Ring Detonation, Demolition Derby and Fauna Frenzy at four intensities, AI rivals with persona brains, the level and style scorecards. Flight on the never-merged BrittleStar branch's numbers. Checked headless (`check_studio.cjs` passes; scorecard in `VesselStudio/README.md`). |
| **Shrike Studio** (round 1: a design studio, 2026-10-15) | `shrike.html`; record `../SHRIKE.md`; scorecard `Shrike/shrike_score.cjs` | The Notion class document as a lab (the game's Shrike is a Manta copy): docking and nests, the Void Lance, the Void Sling, the Targeting Array, Thread the Needle and Den Defense at I1-I4, AI at Easy / Medium / Hard (Hard best on every intensity but Den Defense I2, inside the noise), no-sling and no-array controls. Every kit number a proposal; the open design questions in `SHRIKE.md` §6. |
| **Scarab Studio** (round 5: moving parts in the dash, 2027-01-01) | `scarab.html`, `scarab-sim.js`; courses from `Tools/Build/scarab_rally_lab_export/run.sh` | The Scarab as it ships, on the game's own Scarab Rally courses with AI rivals. Round 1's Tumble (RT / LT somersaults) was played by the team and dropped. Round 3: the flight stays, a dash up or down flips the hull nose over tail. Round 4: a diagonal blends roll and flip. Round 5: every part moves in the dash; built in Unity 2027-01-01 (`ScarabDashPose.cs`) |
| **+ New studio** | `index.html` + `studio-new.js` (D36) | The card beside the studios: pick a vessel (the fleet's, or a new one by name) and what to do, a mini-game (the game's, or a new one by name), say what you want (voice or text), and **Create with Claude Code** starts a Claude Code session on a new branch with the request (also filed in `requests`). Lists come from the game (`studio-game.js`, generated). Unity's studio home has the same card; it opens the artifact, where sending works. |
| **Regatta AI** (its own artifact, 2026-10-15) | **Deleted 2026-10-16** (Yash: "only tests will happen in the Unity editor itself") | Regatta's AIs are tested in the Unity editor (the Third Eye); the page is in git history and its findings are in `Docs/AI_SYSTEM/REGATTA_AI_ROADMAP.md` |
| **Studio agent** | `index.html` § Studio agent | **Ask** (Claude answers with the vessel's spec, through the claude.ai viewer) and **Development requests** (stored in the artifact's database, collection `requests`; a Claude Code session reads them with `ArtifactData`). **Copy as agent prompt** for Amoebius's AGENT page. |
| **Amoebius VESSEL STUDIO page** (STUDIOS until 2026-10-09) | `Port/src/CosmicShore.Launcher/LauncherApp.Studios.cs`, `StudioCatalog.cs`, `ArtifactLibrary.cs`; doc `Port/docs/LAUNCHER.md` § VESSEL STUDIO | **Works** (built and screenshotted headless). One card per studio from `studios.json`: OPEN (browser), AGENT (an Amoebius Agent chat on that studio), DOCS; plus OPEN HUB, WEB LINK, FOLDER, UPDATE FROM ARTIFACT. Below the studios, the ARTIFACTS library (`Docs/Artifacts/`, `/amoebius-artifact`). |
| **OPEN IN AMOEBIUS / PLAY IN ENGINE** (2026-10-09, `claude/peaceful-rubin-hhw49n`) | `LauncherApp.Studios.cs`, `StudioCatalog.cs`, `CosmicShore.Player/ArcadeAutoStart.cs` | **Built and checked on Linux** (`PRISMA_TEST_STEPS.md`). The studio opens as its own app window that knows it is in Amoebius (`#prisma`). The Stoat's PLAY IN ENGINE boots the game and opens Slingshot by itself (`--arcade Slingshot`); the real Stoat flies and slings in Amoebius. The engine gained what this branch's black-hole code needed to compile there (transform jobs, render-graph and `CommandBuffer` API, `Controls.ButtonControl`, `SerializeField`, a GLSL `PrismGravityWarpDeform`). The lens pass is compiled, not drawn. |
| **Unity entry** | `Assets/_Scripts/Editor/LaunchAmoebius.cs` | **FrogletTools ▸ Vessels ▸ Vessel Studio** opens the Vessel Studio HOME in Unity (`Studios/VesselStudioWindow`: the hub's heading and one card per `studios.json` studio with the hub's own looping preview); a card opens that studio built from the checkout and served by Amoebius, with Sync, Ask and Decisions working (`LaunchAmoebius.OpenStudio`, /vessel-studio D34): the same pages, tabs and options as the claude.ai artifact, with no build. **FrogletTools ▸ Amoebius ▸ Vessel Studio Page** opens Amoebius on its VESSEL STUDIO page (PLAY IN ENGINE). Editor-only, owned by the port. |
| Amoebius phone player | `Port/src/CosmicShore.Mobile` | Runs the game itself on Android/iOS; touch feeds the game's own `TouchInputStrategy`. **No device run yet** (`Port/docs/milestones.json` C8). |
| Amoebius web build | — | **Does not exist.** Amoebius's player is .NET + OpenGL; a browser build is an engine milestone (§4). |

**Which vessel gets a studio next, and what each owes:** `VESSEL_STUDIO_ROLLOUT.md` (every vessel's AI on bleeding-edge, the shared gate-race core, the recommended order).

Testing in the REAL game (AI on any seat, free-fly camera, the intensity maps, a graphics-fidelity switch):
**`VESSEL_TEST_RANGE_PLAN.md`**. Building a studio page: the **`/vessel-studio`** skill.

## 2. Two kinds of studio

| | **Web studio** (now) | **Game studio** (next) |
|---|---|---|
| What flies | A JavaScript copy of the vessel, built from the shipped numbers | The real vessel: the game's own code and assets |
| Runs on | Any browser: PC, Android, iPhone; Amoebius opens it | Amoebius on Windows, Amoebius on Android (the player APK); Unity editor for checks |
| Best for | Trying designs and play-style types fast, from a phone | Testing what is actually built, before a release |
| Risk | Can drift from the game: every page names its sources and lists what it does not model | Needs the Amoebius phone player proven on a device (C8) |

Both stay. A decision made in a web studio lands in the game; the game studio then tests what landed.

**The Vessel Studio in Unity (2026-10-10):** **FrogletTools ▸ Vessels ▸ Vessel Studio** opens the studio HOME, the web hub's
front page drawn in Unity (`VesselStudioWindow.Home.cs`): the "Vessel Studio" heading, one card per studio in
`studios.json` with the hub's looping preview (`StudioPreviews.cs`, line for line the hub's canvas code, drawn on the CPU
in well under a millisecond), and the fleet without a studio yet. **OPEN STUDIO** (or a click anywhere on the card)
opens that studio built from the checkout and served by Amoebius (D34) in its own window: the artifact's own build, so it looks and
plays exactly as on claude.ai (Unity has no web view, so the studio is never an IMGUI copy).
**The artifact is the one source of truth; Unity is its clone (the user, 2026-10-10, `/vessel-studio` D33).** Unity
has NO tuning tabs of its own: the "Vessel Studio (in Unity)" tuner, whose hand-kept rows and names differed from the
artifact's, was removed. Everything is made and decided in the artifact (a value becomes a decision when someone
presses **Record** in the studio's decision log), then cloned into the game with **`/artifact-to-unity`**:
`Tools/Build/studio_to_unity.py` writes the artifact's numbers into the vessel's config assets through a per-vessel
map (`Tools/Build/studio_to_unity/<vessel>.json`; the Stoat's has 37 rows, all matching on 2026-10-10), and new
features are ported line for line into C# with tests whose golden numbers come from the page itself.

## 3. Platforms

| Platform | Now | Next |
|---|---|---|
| **Web** (desktop browser) | The published Vessel Studio, or the files opened directly | — |
| **Android** | The same link in the phone browser; **Play on phone** (two thumb sticks, two trigger handles that work like a gamepad) | The Amoebius player APK with a `VesselStudio` scene: the game's own Squirrel on touch. Built from Amoebius's BUILD page, then a cloud Android build so no PC is needed at all |
| **Windows** | Prisma.exe ▸ **STUDIOS** (opens the pages; AGENT chat per studio). From Unity: **FrogletTools ▸ Vessels ▸ Vessel Studio** (the studio home; a card opens the studio) | STUDIOS gains **PLAY IN ENGINE** for the game studio (`--scene VesselStudio --studio-vessel Squirrel`) |
| **iOS** | The same link in Safari works today | The Amoebius `.ipa` from GitHub (`prisma-ios.yml`), installed with Sideloadly (needs a PC weekly) or TestFlight ($99/yr) |
| **Multiplayer** | Not in studios | Web studios can share a session later (the artifact `room` capability); the game studio follows Amoebius's netcode |

## 4. The game studio and Amoebius on more platforms (later phases)

- **Game studio scene** (Unity content, so Amoebius runs it unchanged): `Assets/_Scenes/Studios/VesselStudio.unity`,
  a `VesselStudioCatalogSO` with one `VesselStudioProfileSO` per vessel (class, course, play-style types as
  element-level sets, AI options), a touch-first runtime panel, console verbs (`studio vessel squirrel`,
  `studio type speedster`, `studio element mass 10`, `studio ai hard 2`), runtime views of the vessel audits.
  Rules: no runtime write to a shared ScriptableObject, AI stays input-only, logs on a `Studio` channel.
- **Amoebius on Android:** a `cs-build` studio profile (first scene `VesselStudio`), then the first device run
  (closes C8 item 2), then a `prisma-android.yml` cloud build (download the APK on the phone).
- **Amoebius in the browser** (a web build of the engine): .NET compiles to WebAssembly and OpenGL ES 3.0
  maps onto WebGL 2, so it is possible; it is a large engine milestone (file access, threads, audio, input,
  load size). Until it exists, the web studios are the browser path. To be scoped as a `Port/docs/ROADMAP.md`
  milestone before any work starts.

## 4a. The Amoebius studio: the artifact's studio with the game's own graphics (decided 2026-10-10)

**The owner's decisions (2026-10-10):** the web studio stays (the JavaScript studio: the artifact, whose files ARE
`Docs/Studios/VesselStudio/`, D30); the in-game studio becomes the final check; parameters and mechanics are tied
between them; the Unity window stays for live tuning until the Amoebius studio replaces it. Amoebius in WebAssembly
is a future to-do (`Port/docs/ROADMAP.md` item 13).

**What "a clone of the artifact inside Amoebius" means.** The artifact's JavaScript cannot draw the game's graphics:
the graphics are the game's scenes, prefabs and shaders. So the clone is the studio REBUILT AS GAME CONTENT: the same
six tabs, the same rows, the same players list, cameras, intensity ladder and AI levels, but flying the real vessel
in a real scene through the game's own C#. Being game content (a scene plus a runtime panel under `Assets/`),
Amoebius runs it unchanged with the real graphics, and Unity runs the very same scene.

**The loop it gives:** tune in Amoebius → the panel writes the vessel's assets → Amoebius's GIT page commits and pushes
→ Unity pulls and flies the same numbers. No Unity window needed once it works.

### Steps, in order

1. **Tie the parameters (no new UI). DONE 2026-10-10, the other way round:** the ARTIFACT is the one source of truth
   (the user, 2026-10-10), so the numbers flow artifact -> game, never back. `Tools/Build/studio_to_unity.py` writes
   the page's `SHIPPED` values and the decision log's recorded settings into the vessel's assets through
   `Tools/Build/studio_to_unity/<vessel>.json`; `--check` fails when an asset drifts from the artifact. The
   `/artifact-to-unity` skill runs it (and ports new features).
2. **Tie the mechanics.** Parity tests feed identical inputs to the JavaScript and the C#: the dipole step
   (`fieldSubstep` vs `StoatDipoleMath.Step`), the path prediction (`fieldPath` vs `PredictPath`), the AI's lay /
   let-go rules. Node runs the page's functions, a dotnet harness runs the C#; a difference fails.
3. **Close the renderer gaps** (`Port/docs/ROADMAP.md` item 14): Amoebius must draw `Graphics.RenderMeshInstanced`
   (the 3D path dots) and translate `CosmicShore/BlackHoleLens` (today a white disc). Without them the studio cannot be
   judged by eye.
4. **The studio scene.** `Assets/_Scenes/Studios/VesselStudio.unity`, dev-only, built from the Stoat's gate-race scene
   (Slingshot / Warpline already lay the I1-I4 course ladder): the real vessel, AI seats through
   `ServerPlayerVesselInitializerWithAI` driven by the Players list (domain, difficulty, play style), the three cameras
   (the Third Eye rig's pose maths moved to runtime), simulation speed, auto-restart, and the idle takeover (D31) as an
   AI Config switch.
5. **The studio panel (runtime, dev-only).** The ARTIFACT'S six tabs, cloned exactly: its rows, labels, groups and
   order GENERATED from the page's own `SPEC` rows plus `Tools/Build/studio_to_unity/<vessel>.json`, never a hand-kept
   list (the hand-kept Unity tuner drifted from the artifact and was removed on 2026-10-10 at the user's request). Every row writes the live asset, so the next frame flies it. Built in uGUI with
   the game's look, so it renders in Unity and Amoebius alike.
6. **Saving.** In the Unity editor a Save writes through `AssetDatabase`; in Amoebius it writes the asset YAML through
   the engine's asset tool (`cs-asset set`, what EDITOR ▸ DATA already uses). Then Amoebius's GIT page commits and pushes
   only those files.
7. **Launch.** Amoebius's VESSEL STUDIO page gains PLAY IN STUDIO: `--scene VesselStudio --studio-vessel Stoat`. Unity
   opens the same scene from FrogletTools ▸ Vessels.
8. **The Unity window's tuner is retired (2026-10-10).** `VesselStudioWindow` is the studio HOME only (a card opens
   the artifact's own page); tuning happens in the artifact and reaches the game through `/artifact-to-unity`.

Rules that hold throughout: the AI stays input-only; difficulty edits belief, never the stick; the studio scene and
panel are development-only and never ship; the web studio remains the sketchpad, the Amoebius studio the final check.

## 5. The studio agent

| Where | How |
|---|---|
| Web hub | **Ask**: a question plus the vessel's spec goes to Claude (the viewer's own Claude usage; it asks first). **Development requests**: stored in the artifact's `requests` collection (`vessel`, `kind`, `text`, `status`, `createdAt`, `by`, `reply`). |
| Claude Code session | Reads requests with `ArtifactData` (`list`, collection `requests`, url above), does the work on `vessel-studio`, republishes, then sets `status: done` and a `reply`. |
| Prisma.exe | STUDIOS ▸ **AGENT** opens an Amoebius Agent chat on that studio, in plan mode, pointed at this plan and the studio README. |
| Unity | Opens Amoebius (above); the agent is Amoebius's. |

## 6. Phases

| Phase | Work | Done when | Status |
|---|---|---|---|
| 0 | Web Vessel Studio: hub, Squirrel v1, Stoat, agent | the user flies both on a phone and files a request | **built 2026-10-09**, waiting on the user's phone test |
| 1 | Amoebius STUDIOS page + Unity menu item | Prisma.exe on Windows opens both studios; Unity's menu opens Amoebius there | **built 2026-10-09**, waiting on a Windows check |
| 2 | Squirrel web studio, round 2: the AI sim lab (Easy/Medium/Hard on the four Skim Race courses, cameras, speed, scorecard) | the user races and watches the AI at each level on a phone and a PC | **built 2026-10-09** (`squirrel.html`; scorecard in `VesselStudio/README.md`); the Squirrel's PLAY IN ENGINE opens Skim Race |
| 3 | Game studio scene (Squirrel), then Amoebius desktop PLAY IN ENGINE | the real Squirrel flies in Amoebius with the studio panel | PLAY IN ENGINE **built** (2026-10-09) through the vessel's own arcade mode (`engineMode`); the Stoat flies in Slingshot. The Squirrel needs its `engineMode` (Skim Race), and the studio-panel scene is still to come |
| 4 | Amoebius Android: studio APK, device run, cloud build | the APK installs from the phone and the Squirrel flies on touch | after 3 |
| 5 | Stoat in the game studio once its sling design is in the game | both vessels in the game studio | after 4 |
| 6 | iOS; Amoebius web build (scoped first) | — | later |

## 7. Branches

The studio work lives on **`vessel-studio`**, cut from `claude/peaceful-rubin-hhw49n` (where the Stoat and
its web studio live). The Amoebius changes are confined to `Port/` plus `LaunchAmoebius.cs` (the one Unity file
the port owns), so they can go to bleeding-edge as their own port PR; the studio pages are docs, which Unity
never reads.
