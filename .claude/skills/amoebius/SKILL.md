---
name: amoebius
description: Work on Amoebius (the Cosmic Shore .NET port under Port/) - build it, run the real game, see it, drive it and inspect it live through the engine's MCP tools or control port. Use for anything under Port/, for "run the game in our engine", "take a screenshot of the port", "why does the port show X", or to check an Assets/_Scripts change in the engine without Unity.
---

# Amoebius

**Read `Port/CLAUDE.md` first.** It holds the map, the loop and the pitfalls; this skill is the
checklist.

**Status: Amoebius stays** (decided 2026-10-19, `Docs/TOOLING_DECISIONS.md` §6): a long-term goal of Froglet's own
engine, focused solely on the game; Shombith drives it. Do not ask whether it helped. The Vessel Studio is not part of
the engine.

1. **Tools.** If `mcp__amoebius__*` tools are available, use them. If not, either connect
   them (`claude mcp add amoebius -- dotnet run --project Port/src/CosmicShore.Mcp --`, or
   start with `--mcp-config Port/.mcp.json`) or use the control port with curl
   (`Port/CLAUDE.md` § The loop).
2. **Build before you run.** `engine_build` after every C# edit, in `Port/src` or in
   `Assets/_Scripts` (the engine compiles the game's own source live).
3. **See it, don't assume it.** `game_start`, then `game_screenshot` after every action that
   should change the screen. Coordinates are screenshot pixels from the top-left. Wait
   (`game_wait`) a few frames after input; under xvfb the game runs at a few frames per second.
4. **Start from Amoebius's memory.** `amoebius_tracks` has every recorded run's problems, performance
   and audio; `amoebius_board` the open bugs and tasks. Suggest what you find but won't fix now with
   `amoebius_board_suggest`, always with a `criterion`: the check that will prove it done. A card's
   "done when" is its acceptance test: run it and show the result before calling the work done.
5. **Multiplayer is UGS only.** START ONLINE (`game_start` `online: true`) signs in to the game's LIVE
   UGS project and plays through UGS Lobby and Relay, as the Unity build does; START is offline. There
   is no LAN play, local server or multi-player harness any more, so only start an online game when the
   owner asks. Engine-side work is tested against stand-ins (`UgsMultiplayerTests`, `NetStackTests`).
   `Docs/MULTIPLAYER_START_HERE.md` first, then `Port/docs/MULTIPLAYER.md` §6.10.
6. **Inspect, don't guess.** `game_find` / `game_hierarchy` to locate objects, `game_get` to read
   live fields, `game_ui_at X,Y` for "what is that on screen", `game_dump_ui` for layout and
   anchors, `game_logs` for errors.
7. **Data, models and editor tools without Unity.** `asset_datasets` / `asset_dataset` read the
   ScriptableObject data sets (fields with Unity's labels, ranges, enums, references, stale keys);
   change one with `cs-asset set <file> &<fileId> <path> <value>`. `asset_model` and
   `asset_model_preview` show an FBX as Unity imports it, with a picture. `asset_froglet_tools`
   lists the FrogletTools with their source - read a tool's source before doing its job. Scene and
   hierarchy edits go through `cs-asset` (create, add, delete, overrides, apply), never by hand.
8. **Fix in the right place.** Engine gaps in `Port/src`; gameplay bugs in `Assets/_Scripts` on a
   separate Unity PR. Never edit `obj/live-src` (it is regenerated); errors there already name the
   original `Assets/` file and line. Treat a `AMOEBIUS001` warning (an RPC Amoebius cannot intercept)
   as a bug.
9. **Before committing**: `engine_test`, then `unity_isolation_check` - the port must not change
   anything Unity reads. `game_stop` when done.
10. **UI bugs: test at the user's size, not the reference size.** The launcher opens the game at
   1600x900, and windows get resized. At 1920x1080 (the canvases' reference resolution) the scale
   factor is exactly 1, so scale- and resize-dependent layout bugs disappear. Reproduce at
   `game_start` size 1600x900, then `resize 1280x720` through the control port, before you call a
   menu correct. Three traps cost a whole session (2026-10-13):
   - **Unity saves DRIVEN RectTransform values as zero.** A slider's fill anchors, a scroll bar's
     handle and a layout child's size read 0 in the scene YAML. The component that drives them
     must run, or the bar draws empty. An all-zero rect in a scene usually means "driven", not
     "broken data".
   - **Never write a RectTransform's `localPosition` before it has its real parent.** The setter
     back-solves `anchoredPosition` against the current parent rect, and a zero rect bakes the
     anchor point into it. Stretched children then sit off their anchors (cloned cards).
   - **Copy uGUI semantics, not approximations.** The old ScrollRect said vertical position 0 was
     the top; Unity's 0 is the bottom, and the game relies on that (`verticalNormalizedPosition = 0`
     means scroll a log to the newest line). When a component misbehaves, port Unity's rule for
     rule (ugui 2.0), then fix the tests that pinned the approximation.
   Drive scrolling with `game_input` `scroll X,Y N` (wheel notches) and `drag X,Y X,Y F`.

11. **Multiplayer runs two games, online, with the owner's go-ahead.** Give each its own `profile`
   (each is its own UGS player) and `online: true`; both sign in to UGS and meet in its Lobby. In
   Menu_Main: ARCADE, the party panel's "+", then Invite (accept it in the other game's REQUESTS) or Join
   on the row. Both press START GAME; the match begins when every player presses the HUD's GO (the
   ReadyButton) - a GO that stays on screen is waiting for a press. Check replication with
   `get "Manta(Clone)" NetworkObject OwnerClientId` and `Transform position` on both games (`get` prints
   every match). Stop a stray game by PID (`pgrep -x CosmicShore`), never `pkill -f 'CosmicShore ...'`:
   the pattern also matches the shell running your command, so it kills that shell too.

