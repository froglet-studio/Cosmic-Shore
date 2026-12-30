# Amoebius v0.1 — Architecture Overview

*The Unity-free engine (the "port") that runs Cosmic Shore: how it is put together, how one frame works, and how to drive it.*

This is the map. Each section ends with where to read more. The deeper documents are
`PORT_PLAN.md` (roadmap and status), `docs/ENGINE_CORE.md`, `docs/AUTHORING.md` (`cs-asset`),
`docs/MOBILE_BUILDS.md` (`cs-build`), `docs/AI_TRAINING.md` and the dated `PROGRESS_*.md` logs.

---

## 1. The idea in one paragraph

The port runs **the real game**, not a rewrite of it. Every C# file under `Assets/_Scripts` is
compiled as-is into one assembly, `CosmicShore.Live`. That assembly is built against a first-party
engine that answers Unity's API: `GameObject`, `MonoBehaviour`, `Transform`, the Input System,
uGUI, TextMeshPro, Netcode and the Unity Gaming Services SDKs. The game's content (scenes,
prefabs, materials, models, textures, fonts, animators and audio banks) is read **straight from
the Unity project's files**. Nothing is exported or converted first. So the Unity project stays
the single source of truth: change a script or a prefab in Unity, and the port runs the change.

![Project map](architecture/projects.png)

**Figure 1.** The projects and how they depend on each other. The graph is simplified: the
players also reference Content, Render and Engine directly.

---

## 2. Projects

