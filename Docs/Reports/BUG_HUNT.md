# Bug Hunt — where it stands (2026-12-27)

**Owner:** Yash. **Branch:** fixes land on `Ys-bleeding-edge` first and reach `bleeding-edge` with each merge.
**Board:** [Team Bug Board](https://claude.ai/artifact/5zNw9wDjMrxvZVjGD7KBno). Mechanism: `Docs/DIAGNOSTICS.md` § "The Bug Ledger".

## 1. In one minute

- **Seven machines send errors from Unity**, each to its own `bugledger/<user>` branch: Garrett (`gradi`), Shombith,
  Andrew (`owner`), jtgjones (`mrglo`), Yash (`yskha`), Caleb (`belac`), Will (`will`), and since 2026-12-01 `ashle`.
- **Ledger on 2026-11-22 (by hand; 2026-11-21 20:37 UTC): 380 open, 40 being checked after a fix** (420 issues;
  the Team Bug Board was mirrored with it). **Later that day: 379 open, 42 being checked** (421: one new issue,
  fixed, and the Rider folder error on Yash's machine; section 3). Yash asked for
  the two errors new since the 11-21 sweep, then every open one on his machine (81), then the other machines' (208
  seen since 10-21, 53 of them naming a game script outside the multiplayer folders). Five were code and are fixed
  (section 3), one was already fixed and is now marked, one is a missing backend deploy (the `launch-flags` Cloud
  Code script answers 404 "Script could not be found" at sign-in, E-930ca435ca; the script is in
  `Tools/UGS/CloudCode/`, the game keeps the default flags, Shombith deploys). Two bugs in the multiplayer folders
  went to the multiplayer session, which fixed one and found the other already fixed (section 3). The rest have no fix to make in game code: section 4 says why by group.
- **Daily sweep, 2026-11-22 04:00 UTC (205 branches): 378 open, 43 being checked after a fix** (421 issues). Six
  issues were seen since the last report. Two were code and are fixed (`1424652888`, section 3): the dropped vessel
  and domain picks on Andrew's machine (E-908f18b36f, E-853e9f9090), which with E-31b2135ed2 came from one play run
  where the return to the menu was requested twice. Three are the Unity editor's own account sign-in on Caleb's and
  Andrew's machines, in package code with no project frame (the services gateway token E-fffbda0c5b, the Unity AI
  assistant's token refresh E-742744315c, Vivox's editor API answering 401 E-8e979cd5be): signing in to the Unity
  Hub again is the remedy, nothing to fix in the game. One is the Multiplayer Tools package's `Ngo1Adapter`
  (E-46ca22c3ef, already listed in section 2). The `launch-flags` 404 and the `weekly_challenge` board fired again
  on Andrew's machine (Shombith's backend, unchanged). No new phone session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-11-23 03:57 UTC (205 branches): 386 open, 39 being checked after a fix** (425 issues).
  Seventeen issues were seen since the 11-22 sweep, all on Yash's machine or shared with it; eight are new to this
  report. None is a fault in game code, so nothing was fixed. New: the client's Netcode scene-sync errors from one
  multiplayer test at 13:09 UTC ("NetworkPrefab hash was not found! In-Scene placed NetworkObject soft
  synchronization failure" E-00c68d60ca, with the `[Cell]` and `[Game]` NonAuthorityLocalSpawn lines E-7f1752921e
  and E-e301146740): recorded for the multiplayer work, not edited here. Two are an edit-mode test's own expected
  errors (`OfflineSessionTests.Case7_StartHostThrows`, "StartHost threw: port in use" E-d369a5da76 and E-e6f444fe2c),
  logged because the test was run through the Unity CLI's eval and not the test runner. One is the Unity CLI
  package's `quit` command calling DontDestroyOnLoad in edit mode (E-5298b5f813, package code, no project frame).
  Two more are Claude's editor commands timing out or losing the connection (`/api/exec` E-8909c619e5, E-49e7cdae67,
  beside the listed E-e5bc8c31c5 and E-270a8af1ef). Seen again, unchanged: the Relay drop group (E-e5ff2abb8c,
  E-e6054bc064, E-fda866d511, DTLS E-afa8c57ab8; multiplayer), the `weekly_challenge` board and the `launch-flags`
  404 (E-c8e2f49696, E-930ca435ca; Shombith's backend) and the Rider folder on Yash's machine (E-15034bdc73, 52
  sightings; Preferences > External Tools). No new phone session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-11-24 03:57 UTC (206 branches): 390 open, 30 being checked after a fix** (420 issues).
  Seventeen issues were seen since the 11-23 sweep. Two were code and are fixed (section 3): the Jacks net drawing
  into a destroyed renderer on Garrett's machine (E-720d217e81, 705 sightings in 19 s) and the mode smoke test started
  while the editor was playing on Yash's machine (E-ca266cef07). The sweep's compile also found that
  `Ys-bleeding-edge` did not compile since `f2e457b577` (a missing `using` in `GrizzlyTimeController.Ruins.cs`, on
  no ledger branch); fixed in `2a3e56faac`. Recorded for the multiplayer work, not edited here: "Received error
  message from Relay: not connected" (E-5fa838820d, 811 sightings, four machines), the Lobby rate limit
  (E-4559c252c9), the pre-instantiated `StatsManager` NetworkObject at the offline host's start (E-8186f3205f), the
  session singleton (E-81100c14a5), and a remembered domain pick dropped when the config opens from a lobby change
  before the local Player is resolved (E-9befe1d612, Garrett's and Andrew's machines; the line numbers match today's
  file, so `1424652888` does not cover this path). Needs a capture: "Projectile already released!" (E-fc9c4c779c,
  three sightings since September, the stack names no caller). Not code, unchanged: Vivox and the 403s
  (E-ca127debd0, E-33876f4909, E-ae8d2e4fa2), the services core cancel (E-3e9077e16b), the `launch-flags` 404 and
  the `weekly_challenge` board (E-930ca435ca, E-c8e2f49696; Shombith's backend), Claude's editor commands timing out
  (E-e5bc8c31c5, E-8909c619e5) and the Rider folder on Yash's machine (E-15034bdc73, seen again at 01:09 UTC after
  the 11-22 setting change, one regression counted). The phone report lists one session, from 2026-11-02 on an old
  build (warnings only: the `Boost Amount` FMOD parameter, Charles's content); `check_gamelist_scenes.py` is clean.
  The `/ship` gates fail on `Ys-bleeding-edge` in files no fix here touched: `doc_summaries` (`VoyageRun.cs:1114`),
  `colour_trace` (`Scoreboard.cs:1127`, `Color.gray`), `maelstrom_tiers` (two cards), and generator drift in
  `author_harvest_assets.py`, `author_tandava_assets.py`, `author_tandava_severing_assets.py`; `author_shatterplane_assets.py`
  has an f-string that the sweep machine's Python rejects.
- **Daily sweep, 2026-11-25 03:58 UTC (198 branches): 412 open, 16 being checked after a fix** (428 issues).
  Thirty-seven issues were seen since the 11-24 sweep. Two were code and are fixed (section 3): the Hangar upgrades
  page throwing on a balance change on Shombith's machine (E-111d87fec0), and the mode smoke test again
  (E-ca266cef07): it fired at 22:06 UTC on Yash's machine with the 11-24 fix in the checkout (the stack names the
  fixed file's line), so that fix did not hold and `RunNext` now checks too. **One event produced 21 new issues and
  about 4.4 million sightings on Yash's machine**: the ledger's own trail says the editor reloaded its scripts
  while in Play mode at 22:33:32 UTC ("editor load: play=True"), and for the 63 minutes that play run went on every
  `Update` whose state lives in a non-serialized field threw a NullReferenceException each frame: `PosterDrift`
  (E-ed4206b1f4, 2.4 million), `CrystalFlipWave` (E-f46b6735b2, E-d9571a18d3), `VesselAnimation` (E-ca61559adc),
  `KitAmbient` (E-f127d8f532), `CapsuleMembrane` (E-0c630aed25), `CustomCameraController` (E-194a50b4a5),
  `PosterExit` (E-5fa83423d7), `InputController` (E-99c4b7a2b9), `BootStepBar` (E-c91d0cf94f), Unity's own
  `AnalyticsContainer` (E-36f32a651e, E-b8f21a782f), then `ChargeSeamWalker` (E-30296bfbc7), `ElementalBarsView`
  (E-670a324288), the rigging bind "Transform 'BoneA3' is not a child of the Animator hierarchy" (E-d451263fb3)
  and seven Netcode teardown errors when Play ended (E-8b349e9b84, E-ea423dc7e2, E-6821a96b89, E-d25fe6be93,
  E-207c4fcf7a, E-34127459e3, E-f7eea0fbbd). None of these is a fault in the script named: package code threw
  beside them. `PlayModeReloadGuard` holds the reload lock for the whole of Play mode and should have prevented
  this; what got past it is not captured (the `/api/exec` 60 s timeout E-8909c619e5 fired in the same minute, so a
  command sent to the editor by a Claude session is the first suspect). Needs that run's `Editor.log`; left open,
  nothing silenced. Seen again, unchanged: the Relay drop group (E-0a098d80df, E-4d0d17e44b, E-e5ff2abb8c,
  E-e6054bc064, E-fda866d511; multiplayer), the `launch-flags` 404 (E-930ca435ca, six machines; Shombith's
  backend), Vivox and its 403s (E-ca127debd0, E-ae8d2e4fa2, E-33876f4909), the services core cancel and closed
  socket (E-3e9077e16b, E-fdf6dcdfc7) and Claude's editor commands timing out (E-8909c619e5, E-e5bc8c31c5). No new
  phone session; `check_gamelist_scenes.py` is clean. The `/ship` gates still fail on `Ys-bleeding-edge` in files
  no fix here touched: `doc_summaries` (`VoyageRun.cs:1114`), `maelstrom_tiers` (two cards), `colour_grade.json`
  stale, and generator drift in `author_harvest_assets.py`, `author_tandava_assets.py`,
  `author_tandava_severing_assets.py`.
- **Daily sweep, 2026-11-26 (200 branches): 414 open, 9 being checked after a fix** (423 issues). Twenty-four
  issues were seen since the 11-25 sweep; five are new. None needed a new code fix. Two were already fixed and
  are now marked (section 3): the boid turning toward a zero rotation (Quaternion.Lerp assertion at `Boid.cs:1132`,
  E-73d2a1057f, Yash's machine 15:27 UTC, fixed in `2f8c9d7c55` 24 minutes later; today's line is 1136) and the
  crystal-explode RPC sent with no session (E-b616bf230d, the stack is the file before `e56a9f1d5d`; marked for
  Yash's, Garrett's and Andrew's branches). New and not game faults: `SceneLoader.ReturnToMainMenu` called from a
  Unity CLI eval in edit mode (NullReferenceException at `SceneLoader.cs:593`, E-14118549ba: a runtime call made
  outside Play, no game path), and `OfflineSessionTests.Case7`'s expected "StartHost threw: port in use" run through
  the CLI's eval again (E-ba3a604f7b, with E-6f8a396c25). The gyroid seed-handoff check fired again on Andrew's
  machine (E-faa24ff5b6, 22.04u, Garrett's ecology): `verify_gyroid_octagon_tables.py` passes on today's tables
  ("chirality-clean", worst self-centre 0.01u), so the tables are not the cause; it needs a capture of the colony.
  Seen again, unchanged: the Relay drop group (E-ced2f8d740, E-e5ff2abb8c, E-e6054bc064) and the client scene-sync
  errors (E-00c68d60ca, E-7f1752921e, E-e301146740; multiplayer), the `launch-flags` 404 (E-930ca435ca, seven
  machines; Shombith's backend), the Unity account sign-in on Caleb's and Andrew's machines (E-fffbda0c5b,
  E-742744315c, E-8e979cd5be), Vivox and the 403s (E-ca127debd0, E-33876f4909, E-ae8d2e4fa2), Claude's editor
  commands (E-8909c619e5, E-e5bc8c31c5, E-fa89fca07b), the profiler buffer assertion (E-ffb0263d28) and the Rider
  folder on Yash's machine (E-15034bdc73, 20:50 UTC). No new phone session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-11-27 03:58 UTC (204 branches): 414 open, 9 being checked after a fix** (423 issues, the same
  as 11-26). Four issues were seen since the 11-26 sweep, none new and none a fault in game code, so nothing was
  fixed: Vivox's empty server and its 403s on Garrett's, jtgjones's, Will's and Yash's machines (E-ca127debd0,
  E-33876f4909, E-ae8d2e4fa2) and the `launch-flags` Cloud Code 404 at sign-in (E-930ca435ca, seven machines,
  22:28 UTC; Shombith's backend deploy). No new phone session (the report still lists the 2026-11-02 one);
  `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-11-28 (203 branches): 414 open, 9 being checked after a fix** (424 issues). One issue is new
  and was already fixed, now marked (section 3): the offline boot calling `FindAnyObjectByType` off the main thread
  after the 5 s data-init timeout (E-07a99d5bfe, Yash's machine, 2026-11-26 21:34 UTC, reached his branch after the
  11-27 sweep; fixed in `23dd974a86` on `Ys-bleeding-edge`, not yet in `bleeding-edge`). One more was seen since the
  11-27 sweep and it is not a fault in game code: the `launch-flags`
  Cloud Code 404 at sign-in (E-930ca435ca, seven machines, last on Caleb's at 18:29 UTC; Shombith's backend deploy).
  One issue moved from being checked back to open: the Rider folder on Yash's machine (E-15034bdc73, a sighting at
  01:07 UTC on 11-27 that reached his ledger branch after that day's sweep; Preferences > External Tools, not code).
  No new phone session (the report still lists the 2026-11-02 one); `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-11-29 03:57 UTC (204 branches): 415 open, 9 being checked after a fix** (424 issues). Ten
  issues were seen since the 11-28 sweep. Two were code and are fixed on `Ys-bleeding-edge` (section 3): an
  "Out of memory" in the Voyage chart line's dash walk on Shombith's machine (E-3c78325323, `c503160f16`, marked),
  and `Cell0_RetiringWorld` left behind when Play mode ends, on Shombith's Voyage runs at 21:20 UTC with a checkout
  that already had `d391dc761d`, so that fix did not hold for leaving Play mode (E-c703a8f80b, `60a65a11e7`; left
  open, its text is shared with other causes, section 2). To fix the chart line the sweep merged `bleeding-edge`
  into `Ys-bleeding-edge` (132 commits, clean; `c0c1630da2`). New and not game code: the Wire websocket closed by
  the remote host on Andrew's machine (E-d08bb54dff, services package). Seen again, unchanged: the Relay drop group
  and DTLS handshake (E-e5ff2abb8c, E-e6054bc064, E-fda866d511, E-afa8c57ab8; multiplayer), the services core
  cancel and closed socket (E-3e9077e16b, E-fdf6dcdfc7) and the `launch-flags` Cloud Code 404 (E-930ca435ca;
  Shombith's backend). No new phone session; `check_gamelist_scenes.py` is clean. The `/ship` gates still fail on
  files no fix touched: `doc_summaries` (`VoyageEdgeGr…`, from `bleeding-edge`), `maelstrom_tiers`, generator drift
  (harvest, tandava, tandava severing), `author_shatterplane_assets.py`'s f-string, and numpy missing on the sweep
  machine.
- **Daily sweep, 2026-11-30 (206 branches): 415 open, 9 being checked after a fix** (424 issues, the same as
  11-29). Two issues were seen since the 11-29 sweep, neither a fault in game code, so nothing was fixed. Vivox's editor
  API client failing a DNS lookup, "Cannot resolve destination host" (E-16885c8baa, on Yash's machine since 11-06,
  now on Shombith's at 2026-11-29 20:05 UTC; package code, no project frame, the machine's network). Seen again: the
  `launch-flags` Cloud Code 404 at sign-in (E-930ca435ca, seven machines, last 23:11 UTC; Shombith's backend deploy).
  No new phone session (the report still lists the 2026-11-02 one); `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-01 (212 branches): 306 open, 117 being checked after a fix** (423 issues). The drop from
  415 open is Yash's work on 11-30 (section 3, 2026-12-01): the ledger's noise cut and eval filter (`2db822d8a2`,
  `77ec1853a2`, `d656cbf966`) and five fixes, 111 issues marked. Fourteen issues were seen since the 11-30 sweep; four
  are new to this report and none is a fault in game code, so nothing was fixed. Vivox "initialization failed" with a
  NullReferenceException inside the package, called from `FactionChatService.cs:50` (E-af714de326, Garrett's and
  Will's machines) and the services gateway token's empty answer (E-b617cede11, Andrew's) are in the backend hand-off
  to Shombith (`H-20261201-backend-09cf9c`). "Failed to establish connection with the Relay server (server didn't
  answer any BIND message)" (E-ced2f8d740, four machines, last 11-30 05:39 UTC) is for the multiplayer work. URP's
  global settings calling `AssetDatabase.SaveAssetIfDirty` during an asset import (E-13dedc42f7, Andrew's machine,
  11-30 04:01 UTC, edit mode) has no project frame: Unity's render pipeline package, not code. Seen again, unchanged:
  Vivox's empty server and the 403s (E-ca127debd0, E-33876f4909, E-ae8d2e4fa2), the services core cancel and closed
  socket (E-3e9077e16b, E-fdf6dcdfc7), the Relay drop pair (E-e5ff2abb8c, E-e6054bc064), the `launch-flags` 404 and
  the `weekly_challenge` board (E-930ca435ca, E-c8e2f49696; Shombith's backend). "Projectile already released!"
  (E-fc9c4c779c) is being checked against `1ad3e1bd8a`. No new phone session (the report still lists the 2026-11-02
  one); `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-02 (232 branches): 304 open, 119 being checked after a fix** (423 issues). Five issues were
  seen since the 12-01 sweep; none is a fault in game code, so nothing was fixed. New to this report: "Blender could
  not be found" (E-fd64b43840, Andrew's machine since 10-26, and on a second machine on 12-01, at editor load): Unity imports
  `Assets/_Models/shield1.blend` through Blender, which those machines do not have installed (the file is old, is
  referenced by no prefab or scene, and Amoebius's asset-tool tests read it). Machine environment: install Blender, or
  the asset's owner moves it out of `Assets/` or converts it to FBX. Seen again, unchanged: Vivox's empty server, its
  403s and the initialization NullReferenceException (E-ca127debd0, E-ae8d2e4fa2, E-af714de326; backend hand-off
  `H-20261201-backend-09cf9c`) and the `launch-flags` 404 (E-930ca435ca, eight machines; Shombith's backend). No new
  phone session (the report still lists the 2026-11-02 one); `check_gamelist_scenes.py` is clean.
- **By hand, 2026-12-27 (662 branches): 344 open, 29 being checked after a fix** (373 issues; 363 and 10 before the
  marks). The hunt ran on `Ys-work`, where Yash now works and tests (fixes land there; he promotes to
  `bleeding-edge`). It began with the merge of `bleeding-edge` into `Ys-work` (`5fe14386b6`): Amoebius's build of the
  game's scripts and Unity's own compiler run outside the editor both give 0 errors. Yash opened the
  Unity editor on the merge commit at the end of the hunt (20:25): its first script compile built all seven project
  assemblies with 0 errors (142 warnings). That compile was of the merge only. Later the same evening, on Yash's
  yes, his folder was pulled to `Ys-work` `9a91d22963` (22:25, the hunt's fixes in it): the editor compiled it with
  0 errors (71 warnings), `ExpiredSessionSignInTests` passed 11 of 11 and the three `PartyInvite` test classes 112 of
  112. The whole edit-mode suite (14,550 tests) was then started and did not finish: it held the editor for 64
  minutes and Yash closed the editor on purpose at 23:47, to test by hand, with no result written (section 4).
  Bidipta's fifteen open errors (one play run on 2026-12-24, 09:32 to 10:47 UTC) come down to one event: the editor
  froze for 31 minutes in Skim Race (`stall 1848.9s`, window not focused), the sign-in expired, and the Relay
  connection, the lobby socket and the Friends service all went with it. One of those is a fault in game code and is
  fixed (the Friends service, section 3); the Relay group, the lobby socket (E-a63720318c, package code), the Vivox
  403 and 401 lines and the services cancel are as already recorded. Two errors from Garrett's machine in the
  ecology are fixed (section 3), three issues that were already fixed are marked, and the rest is in section 4.
  Yash's own branch has nothing new since 12-23 but a Netcode send error at Play stop (E-187231bd6b, multiplayer).
  His thirteen Amoebius runs from 12-23 to 12-26 had errors in one (Skim Race, 12-26, commit `6931a6f`): 711
  `Spindle.MorphIntoShard` index errors, which Garrett's `da09cb41a4` (12-24) had already fixed and that build did not
  have, and a vessel pick dropped twice at Start (section 4).
- **Daily sweep, 2026-12-12 (241 branches): 337 open, 10 being checked after a fix** (347 issues). Seven issues
  were seen since the 12-11 sweep; nothing was fixed in game code. New on Andrew's machine (12-11 05:00 UTC, after
  two SkimRace flights): a Cloud Code call answered "(504) HTTP/1.1 504 Gateway Timeout" (E-b624fc74b7, title
  "Unknown"; package code `CloudCode.cs`, no project frame, so the script is not named and no redlog was sent):
  recorded for Shombith's backend, needs the script name if it fires again. Recorded for the multiplayer work, not
  edited here: the Relay drop group from one test at 05:31 UTC on Garrett's and Yash's machines (E-4d0d17e44b,
  E-0a098d80df, E-fda866d511, E-e5ff2abb8c, E-e6054bc064; shared signatures, left open) and the Wire package's
  "WebSocket is already closed" (E-ad793f31fe). Seen again, not code: Vivox's editor 403 (E-ae8d2e4fa2, `ashle`,
  Garrett's, jtgjones's and Will's machines) and the services core cancel (E-3e9077e16b). The phone report still
  lists the 2026-11-02 session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-11 (236 branches): 336 open, 10 being checked after a fix** (346 issues, unchanged). Five
  issues were seen since the 12-10 sweep; nothing was fixed in game code. New to Caleb's machine (12-10 17:00 UTC; on
  Shombith's since 2026-10-14): two NullReferenceExceptions in the render pipelines' own
  `MaterialPostprocessor.OnPostprocessAllAssets` during an asset import (URP's, E-18bfa45b5a, and Shader Graph's
  Built-In one, E-db8386c321; edit mode, package code with no project frame). The one material committed to `bleeding-edge` in the day before,
  `StoatLatchRing.mat`, names a shader that exists, so no asset here is shown to cause it; needs the import that ran
  (that minute's `Editor.log`) if it fires again. Seen again on Caleb's and Andrew's machines, not code: the Unity
  editor's account sign-in (E-742744315c, E-fffbda0c5b, E-8e979cd5be); signing in to the Unity Hub again is the
  remedy. The phone report still lists the 2026-11-02 session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-10 (247 branches): 336 open, 10 being checked after a fix** (346 issues). Seven issues
  were seen since the 12-09 sweep. Two are new and were already fixed by their own author (section 3): the title
  card's null root on Shombith's machine (E-d4ab3a98d5, E-c07a05c183, 12-09 19:21 UTC), in the match titles work on
  `ui-checks-before-bleeding-edge`, code that is on neither `bleeding-edge` nor `Ys-bleeding-edge`. Both are now
  marked with that fix. Nothing was fixed in game code by this sweep. Seen again, none in game code: Vivox's editor
  403 and 401 (E-33876f4909, E-ae8d2e4fa2, E-e5c44d7377; four machines, package code), the Asset Store search
  provider failing to reach Unity ID on Garrett's machine (E-046076db36, editor code, no project frame) and the
  Unity AI assistant's `connection.state_change` "Process exited unexpectedly" (E-15940b78c5, package code); signing
  in to the Unity Hub again is the remedy for the account ones. The phone report still lists the 2026-11-02
  session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-09 (232 branches): 336 open, 8 being checked after a fix** (344 issues, unchanged). Three
  issues were seen since the 12-08 sweep, none new and none in game code, so nothing was fixed: the Vivox
  initialization NullReferenceException inside the package from `FactionChatService.cs:50` (E-af714de326, Garrett's
  machine 12-08 19:51 UTC), Vivox's editor 403 (E-ae8d2e4fa2) and the services core cancel (E-3e9077e16b); all three
  stay with the backend and account notes above. The phone report still lists the 2026-11-02 session;
  `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-08 (229 branches): 336 open, 8 being checked after a fix** (344 issues). Eight issues were
  seen since the 12-07 sweep; five are new. Three StackOverflowExceptions on Shombith's machine (E-52f071e2a0,
  E-b208cbd1a4, E-a42cb07a70; 12-07 16:52-21:41 UTC) are the Hangar legacy-level adoption loop already fixed for
  E-7ce2c75c91: their `HangarUpgradeStore.cs:39/:43` are the pre-fix lines, so they are marked validating on
  `bugledger/shombith` with `255d91a65d` (the same fix is `a04d6ca91e` on `bleeding-edge`); a pull closes them.
  New on Caleb's machine, the host of a three-player Serpent Hood test at 00:15 UTC (`net_logs.py show 1`): a
  NullReferenceException in `MaterialPropertyAnimator.ClockColorTransition` (E-f415a87010, 7 sightings; line 247
  matches today's file): a Serpent prism laid by `VesselPrismController.CreateBlock` -> `Prism.ChangeTeam` had no
  `MeshRenderer.sharedMaterial` to read its start colours from. Every bind in the animator refuses a null material and
  the prefab has one, so what cleared it is not captured; left open, not guarded (a null skip would silence it), for
  the prism owner with a repro. For the multiplayer work, not edited here: the Serpent's "Rpc message received from a
  client without permission" on the same host (E-50783a381f, beside the Stoat's E-a6db1959e2). Seen again, unchanged:
  Vivox's 403s (E-ae8d2e4fa2, E-33876f4909) and the services core cancel (E-3e9077e16b). The phone report still lists
  the 2026-11-02 session; `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-07 (230 branches): 334 open, 5 being checked after a fix** (339 issues, unchanged). No
  issue was seen since the 12-06 sweep (the newest sighting is 2026-12-05 21:28 UTC), so there was nothing to triage
  and nothing was fixed. No new phone session (the report still lists the 2026-11-02 one);
  `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-06 (229 branches): 334 open, 5 being checked after a fix** (339 issues). Eighteen issues
  were seen since the 12-05 sweep; six are new to this report. Nothing was fixed. "No Player found to get domain!"
  (E-6e925c3b8b) fired on Andrew's machine (12-05 21:22 UTC) through a NEW path the 12-03 fix (`2ba10b2bf3`, the
  silence RPC) does not cover: `NetworkVesselImpactor.FulmenStrike_ClientRpc` -> `FulmenNetSync.ApplyStrike` reads
  the striking hull's domain on a client whose copy has not paired its pilot yet, so the client's bolt takes the Jade
  fallback and can burn the wrong domain's prisms (`FulmenNetSync.cs:223`, the `Nearest(..., l.Domain)` pick). The
  fix is to carry the igniter's domain in `StrikeMsg` from the server, a wire change that needs a protocol bump
  (`Docs/claude/MULTIPLAYER_AND_SOCIAL.md`), so it is left for Garrett's Fulmen and the multiplayer work, not made by
  the sweep; Andrew's copy stays open. New on Caleb's machine: the Squirrel crystal morph refused two crystals that
  are not the omni cage (`Solid.056 (EdgeArcs)` not Read/Write, E-99440b4029; `TimeCrystalMesh` with no panel faces,
  E-3420bf669f), the same import setting the Scarab's morph already needs (E-f876d5f10a, Garrett's, section 4): a
  morph-on-a-non-cage-crystal design call or the FBX's Read/Write, Garrett's. New on Garrett's machine:
  `[PrismOcclusion]` measured the Starling's radius at 1710 units and clamped it to 80 (E-b9faca746a, once; a
  deliberate diagnostic: a stray oversized renderer under the Starling hull, needs a look by its owner). For the
  multiplayer work, not edited here: a duplicate key in the multiplayer layer (E-d6f0e75637, Yash's), "lobby not
  found" (E-0a427c50aa, three machines), a party rejoin bounce (E-4663802e00, Andrew's), plus seen again the lobby
  events subscription loss (E-cd8ad9dbfe), the session singleton (E-81100c14a5), "Rpc methods can only be invoked
  after starting the NetworkManager" (E-b616bf230d), the Stoat RPC permission (E-a6db1959e2) and Relay "not
  connected" (E-5fa838820d, 835 sightings). Seen again, unchanged: the wormhole's frustum error (E-fcf50f15ac),
  URP's `SaveAssetIfDirty` during import (E-13dedc42f7), Vivox and the 403s (E-ca127debd0, E-ae8d2e4fa2,
  E-33876f4909) and the Netcode dispose NRE (E-46ca22c3ef). No new phone session (the report still lists the
  2026-11-02 one); `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-05 (226 branches): 328 open, 6 being checked after a fix** (334 issues). Ten issues were
  seen since the 12-04 sweep; six are new to this report. None is a fault
  in game code, so nothing was fixed. New: three editor window-layout save failures on `ashle`'s machine
  (`UserSettings\Layouts\default-6000.dwlt` and the Preferences layout, E-5adc43cd87, E-bea85d53f3, E-dc89391636;
  the project sits under OneDrive, which locks files mid-sync: move the checkout out of OneDrive or pause its sync),
  and on Will's machine an import worker reading `ChakraPetch-SemiBold SDF.asset` as empty or corrupted
  (E-f20c32802b, once; the committed file is a valid 5.4 MB asset, so it was read mid-checkout: reimport the folder if
  it repeats). `connection.state_change` "Relay process exited" (E-3c306eac58, five machines) is the Unity AI
  Assistant package's own relay process (its stack is all `com.unity.ai.assistant`), not the game's Relay. Seen
  again, unchanged: Vivox's empty server and the 403s (E-ca127debd0, E-ae8d2e4fa2, E-33876f4909), the editor
  services token exchange (E-e0969253ac; sign in to the Unity Hub again) and the Netcode package's
  `NetworkSceneManager.Dispose` NRE (E-46ca22c3ef). No new phone session (the report still lists the 2026-11-02
  one); `check_gamelist_scenes.py` is clean.
- **Daily sweep, 2026-12-04 (223 branches): 327 open, 4 being checked after a fix** (331 issues, before the marks below). Twenty-eight
  issues were seen since the 12-03 sweep; sixteen are new to this report. One cause was code and is fixed (`255d91a65d`,
  section 3): three StackOverflowExceptions on Shombith's machine (E-7ce2c75c91, E-052b2a7b8a, E-9f2c3b3d20, 45+
  sightings) were one loop. `HangarUpgradeStore.GetLevel` compared the raw legacy PlayerPrefs level with the saved one
  but wrote it back clamped to 5, so a legacy level above 5 adopted on every read; each adoption raised
  `OnProfileChanged`, which redrew the GameCards, the Arcade lobby list and the party identity, which read again.
  Marked on `bugledger/shombith`; queued for Shombith's `/approve`. NOT compiled: the sweep box has no .NET runtime
  for `unity_refcompile` (checklist entry added). For the multiplayer work, not edited here: Relay/transport drops
  (E-e0844806c9, E-625609559e, E-0a098d80df, E-e5ff2abb8c), the lobby events connect failure (E-dc45515190), the
  direct-join "never became ready" bounces (E-d1dcdd9f72, E-ac3ceb57c1), invite send aborts (E-30eeaa1351,
  E-b61b021245), Netcode "Rpc message received from a client without permission" on Grizzly and Stoat (E-3de7043c0e,
  E-a6db1959e2) and a WebSockets/UDP Relay mismatch (E-cdde060e60, E-d8dc32ed39, E-fe021bcf93, E-7829410568, one
  Shombith run). Needs a look: `[MenuServerVesselInit] Player or Vessel not available` (E-f34f125615). Not code,
  unchanged: Vivox, 403s, services state change (E-3c306eac58), the Netcode dispose NRE (E-46ca22c3ef), and the profiler
  "Allocating too large buffer" (E-ffb0263d28, Yash's editor).
- **Daily sweep, 2026-12-03 (217 branches): 310 open, 4 being checked after a fix** (314 issues). The drop from 423
  is the editors closing what they validated: 115 of the 119 issues being checked yesterday stayed silent for two
  clean play tests and were removed from their senders' branches. Thirteen issues were seen since the 12-02 sweep;
  six are new to this report. One was code and is fixed (`2ba10b2bf3`, section 3): "No Player found to get domain!"
  (E-6e925c3b8b, Caleb's machine 12-02 20:31 UTC and Yash's 12-01): a client that had just joined a party match
  received `NetworkVesselImpactor.PublishSilence_ClientRpc` for a hull whose pilot was not paired on that copy yet,
  so `VesselSilence.Record` keyed the window under "No-name" in the Jade fallback. The silence RPC now skips a hull
  not initialized for impact, the rule the crystal RPCs keep since `fb2466b822` (queued for Garrett's `/approve`);
  marked on both branches. "SessionConflict" on a
  direct party join (E-9a3e719250, E-cb21d2ebc1 on Garrett's machine, E-d75fe6a25e on Will's) and Relay "There is no
  allocation" (E-56cc81fb44, Yash's) are for the multiplayer work. Seen again: the wormhole's "Screen position out
  of view frustum" (E-fcf50f15ac) fired three times in one Waystation run on Caleb's machine (12-02 21:08-21:09 UTC,
  targets 96x64, 64x128, 192x64) on a checkout that has `fde492f525`, so `FarCornersAreFinite` does not catch every
  failing frame; it was never marked fixed. Its next step is the failing frame's exact-eye projection matrix, which
  the logs do not carry (Yash). "Some objects were not cleaned up" (E-c703a8f80b, six machines) fired again without
  naming its object in the ledger copy; it stays open (shared text, section 2). Not code, unchanged: Vivox's empty
  server and 403/401s (E-ca127debd0, E-ae8d2e4fa2, E-8e979cd5be), the services gateway token (E-fffbda0c5b), the
  Netcode package's `NetworkSceneManager.Dispose` NRE at teardown (E-46ca22c3ef) and the `launch-flags` 404
  (E-930ca435ca, eight machines; Shombith's backend). No new phone session (the report still lists the 2026-11-02
  one); `check_gamelist_scenes.py` is clean.
- **Ledger on 2026-11-21 (03:57 UTC sweep, 182 branches): 386 open, 35 being checked after a fix** (421 issues).
  The routine's first run with the repository attached: its push to `Ys-bleeding-edge` worked. Eight issues were new
  or seen again since the 11-20 report. One was code and is fixed (`65ffb622dd`, section 3); the rest are not code or
  already routed: the Unity profiler's own "Allocating too large buffer" assertion (E-ffb0263d28, no project frame),
  four failures of Claude's editor commands (`/api/exec` E-e5bc8c31c5 and E-270a8af1ef, `capture_game_view`
  E-d286e5f8e2, `list` E-fa89fca07b), the Rider folder on Yash's machine again (E-15034bdc73, 50 sightings) and the
  `weekly_challenge` board serving last week's row again (E-c8e2f49696, six machines, Shombith's backend, #1585).
  No new phone sessions were ingested; `check_gamelist_scenes.py` is clean.
- **Ledger on 2026-11-20: 383 open, 34 being checked after a fix** (417 issues; it was 406 open and 11 this morning).
  Every one of the 417 has an outcome, listed by id in section 5.
- **Why nothing was fixed from 2026-11-17 to -20:** the daily sweep is a cloud routine ("Bug Hunt daily sweep", 03:54
  UTC). It was recreated on 2026-11-16 with no repository attached, so every run stopped at its first push: the git
  proxy answered 403, "not in this session's authorized repository set". The routine now has
  `froglet-studio/Cosmic-Shore` as its source. A check run on 2026-11-20 15:39 UTC cloned the repository, and its
  push dry-runs to `Ys-bleeding-edge` and `bugledger/yskha` were no longer refused; the first real push is the
  2026-11-21 03:54 UTC run. The board's database writes work from that routine without an approval (its 11-20 run
  wrote `runs/2026-11-20`).
- **Fixed on 2026-11-20, nine commits on `Ys-bleeding-edge`** (section 3). None was run in the Unity editor: the
  editor was in Play mode for a multiplayer test all session. Each was compiled with Unity's own compiler (0 errors);
  the hand tests are in `Docs/UNITY_VERIFICATION_CHECKLIST.md` § "Bug ledger fixes (2026-11-20)".
- **Already fixed, handed back on 2026-11-20:** 15 issues whose fix was in `bleeding-edge` but never marked on the
  sender's branch (section 3).
- **Three of the five "regressed" issues were never regressions.** The destroyed `VesselController` and destroyed
  `Player` errors (E-17461650a8, E-edc6a81429) carry line numbers from files older than their fix (`5787029688`,
  2026-09-21). The MPPM reflection error (E-1f1ff22829, 414 sightings) carries the package hash of Multiplayer Play
  Mode 1.6.1 in every sighting; the project has been on 2.0.2 since `8bcdde930`.
- **Not code, on Yash's machine:** Unity's external script editor points at
  `A:\Installed Apps\Rider\JetBrains Rider 2025.1.4`, a folder with no `plugins/rider-unity` in it, so the Rider
  package throws on every script reload (E-15034bdc73, 48 sightings). Pick the installed editor in
  Preferences > External Tools, or reinstall Rider.

## 1a. Errors from a build's console that the ledger never had (2026-11-20)

A development build showed "Scene 'MinigameElimination' couldn't be loaded" and the same for `MinigameMazeRun`. Neither
was on any ledger branch. Why:

1. **The ledger hears the editor only.** That console is a development build's. Nothing of it is in this PC's editor
   log or Windows player log, so it came from a phone or another machine's build. A phone's sessions reach Git only
   through a USB ingest (last one 2026-11-02) and land on `bugledger-android/<user>`, which the sweep did not read. A
   Windows development build sends nothing at all.
2. **The static check that exists for dead cards looked at rosters only.** `check_gamelist_scenes.py` read every
   `SO_GameList`. The vessel class assets' `Games` lists and the training games' `Game` field are not rosters, so the
   23 cards archived on 2026-10-13 stayed linked from there. On Windows the check also failed every card (backslash
   paths), so here it read as noise.

What was dead: 12 card entries in ten vessel class assets, the eight training entries of four of them, and **all four** entries of `TrainingGames`, the daily
challenge's whole pool (Block Bandit, Dolphin Darts, Maze Run, Slip and Stride), each leading to a deleted scene.

Fixed: the dead entries are gone and the four training games are in `Games/_Archive/`; the check now fails on any live
asset that points at a dead archived asset, and runs on Windows; the sweep reads phone sessions and runs the check
(`/bug-ledger` section 6). **Left for a decision:** `TrainingGames` is now empty, so the daily challenge reports itself
unavailable and the Hangar's training modal does not open, instead of loading a scene that is not there. Which live
games the daily challenge should offer is its owner's call.

## 2. What is blocking it

1. **Testers on old checkouts.** Each tester pulls `bleeding-edge`; their editor then takes the fixes and closes them
   after two clean play tests. Today's nine fixes are on `Ys-bleeding-edge` only until its next merge.
2. **Three fixes cannot be marked**, because their error text is shared by other causes and a mark would reopen as a
   false regression (`/bug-ledger` section 3). They stay open on purpose:
   - E-c703a8f80b "Some objects were not cleaned up when closing the scene". The `Cell0_RetiringWorld` cause (Caleb,
     Garrett, Shombith) is fixed in `d391dc761d`. The same text also covers `[PrismDebris]` (Andrew, 10-27),
     `[PrismRenderVisibilityFlush]` (Yash, 11-10) and `[PrismTimerManager]` (Will, 09-25), which were not looked at.
     A sighting after 2026-11-20 that names `Cell0_RetiringWorld` means the fix did not hold.
   - E-46ca22c3ef, a NullReferenceException whose signature is only the log filter's frame. Its 11-11 sighting is the
     conveyor's re-parent at scene close, fixed by the same commit.
   - E-b616bf230d "Rpc methods can only be invoked after starting the NetworkManager!". The crystal-explode caller is
     fixed in `e56a9f1d5d`; any other RPC sent with no session logs the same line.
3. **The Relay marks are already right.** The five Relay errors no longer read "validating `24ba982c8`" on Yash's
   branch: they are open with no fix commit, and belong to the multiplayer work (section 4). The one issue still
   carrying that commit is E-f4286d786f, Unity's own `Library/StateCache` file locked by a second editor or an MPPM
   player: a machine condition, never a code fix.

## 3. Fixed

### 2026-12-27 (by hand, on `Ys-work`; Amoebius build 0 errors, Unity's compiler outside the editor 0 errors; the Unity editor compiled `9a91d22963` with the fixes in, 0 errors; `ExpiredSessionSignInTests` 11 of 11 and the `PartyInvite` tests 112 of 112 pass in the editor; not played)

- **E-cbee731a01, E-d8dcb12dd5** "Unable to call FriendsService.ForceRelationshipsRefreshAsync / SetPresenceAsync:
  Friends Service is not initialized" every refresh after a sign-in expires (Bidipta, after a 31 minute editor
  freeze; any player whose session expires gets the same). Nothing in code or in any prefab, scene or asset listened
  for the sign-out event, so when the token expired the Friends SDK cleaned itself up and the game went on calling
  it. A player would see the friends list stop updating and presence go stale until the game was restarted.
  `FriendsInitializer` now listens for sign-out from Start to OnDestroy and resets the facade, which starts again at
  the next sign-in; `FriendsServiceFacade` tracks its own event wiring, so the reset cannot throw on a service that
  is already gone (`629dfe2893`). Two new tests in `PartyInviteSystemTests`; both pass in the Unity editor
  (2026-12-27, with the class's other 95). Validating on
  `bugledger/bidipta`. **The fix stops the errors; it does not bring the friends list back by itself.** Nothing
  signs the player in again after an expiry (only the boot and the sign-in screen call
  `EnsureSignedInAnonymouslyAsync`), so friends, cloud saves and the party stay off until a restart, as before. A
  second sign-in in one session runs every `OnSignedIn` listener again, `MultiplayerSetup.OnAuthenticationSignedIn`
  among them (it starts the host and, in a game scene, raises SessionStarted), so signing in again by itself in the
  middle of a match is a decision for the multiplayer owner and a test, not a blind fix: section 4.
  **Added the same day, on Yash's yes ("Add it"):** the game now signs in again by itself after an expiry.
  `ExpiredSessionSignIn` (new, built by `AppManager`) hears the expiry from the facade
  (`AuthenticationServiceFacade.SessionEnded`, true for an expiry, false for a sign-out) and calls
  `SignInAgainAfterExpiryAsync`, which uses the saved session and never makes a new guest. It runs only when the app
  state is MainMenu and `GameDataSO.IsMultiplayerMode` is false; otherwise it is held and tried at the next return to
  the main menu (a match ending, the app coming back from the background, the network coming back). A failed try is
  tried again there; a sign-out is never undone. Reading the package for this found a second cause: Unity
  Authentication 3.7.3 keeps answering `IsSignedIn == true` after its session expired (its token already cleared), and
  every "already signed in" fast path in the facade asked exactly that, so a sign-in asked for after an expiry was
  announced without one request sent. The facade now asks `HasLiveSession` (signed in and not expired).
  `ExpiredSessionSignInTests` (11 tests) hold the decisions; the SDK's expiry itself cannot be planted in an
  edit-mode test. Compiled outside the editor and by Amoebius (0 errors); in the Unity editor it compiles and the 11
  tests pass (2026-12-27 22:42). No real expiry has been reproduced.
  `HostConnectionService.HandleSignedOutEvent` has no caller either; wiring it changes what a party does when the
  sign-in expires, so it went to the multiplayer session as a note and was not changed.
- **E-b1bfa8968e** IndexOutOfRangeException in `Fauna.RearmourBody` (Garrett, twice): the coroutine kept its place
  in the body across a `CacheBodyPrisms` that had swapped in a shorter body. A player would see that creature stop
  growing its armour back for the rest of the match. The place now wraps when it is past the new body's end
  (`71dade76a1`). Validating on `bugledger/gradi`.
- **E-2ac492440f and twelve like it** "Quaternion To Matrix conversion failed because input Quaternion is invalid"
  from `SnowChanger.WriteMatrix`, called by `Spindle.MorphIntoShard` (Garrett, 12-22): the dying limb's rotation had
  drifted to a length of 1.000011 and `Matrix4x4.TRS` refuses that. A player would see a dying limb leave no shard
  behind. `SnowChanger` now normalises a rotation where it stores it (`71dade76a1`). Validating on `bugledger/gradi`.
  The shard looks and moves as before; only rotations that were refused are changed.
- **Already fixed, marked now:** E-56c452344e, `ShapeshifterFauna.TickEcology` index out of range (Garrett, 12-18),
  fixed the next day by `951fe4a2e8`. E-cdf0c783c1, the Manta's "Boost Activate" one-shot that loops (nine machines,
  last seen 2026-10-31), fixed by `95abeed5fa` on 10-29: every held vessel sound plays through `HeldVesselSfx`.
  E-5bf1bf500c, "'FaunaNetworkSync' is missing the class attribute 'ExtensionOfNativeClass'" (Yash, Shombith,
  Bidipta, 12-19 to 12-21): a one-time error at the pull of `395ae59d69`, which made the script a static class and
  took it off every prefab; no prefab, scene or asset refers to it now.

### 2026-12-10 (daily sweep; no code changed by the sweep)

- **E-d4ab3a98d5, E-c07a05c183** NullReferenceException in `TitleCardKit.Stretch` and then `TitleCardView.Show`
  when the Profile's Record tab opens (Shombith): `TitleCardKit.Make<RectTransform>` added a second RectTransform to
  an object made with one, Unity returns null for that, so the card's root was null. Shombith's session fixed it
  seven minutes after the capture in `9ed50cbd1b` on `ui-checks-before-bleeding-edge` (`Make` fetches a component
  the new object already has). Marked validating on `bugledger/shombith` with that commit, checked by reading the
  fix against the stack, not by a play run; two clean play tests on that machine close it.

### 2026-12-03 (daily sweep; `unity_refcompile` 0 errors in project code, not run in an editor)

- **E-6e925c3b8b** "No Player found to get domain!" from `VesselSilence.Record` via
  `NetworkVesselImpactor.PublishSilence_ClientRpc` (Caleb, Yash): fixed in `2ba10b2bf3`, validating on both branches.
  Pull `Ys-bleeding-edge`; a party match joined as a client then closes it after two clean play tests.

### 2026-12-19 (seen on Amoebius only; not compiled in Unity, no Unity tests run)

- "Projectile already released! Should not call twice!" again, this time mid-match in headless real play on
  Amoebius (Breakwater, Salvo and Regatta, 2026-12-13), not at round end. The caller is the detonator's delayed
  return: a SkyBurst missile inside two or three prisms in one physics step commits one detonation per prism, each
  waits and then returns the round, and the pool's guard refused every return after the first.
  `ProjectileDetonatorSO` now returns a round only while it is still out of its pool; the guard stays. Breakwater
  and Salvo, 8 setups: 9 errors before, 0 after. `ProjectileDetonatorReturnTests` fails without the fix. No ledger
  issue is marked: E-fc9c4c779c (the round-end listener, 12-01 below) was another caller, and this one was never
  sent from Unity. Not played in Unity; Regatta was played twice after the fix and never reached the case.

### 2026-12-03 (not compiled in Unity, no Unity tests run)

- "No Player found to get domain!" (E-6e925c3b8b) came back from a fourth broadcast RPC, the silence publish, on a
  guest still loading a scene; it also kept the window under "No-name". Earlier fixes guarded the crystal pickups and
  the joust one at a time. The broadcast ClientRpcs on `NetworkVesselImpactor` now share one check,
  `PilotPairedHere`, and `NetworkVesselImpactorRpcTests` fails on a broadcast RPC that skips it without a listed
  reason. Still open: Fulmen's strike reads the igniter's domain the same way (listed, a follow-up).

### 2026-12-02 (log text only; no issue marked; not compiled, no Unity tests run)

- Relay timeouts (E-4d0d17e44b, E-0a098d80df) are B36: many follow a freeze of 10 s or more, and the freezes have
  several causes. Both stay open. A `relayDrop` mark now names the longest freeze in the last 30 s that ended after the
  previous recorded drop, not the latest one. This changes which freeze is named, not whether Relay drops anyone;
  after a reconnect with no drop recorded it can still name an older freeze (`Docs/PartySystem/BUGS.md` B36).

### 2026-12-01 (by hand; compiled in the open editor, 0 errors)

Ledger after it: 198 open that were seen since 11-01, 26 being checked. The month's open errors by cause are on
[Open Errors, November](https://claude.ai/artifact/UWuLzVxvjRSQz5YKowwAsp) (Yash's page, private until shared).

- The offline "StartHost threw: port in use" and "StartHost failed" issues (E-ba3a604f7b, E-d369a5da76, E-6f8a396c25,
  E-e6f444fe2c) were not the offline port fix of `475c34feb7` failing. They are `OfflineSessionTests.Case7`'s
  expected errors: a session ran the test by reflection through the unity CLI's `eval`, so the stack had no Test
  Runner frame and the ledger filed them. Fixed in `77ec1853a2`: `BugLedger.OnLogMessage` skips a stack that comes
  from an eval. 16 open issues carried an eval frame and are marked against it. The filter was not exercised by
  raising an error from an eval.
- The Rider folder error on Yash's machine (E-15034bdc73) came back after the 11-22 marking: seen up to 11-27, 57
  sightings. Why the setting returned is not known. On 12-01 the script editor is none, the folder and Rider's
  install registration are gone, and an editor start plus a recompile were read clean from the log. Marked again.
- Noise cut (`2db822d8a2`): `BugLedgerNoise` makes the ledger skip errors no game change can fix (one computer's
  video codec, Unity's "fix the compiler errors" notice, the Android device tool, a dead Rider folder, the unity
  CLI's bridge and eval; it replaces the eval-only check above, which missed the bridge's own frames). 66 open
  issues of those kinds are marked against it, 62 of them Garrett's video files from 11-05. Ledger after it: 132
  open that were seen since 11-01, 92 being checked. Its 15 cases pass against the shipped file outside Unity;
  `BugLedgerNoiseTests` was not run in the Test Runner.
- "Projectile already released! Should not call twice!" (E-fc9c4c779c, Andrew 11-30, at round end): the SkyBurst
  round's round-end listener was bound until destroy, so every round RESTING in the pool heard the round end and
  returned itself again. The prefab's listener now listens only while the round is live. Not played.
- Chain fire on a destroyed pool (E-11a0f573e2, Andrew 11-02 and 11-14): an Urchin spike still flying after its
  shooter's pools were destroyed threw from the chain-fire effect. `LoadedGun.FireGun` now asks
  `ProjectileFactory.CanSupply` first and fires nothing. Not played. "Gun.FireSingle - Failed to spawn projectile"
  (E-debe17fb43) has the same stack and dates but a live pool that handed back nothing; its cause is not known and
  it stays open.
- Multiplayer spawn errors on Yash's host (E-00c68d60ca, E-7f1752921e, E-e301146740, 11-22 to 11-27: "NetworkPrefab
  hash was not found! In-Scene placed NetworkObject soft synchronization failure!"): the Game and Cell ids in the
  errors are a DONOR scene's. 77 of the 98 scenes with in-scene network objects had never been saved by the
  Editor after being cloned and carried a donor's ids (154 objects). `check_network_prefab_hashes.py` now checks
  scenes and `--fix` wrote each scene's own values. Not played: no host and client were joined afterwards.
- The 22 errors of 11-24 on Yash's machine (22:33 and 23:29 UTC, each seen once: NullReferenceExceptions in
  PosterDrift, KitAmbient, InputController, BootStepBar, CrystalFlipWave and others, plus Unity Analytics, Netcode
  and Animation Rigging in the same seconds) were one event: the scripts were recompiled while the game was
  playing, which wipes every field Unity does not serialize. Not 22 bugs. `BugLedger` now files nothing from a
  reload during Play until edit mode is back, and that run validates no fix. Who recompiled was not established
  (a session committed at 22:39 UTC). Not exercised in the editor.
- Wormhole "Screen position out of view frustum" (E-fcf50f15ac, Yash, three sightings): at one exact tilt of the
  window camera's oblique near plane a far corner of its frustum is at infinity and Unity logs the error in
  place of the render. `WormholeGeometry.FarCornersAreFinite` detects it and `RenderExact` skips that frame's
  render. Shown with numbers outside the editor; not reproduced in the game.
- Not fixed, cause unknown: the two AppManager "not found at injection time" errors of 11-26 (E-bb0801d0dc,
  E-22344fbacd, edit mode), and the Relay timeouts (E-4d0d17e44b, E-0a098d80df).
- Gyroid colony "INCOHERENT SEED HANDOFF" (E-0221e91bca, E-faa24ff5b6): the tables the message blames are
  right. When a site's contributor has died, another plant stands in as donor and the daughter inherited the
  STAND-IN's variant. With element spread on (11 Gyroid configs) one book holds lattices of several scales, so
  a Charge or Time stand-in planted an unscaled daughter into a Mass or Space frame: 11.06 = 10.063 x (2.099 - 1)
  and 22.04 = 10.063 x (3.1902 - 1). A frontier site now carries its contributor's variant and a stand-in
  plants the daughter with it. Not played.
- Mode preview "no gameplay camera to lend" (E-1eea72bc60): cause not known; five absences shared the
  message. It now names the missing piece (`442f7e7e52`). Still open.
- AppManager "not found at injection time" (E-bb0801d0dc, E-22344fbacd, E-99d4d23e58, E-4445f3521c): Play was
  stopped during startup. In the three crash-detector logs that hold it (one on Yash's machine, two on
  gradi's) and in belac's ledger times, the errors come 0.6 to 2.6 s after "leaving play mode". Play had been
  running 1 to 14 s (Yash's 328 s run was about 316 s of a stuck main thread). No full stack survives, so the
  late scene load is inferred, and why the managers are already gone is not known. While the editor is leaving
  Play mode the lookup now returns null without the error; during play and in a build it still reports it. It
  reads the editor's state, not `Application.quitting`: Reflex unhooks scene injection on that event, so an
  injection that still runs may come before it. Not reproduced, not played. E-9fce069a8c and E-9fe3e1b54c
  (September, same message) have no log, so they are not counted as this.

### 2026-11-29 (daily sweep)

- **E-3c78325323** "OutOfMemoryException: Out of memory" in `VertexHelper.AddVert` from
  `VoyageChartLine.Segment` (Shombith, 11-26 and 11-28): the dashed line's step-by-step walk could stall on a float
  remainder (or never end on an infinite segment) and add quads until memory ran out. It now walks whole periods by
  index. `c503160f16`, marked on Shombith's branch; queued for his `/approve`.
- **E-c703a8f80b** "Some objects were not cleaned up when closing the scene" listing four `Cell0_RetiringWorld`
  (Shombith, 11-28 21:20 UTC): `CellConveyor.OnDestroy` skipped its strike only when the scene read as unloaded,
  which leaving Play mode does not guarantee; it now also skips once `Application.quitting` fired. `60a65a11e7`,
  not marked (shared text, section 2); queued for Shombith's `/approve`. A `Cell0_RetiringWorld` sighting from a
  checkout with `60a65a11e7` means it did not hold.

### 2026-11-28 (already fixed, marked; no new code)

- **E-07a99d5bfe** "FindObjectsByType can only be called from the main thread" in
  `OfflineModeService.EnterOfflineSessionAsync` (`OfflineModeService.cs:173`): the offline data-init timeout resumed
  the boot on a .NET timer thread. Fixed by `23dd974a86` (2026-11-27, `AwaitWithTimeoutOnMainThread`, ends in
  `.AsMainThread()`), after this sighting; marked on `bugledger/yskha`. Not run in the editor; its checklist entry
  is in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

### 2026-11-26 (already fixed, marked; no new code)

| Error | Machines | Cause | Fix |
|---|---|---|---|
| "Assertion failed on expression: '!CompareApproximately(aScalar, 0.0F)'" from `Boid.Update` (E-73d2a1057f) | one (Yash) | a new boid lerped toward a never-set (zero) `desiredRotation` before its first steering tick | `2f8c9d7c55` (already on `Ys-bleeding-edge`; the sighting predates it) |
| "Rpc methods can only be invoked after starting the NetworkManager!" from a crystal (E-b616bf230d), seen again | three | a checkout older than the fix | `e56a9f1d5d` (marked on Yash's, Garrett's and Andrew's branches) |

### 2026-11-25 (not run in the editor; `unity_refcompile` 0 errors)

Hand tests: `Docs/UNITY_VERIFICATION_CHECKLIST.md` § "Bug ledger fixes (2026-11-25)".

| Error | Machines | Cause | Fix |
|---|---|---|---|
| "NullReferenceException" in `HangarUpgradesPage.DrawFocused` (E-111d87fec0) | one (Shombith) | a balance change (the elemental converter paying crystals) redrew the page for an element with no ability entry; the earlier fix covered the ability title and line, and the upgrade block below still tested `!row.open` and read `entry.UpgradeLabel` | `3f7ec9c5a4`: the upgrade block uses the same `open` (`row.open || entry == null`) |
| "InvalidOperationException: This cannot be used during play mode" in `ModeSmokeLauncher.RunNext` (E-ca266cef07), again | one (Yash) | `c7f4c53311` checked Play mode in `Start` only; `RunNext` runs a frame later and again after every mode, so Play entered in between still reached `OpenScene` | `0fe1070306`: `RunNext` records a harness fault on the mode that could not start and completes the run (the offline preference is put back). Affects Shombith's launch tooling (queued for `/approve`) |

### 2026-11-24 (not run in the editor; `unity_refcompile` 0 errors)

Hand tests: `Docs/UNITY_VERIFICATION_CHECKLIST.md` § "Bug ledger fixes (2026-11-24)".

| Error | Machines | Cause | Fix |
|---|---|---|---|
| "MissingReferenceException: The object of type 'UnityEngine.MeshRenderer' has been destroyed" in `JacksBodies.NetMesh.Draw` (E-720d217e81) | one (Garrett) | the Jacks net is a scene-root object made in `Awake`, so it could be destroyed while the hull lived on, and the hull drew into it every frame. Which unload did it on that run is inferred, not captured | `a5a7ef89c3`: `DrawNet` builds the net again when its renderer is gone. Affects Garrett's Jacks (queued for `/approve`) |
| "InvalidOperationException: This cannot be used during play mode" in `ModeSmokeLauncher.RunNext` (E-ca266cef07) | one (Yash) | only the menu entry checked for Play mode; `Run()` from the command line or the Unity CLI planned the run and then could not open Bootstrap | `c7f4c53311`: the check is in `Start`, for every entry point. Affects Shombith's launch tooling (queued for `/approve`) |
| `error CS0103` twice in `GrizzlyTimeController.Ruins.cs` (no ledger issue: the branch did not compile) | the branch | `CSDebug` used without `using CosmicShore.Utility` since `f2e457b577` | `2a3e56faac` |

### 2026-11-22 (not run in the editor, which did not answer the CLI; compiled with Unity's compiler, 0 errors)

Hand tests: `Docs/UNITY_VERIFICATION_CHECKLIST.md` § "Grizzly scope camera at teardown", "Bug ledger fixes from
Yash's machine" and "Serpent wall after its owner is gone" (all 2026-11-22).

| Error | Machines | Cause | Fix |
|---|---|---|---|
| "Cannot set the parent of the GameObject 'ScopeCamera' while its new parent 'Grizzly(Clone)' is being destroyed" (E-5e0864d332) | one (Andrew) | `GrizzlyHUDView.OnDestroy` put a scope camera that was out on a round back on a hull Unity was destroying | `536a720a85`: a camera still off the hull is destroyed with the view |
| "[OfflineModeService] StartHost failed - offline session unavailable" (E-6f8a396c25) and the bind errors with it | two (Yash, Garrett) | a second copy of the game on one computer found UDP 7777 taken, so its offline host never started | `475c34feb7`: the offline host takes any free port when 7777 is in use |
| NullReferenceException in `MultiplayerDomainGamesController.OnReadyClicked_` (E-c223e6e8e9) | one (Yash) | Ready pressed before the local player exists | `beb7a758b0`: the press is ignored and the button stays up |
| MissingReferenceException in `PreGameCinematicController.TransitionToPlayer` (E-b872184a91) | one (Yash) | the vessel was destroyed while the camera was moving to it | `981fff05df`: the move ends |
| MissingReferenceException, `VesselStatus` destroyed, in `SerpentWallAssembler.LockdownActive` (E-05e4645aad) | one (Shombith) | a wall outlives its Serpent, and `?.` does not stop at a destroyed owner held as an interface | `25d287a0b2`: both reads go through the wall's `IsOwnerAlive` |

Marked only where the error text has that one cause. Left open though the cause is fixed: the three transport bind
errors that come with the offline host (E-849115e303, E-f18360ba1d, E-55c19c8f2b), whose text other causes share.

Already fixed, marked on 2026-11-22: the voyage stop's NullReferenceException in `VoyageRun.StandStop`
(E-2367abc157, Garrett's machine), fixed on 11-08 by `fe32896d7b`.

From the multiplayer session, the same day:

- `NetworkSceneObjectGuard.NeutralizeStray` stripped a stray NetworkObject with `DestroyImmediate` inside a physics
  callback, which Unity refuses, so the stray stayed (E-6bc7e07601, five machines). Fixed in `97aab2a6a7`: a deferred
  form (`Destroy` at the end of the frame) that the three creature-birth callers in `FaunaNetworkSync` use. Compiled
  in Unity; the Angler tame hit was not replayed. Marked on all five machines.
- "Double initialization not allowed" from `ClientPlayerVesselInitializer.ReInitializePair` (E-71cedd035d, Yash's
  machine) was already fixed on 11-02 by `b6c5ad826` (B47: a reclaimed seat uses `ChangePlayer`, not a second
  `Initialize`). Marked against that commit.

Later the same day (ledger then: 379 open, 42 being checked, 421 issues):

- Start on a game card threw NullReferenceException inside Netcode from
  `ArcadeConfigSyncManager.ConfirmReady_ServerRpc` and left the card on "Waiting for others..." (E-31b2135ed2,
  Andrew's machine, new on 11-21, 5 sightings). A host was listening but the card's sync manager was not spawned.
  Fixed in `ecdcc06b6e`: `ArcadeGameConfigureModal.OnStartGameClicked` refuses Start with a warning in that state.
  Compiled in the open editor (0 errors), not played. Why the manager was unspawned is not known: it needs Andrew's
  editor log from such a session.
- The Rider plugin folder error on Yash's machine (E-15034bdc73, 51 sightings) was a machine setting, not code:
  Unity's external script editor pointed at a leftover Rider folder with no `rider-unity` plugin. The setting is now
  none and the folder is deleted; one editor start was read clean from the log. Marked against `860bc615d2` so the
  editor counts clean sessions.

Daily sweep, 2026-11-22 04:00 UTC (not run in the editor; `unity_refcompile` OK):

- A game card dropped every vessel and domain pick with "no owned local Player resolved" (E-908f18b36f,
  E-853e9f9090, Andrew's machine, the same 950 s play run as E-31b2135ed2 above). His load reports show "Return to
  menu" requested twice within 2.6 s from the Voyage scene, the second while the first was still in its scene exit
  drain. Each started a scene load; Netcode refuses a second one, and `SceneLoader.LoadSceneAsync` then loads the
  menu locally over Netcode's own load, which leaves the menu with no local Player and its network objects
  unspawned. That is very likely the state `ecdcc06b6e` could not explain. Fixed in `1424652888`:
  `SceneLoader.ReturnToMainMenu` drops a request made while one is loading (30 s at most, a field on the
  SceneLoader). The cause is read from the load reports, not reproduced; the hand test is in
  `Docs/UNITY_VERIFICATION_CHECKLIST.md` § "One return to the menu at a time". Marked on Andrew's branch only: the
  copies on Garrett's (11-08) and Will's (09-10) machines are single older sightings with no load report to tie
  them to this cause, and stay open.

### 2026-11-21 (not run in the editor; `unity_refcompile` OK)

| Error | Machines | Cause | Fix |
|---|---|---|---|
| "Local keyword _MW_STANDIN comes from a different shader" in `SolitonTunnelLensPass.SetStandin` (E-8ddade9b04) | one (Yash) | the keyword was cached once, and a shader edit or reimport during Play replaced the shader's keyword space | `65ffb622dd`: made from the current shader each call |

### 2026-11-20 (not run in the editor; compiled with Unity's compiler)

| Error | Machines | Cause | Fix |
|---|---|---|---|
| "Some objects were not cleaned up when closing the scene": `Cell0_RetiringWorld` (E-c703a8f80b, E-46ca22c3ef) | six | `CellConveyor.OnDestroy` struck its cells while the scene closed, and a strike makes a new GameObject | `d391dc761d` |
| "Trying to remove Slice (TextMeshProUGUI) from rebuild list" (E-e061201544) | five | the Voyages edge strip switched its label on and off inside the canvas rebuild | `e357fbad6c` |
| `[PrismOcclusion]` cannot measure the Serpent / the Jacks (E-5f2ee86d9b, E-d6b3d6f496) | two | the hull was measured once, at bind, while still hidden | `ba3ad0569a` |
| Destroyed `Material` in `UIThemeLive.SwapSea` (E-0f0eb8a59f) | three | a TMP sub-mesh's `material` getter clones a material that was destroyed | `c0ef0c8281` |
| "Destroying components immediately is not permitted" from `MantaDecoyCrystal` (E-3e99fba873) | two | the decoy was stripped inside `OnTriggerEnter`, so it kept its gameplay parts | `dedc985d2a` |
| "Rpc methods can only be invoked after starting the NetworkManager!" from a crystal (E-b616bf230d) | three | the explode RPC was sent with no session | `e56a9f1d5d` |
| NullReferenceException in `UrchinAnimation.Update` (E-75a12f0559, #1773) | three | the pods read the vessel before the hull was bound | `d8a7763cd0` |
| NullReferenceException in `HangarUpgradesPage.DrawFocused` (E-111d87fec0) | three | a redraw with no ability entry | `79f1ff888b` |
| Destroyed `ToastNotificationItem` (E-245165ae01) | four | the pool handed out an item destroyed with its scene | `540bac6a24` |

Their owners were told through `/approve`: Shombith, Garrett, Caleb (`Docs/Approvals/`).

### Already fixed, marked on 2026-11-20

| Error | Fix | Marked for |
|---|---|---|
| MPPM `ProjectDataStore` reflection error (E-1f1ff22829) | MPPM 2.0.2, `8bcdde930` | Garrett, Will |
| Destroyed `VesselController` / `Player` (E-17461650a8, E-edc6a81429) | `5787029688` | Garrett, Will, Andrew |
| Voyage scoreboard NullReferenceException (E-6b08617cca) | `37aac575d8` | Shombith |
| `ResolveAIAvatarSprite` null key (E-376e5a6f8d) | `be6f1058e4` | Garrett |
| Dolphin / Squirrel / Rampage assets did not parse (seven issues) | `8df5d3359c`, `5846aaab12`, `a227e1e2bb` | Will, Shombith |
| Urchin occlusion radius, Urchin skimmer container (E-5103c76904, E-5a15f5e924) | `f3b155dd30` | Will |
| Party recovery "Recovery failed (ArgumentNullException)" (E-0de9ec6c70) | `93765d6aa8` | Garrett, Will |

Earlier fixes are in each issue's ledger note and in `git log --grep "bugledger"`.

## 4. Left, and for whom

- **Left on 2026-12-27:**
  - Yash: the play checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md` § "Bug hunt 2026-12-27" (the compile and the
    hunt's own edit-mode tests are done).
  - Anyone, with an editor nobody needs for two hours: the whole edit-mode suite. On 2026-12-27 it ran 64 minutes in
    Yash's editor and froze its window for all of it; Yash then closed the editor on purpose, so no result was written.
    Its log shows the run had reached `GameObjectExtensionTests` (about test 3,370 of 14,550) after 36 minutes, with no
    failure line, and nothing in the 27 minutes after that: one thread at full load, no disk reads, flat memory. Only
    19 of the roughly 150 classes run by then had logged anything. The first 1,920 tests took 30 minutes; in that
    stretch the log shows one script reload and one test that loaded about 31,600 asset files (between
    `DrillComposerTests` and `ExpiredSessionSignInTests`). The folder was pulled twice while the run was on, the
    second time with five scripts changed. Unity writes results only at the end and the Pipeline package's
    `cancel_tests` does not stop Unity's runner, so a long run cannot be read or stopped from outside. Not known:
    whether one test is stuck or the suite is only slow (the 5,173-case `SpawnableAuthoredWorldTests` alone is a
    third of it). Run it in halves by class name to find out.
  - Yash, a test only a real expiry gives: the game now signs in again after the UGS sign-in expires (decided and
    built on 2026-12-27, section 3). Its edit-mode tests pass in Unity; it has not been played. A real expiry takes a long freeze or about an hour
    without network; the checklist has the steps.
  - Multiplayer: **fixed in code 2026-12-30** (`claude/fix-stale-multiplayer-flag`; not compiled in Unity, not played).
    `GameDataSO.IsMultiplayerMode` stayed set after a plain return to the menu from a multiplayer match, so any
    `OnSignedIn` raised in the menu made `MultiplayerSetup.OnAuthenticationSignedIn` run the match setup there. Now
    `MainMenuController.ConfigureMenuGameData` clears it when Menu_Main has loaded: every peer loads that scene, while
    a guest never runs `SceneLoader.ReturnToMainMenu` (so a guard on the app state would have missed guests). The
    Reconnect path did not check the flag either, and the disconnect notice offers it inside a match, where the sign-in
    comes before the menu: `ReconnectService` clears it before it loads the Authentication scene. Held by
    `MenuEndsMultiplayerModeTests` (3, run headless on Amoebius; all 3 fail without the fix). Hand test: the checklist.
    Left as it was: `ExpiredSessionSignIn` still holds back while the flag is set. The app state turns MainMenu when the
    return STARTS, before the flag is cleared, so an expiry during a multiplayer match is still not retried on arrival
    in the menu, only at the next change to that state (the app resuming, the network coming back). Its header comment
    still says a plain return does not clear the flag.
  - Multiplayer: `HostConnectionService.HandleSignedOutEvent` has no caller; the vessel pick dropped twice within a
    millisecond at Start in Yash's hub run of 2026-12-26 ("[ArcadeConfigModal] Vessel selection DROPPED - no owned
    local Player resolved", `ArcadeGameConfigureModal.cs`, t=9731 s); the Relay drop group stays open on purpose
    (several causes share its lines); the Netcode lines at Play stop (E-187231bd6b, E-81100c14a5, E-355aba3e5a,
    E-bfede9e180, E-ad793f31fe).
  - Garrett: the arcade preview once refused to enter flight, "no gameplay camera to lend (CameraManager would not
    start a windowed player camera)" (E-3942594c34, his machine, 12-21). `CameraManager.BeginWindowedPlayerCamera`
    refuses by design while the player camera draws the screen; what left it drawing the screen with the arcade open
    is not known and needs the steps.
  - Not run to a cause: "SceneManager.LoadSceneAsync('Authentication') returned null" in edit mode on four machines
    on 12-16 (E-4ca5823107), the replay uploader's "no MainCamera" (E-a19807db9d, an editor tool of Shombith's), a
    Cloud Code 504 on Andrew's machine (E-b624fc74b7, backend).
  - `check_agent_first.py` fails on `Ys-work` and none of it is from this hunt: six files grew past their size
    baseline (`AIPilot.cs`, `Player.cs`, `JewelWaspExecutor.cs`, `VoyageRules.cs`, `EndConditionOverridesSO.cs`,
    `LogControlWindow.cs`) and `ProvenWinSceneBench.cs` has one more string-named lookup than its baseline.

- **Left on 2026-12-11:**
  - Needs a capture: the render pipelines' material import NREs (E-18bfa45b5a, E-db8386c321), package code.

- **Left on 2026-12-08:**
  - Prisms: the Serpent prism with no material at `ClockColorTransition` (E-f415a87010, Caleb's host run) needs a repro.
  - Multiplayer: the Serpent RPC permission error (E-50783a381f).

- **Left on 2026-12-05:**
  - `ashle`'s machine: the checkout under OneDrive breaks the editor's layout saves (E-5adc43cd87, E-bea85d53f3,
    E-dc89391636); move it or pause OneDrive's sync. Nothing for game code.

- **Left on 2026-12-03:**
  - Multiplayer: the
    party direct-join `SessionConflict` (E-9a3e719250, E-cb21d2ebc1, E-d75fe6a25e), Relay "no allocation" (E-56cc81fb44).
  - Yash: the wormhole frustum error past `fde492f525` (E-fcf50f15ac) needs the failing frame's projection matrix.

- **Left on 2026-11-25:**
  - Yash (or whoever holds that machine's `Editor.log` for 2026-11-24 22:33 UTC): what reloaded the scripts during
    Play mode past `PlayModeReloadGuard`. The 21 issues it produced stay open until the cause is known.
  - Multiplayer: the Relay drop group, seen on all seven machines. Shombith, backend: the `launch-flags` deploy.

- **Read again on 2026-11-22, nothing to fix here:**
  - Shombith, backend: the `launch-flags` script not deployed (E-930ca435ca), the `weekly_challenge` board (42
    sightings on five other machines), Vivox (about 38).
  - Code that changed since the one or two sightings, so the reported line no longer matches and a new capture is
    needed: the menu spotlight's `OnPath` (E-15b4eb64f0), `KitRectMask2D.PerformClipping` (E-4ae8006406),
    `Crystal.ActivateCrystal` (E-57b430e550), the Meerkat zap (E-f19547a0fb), the wormhole frustum error (E-fcf50f15ac).
  - One edit-mode session on Garrett's machine where the app never booted: the "not found at injection time" family
    and the three toast `Start` errors (E-cb6faeeaa6, E-eb8720ddfc, E-b72940176d).
  - Yash's machine: the Rider folder (51 sightings) and about 25 failures of Claude's own editor commands, compile
    gates and Unity sign-in, none of them the game.
- **With the multiplayer work (81 issues):** Relay, transport, lobby, session and party errors, including today's
  two-machine test (E-0a098d80df, E-e5ff2abb8c, E-e6054bc064, E-fda866d511, E-ced2f8d740, E-cd8ad9dbfe,
  E-abc13c880b, E-b2c9301f4c, E-f4fd02cb76, E-afa8c57ab8) and the "address already in use" family on Yash's and
  Garrett's machines. One has a known cause nobody has fixed: `NetworkSceneObjectGuard.NeutralizeStray` strips a
  stray NetworkObject with `DestroyImmediate` inside a physics callback, which Unity refuses, so the stray stays
  (E-6bc7e07601, five machines; the B16 guard).
- **Shombith, backend (23):** Vivox is not set up for this UGS project (`'server' is null or empty`, 403 on the
  credentials), 401 / token refresh failures, two Cloud Save writes that failed after four attempts, and the
  `weekly_challenge` board with no weekly reset (#1585).
- **Charles, FMOD content (3):** Manta Boost Activate loop (E-cdf0c783c1, T-20261015-4996) and the two Morningstar
  events missing from the built banks (E-b6c18a87a2, E-eee0bbbdf4).
- **Owners' systems (14), not committed here:**
  - Garrett: the gyroid colony's seed-handoff check fails (E-faa24ff5b6, E-0221e91bca, three machines); the
    chain-fire prism effect fires a gun whose projectile pool was destroyed (E-debe17fb43, E-11a0f573e2, #1774);
    the Scarab's crystal morph needs `Solid.056 (EdgeArcs)` Read/Write enabled (E-f876d5f10a); the Honeyguide's
    impactor container has an empty crystal-effect slot (E-f8152d07a5).
  - Shombith: destroyed mask / RectTransform in a uGUI rebuild (E-4ae8006406, E-3233be5687, E-9d5b82005a,
    E-cbdc6be185; T-20261025-0c78, needs a capture); Block shown before the friends service starts (E-5bea1a27c8);
    the menu spotlight runs on after its target is destroyed (E-15b4eb64f0, with Caleb); Serpentine's card lists no
    vessel the player owns (E-1f8f2b4960).
  - Arcade preview: "no gameplay camera to lend" (E-1eea72bc60, four machines), a deliberate diagnostic.
- **Needs a capture (23):** errors with no project frame, or seen once on code rewritten since. Among them Unity's
  `t.GetParent() == nullptr` assertion (E-73d255442d, three machines), a uGUI mesh over 65,000 vertices on
  Shombith's machine (E-281310eb70), the wormhole's "Screen position out of view frustum" (E-fcf50f15ac, not seen
  since the wormhole was rebuilt on 11-19), the `[AppManager] ... not found at injection time` family in edit mode,
  and Skein's "Turn started with no course" in Play (E-598aa7898c).
- **Silent for a month or more (57):** last seen before 2026-10-21 on machines that still send. Not looked at
  one by one; a new sighting brings one back to the top of the next sweep.
- **Not code (179):** machine environment (142: Garrett's video codecs, `Library` files locked by a second editor,
  Unity account and network errors, a build profile without the Authentication scene, the Rider folder above),
  Unity editor internals with no project frame (24), Claude's own editor commands failing (12:
  `capture_game_view`, `/api/exec`, the AI assistant's `connection.state_change`), and the ledger's own test (1).

## 5. Every issue's outcome (2026-11-20)

Ids without their `E-` prefix. FIXED: fixed today. ALREADY: fixed earlier, marked today. VALIDATING: being proven
since before today. MP: with the multiplayer work. ENV, EDITOR, TOOL, TEST: not code. BACKEND: Shombith's. FMOD:
Charles's. OWNER: section 4. CAPTURE: needs a capture. STALE: silent for a month or more.

- FIXED (11):
  0f0eb8a59f 111d87fec0 245165ae01 3e99fba873 46ca22c3ef 5f2ee86d9b 75a12f0559 b616bf230d c703a8f80b d6b3d6f496
  e061201544
- ALREADY (15):
  17461650a8 1f1ff22829 2f25b16a12 376e5a6f8d 4065bcae2a 4ad9e5ca21 5103c76904 5713660fbd 5a15f5e924 6020da4524
  6b08617cca 8780898fab cb11787d50 edc6a81429
  0de9ec6c70 (party recovery after Stop, `93765d6aa8`)
- VALIDATING (11):
  14bef8c883 251530c87b 3455204aad 603d7f129d 76248f9266 76d7341dae 79b40242f7 7a0e239d28 95af7aa88a c52c39070d
  f3658978b8
- MP (81):
  002734c541 0125d8211e 0a098d80df 0a427c50aa 0edf9dfeaa 0ef8eba542 183fb7b4d5 187231bd6b 1a188c52a2 1fd0145e5d
  2171c71550 3cf2e96718 3e1ec07e1f 3e9077e16b 401a4f6ec5 4559c252c9 4c0f5f8d33 4d0d17e44b 4e2cacc9d8 50d1b641dc
  554961be6d 55c19c8f2b 5692ad45af 5b3fdac4a4 5fa838820d 625609559e 62ac69194a 69d8f59062 6b79cd07f1 6bc7e07601
  6f8a396c25 71cedd035d 71e3ad3027 756b8af285 7d8ce3b9c2 81100c14a5 8186f3205f 849115e303 853e9f9090 8ab5bbf2a3
  908f18b36f 90ae02dce6 9a3e719250 9befe1d612 9e181c28f7 a22e91689e a2a3f23a3c a9ca990531 abc13c880b abcd20023a
  ad793f31fe add091a12b afa8c57ab8 b2c9301f4c b50054597d c223e6e8e9 c2a4d444b8 c407a02dbc c4b8b2d53e c523697cae
  c93e2a9474 cd8ad9dbfe ced2f8d740 d038e41c9d d0e25fe166 dc45515190 e0844806c9 e0d6e82a03 e3eed3e493 e5ff2abb8c
  e6054bc064 f18360ba1d f1dc9191b6 f4fd02cb76 f900f1f48d fa0982802a fa3a8bf2c0 fae86e6882 fda866d511 fdf6dcdfc7
  ff763c29c3
- BACKEND (23):
  078446dd03 2716e55218 33876f4909 4463d4fc1c 5c27bd1550 742744315c 8a0a0c4bb4 8e979cd5be 9b3f50bb34 9f61a934b0
  a8cb6be7ff aa2bfdf370 ac1a17e953 ae8d2e4fa2 af714de326 b389bd51d7 b7e16abd76 be1ab728fa c8e2f49696 ca127debd0
  e5c44d7377 e7bdcce56e fffbda0c5b
- FMOD (3):
  b6c18a87a2 cdf0c783c1 eee0bbbdf4
- OWNER (14):
  0221e91bca 11a0f573e2 15b4eb64f0 1eea72bc60 1f8f2b4960 3233be5687 4ae8006406 5bea1a27c8 9d5b82005a cbdc6be185
  debe17fb43 f8152d07a5 f876d5f10a faa24ff5b6
- CAPTURE (23):
  05e4645aad 1721f99ea8 1b416ae026 1e7b21606a 22344fbacd 2367abc157 281310eb70 41c5e7a809 4445f3521c 57b430e550
  598aa7898c 73d255442d 78e5f3122b 80426dcfb6 8a31922102 93bb3fc04a 99d4d23e58 9fce069a8c b872184a91 bb0801d0dc
  f19547a0fb f6825303a7 fcf50f15ac
- STALE (57):
  003c05338a 0063ca5460 0084b9a5a6 0febd0fa90 18bfa45b5a 1a37dc048f 1bac401028 1ea298a4bc 1f2b9b867b 20f939a2fa
  2294d7e48b 24400ce3c5 28083172e6 2fdd4bd1ee 32addbd21c 3c585ab5f3 54be168eb9 58954f7f1c 5bf4159451 6bde731994
  768535ee5a 79952bd865 7c9f07bec9 7eb0b887f2 818bd55cce 84237fd8d2 89bf9930c1 9ed5f7c109 9f08f3d857 9fe3e1b54c
  a717aff812 a9dd76681a aaff34252c ae3f066ffb b1dc953670 b23157117d b8c609adec c06496382a c11906bacf c752caf6be
  c928286e9f ca00d5ef36 d7cf8db622 db8386c321 df6378a670 e5defe493b e65af9197f ee5d3d0eab efc775ff71 efda4b2237
  f1681b036f f3a44fed1c f617c39622 fa9f643cd7 fc9c4c779c fcf19bd06c febb83dcaf
- ENV (142):
  0061e6c5f7 011f8d520d 01b3e5fd59 01cf00ddb4 0397b44bed 046076db36 0507a960f6 05438e1d61 084a85b821 0a832d3776
  0ac0d710cc 0adce869a9 0c7c8b3d0f 0e219b2c5d 102354e1f2 15034bdc73 15885ab856 15e3c23f46 16885c8baa 19b5e2e213
  1d865224da 1e1a6dabc9 1fbcdd5e4d 208ecf1d88 21903a14f4 21b9961e80 247fc88ce0 25b4ba509d 273c2f99c5 2a061815b6
  2be77d57a6 2cd72006ea 2eb26581a5 2f27c26cfe 33f6725d3d 3b7cdfcf7d 3cf50682ff 43613e6a88 46e1d3f89c 492b512064
  4a47abc679 4add71f9f5 4bd74219e7 4c62e1381c 4ca5823107 4cd7f6d77b 4f543b3fb8 516daa47ca 54b04ca859 54eba394a6
  5704e118df 57800baab0 57a239cbed 5b908ffe22 652847526d 65638634f3 66c1bee5bf 69c55a96e3 6a2fe16801 6c5e0609b0
  707d3265ce 70e05e3f21 7229201e16 74aef63b3d 7712c9fd63 7799a58803 789aa7a820 792cc7aad1 7d2fae3ddf 7fa56946fe
  8162d08fd4 818ec86bd7 82eb7b2aa2 843006179c 85c9d9ad01 86049370b8 888f918ae4 892cf10314 8d31fa49f2 8f8126a76c
  907adc2b84 967cc14e66 972e307f5e 97c743d574 98a4a68b3c 9ac7e65c2e 9adaaaec66 9f61829c75 a09b67493a a0bd740b03
  a2f5ccdc6a a37b5d90cb a5c45a9a45 a6f683ebb4 a771e8a767 aa2f68903d ac39b2bbe4 acd6b94d3e b02e474cf6 b260a49c69
  b2929e9de8 b2d3e3baa6 b3d043826e b55bf6c7c8 b72940176d b8568409d5 bc503bb960 bd62debc1c c021090fec c04371ccbc
  c04e06d361 c1dffb3937 c72b4a2f90 c758aee5a9 cb6faeeaa6 cde434cc0a ce4f856488 cea5aa7fe7 d257533757 da61ed0d72
  dbe3705efe dd951e4e48 ddabadd8ad ddb09125ab e0969253ac e2135e0133 e349862f50 e4bb9080ed eb8720ddfc ece1330de5
  ef80d03980 f0f2e21850 f2200431ab f4286d786f f42fdb54dd f89b2c13ae fc9629a670 fd64b43840 fe131fc992 ff51e7bd22
  ffa14aaf30 ffb4a34861
- EDITOR (24):
  01a3ab701c 05bd04a49e 19fa85f54b 1aef017e7a 1e767a3761 31bed942ff 3424ad79f9 3a31ac8c46 3a3f07efa7 3f1dc6d742
  3fc7c12978 41e1c36fe8 472f1ed686 5079fe4e71 6b4acf8b65 8326779b3c 8bc1875f13 9dca713157 a574f06fb0 b846bc69af
  c6177045e1 d6a7052ce2 df312d6546 e476e11261
- TOOL (12):
  15940b78c5 1f8c574eac 3c306eac58 49e7cdae67 61bdbed499 6c008f062d 8909c619e5 d286e5f8e2 d8093775c7 e339480c7b
  e5bc8c31c5 f668e8c5a5
- TEST (1):
  8cd155dc89

## 6. Performance (`perf_hunt.py status --refresh`, 2026-10-25)

Gates all OK. **Baselines are per machine since 2026-10-25** (`scene|label|user`; each tester's first valid capture of a
scenario is their baseline, and the 17 older baselines went to the tester whose capture they were). Only each
machine's NEWEST capture of a scenario counts. The flagged regressions fell from 184 to 35; most of the 184 were Caleb's
and Andrew's captures judged against Yash's faster machine. What still stands:
- Grizzly Charge (jtgjones, 10-25): `LateBehaviourUpdate` 0.40 -> 2.44 ms, CPU +35% (T-20261017-19f0).
- Garland (Yash, 10-26): `UGUI.Rendering.UpdateBatches` 0.82 -> 4.65 ms.
- Menu_Main S2 (Yash): `BlackHole.Tick` / `BlackHole.Field` ~0.01 -> 2 ms (T-20261017-9990).
- Regatta (Caleb, 10-16): GC per frame 47 -> 89 KB (T-20261017-2129).
- Andrew's Garland and Bloomrush: 19 lines against his own first capture; check one more capture before acting.

T-20261017-1809 closed: Caleb's next capture read its two markers within his baseline. Open capture tasks:
T-20261015-56dd, -3e0b, -3972, -1551, -7edd.

## 7. Latest activity (generated)

This block is refreshed by `python3 Tools/Build/team_report.py area bug-hunt --write`.

<!-- team_report:begin (generated by Tools/Build/team_report.py; do not edit) -->
_Generated 2026-12-12 from git (last 14 days), who_works_where.py: `python3 Tools/Build/team_report.py area bug-hunt --days 14`._

### Recent changes (25+)
- 2026-12-12 `12672087e` bugledger: 134 open error(s) from gradi's play tests, 12 report file(s) — on another branch
- 2026-12-12 `e8c9198d2` feat(bug-ledger): retire old play-test diagnostics from the branch and the machine — on another branch
- 2026-12-12 `1da1fdf98` bugledger: 73 open error(s) from yskha's play tests, 12 report file(s) — on another branch
- 2026-12-11 `68c41c430` bugledger: 38 open error(s) from belac's play tests, 12 report file(s) — on another branch
- 2026-12-11 `fb5d887c6` bugledger: 42 open error(s) from Will's play tests, 12 report file(s) — on another branch
- 2026-12-11 `83f3aa957` bugledger: 71 open error(s) from Owner's play tests, 12 report file(s) — on another branch
- 2026-12-11 `632d8a878` bugledger: 70 open error(s) from Owner's play tests, 12 report file(s) — on another branch
- 2026-12-10 `96ade366c` feat(perf): unattended phone bench - simulation first, then the Fold 8, batches of fixes — on another branch
- 2026-12-10 `2d9e651cf` bugledger: E-c07a05c183 fixed in 9ed50cbd1b — on another branch
- 2026-12-10 `e3062b7d2` bugledger: E-d4ab3a98d5 fixed in 9ed50cbd1b — on another branch
- 2026-12-09 `759478d50` bugledger: 36 open error(s) from belac's play tests, 12 report file(s) — on another branch
- 2026-12-09 `c97ed24bb` bugledger: 144 open error(s) from Shombith's play tests, 12 report file(s) — on another branch
- 2026-12-08 `56475a14e` bugledger: 142 open error(s) from Shombith's play tests, 12 report file(s) — on another branch
- 2026-12-08 `e9e3d82cd` bugledger: E-a42cb07a70 fixed in 255d91a65d — on another branch
- 2026-12-08 `e51b12542` bugledger: E-b208cbd1a4 fixed in 255d91a65d — on another branch
- 2026-12-08 `c905dbecd` bugledger: E-52f071e2a0 fixed in 255d91a65d — on another branch
- 2026-12-07 `2779fcaf1` bugledger: 34 open error(s) from belac's play tests, 12 report file(s) — on another branch
- 2026-12-07 `3d74e986d` bugledger: 141 open error(s) from Shombith's play tests, 12 report file(s) — on another branch
- 2026-12-05 `b08846d1d` bugledger: 68 open error(s) from Owner's play tests, 12 report file(s) — on another branch
- 2026-12-05 `5e9416177` bugledger: 66 open error(s) from Owner's play tests, 12 report file(s) — on another branch
- 2026-12-05 `16254e1a5` bugledger: 71 open error(s) from yskha's play tests, 12 report file(s) — on another branch
- 2026-12-05 `cad00bca3` bugledger: 32 open error(s) from belac's play tests, 12 report file(s) — on another branch
- 2026-12-05 `c75cba72b` bugledger: 131 open error(s) from gradi's play tests, 12 report file(s) — on another branch
- 2026-12-04 `6c49cc7e9` bugledger: 14 open error(s) from ashle's play tests, 10 report file(s) — on another branch
- 2026-12-04 `f9477b9fc` bugledger: 41 open error(s) from Will's play tests, 12 report file(s) — on another branch

### Also in flight on other branches
- `bugledger/gradi` (Yash, Garrett, 2026-12-11): bugledger: 134 open error(s) from gradi's play tests, 12 report file(s)
- `claude/modest-hawking-7n6ic8` (unattributed, 2026-12-12): feat(bug-ledger): retire old play-test diagnostics from the branch and the machine
- `bugledger/yskha` (Yash, 2026-12-12): bugledger: 73 open error(s) from yskha's play tests, 12 report file(s)
- `bugledger/belac` (Caleb, 2026-12-11): bugledger: 38 open error(s) from belac's play tests, 12 report file(s)
- `bugledger/will` (ownerbynight, Yash, 2026-12-11): bugledger: 42 open error(s) from Will's play tests, 12 report file(s)
- `bugledger/owner` (Andrew, Yash, 2026-12-11): bugledger: 71 open error(s) from Owner's play tests, 12 report file(s)
- `bugledger/shombith` (Shombith, Yash, 2026-12-10): bugledger: E-c07a05c183 fixed in 9ed50cbd1b
- `bugledger/ashle` (HackAttack25, 2026-12-04): bugledger: 14 open error(s) from ashle's play tests, 10 report file(s)
<!-- team_report:end -->