12. **Traps from the UGS-online session (2026-10-14).**
   - **Amoebius.exe and the game update separately.** START pulls and builds the GAME from the branch;
     the launcher itself only changes through its own UPDATE (rail badge, or SETTINGS > ABOUT > CHECK /
     INSTALL). A launcher feature you just pushed is invisible to a user who only pressed START: tell them
     to update Amoebius, and read the PLAY page's own buttons in their screenshot to see which build they run.
   - **A file the player window uses must also be linked into `CosmicShore.Mobile.csproj`.** The phone build
     compiles the shared player sources by link; `MobileLinkTests` fails when one is missing (it caught
     `XInputRumble.cs` and `PlayerDiagnostics.cs`). Add the `<Compile Include=... Link=...>` with the file.
   - **Launcher screenshots under xvfb show a tooltip** wherever the pointer sits (the screen's centre).
     Use a virtual screen much larger than the window (`xvfb-run -s "-screen 0 3400x2200x24"`) so the
     pointer is off it.
   - **Never assume the user's workspace path.** `%LOCALAPPDATA%\Amoebius\workspace` is only the default;
     BESIDE MY CLONE puts it next to their clone. Prefer a launcher button over hand-run PowerShell.
   - **F3 is Amoebius's diagnostics overlay** (`PlayerDiagnostics.cs`, ARCHITECTURE §11.3): read it in a
     user's screenshot for fps, sign-in, lobby and ping before guessing. The game's own top-left panel (F7)
     used to report 60 fps while the game ran at 5-9. Since 2026-10-14 both read one clock
     (`FrameTimingManager`) and agree within a few percent in a normal run. In a scripted (`--frames`) run
     F7's FPS and Frame Time still read the fixed 1/60 step, on purpose (item 13); F3 reads the real frame.

13. **Traps from the frame-timing session (2026-10-14).**
   - **The cloud container has no .NET.** `curl -sSL https://dot.net/v1/dotnet-install.sh | bash -s --
     --channel 10.0 --install-dir /opt/dotnet`, then `PATH=/opt/dotnet:$PATH`. The built `CosmicShore`
     apphost also needs `DOTNET_ROOT=/opt/dotnet`, or it exits 131 with "You must install .NET".
   - **A scripted run (`--frames`) fixes every game clock at 1/60 s.** `Time.unscaledDeltaTime`,
     `Time.time` and `realtimeSinceStartup` all advance by the step, so judge fps from a normal run (control
     port, no `--frames`). `FrameTimingManager` is the API that measures the real frame in both kinds of run.
   - **F3's frame figures average its last 240 frames.** At 3 fps that is 80 seconds, so after a scene
     change it still mixes in the previous scene. Before comparing F3 with anything, `wait` 240+ frames in
     the scene.
   - **Never link a `CosmicShore.Player` source file into `CosmicShore.Tests`.** The tests' namespace
     is `CosmicShore.Tests`, so a linked file that declares `namespace CosmicShore.Player` makes `Player`
     resolve to that namespace instead of the game's `Player` type. Six existing test files then fail
     with CS0118 ("'Player' is a namespace but is used like a type"). To test player logic, move the part
     you need into the engine (`FrameTimingWindow` went to `Engine/Rendering/`), where the tests already
     reach it. Linking into `CosmicShore.Mobile` is fine: the phone build has no such type.

14. **Traps from the style-B menu branch (2026-10-19, `claude/new-session-76hnyc`).**
   - **One live-compile error can hide the rest.** The perf-daily `amoebius` job reported exactly ONE error
     (`KitSelectableBase.DoStateTransition(SelectionState, bool)`: no method to override). That is a
     declaration error, and with it present Roslyn never reported the method-body errors behind it. Fixing it
     surfaced 15 more: 9 from this branch's UI code and 6 already red on bleeding-edge. So never estimate the
     size of an Amoebius break from the first CI run. Build locally until 0 errors.
   - **A/B the live compile against bleeding-edge before calling an error yours.** `git worktree add --detach
     <scratch> origin/bleeding-edge`, then build the player there too. Six errors (`NativeParallelHashMap.Capacity`,
     `RenderParams.camera`, `Graphics.RenderMesh`, `Mesh.bindposeCount`) were the base's own.
   - **The fix is a stand-in with Unity's exact signature, never a game edit.** Match Unity's member as declared
     (`DoStateTransition(SelectionState state, bool instant)`, `GetPreferredValues(string, float, float)`), and
     keep any old overload as a non-virtual forwarder so existing callers still bind.
   - **Inserting a stand-in above a member steals that member's `///` doc.** Two insertions did this (`Canvas`,
     `Mesh.bindposes`). Put new members AFTER the neighbour, and run the ship doubled-`<summary>` scan.
   - **Engine tests that read the game's scenes go red when a UI redesign lands.** `ContentSceneTests
     .MenuMainInstantiatesItsUiTree` asserted an `AvatarStrip` override the redesign deleted. Repoint it at an
     override that still exists, and pick one whose value differs from the prefab's own (a same-value override
     proves nothing).

15. **Traps from the cell-environment bake session (2026-10-21, `cece/relaxed-hopper-ns2hdu`).**
   - **A scripted run's game clock is synthetic.** With `--frames`, `Time.realtimeSinceStartup` also steps at 1/60 s, so
     two runs of different real cost print identical timestamps. Time real work with `System.Diagnostics.Stopwatch` in
     temporary marks, and compare FRAME numbers, not seconds.
   - **`--scene Menu_Main` skips Bootstrap, and the world build dies after its first clone batch**: the theme manager
     is not injected, so the first prism's colour lookup throws and ends the lay (Garland lays 2,048 of 4,259). Count
     what really laid with `get Environment/Cell/<Spawnable> Transform childCount` before reading anything from such a
     run (team task T-20261021-aa08).
   - **`pkill -f '<pattern>'` kills your own shell** when the pattern also appears in the bash command line that runs
     it, and every command after it in that call silently never runs. Stop the player with the control port's `quit`,
     or `pkill -f` a pattern only the player's own command line contains (`net10.0/CosmicShore`).
   - **`Resources.Load<TextAsset>` returned null for `.bytes` until 2026-10-21**: `ContentRuntime.LoadResource` had no
     text-asset case. A game feature that ships data in `Resources/` as text or bytes is worth one boot to confirm
     Amoebius finds it; the miss reads as "the feature quietly falls back".

16. **Traps from the Settings > REGION session (2026-11-12, `claude/ecstatic-curie-fjt6ep`).**
   - **A game file that opens a NEW `Unity.Services.*` namespace breaks the live compile unless the sync maps it.**
     `SyncUnitySources.targets` rewrites only the namespaces in its table; `using Unity.Services.Relay;` and
     `Unity.Services.Qos` were not there, so `RelayRegionProbe.cs` failed with CS0234 "'Services' does not exist in
     'Unity'". The fix is a map row plus a stand-in with Unity's shape (`Services/RelayQosSdk.cs`), in its own
     Port-only commit. A sub-namespace (`.Models`) follows its root's row by itself.
   - **When the live build is already red, compare error SETS, not exit codes.** `grep "error CS" | sed 's/ \[.*//'
     | sort -u` before and after: identical sets mean the change adds nothing. Then remove the new map rows and build
     again to prove the comparison can fail (here it named `RelayRegionProbe.cs` twice).
17. **Traps from the catch-up session (2026-11-05, `claude/dazzling-einstein-gnr5iw`).**
   - **The live compile had been red on bleeding-edge since about Oct 29** (77 errors there, 72 on this branch, behind 3
     declaration errors that hid the rest). The gaps were Unity members newer game code calls: batched queries
     (`SpherecastCommand`, `OverlapCapsuleCommand`, `QueryParameters`, `ColliderHit`), IMGUI (`Event`, `GUILayout`
     scroll views / text fields / sliders / size options, `GUIStyle` from a string), immediate-mode `GL`,
     `Mesh.CombineMeshes`, ranged `SetColors` / `SetIndices`, `Gradient.mode`, `Application.exitCancellationToken`,
     netcode metrics switches and `OnInstantiated`, TMP `alpha` / `isTextObjectScaleStatic` / `TMP_UpdateManager`,
     `Graphic.s_WhiteTexture`, Game Center / Play Games sign-in. Fill them as engine members, never by moving game files
     out of the sync (moving the 15 failing files cascaded into the arcade screens within 8 rounds).
   - **An engine type named like a Silk.NET type collides in the renderer.** `CosmicShore.Engine.GL` made every `GL` in
     `CosmicShore.Render`, `.Player`, `.Client` and `.Launcher` ambiguous; each has `GlobalUsings.Gl.cs` pinning
     `GL` to Silk.NET's binding.
   - **Clean world pictures from the menu**: `set UI_Refactored Canvas enabled false` hides the menu UI, and
     `set Camera Transform position (x,y,z)` / `eulerAngles (p,y,0)` plus `Camera Camera farClipPlane 6000` frame the cell
     from anywhere (the menu camera holds still once its intro ends).
   - **Maelstrom's launch panel waits for others**: `do arcade start` does not reach it; drive another mode.

17. **Traps from the weeks-red compile (2026-11-13, `claude/great-pascal-gelycr`).**
   - **CI's error count is a floor, not the size.** The parity build listed 6 errors (four missing types); adding
     them surfaced 103 more in 29 game files, all hidden behind the declaration errors (item 14). Budget for the
     full set and build locally until 0.
   - **A look-alike named like a renderer type collides in the renderer.** `UnityEngine.GL` (debug lines) became
     `CosmicShore.Engine.GL`, and every Render, Client and Player file that imports both namespaces hit CS0104 against
     Silk's `GL`. The fix is one project-level alias, `<Using Include="Silk.NET.OpenGL.GL" Alias="GL" />` in those
     csprojs (Mobile too), not a rename of either type.
   - **Two Unity namespaces mapped onto one port namespace leak names Unity keeps apart.** Unity.Netcode and
     Unity.Services.Multiplayer both map to `CosmicShore.Engine.Networking`, so a file importing only Netcode also
     saw Multiplayer's `IPlayer` and clashed with the game's (`AnalyticsServiceFacade`). The sync adds a
     `using IPlayer = global::CosmicShore.Gameplay.IPlayer;` alias for exactly that shape (`SyncUnitySources.targets`).
   - **An engine type that returns a JobHandle or NativeArray lives in Compat** (those are Compat types), in
     `namespace CosmicShore.Engine`, beside `Jobs/TransformJobs.cs`: `Jobs/PhysicsCommands.cs`
     (SpherecastCommand, OverlapCapsuleCommand), `Collections/TexturePixelData.cs` (`Texture2D.GetPixelData`).
   - **Once the build is green, the content tests report game-data drift, not engine bugs.** Read each failure's
     asset history before touching the test: `UnreliableDeltasPrefabTests.NoVessel_OptsIn` failed because 17 vessel
     prefabs opted in on 2026-11-01 and 6 did not. That is a question for the multiplayer owner, not a test to flip.

18. **Traps from the Unity look-parity session (2026-12-21, `claude/project-thread-bsxmt3`).**
   - **Match the quality preset before judging a look** (`Port/CLAUDE.md` § Things that bite): a fresh profile under
     xvfb lands on Low, and Low looks like a broken renderer. Then `--check-shaders` (82 of 82 linked after the fix):
     a GLSL port that takes fewer arguments than its HLSL draws nothing, with no error in a normal run.
     `ShaderGraphCompilerTests.EveryCustomFunctionCall_PassesAsManyArgumentsAsItsGlslPortTakes` pins the count.
   - **TextMesh Pro measures an auto-sized text's preferred width at `fontSizeMax`, and every setter marks the layout
     dirty.** A port that measured at the shrunk size and never re-laid out drew titles and chips in layout groups
     small (the arcade's "Explore games", GAMES: ALL, the Toy Box's activity line). Copy TMP's rule, not a guess.
   - **A script's `Shader` field needs its own importer** (`Assets.Importers[typeof(Shader)]`). Without one it loads
     null with no error and the feature quietly falls back: the Ark's converter room vanished behind the combine.
   - **An always-present script Gamepad turns every `Gamepad.current` check into pad hints** (LT, A, "Right stick to
     turn") where Unity on a PC shows keys. `InputScript` adds the pad only when a step drives it.
   - **Unity frames come from the owner's PC through computer use** on the Unity editor only (Game view maximized,
     Play mode), never their files. Their Unity checkout can be far behind `bleeding-edge`: a different card order,
     arcade list or Skim card is content, not the engine. Compare commits before calling a difference a port bug.
   - **`play MODE` without an intensity takes the card's own.** From I2 a hull starts at level 5 in the game's
     element, which lights that slot on the HUD; pass the intensity the Unity run used (`play SkimRace 1`).

Report what you saw (attach the screenshot path) and what you verified; say plainly if a check
did not run.