| Project | What it is | Depends on |
|---|---|---|
| **CosmicShore.Engine** | Unity's runtime API re-implemented: scene graph, frame loop, physics, uGUI, TextMeshPro layout, Input System, Reflex DI, SOAP, Netcode, UGS stand-ins, FMOD surface | — |
| **CosmicShore.Compat** | Third-party packages in their **original namespaces**: UniTask, DOTween, Entities (+ Entities Graphics), Mathematics, Burst, Jobs, Collections, Cinemachine, Rigging, Timeline, VFX | Engine |
| **CosmicShore.Live** | The game. `Assets/_Scripts` is synced and compiled at build time; no file is hand-ported | Engine, Compat |
| **CosmicShore.Content** | Reads Unity's file formats: YAML scenes and prefabs, metas, FBX, textures, TMP fonts, materials, animators, mixers. Its `Editing/` folder writes them back for `cs-asset` | Engine |
| **CosmicShore.Render** | The OpenGL renderer: scene (uber-shader with the project's material families), skybox, post-processing, uGUI, TMP text. GL 3.3 core, or GL ES 3.0 on phones | Engine |
| **CosmicShore.Player** | The desktop player (`CosmicShore.exe`): window, headless mode, AI training host | Engine, Compat, Live, Content, Render |
| **CosmicShore.Mobile** | The Android/iOS player: the same `PlayerWindow` on an SDL GL ES view, with touch | same as Player |
| **CosmicShore.AssetTool** | `cs-asset`: edit scenes, prefabs and assets from the command line | Content, Live, Compat |
| **CosmicShore.Build** | `cs-build`: Unity-style player builds (player data, Android APK/AAB, iOS) | none (reads files only) |
| **CosmicShore.Launcher** | `Amoebius.exe`: pick a branch, fetch, build and play it; Android/iOS builds. Dear ImGui on Silk.NET | none (drives git, `dotnet`, `cs-build`) |
| *Data, Game, Cli, Client* | **Legacy.** Early hand-ported gameplay, headless round drivers and "sprint" windows. The player does not use them; the tests still do | Engine |
| Tests | `CosmicShore.Tests` (xunit, 1,568 tests); `CosmicShore.Tests.Ported` (the project's Unity EditMode tests, 352) | — |

Everything targets .NET 10 (`Directory.Build.props`). The solution is `Port/CosmicShore.slnx`.

---

## 3. Running the real game: the source sync

![Live compile](architecture/live_compile.png)

**Figure 2.** `CosmicShore.Live` compiles the game's own source.

`src/CosmicShore.Live/SyncUnitySources.targets` is an MSBuild task that runs before every build of
`CosmicShore.Live`.

1. **Gathers** `Assets/_Scripts`, `Assets/FTUE`, `ArcadeDPadNav.cs` and `Resources`. It skips
   any path containing an `Editor/` or `Tests/` folder, as a Unity player build does.
2. **Rewrites namespaces** from one table, longest match first. For example:
   - `UnityEngine` → `CosmicShore.Engine`
   - `UnityEngine.UI` and `TMPro` → `CosmicShore.Engine.UI`
   - `Unity.Netcode` → `CosmicShore.Engine.Networking`
   - `CosmicShore.Soap` (our SOAP; `Obvious.Soap` before 2026-11-06) → `CosmicShore.Engine.Soap`
   - `FMODUnity` → `CosmicShore.Engine.Audio.Fmod`
   - the UGS SDKs → `CosmicShore.Engine.Services.*`

   Fully-qualified names are rewritten as well as `using` lines.
3. **Stands in for Netcode's IL weaver.** Every `[ServerRpc]` / `[ClientRpc]` method gets a
   first line, `if (NetRpc.Intercept(this, "Name", args)) return;`. That one line routes the call
   over the network, or lets it run locally. An RPC it cannot intercept (a generic method, an
   attribute split over lines, Netcode 2's `[Rpc(SendTo...)]`) is reported as warning
   **`AMOEBIUS001`** at its file and line, never skipped silently: it would run locally instead of
   over the network.
4. **Maps back to the original file.** Each output starts with `#line 1 "<path under Assets/>"`
   and the rewrite keeps line numbers, so compiler errors, stack traces, debugger steps and
   `[CallerFilePath]` name the real `Assets/_Scripts` file and line.
5. **Writes** the result to `obj/live-src`, incrementally. A manifest (`obj/live-src.manifest`)
   records each source's size and timestamp, stamped with the rules file and the source path; an
   unchanged source is neither read nor transformed (~70 ms per sync instead of ~1 s), and an
   output is written only when its text changes. The task never writes back into `Assets/`.

Packages that keep their own namespace (`DG.Tweening`, `Cysharp.Threading.Tasks`,
`Unity.Entities`, `Unity.Mathematics`…) are not rewritten. Compat implements them under those
same names. **One consequence:** the port compiles whatever `Assets/` is checked out. A branch
whose scripts use an API the engine has not implemented yet fails here, at compile time.

*More:* `src/CosmicShore.Compat/README.md`; `PORT_PLAN.md`.

---

## 4. The engine core (`CosmicShore.Engine`)

The engine keeps Unity's type and member names, so the game binds to it without changes. What
sits behind those names is first-party code.

| Area | What it does | Key files |
|---|---|---|
| Object model | `Object` (a destroyed object compares equal to `null`), `GameObject`, `Component`, `Transform` (local TRS is authoritative; world pose is cached), `RectTransform`, scenes | `Object.cs`, `SceneGraph/` |
| Lifecycle | Unity messages (`Awake` … `OnDestroy`, `OnTrigger*`) are found by reflection once per type and bound as open-instance delegates (no `Expression.Compile`, which is slow on iOS's interpreter). They run in Script Execution Order: the `.meta` `executionOrder` (read by Content at boot) overrides `[DefaultExecutionOrder]`, and it orders Awake/OnEnable at a scene load, Start, and every per-frame phase. The application messages go to every behaviour on an active object: `Application.Quit()` quits at the end of the frame, in Unity's order (`wantsToQuit` may cancel, then `OnApplicationQuit`, then `quitting`), and closing the window runs the same sequence; the window gaining or losing focus sends `OnApplicationFocus` | `SceneGraph/MonoBehaviour.cs`, `LifecycleMethodCache.cs`, `ScriptExecutionOrder.cs`, `ApplicationMessages.cs` |
| Frame loop | `GameLoop.Tick` (Figure 4). Headless by design: tests tick it directly | `SceneGraph/GameLoop.cs` |
| Time | Frame clock, fixed-step accumulator (the project's 0.04 s), unscaled clock | `Time.cs` |
| Physics | Custom trigger physics. Overlap pairs with a Rigidbody on at least one side whose layers meet in the Layer Collision Matrix (Unity's rules) fire `OnTriggerEnter/Stay/Exit` on the collider's GameObject and its Rigidbody's, sweep-sorted, deterministic. Raycast, SphereCast, OverlapSphere/Capsule/Box and `Collider.ClosestPoint` are supported, and Rigidbodies integrate ballistically. Spheres, oriented boxes and capsules are exact; a mesh is the oriented box of its bounds. A contact pass resolves a dynamic Rigidbody's solid SPHERE against solid colliders and fires `OnCollision*` (the census in §13.1); there is no general solver | `Physics/ShapeMath.cs`, `Physics/ContactPass.cs`, `SceneGraph/TriggerPass*.cs`, `Compat/EngineCompat.cs` |
| Animation | A Mecanim driver: layers, nested state machines, transitions, triggers, 1D/2D/direct blend trees, FBX and `.anim` clips | `Animation/` |
| Input | The Input System (actions, maps, bindings, composites, devices). `TouchFeed` gives EnhancedTouch semantics on phones. A gamepad's `SetMotorSpeeds` reaches the device through its `MotorOutput`: GLFW has no rumble, so on Windows the player sends it to the pad's XInput slot (`XInputSlots` matches GLFW's joysticks to slots), and a backend that exposes motors (SDL's) takes it directly | `InputSystem/`, player `XInputRumble.cs` |
| UI | uGUI: anchors, layout groups, masks, `EventSystem` raycasting and navigation, `Selectable` / `Button` / `Slider` / `Scrollbar` / `ScrollRect` / `InputField`, ported rule for rule (a slider or scroll bar drives its fill and handle anchors, which Unity saves as zero; a scroll view rubber-bands, flings and remaps the wheel on a one-axis track). Rects are computed on read, so the hierarchy messages are sent from the transform calls that change it, and `OnRectTransformDimensionsChange` is found by comparing the watched rects before and after each layout solve (`RectDimensionWatch`). The canvas update runs `CanvasUpdateRegistry`'s Prelayout/Layout/PostLayout and graphic phases around the queued layout roots. TMP layout builds SDF glyph quads | `UI/`, `SceneGraph/TransformMessages.cs`, `SceneGraph/RectDimensionWatch.cs` |
| DI and events | Reflex (`[Inject]`, installers, containers) and SOAP (variables, events, lists; the game's own `CosmicShore.Soap`, Obvious SOAP before 2026-11-06) | `Injection/`, `Soap/` |
| Async | A frame-driven task scheduler; awaits resume on the game-loop thread | `Tasks/` |
| Rendering data | `Mesh`, `Material`, `Camera`, `RenderTexture`, volumes, change tracking. **Data only:** the Render project draws | `Rendering/` |
| Audio | The FMOD Studio surface (`EventReference`, `EventInstance`, buses, VCAs). It runs silent on local state, or drives the real FMOD C API when a native backend is installed (which then also answers event descriptions: one-shot, snapshot, length). `RuntimeManager.EventRecorded` is the parity harness's FMOD channel (starts, restarts, stops, FMOD and Unity mixer snapshots); `FmodGuids` names GUID-only references from the build's `GUIDs.txt` | `Audio/` |
| Networking | Netcode for GameObjects' model over Froglet's UDP transport through UGS Relay, with UGS Lobby for sessions: START ONLINE plays the way the Unity build does (section 8) | `Networking/`, `Networking/Wire/Ugs/` |
| Services | Authentication, Cloud Save, Friends, Leaderboards and Analytics, kept on local disk | `Services/` |

*More:* `docs/ENGINE_CORE.md`.

---

## 5. Content: reading Unity's files (`CosmicShore.Content`)

**`AssetDatabase`**
- Scans every `.meta` under `Assets/` and `Packages/` to map guids to paths.
- Parses files lazily, using a hand-written parser for the YAML subset Unity writes.
- Also accepts **packaged player data** (section 10), which ships no source.

**`ContentRuntime`** is the runtime backend.
- Installs itself as the backend for `SceneManager` and `Resources.Load`.
- Reads `ProjectSettings/`: build scenes, time step, gravity, render pipeline.
- Boots the Reflex root scopes from `Resources/ReflexSettings`.

![Scene load](architecture/scene_load.png)

**Figure 3.** A scene load builds the hierarchy inactive, wires every field, then activates it.
That way `Awake` sees a complete tree, as in Unity.

| Piece | Job |
|---|---|
| `PrefabGraph` | Expands nested prefab instances into one id space. Applies overrides, removed objects and added objects, honouring stripped stand-ins |
| `ScriptTypeMap` | Maps a script's guid to its C# type: the `.cs` path gives the class, the source gives the namespace. Package scripts come from a fixed table |
| `SerializedReader` | Binds YAML onto fields by reflection, nested `[Serializable]` types and references by fileID/guid. Script types follow Unity's serializer exactly (`UnitySerializationRules`): public or `[SerializeField]` fields of a serializable type, `[field: SerializeField]` backing fields, `[FormerlySerializedAs]`, then `OnAfterDeserialize`; properties and private unmarked fields never load. Engine built-ins keep `m_Foo` → `foo` aliases. `cs-asset serialization-audit` measures the difference against Unity (0 dropped, 0 extra) |
| `AssetLoader` | Loads referenced assets: YAML assets, materials, prefabs, animators, and meshes and clips inside FBX files |
| Importers | **FBX** (binary/ASCII, following Unity's axis, scale and winding rules), **textures** (PNG/JPG/TGA/PSD; sprites and 9-slice), **TMP fonts** (Unity's baked SDF atlases), **shaders** (declared properties, so `Material.HasProperty` answers as in Unity), **animators**, **mixers** |

`Editing/` is the writing side, used by `cs-asset`. It edits a file in place and keeps every byte
it did not change; that holds on all 2,030 YAML files in the project.

---

## 6. One frame

![Frame](architecture/frame.png)

**Figure 4.** `PlayerWindow`: the window backend feeds input, the engine ticks, then the renderer
draws.

- **Simulate** (`GameLoop.Tick`), in this order:
  1. Time, the Input System, the synchronization-context pump, and network receive.
  2. Pending `Start`s.
  3. The **fixed steps**: `FixedUpdate`, rigidbodies, then the trigger pass.
  4. `Update`, coroutines and tasks.
  5. The Animator, then `LateUpdate`.
  6. Network send, layout rebuild, destroy queue.
  7. FMOD's update.
- **Draw** (`CosmicShore.Render`), in this order:
  1. Cameras that target a `RenderTexture`, such as preview windows.
  2. The main camera: skybox and scene into an HDR target.
  3. Post-processing: bloom and Panini from the URP volume stack.
  4. uGUI canvases with TMP text.
  5. Present: clamp and sRGB-encode to the screen.

Because the simulation never touches the GPU, `--headless`, AI training and the test suite run the
exact same `GameLoop`.

---

## 7. Rendering (`CosmicShore.Render`)

**`SceneRenderer`** draws every visible `MeshRenderer`, `SkinnedMeshRenderer`, trail and line
renderer, plus Entities Graphics entities. The game's `PrismRenderService` drives prism mass
through those entities.

**Shaders.** Each material takes one route (the session report counts instances per route,
`render.shaders`; `cs-asset shadergraph-census` lists every project shader's):
- **family**: the scene uber-shader's hand-tuned code for the prism graphs (instancing, entity
  overrides, the clock block), the slice and the forcefield. The project's own HLSL is translated
  into it: the prism clock animation and sway, the occlusion corridor, the destruction sight, the
  vessel vision band, the cradle and the slice.
- **compiled**: every other Shader Graph, compiled node by node to GLSL (`Content/Shaders`) inside
  `GraphProgramCache`'s template. `cs-asset shadergraph-glsl FILE` prints what it draws.
- **hand**: a hand-written `.shader` translated in `Content/Shaders/Hand/*.glsl` (the crystals:
  OmniCrystalFresnel, ChargeCrystal, OmniShepardFresnel, SpreadFresnel). They
  read the mesh's TEXCOORD2/3 (attribute locations 10/11 in a graph draw) and honour `Offset`.
- **builtin**: Unity's own shaders by name, each by its source's formula — Particles/Standard
  Unlit (the vessel jets' flares), the legacy particle shaders, Sprites/Default, URP Unlit and
  Particles/Unlit (family 9), URP Lit (family 1, below). Default-Line and Default-Particle are the
  legacy Alpha Blended Premultiply shader.
- **fallback**: anything else draws unlit (base colour x texture) and is reported once.

**Colour space.** The project is Linear (`ColorSpaceRules`): a plain colour property is stored
sRGB and reaches the GPU linearised (`Mathf.GammaToLinearSpace`, pow 2.2 above 1), an [HDR] one is
stored linear and goes up as stored (`Material.SetColor` converts on the way in), vectors are raw,
a property block's colour is linearised, `Shader.SetGlobalColor` is not, and particle, trail and
line vertex colours are converted. `Material.color` / `mainTexture` address the shader's
[MainColor] / [MainTexture] (URP's `_BaseColor` / `_BaseMap`), else `_Color` / `_MainTex`; a
material's queue is the shader's (its `Queue` tag, or the graph target's) until it sets its own.

**Lighting.** URP's Lit BRDF (`UrpLitGlsl`) for URP Lit materials and Lit graphs: the main light
(the sun, else the brightest directional light; gameplay scenes have none, so none), the ambient
probe and the default reflection from `EnvironmentLighting`. The probe follows the scene's ambient
mode: Skybox projects the skybox (captured into a 128 cubemap) onto L2 spherical harmonics x
ambient intensity, Flat is the sky colour, Trilight the gradient. Not drawn: additional lights,
shadows, texture-driven metallic/smoothness, GGX-convolved reflection mips (box-filtered here),
soft particles (no depth texture).

**Cameras.** The player raises URP's `RenderPipelineManager.beginCameraRendering` /
`endCameraRendering` around every camera it draws (the wormhole view depends on them).

**Batching.** Opaque geometry is instanced per (mesh, submesh, material). Transparent geometry
is sorted back to front. A per-instance "clock block" (15 vec4) rides in a texture buffer.

**Culling.** Frustum culling uses cached bounding spheres. Vertex-animated debris is never culled.

**Other passes:**
- `SkyboxPass`: the HyperSea skybox, translated (also drawn into the environment cubemap).
- `PostPass`: URP 17.3's order and maths: the Panini projection, then the Gaussian bloom (gamma
  threshold and knee, clamp, a 9-tap/5-tap pyramid of URP's depth, scatter, luminance-normalised
  tint, the high-quality bicubic upsample), then the composite. The project authors no tonemapper.
- `UguiRenderer` and `TmpTextRenderer`: canvases in hierarchy order, CanvasGroup alpha,
  RectMask2D, stencil masks, SDF text. A Graphic whose material names a translated UI shader
  (`UiCustomShaders`: the HUD's team-volume gauge) draws with it; any other draws as UI/Default.
- `PresentPass`.

**GL ES (phones).** `GlCaps` translates every shader at the one compile point
(`#version 300 es` plus precision). It swaps three desktop features for ES 3.0 equivalents:
- texture buffers → a 2D float texture;
- float render targets → half-float or RGBA8;
- base-vertex draws → plain instanced draws.

`COSMIC_SHORE_GLES=1` runs the desktop player on an ES context to check that path.

---

## 8. Networking and online services

![Network](architecture/network.png)

**Figure 5.** START ONLINE: players on any network party up and play together through UGS Lobby and UGS Relay (drawn by `tools/draw_network_figure.py`).

**`NetDriver`** carries Netcode for GameObjects' model over TCP. Each frame is
`[length][kind][payload]`, encoded by `NetWire`. It covers:
- connection approval;
- scene synchronization: the joining client loads the host's scenes, then receives a snapshot of
  every spawned object with its NetworkVariables applied before `OnNetworkSpawn`;
- spawns and despawns;
- tick-rate NetworkVariable/NetworkList replication with read/write permissions;
- ownership and parenting;
- `NetworkTransform` interpolation;
- networked scene loads and named messages;
- RPCs, routed by the prologue from section 3.

**The transport seam.** `NetDriver` never touches a socket. It opens an `INetTransport`
(`Networking/Wire/INetTransport.cs`) through `NetDriver.TransportFactory`, and reads its events
in `EarlyUpdate`. The contract is reliable, ordered, whole frames; events come only through `Poll`
on the main thread; peer 0 is the server; a failed connect reports `Disconnected`; a listen on a
taken port throws. TCP (`NetSocket`, `TcpTransportFactory`) was the first implementation, and stays
the engine's in-process default for tests; Froglet's UDP transport (`UdpTransport`: reliable-ordered
fragments with selective acks and RTT-timed resends, plus an unreliable channel) is what every
networked player uses unless `COSMIC_SHORE_NET_TRANSPORT=tcp` (`MULTIPLAYER.md` §6.6). Below it,
an `IDatagramLink` decides where its datagrams go: straight to the peer (`DirectLink`), or through a
relay speaking Unity Relay's protocol (`RelayLink`), which is how players behind home routers reach
each other. `FrogletRelayServer` speaks the same protocol and REST shape as UGS Relay and is the tests'
stand-in for it (`MULTIPLAYER.md` §6.7). `NetTransportContractTests` runs the same checks against every
implementation (TCP, UDP, UDP through the relay, the in-memory loopback the tests use, and each behind
the network simulator), and `NetDriverTransportTests` and `UgsMultiplayerTests` drive the driver's
handshake.

**Online is UGS, as the Unity build's** (`MULTIPLAYER.md` §6.10). The launcher's **START ONLINE** runs the
game with networking on, and `UgsSetup.InstallOnline` puts it on Unity Gaming Services through REST (no
Unity SDK, no Unity package code):
- **Sign-in** (`UgsAuthentication`): anonymous, then the session token kept in the save profile's
  folder, so a profile stays one UGS player. The game's own `SignInAnonymouslyAsync` goes through it
  (`AuthenticationService.RemoteSignIn`), so the game's player id is its UGS id.
- **Sessions** (`UgsMultiplayerService` over `UgsLobbyClient`): a session is a UGS Lobby lobby, as the
  Multiplayer Services SDK makes it: roster, per-player properties (the game's invite channel), session
  properties with their query index (S1..S5), host, private and locked, seats. The host heartbeats the
  lobbies it holds in turn, one every 8 s (UGS's budget is 5 a player per 30 s). Lobby refusals become the SDK's `SessionException` codes the game's
  `UgsRequestPolicy` reads (429 rate limited; 404 gone; a full lobby by its words "is full"; 5xx and no
  answer a transient `RequestFailedException`).
- **The match** (`RelayedSessions`): creating a Relay-networked session allocates on UGS Relay, starts
  the NetworkManager host on the allocation, and puts the join code in the lobby as member-visible data
  (`amoebius_relay`); a joiner joins Relay by that code and starts the client. Frames go over Froglet's
  UDP transport in Unity Relay's protocol.
- **Which UGS environment**: `COSMIC_SHORE_UGS_ENVIRONMENT` (the launcher's SETTINGS > ONLINE), else
  `Network.UgsEnvironment` in `Port/ProjectSettings/AmoebiusProject.json`, else **`amoebius`**, which keeps
  Amoebius's lobbies apart from the Unity build's (their netcode does not talk to each other). It must
  exist in the UGS dashboard; `""` means the project's default.

**START** runs with `COSMIC_SHORE_NET=off`: one offline process, sessions in `LocalMultiplayerService`.
There is no LAN discovery, local server or shared-folder backend (removed 2026-10-14: UGS is the one
place players meet, as in the Unity build).

**How a player puts it together (`NetStack`, `Wire/NetStack.cs`).** `UgsSetup.InstallOnline` calls one
method, which installs the layers in the only order that works: the transport (`NetTransports.Select`),
UGS Relay over it, the session service (UGS Lobby), then the network simulator around the whole transport
chain and session faults around the service. The player prints the result at boot:
`[net] stack: simulated > relay > udp; sessions: faults > ugs`. `NetStackTests` holds the order and fails
if the player stops calling it (a merge on 2026-10-13 dropped the transport, relay, simulator and fault
wiring while every per-layer test stayed green); `UgsMultiplayerTests` plays a match through it against
local stand-ins for UGS Lobby (`UgsLobbyStandIn`) and Relay (`FrogletRelayServer`).

**Services** are local stand-ins:
- Authentication: offline, an anonymous id persisted per install; online, the UGS sign-in above (one
  UGS player per save profile: each player on one machine needs their own `COSMIC_SHORE_PROFILE`).
- Cloud Save: a JSON file.
- Friends: an empty friend book.
- Leaderboards and Analytics: in memory.

**Turning it off:** `COSMIC_SHORE_NET=off` (START) keeps everything in one process. A second player on
one machine runs with `COSMIC_SHORE_PROFILE=b`. A headless player in a multiplayer run needs
`--realtime`, which keeps its game clock on the wall clock (`RealtimePacer`).

**The plan, the backends and the test tools** (simulator, stats, faults, the UDP transport) are in
`MULTIPLAYER.md`.

---

## 9. Boot

![Boot](architecture/boot.png)

**Figure 6.** `PlayerBoot.Start`, then the game's own flow.

1. **Audio and services.** The player brings up FMOD and the local service backends.
2. **Content.** It creates the content runtime over the project (or packaged data).
3. **Initialization.** It runs the `[RuntimeInitializeOnLoadMethod]` phases in Unity's order.
4. **DI.** It builds the Reflex root container.
5. **First scene.** It loads build scene 0.

From there the game's own `AppManager` and `SceneLoader` drive the flow: Bootstrap →
Authentication → Menu_Main → minigames. Those scenes are the ones in `ProjectSettings/EditorBuildSettings`.

---

## 10. Builds: desktop and phones

![Build](architecture/build.png)

**Figure 7.** `cs-build` applies Unity's own inclusion rules, then hands off to the platform
toolchain.

- **Desktop.** `CosmicShore.Player` runs against the project folder. The Windows zip in `dist/`
  must sit inside a clone, because it reads `Assets/`.
- **Phones.** `cs-build` writes the **player data**:
  - enabled build scenes, `Resources/` and preloaded assets, followed through every reference;
  - no `Editor/` folders and no source;
  - each script's identity in `ScriptTypes.tsv`;
  - `ProjectSettings/` and the FMOD banks.

  Today that is 2,260 files, 467 MB. Then:
  - **Android:** an APK/AAB with the data packed inside, unpacked on first launch. Signed with the
    debug key unless you pass a keystore.
  - **iOS:** exported anywhere, built and signed on a Mac.

*More:* `docs/MOBILE_BUILDS.md`.

---

## 11. Using the engine: screens and controls

The port has **no editor window**. Unity stays the editor; the port is the **launcher**, the
**player** and two command-line tools. The screenshots below are the engine's own surfaces.
Numbered badges mark what to click.

### 11.1 The launcher (start here)

`Amoebius.exe` (`Port/dist/Amoebius-Windows.zip`) is the one file to give a tester.
Full guide: `docs/LAUNCHER.md`.

![Launcher PLAY](architecture/launcher_play.png)

**Figure 8.** PLAY: the branch, **START** (fetch, compile that branch, launch), four quick
toggles, and small buttons to update without playing or open the workspace. The left rail holds
the pages; the two dots under it are git and .NET; the bottom bar shows the current step,
progress and CANCEL.

![Launcher BUILD](architecture/launcher_build.png)

**Figure 9.** BUILD: one card per phone. Android builds an APK or AAB. iOS exports an Xcode
project, or on a Mac builds a signed `.ipa` (the unsigned GitHub-Mac `.ipa` for Sideloadly was
retired on 2026-10-13; TestFlight is the only route onto a phone). Everything else is folded under
*Options*.

![Launcher PROJECT](architecture/launcher_project_1.png)

**Figure 10.** PROJECT: the engine's own Project Settings (`Port/ProjectSettings/AmoebiusProject.json`),
so Unity's `ProjectSettings/` is never edited. PLAYER (names, version, bundle ids, build numbers),
SCENES (Scenes In Build, shown), QUALITY (MSAA, render scale, filtering, vsync). Empty fields
inherit Unity's values.

![Launcher CLAUDE](architecture/launcher_claude.png)

**Figure 11.** CLAUDE: Claude Code inside the launcher, working in the branch's workspace.
ASK reads only, EDIT may change files, AUTO may also run commands.

### 11.1b Other ways to start it

| How | Command |
|---|---|
| From source | `cd Port && dotnet run --project src/CosmicShore.Player` |
| Open one scene directly | `CosmicShore --scene Menu_Main` |
| No window (fast checks) | `CosmicShore --headless --frames 600` |
| Phone render path on desktop | `COSMIC_SHORE_GLES=1 CosmicShore` |

### 11.2 Flying (keyboard)

| Key | Action |
|---|---|
| **W A S D** | Left stick |
| **P ; L '** | Right stick |
| **Left Shift / Right Shift** | Left / right trigger |
| **Space · R · Q** | Ability buttons 1 · 2 · 3 |
| **E** | Flip / throttle |
| Mouse | The stick, on one-thumb vessels (Sparrow, Serpent, Scarab…) |
| **C** | Look back (rear view) |
| **Escape** | Overview / leave flight |
| **0** | Screenshot (UI-free) |
| **F11** | Fullscreen |

Gamepads work as in the Unity build, rumble included on Windows for Xbox-type pads (XInput; a PlayStation pad rumbles when Steam Input presents it as one). The pad you last pressed a button on is the one that rumbles. On phones, touch replaces all of these and the game uses its
own touch controls.

### 11.3 The diagnostics panel (top-left)

![Diagnostics](architecture/ui_diagnostics.png)

**Figure 12.** The game's `DiagnosticsHUD`.

| # | Control | What it does |
|---|---|---|
| 1 | Readout | FPS, frame time, CPU time, what bounds the frame |
| 2 | **Advanced** (F6) | Adds the CPU thread breakdown |
| 3 | **Run 10s** (F5) | Runs a timed diagnostic and reports it |
| 4 | **− / +** | Shorten or lengthen that run by 5 s |
| 5 | **Min** | Shrink the panel; click it again to restore |
| 6 | Command box + **Run** | Type a registered command, e.g. `prisms 50000` (a stress test) or `prisms off` |
| — | **F7** | Show or hide the panel |

### 11.3b Per-system profiling: the game's own markers

Every `ProfilerMarker` the game times (`SkimRace.Pilot.Decide`, `ShellContact.Query`, ... - about 160
scopes) records in this engine (`src/CosmicShore.Engine/Profiling/MarkerCollector.cs`): inclusive
time, call count and **bytes allocated** per marker per frame, on the loop thread only. The
original surface reads it unchanged - `ProfilerRecorderHandle.GetAvailable`, `new
ProfilerRecorder(handle)`, `CopyTo`, `Reset` (which stops, as in Unity), `ProfilerRecorder.StartNew(marker)`
and the `GC Allocated In Frame` counter - so the game's `diag` (`MarkerBudgetRecorder`) reports real
numbers here. `COSMIC_SHORE_MARKERS=off` turns it back into a no-op.

| Where | What |
|---|---|
| `--do markers reset` / `markers [N]` / `markers json PATH` (also over the control port) | Open a window, print the top N, write it as JSON |
| `--session-report` → `markers` | Every marker from frame 30: ms/frame, p50/p95/max, calls/frame, KB/frame, plus an `allocating` list |
| `tools/amoebius_markers_run.py` | One command: boot headless, drive Menu_Main to a mode (`arcade MODE`, `arcade intensity N`, `arcade players N`, `arcade start`, `arcade ready`), open a window, write JSON. `--compare A B` diffs two runs |

What carries over to Unity: the names, the **allocations** (the game's own IL allocates the same way - but a stand-in
that copies on every call charges its copy to the game's marker: `Mesh.Set*(List)` does, because the renderer keys
on array identity; `Docs/perf/amoebius_known.json` lists such markers) and the change between two runs. What does not: absolute milliseconds (.NET JIT, no Burst, jobs on
the loop thread). Measure with `DOTNET_TieredCompilation=0` (the script's default): with tiering on,
a short headless window runs part of the hot code unoptimised and reads ~3x slow.

The readout's FPS and frame time come from `Time.unscaledDeltaTime`. Its CPU, GPU and bound verdict come from
`FrameTimingManager`, which the engine measures on the wall clock (`src/CosmicShore.Engine/Rendering/FrameTimingManager.cs`).
The game loop times each tick, and the player reports its draw CPU and GPU timer queries. F3 (below), the session
report's frame times and the control port's `frameMs` read the same measured frames, so in a normal run the two
panels agree. Only their averaging differs: F7 smooths over about 10 frames, F3 over 240. A scripted run (`--frames`)
steps every game clock by 1/60 s, so there F7's FPS and frame time read 60 / 16.7 ms while its CPU and GPU rows, and
all of F3, show the real cost.

**Amoebius's own diagnostics (F3, top right).** The game's panel above is the game's; F3 shows the engine's
view of the same process (`src/CosmicShore.Player/PlayerDiagnostics.cs`), refreshed twice a second:

![Amoebius diagnostics](architecture/ui_amoebius_diagnostics.png)

| Section | What it shows |
|---|---|
| FRAME | fps (green 55+, amber 30+, red below), frame time average / 1% worst / max over the last 240 frames; simulation and render CPU and GPU from timer queries (desktop GL; a GL ES context has none), averaged over the frames since the last refresh and at least the last 10; the game loop's phases. All read from `FrameTimingManager` through `FrameTimingWindow`, the clock F7 reads |
| MEMORY | managed heap, process working set, allocation per frame, collections per generation and GC pause in the last half second |
| SCENE | the active scene, resolution, draw calls and instances |
| NETWORK | offline (START) or online (START ONLINE); the NetStack chain; the UGS sign-in (player id, or why it failed), project and environment; every lobby this player is in (code, host or member, seats, relay join code, properties) and the last Lobby error; the match role, relay code and region, traffic, and each peer's round trip (green under 80 ms, amber under 160); the network simulator and session faults when set |

Start a game with it shown: `--diag`, `COSMIC_SHORE_DIAG=1`, or the launcher's SETTINGS > GAME > Diagnostics overlay.

### 11.4 Player command-line options (testing)

| Option | Use |
|---|---|
| `--scene NAME` | Boot straight into a scene |
| `--size WxH` | Window size |
| `--frames N` | Quit after N frames |
| `--screenshot out.png` / `--shot F:path` | Capture frame F |
| `--do "F:click X,Y"` · `type TEXT` · `key NAME` · `hold NAME N` · `pad BUTTON` · `padhold BUTTON N [V]` · `stick left|right X,Y N` · `autopilot on|off` (the game's AI flies your vessel) · `scroll X,Y N` (wheel notches) · `drag X,Y X,Y F` (press, move over F frames, release) | Scripted input (how these screenshots were made) |
| `--do "F:inspect OBJECT Component"` · `eval Type.Member` | Print live state at frame F |
| `--record DIR:FROM-TO` | Record frames (`tools/record_session.sh` makes a video) |
| `--headless` · `--verbose` · `--seed S` | No window · every log channel · reproducible runs |
| `--diag` | Start with Amoebius's diagnostics overlay shown (F3 toggles it; section 11.3) |
| `--ugs-relay-check [REGION]` | Signs two UGS players in, allocates, joins by code and times frames through UGS Relay (the launcher's UGS CHECK) |
| `--train train\|replay\|eval` | The game's AI genetic training (`docs/AI_TRAINING.md`) |

Environment variables:
- `COSMIC_SHORE_AUDIO=off|wav:PATH|nrt` (`nrt`: the FMOD runtime and banks, no output, mixed only on the engine's tick; what `engine_parity` runs)
- `COSMIC_SHORE_NET=off` (START: offline); online, `COSMIC_SHORE_UGS_ENVIRONMENT` (default `amoebius`), `COSMIC_SHORE_UGS_PROJECT`, `COSMIC_SHORE_RELAY_REGION`, `COSMIC_SHORE_NET_TRANSPORT=tcp`, `COSMIC_SHORE_NET_SIM`, `COSMIC_SHORE_NET_FAULT`
- `COSMIC_SHORE_PROFILE=b` (second install)
- `COSMIC_SHORE_PROJECT=DIR` (use another project or packaged data)
- `COSMIC_SHORE_GLES=1`

### 11.5 The command-line tools

![cs-asset](architecture/ui_cs_asset.png)

**Figure 13.** `cs-asset`: list a scene's objects, read a field, change it. `--dry-run` shows the
change without writing it. Close the scene in Unity before writing to it.

![cs-build](architecture/ui_cs_build.png)

**Figure 14.** `cs-build android`: player data, then a signed APK. On Windows, double-click
`Port\build-android.bat`.

### 11.6 Agents: the control port and the MCP server

`--control-port N` opens a local HTTP endpoint (127.0.0.1 only) on a running player. Each
request is one command - `state`, `do click X,Y`, `wait N`, `screenshot`, `find`, `hierarchy`,
`get`/`set` a live component member, `ui_at X,Y`, `dump_ui`, `logs`, `scene`, `quit` - run on the
main thread between frames, where a `--do` step runs (`src/CosmicShore.Player/ControlServer.cs`).

The port answers tools, never web pages: a request that carries an `Origin` header is refused (a browser adds one to
every cross-site POST, and `do eval` runs code). When `AMOEBIUS_CONTROL_KEY` is set in the player's environment,
every request must also repeat it in the `X-Amoebius-Key` header.

**The hulls, for the Atlas** (2026-12-30). `--export-hulls DIR [--hulls Manta,Dolphin]` opens no window: it builds each
vessel in the prefab container the way the Hangar does (`VesselModelBuilder.TryBuildLive`) and writes its triangles,
normals and materials as JSON (`src/CosmicShore.Player/HullExport.cs`). froglet-tools' `atlas/tools/hulls.py` runs it.

**A host app's warm player** (the Froglet Hub, 2026-12-19). `amoebius://warm?port=N&owner=HWND[&size=WxH]` makes the
launcher start the player `--windowed --hidden --borderless --owner HWND --control-port N`, with no launcher window,
or not at all when the build is not fresh (exit code 3). The launcher honours it only when it was itself started
with a control key in its environment, which a clicked link cannot set (`TestSceneLink.ParseWarm`); the launcher
says it knows the link with the value `Warm` beside its `amoebius://` registration. The player's window is then
owned by the host's window (`HostWindow`, Windows only: in front of the host, hidden with it, no taskbar button,
closed when the host is gone), idles while hidden (a few ticks a second, nothing drawn), and the host drives it over
the control port: `play MODE [I] [P]` opens and starts an arcade card in the running player (through the menu when a
game is on), `window place X,Y,WxH`, `window show`, `window hide`, and `menu` (the game's own
`SceneLoader.ReturnToMainMenu`). `state` reports `arcade`: `idle`, `menu`, `card` or `started`. A hosted player is a
person's, so it never answers the first-run prompts for them. Run on Linux under xvfb (the port's key and Origin
checks, `play`, `menu`, a level switch, the window commands, the idle); the ownership calls are not yet run on Windows.

`cs-mcp` (`src/CosmicShore.Mcp`) wraps it, plus build, test and the Unity isolation check, as an
MCP server, so Claude Code drives the engine with tools: `engine_build`, `engine_test`,
`engine_smoke` (a headless boot that answers PASS/FAIL with every logged problem),
`unity_isolation_check`, `game_start` / `game_stop`, `game_screenshot` (returned as an image),
`game_input`, `game_wait`, `game_find`, `game_hierarchy`, `game_get` / `game_set`, `game_ui_at`,
`game_dump_ui`, `game_logs`, `game_load_scene`. On a server without a display it runs the game
under `xvfb-run`. Connect it with `claude mcp add amoebius -- dotnet run --project
Port/src/CosmicShore.Mcp --` or `claude --mcp-config Port/.mcp.json`; the launcher's CLAUDE page
connects it on its own. `Port/CLAUDE.md` is the agent's guide.

`--session-report PATH` makes the player write a JSON report when it closes or crashes (scenes,
frame-time percentiles, per-marker costs (§11.3b), distinct errors/warnings/exceptions, crash, branch and commit); the
launcher passes one for every play session. Amoebius folds them into **tracks** (`src/Shared/AmoebiusTracks.cs`:
runs, per-scene performance, features, audio, problems grouped across runs) and keeps a task and
bug **board** (`src/Shared/AmoebiusBoard.cs`) that it and its agents suggest items to. Two agent
scopes run in the app: the Amoebius Agent (the game; `Port/` is denied) and milestone sessions
(the engine; the Unity project is denied). The MCP server exposes `amoebius_tracks`, `amoebius_board`
and `amoebius_board_suggest`. Where the engine is going: `docs/ROADMAP.md` and `docs/milestones.json`.

---

## 12. Testing and verification

| Layer | How |
|---|---|
| Engine, content, networking, services, gameplay | `dotnet test tests/CosmicShore.Tests`: ~1,590 tests in about 70 s, no GPU. Includes execution order, Unity's serialization rules, the tracks/board criteria, and `RenderBoundaryTests` (GL only inside `CosmicShore.Render`) |
| The project's own Unity tests | `dotnet test tests/CosmicShore.Tests.Ported`: 352 tests, verbatim |
| File round-trip | `cs-asset roundtrip`: every YAML file parses and writes back byte-identical |
| Loader vs Unity's serializer | `cs-asset serialization-audit`: every YAML key Unity reads, Amoebius reads too, and nothing more (exit 1 otherwise) |
| RPC coverage | The source sync warns `AMOEBIUS001` for any RPC it cannot intercept (0 today) |
| Run data | Every launcher play writes a session report (frame, CPU-per-phase, allocation, GC, audio, problems); Amoebius's tracks compare it with earlier runs |
| Rendering | Scripted windowed runs with screenshots, under xvfb on Linux |
| Shaders on phones | Every shader is translated and compiled by the Khronos GLSL ES reference compiler (`GlslEsTranslationTests`) |
| Fidelity | `--train replay` re-scores a generation Unity already scored and reports the difference |

---

## 13. Known gaps and deliberate differences

| Area | Status |
|---|---|
| Physics | Contacts for dynamic spheres only (the census below); a dynamic body with any other solid shape gets no contacts and a one-time warning. Meshes are the oriented box of their bounds. Since 2026-10-08 a trigger pair needs a Rigidbody on one side, as in Unity (two static triggers stay silent), and the layer collision matrix (with each collider's include/exclude layers) filters trigger pairs as it does contacts. Gravity is not simulated (no live user) |
| Shaders | Material families are reproduced, not Unity's compiled shaders. A new Shader Graph needs a translation in `SceneRenderer` |
| Online services | Local stand-ins: no real UGS accounts, cloud or leaderboards |
| Provenance | No Unity binary is used. Two spots still follow Unity source too closely (TMP SDF text-shader terms, a Voronoi hash from Unity's docs) and are queued for clean rewrites: `docs/LEGAL_REVIEW.md`. Third-party notices: `THIRD_PARTY_NOTICES.md` |
| Animation Rigging, Timeline, VFX Graph | Data only; they do not animate or emit |
| GPU-buffer drawing | `GraphicsBuffer`/`ComputeBuffer` hold their data on the CPU, and `Graphics.RenderMeshPrimitives` (procedural instancing) draws nothing. The renderer is GL 3.3 / GL ES 3.0, so `SystemInfo.maxComputeBufferInputsVertex` is 0, as Unity reports on such a device. The swarm and substrate fauna check that and skip their member "hearts"; their bodies are prism entities, which Amoebius draws. The swarm cell itself (entered through the Cell Selector in Menu_Main) has not been flown in Amoebius yet |
| Rumble | Windows only, through XInput: GLFW has no rumble API, so Linux and macOS players do not rumble, and neither does a PlayStation pad read through DirectInput (Unity drives its HID motors directly). The control port's `state` reports the current pad's motor speeds and rumble count, so the game's haptics are checked without a controller |
| Phones | Android APK builds, but has not been run on a device yet. iOS needs a Mac. Android audio needs `git lfs pull` |
| Platform defines | `CosmicShore.Live` defines `DEVELOPMENT_BUILD` but no `UNITY_STANDALONE`, `UNITY_ANDROID` or `UNITY_IOS`, so game code behind those symbols is compiled out in every Amoebius build. One consequence is deliberate and fail-closed: `IAPManager`'s browser checkout, fenced to `UNITY_STANDALONE` since 2026-10-13 (store policy on phones), declines in Amoebius on every platform. Commerce is switched off in the game anyway. Defining the platform symbols would also switch on `MultiMouseService`, `PaintingShareExporter` and `InputController` paths, so it is a separate decision |
| Branches | `CosmicShore.Live` compiles whatever `Assets/` is checked out. Run the port on the branch it was built for |
| Legacy projects | Data, Game, Cli and Client are kept for their tests; new work goes into Engine, Content, Render or the players |

### 13.1 Physics census (C3, 2026-10-08)

Every runtime use of `Rigidbody` and `OnCollision*` in `Assets/_Scripts`, and the contact behaviour it needs. Only the Astro League ball needs a contact; it is a sphere with bounciness 1 (Maximum) and zero friction (Minimum) hitting spheres, boxes and one capsule, so the contact pass covers it and **no physics library is bound** (ARCHITECTURE_REVIEW E13: BepuPhysics v2 only if mesh contacts or PhysX-like friction are ever needed).

| Script | Use | Contact it needs |
|---|---|---|
| `AstroLeagueBall` | Dynamic body on the server; `OnCollisionEnter/Stay` (contact point, normal, collider); runtime PhysicsMaterial; `excludeLayers` TrailBlocks; `AddTorque` | Sphere vs solid hulls (sphere, rotated box, Rhino's capsule; all kinematic) and vs other balls; restitution, no friction; callbacks after the solve. Court walls are analytic (`AstroLeagueBoundary`), goals poll positions |
| `MantaBomb` | `OnTriggerEnter` on the carrier root | Trigger messages routed to the attached Rigidbody's GameObject |
| `ShapeCollisionTrigger`, `SpawnableShapeBase` | Kinematic carrier + trigger sphere | Trigger only |
| `FullAutoBlockShootActionExecutor`, projectile prefabs | `isKinematic` toggles on trigger carriers moved by script | Trigger only |
| `VesselImpactor`, `ScarabCavitationBlast` | Collider partition by owning Rigidbody | None |
| `PrismOctahedronShield`, `PrismStellatedOctahedronShield`, `PrismStateManager` | `mass` written | None (never read) |
| `ProjectileDetonatorSO` | Zeroes velocities | None |
| `ShipAudioController` | `(Rigidbody)null` to FMOD | None |
| `SkimmerForcefieldCracklePrismEffectSO` | `Collider.ClosestPoint` | Closest point on a rotated box |

Firework and AxeBubble carry solid gravity bodies but nothing references them.
