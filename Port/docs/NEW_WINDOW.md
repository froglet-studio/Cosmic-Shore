# The new Amoebius window: "Say it. See it."

Shombith, 2026-12-20: Amoebius becomes a lean input-output engine. Claude is the input, the engine is the output; the
engine plays one level, silent, and the window around it holds everything else. It replaces the FOCUS page (same
`Page.Focus`, `--page focus`, the FOCUS chat scope) and opens on the layout last used, or the one named:
`--page focus:theater|duet|reel`. The rest of the launcher stays one click away (**All pages**).

Amoebius opens here (Shombith, 2026-12-22): with no page named, and for `--page play`, which is what the Froglet Hub's
Play button sends. So does a level's or the whole game's link (`amoebius://play/MODE`, `amoebius://start`) whose game
has to be built first, because the build is over a day old or another commit's: the view shows the build's steps and then
the link's level, with sound (2026-12-25; a link whose game is ready still starts it with no Amoebius window). The classic
pages still open first for another page by name, a refused link, `--auto`, a docs screenshot, and the first start on a PC
(`LauncherApp.OpensNewWindow`).

## What the person sees

- **The bar**: the mark (Nucleus, Mitosis, Pseudopod A, Hex membrane: click to pick), the branch, the **level** (every
  arcade and arena card in the workspace, read like `tools/amoebius_scenes.py` does: `ArcadeCards.cs`) at **I1-I4**
  (switched at once on the running engines with the control port's `play MODE I`, or `menu`), **Reload**, the turns
  (**Undo**, the count, **Redo**), the layouts, **Ship** and **All pages**. Amber pulses along it while Claude works.
- **Theater**: the game fills the window; the dock floats over it and folds to one slim pill while the game has the
  keys; Claude's last steps fade in at the top left while it works and nine seconds after.
- **Duet**: the conversation (the same chat items as the AGENT page) and the dock on the left, the game on the right,
  the turns under it.
- **Reel**: two engines side by side, A and B. A request asks Claude for two takes of the change as live values, not
  file edits (`ReelTakes.cs`): take A is set on A and take B on B with the control port's `set`, the person plays both
  and picks **Keep A**, **Keep B** (Claude then writes it into the project's files, an ordinary turn) or **Neither**
  (the old values go back).
- **The dock** is Claude Code's controls: the project (only Cosmic Shore runs here; another says where it runs), the
  model, the effort, **Frame** (a picture of the game goes with the words: the engine's `screenshot` into the sessions
  folder, which every chat may read), the mic (Windows dictation) and Send / Stop.
- **Point and ask**: Alt+click, or right-click a view that is not being played: the card names what is under the
  pointer (the topmost visible UI element from `ui_at`, else the 3D object from `pick`, which falls back to renderer
  bounds when no collider is hit) and offers Slower, Bigger, Recolour, Why does it do that?, or the person's own words.
- Click a view to play it: its keys, mouse and wheel go to that engine until a click lands outside it.
- Shortcuts while no view is played: Ctrl+1/2/3 the layouts, Ctrl+Z undo, Ctrl+Shift+Z or Ctrl+Y redo.

## Turns (`TurnStore.cs`)

Every request that changes the workspace is a turn. Before a request is sent the working tree is snapshotted (tracked
and untracked files, ignored ones left out) as a commit made with a throwaway index, so the person's own index, branch
and stash are never touched; refs under `refs/amoebius/turns/` keep the snapshots from being collected. When Claude's
reply ends, a second snapshot is taken: if it differs, the turn is recorded and the engines reload. Going to a turn
rewrites only the files that differ. A new request after an undo drops the undone turns. **Ship** puts the applied
turns' titles in the GIT page's commit message; committing and pushing stay the person's own step there.

## The engine link (`--link BASE`)

The player's `--link BASE` (`src/CosmicShore.Player/EngineLink.cs`) publishes every presented frame into `BASE.frame`
and reads the host's input from `BASE.input`; the launcher's side is `EngineLinkClient.cs`. Both are plain files
mapped into memory (no GL in the launcher's reader, no sockets, any language can read them).

`BASE.frame`: a 64-byte header, then the pixels (RGBA, the bottom row first, room for 2560x1600).

| Offset | Type | Field |
|---|---|---|
| 0 | int | magic `AMFR` (0x52464D41) |
| 4 | int | version (1) |
| 8 | long | sequence: odd while the engine writes, even when the frame is whole (a seqlock) |
| 16, 20 | int | width, height |
| 24 | long | the engine's frame number |
| 32, 36 | float | frame ms, simulation ms |
| 40 | int | pixel capacity in bytes |
| 44 | int | the engine's process id |
| 48 | long | UTC milliseconds when written |

`BASE.input`: magic `AMIN` (0x4E494D41) at 0, version at 4, a long sequence at 8 (the same seqlock), then focus (int,
16), mouse x and y in frame pixels from the top left (floats, 20 and 24), buttons (int, 28: 1 left, 2 right, 4
middle), the wheel's running totals (floats, 32 and 36), and from 64 one byte per key, indexed by the Input System's
`Key` value. While focus is 0 the engine releases every key and button it holds.

The read-back is asynchronous (two pixel-pack buffers, the previous frame mapped while this one copies), so the window
shows the frame before last and the engine never waits on it. The window asks the engine to render at its slot's own
pixel size (`resize WxH`, 300 ms after the slot stops changing).

## What runs where

- Engine A is PLAY's game (`LauncherJobs.Play(args, silent: true)`): built from the workspace, started hidden with
  `--hidden --size --control-port --link` and the level (`--arcade MODE --arcade-intensity N`), audio off. Claude is
  told its control port (`game_attach`).
- Engine B (Reel only) is a second player from the same build, offline and silent, with its own profile (the PLAY
  profile plus `-reel`); it stops when Reel is left.
- Code: `LauncherApp.Focus.cs` (the page, bar, layouts, dock), `LauncherApp.FocusEngines.cs` (A and B, frames, input,
  control commands), `LauncherApp.FocusTurns.cs` (levels, requests, turns, Ship, point and ask, takes), `Membrane.cs`
  (the look: ink, one plasma mint, amber while Claude works). Tests: `tests/CosmicShore.Launcher.Tests/TurnStoreTests.cs`,
  `NewWindowTests.cs`.

## Checked, and not yet

Checked on Linux under Xvfb with real clicks and keys (2026-12-20): all three layouts streaming the real engine
(software GL, 3 to 9 frames a second there), START pressed in the game through the window, Reel's two engines side by
side, point and ask, Ctrl+1/2/3, keys reaching the engine's input file. Not yet run: on Windows, a real Claude request
becoming a turn and its undo in the window (the turn store itself is unit-tested), and a Reel take applied by Claude.

## How an engine starts quickly

- `MetaIndex` (`Port/src/CosmicShore.Content`) keeps what a start needs from the project's metas in
  `<temp>/amoebius-index/`, and opens only the metas whose time or size changed.
- `ReadAhead` keeps the pictures and models the last boot used in the same folder, and reads them on up to four other
  threads until the main menu loads. The loading thread still makes every texture and mesh, in its own order.
- Both are only a help: delete the folder and the next start reads everything as before, and writes it again.
- One warm start builds at a time (`LauncherJobs.BuildTurn`), and a warm start whose host window has closed starts no
  engine.

## Several games and an update side by side

- A build never writes into a folder a game runs from: it takes the first free one of `bin/Release/net10.0`,
  `net10.0-2`, `-3` and `-4` (`PlayerFolders`), and `bin/Release/current.txt` names the newest. A tool that starts the
  player itself reads that file; no file means `net10.0`.
- A warm start beside another running game opens on the build that is there, and one whose build fails opens on the
  last build.
- A player started with `AMOEBIUS_HOST_PID` closes when that process ends, and is ended 15 s later if it is stuck
  (`HostProcess`). Amoebius sets it for the hidden engines of its new window, and for the Hub's warm engine.
- Hidden engines an older Amoebius window left running are closed before a warm build (`LeftGames`).
