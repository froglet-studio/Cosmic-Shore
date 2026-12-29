# Video production hand-off: Garrett's "Video gen" project to Shombith

Garrett, 2026-12-20: "give shombith everything he needs to build off of our work here because he has been taking
video production far in parallel."

This is everything the Video gen project built from 2026-11-01 to 2026-12-20, where each piece lives, what Garrett
said about the results, and where it meets your replay pipeline (Replay Uploader, live MP4 recording, the R2 bucket and
Worker, the replay app, Amoebius scene clips). Nothing here asks you to adopt it; take what helps.

## 1. The short version

- **What exists:** a footage *quality loop* (`Tools/Build/footage_loop/`, merged in #2673): it measures a reel, has a
  Claude critic judge it against explicit criteria, proposes one change (a recut, a re-shoot or a game change), judges
  the result blind against the best so far, and keeps only what got better. Tagline briefs let it sell one line
  ("Every trail tells a tale", "Fly with your friends", "A galactic adventure", ...) to one audience.
- **How footage is filmed:** a Unity *trailer director* (`TrailerShoot.cs`) that boots the real game and runs text
  shot scripts dropped into an inbox folder, with stepped 1/60 s frames (true slow motion, any cost per frame) and
  game audio rendered in step through FMOD's non-realtime writer. It was never merged; the latest copy is now in
  this repo (section 3).
- **Honest quality:** not shippable. Garrett (2026-12-13): "you are still learning how to evaluate these. you know
  this is far from the quality we need." The critic was made much harsher after that; the best reels score 43-53 of
  100 against a shipped-trailer bar. Garrett (2026-12-14) on the best one: it does not tell the game's story.
- **What it taught about the game:** much of what held the footage back was the game, not the camera (section 6). Those
  findings turned into real game fixes (take the cell, Ark regrowth, Frenzy rules), most already on bleeding-edge.

## 2. Garrett's standing rules for video (collected from the project; all still apply)

1. Public footage comes from **Unity**, not Amoebius (2026-11-07: earlier Amoebius reels and music-video cuts were
   "amateur"). Report a video with a link to the video, never with a score.
2. **Wide shots and slow motion.** No close-ups where only the vessel shows (2026-11-12).
3. Every reel shows the **four elements: PvP, maneuvering, destruction, creation.** End card: "EVERY TRAIL TELLS A
   TALE" (the house tagline). Earlier trailer end card: "THE PARTY GAME FOR PILOTS".
4. **Points of reference in every shot** (2026-12-13): "viewers always need to know what isn't moving and use those
   things to tell how fast other things are moving." That is why the shards matter. Keep the camera level; the Orca
   follow cam sat at "very strange viewing angles".
5. **Tell the game's story from the lore** (2026-12-14): Cosmic Shore is a galactic adventure. Squads of pilots
   protect an Ark from pirates and fauna, destroy and outcompete the flora in a cell to take it, regenerate the Ark,
   and journey on to a new cell. Each pilot flies a very different vessel. "A few Squirrels flying past prisms", or the
   same with Rhinos, is "not even close". Build reels from `Docs/Canon`, and use canon terms (a "cell", not an
   "escort world").
6. **Taglines** (2026-12-10): he wants to name a line and get a reel that sells it. His list: every trail tells a
   tale; fly and destroy; flow state flying; create, maneuver, disrupt; fly, poop, destroy; a galactic adventure; fly
   with your friends; puzzle through space; blow stuff up; space extraction; a party game for pilots; every vessel
   poops; multi-genre space combat; a casual game for hardcore gamers. Briefs: `Tools/Build/footage_loop/taglines.json`.
7. **If the game limits the footage, change the game** (2026-12-12, 2026-12-17): "a lot of what we expose is a
   problem with the game not our ability to film it." Propose the fix to the system, never a filming exception
   (only a Party game breaks the rules of the HyperSea).
8. **Judge against the trailer bar, not our last reel.** Never report "beat last night's reel" as quality.
9. Gbox (Garrett's GPU PC) shoots ran only 2-7 AM ET, and never share a checkout, branch or Unity project with another
   running session there.

## 3. Where everything lives

### In this repo (bleeding-edge after this hand-off merges)

| Path | What |
|---|---|
| `Docs/FootageLoop/README.md` | The loop's method: criteria, levers, one turn, running it, taglines, shoot look verbs. |
| `.claude/skills/footage-loop/SKILL.md` | The operating card a session follows (`/footage-loop`). |
| `Tools/Build/footage_loop/` | `loop.py` (state machine), `measure.py` (ffmpeg + numpy measures), `judge.py` (critic packets, blind A/B), `cut.py` (renders a recipe), `criteria.json`, `levers.json`, `taglines.json`, `shoots/` (library shot scripts). Self-tests: `python3 Tools/Build/footage_loop/{measure,cut,judge,loop}.py --self-test`. |
| `Tools/Build/footage_loop/unity/TrailerShoot.cs` | **New here.** The latest trailer director (Gbox worktree, 2026-12-15), as a drop-in, outside `Assets/` so nothing compiles it. Verbs listed in its header, plus the later ones: `escort`, `escortlocal`, `estatus`, `waitescort`, `eparam`, `eseed`, `eroll`, `arkcam`, `arklevel` (Ark voyage shots), `upright` (level camera on the hull root), `shields off`, `gamevol`, `ram`, `hold`, `leave`, `camhead`, `camprobe`, `diag`. |
| `Tools/Build/footage_loop/unity/TrailerShootLook.cs` | Look verbs: `colorset`, `sky`, `lens`, `timescale`, `look reset`. |
| `Tools/Build/footage_loop/unity/fmod_nrt_audio.patch` | The local-only FMOD edit that records game audio in step with stepped frames: `CS_FMOD_NRT=path.wav` switches `RuntimeManager` to `WAVWRITER_NRT`, 800-sample blocks (1/60 s at 48 kHz), synchronous update. Applied in a shoot worktree only; never committed to `Assets/Plugins`. |
| `Tools/Build/footage_loop/gbox/` | **New here.** The Gbox staging scripts that made the best takes (see its README). |
| `Docs/FootageLoop/state/` | **New here.** A snapshot of the live loop: the boards, the lever ledger, the footage pool, the next shoot list, the per-take notes of the last four shoots, and the game-fix notes. |

### Not in this repo

| What | Where | How to get it |
|---|---|---|
| Reels (MP4) | The project's shared files (`footage-loop/reels/`): trail-tale 001-022, fly-with-friends 002, galactic-adventure 002 (rejected), best-006. | Garrett can share them; they are 50-60 MB each, so they stay out of git. |
| Raw takes | Gbox `D:\FootageLoop\clips-e017` ... `clips-e021`, `clips-fix01`, `clips-fix01b` (encoded 720p60 with game audio); raw frames in `D:\FootageLoop\trailer-e0NN\raw` (large, deletable). | On Gbox. A natural first load for your bucket: Replay Uploader's "Add video file" (`v_` ids). |
| Before/after game-fix videos | Gbox `C:\Claude\game-fixes\` (01 take the cell, 02 regrowth, 02 frenzy, 03 frenzy comes down, 04 one Frenzy rule). | On Gbox; the notes are in `Docs/FootageLoop/state/game-fixes/`. |
| Shoot worktree | Gbox `D:\CosmicShoreBuild\loop-latest-wt` (the director and FMOD patch, now copied here). | Not needed any more. |
| The voyage reel treatment | Project files `footage-loop/story/VOYAGE_REEL.md`. | Kept out of this public repo on purpose: it retells unreleased canon (Froglet's first rule). Ask Garrett. |
| Critique pages | Footage critique (2026-11-13): https://claude.ai/artifact/2enQ86ngsqKiSMbQ6rPe4R; eight ranked game changes the footage exposed (2026-12-13): https://claude.ai/artifact/Ko7HXvQEFP9zbYSfP7f973; the Frenzy explainer: https://claude.ai/artifact/QfFprgdcLC14qaaL91sw9B. | Private to Garrett until he shares them. |
| Older branches | `claude/project-thread-qhoug0` (PR #1925, open: the story flywheel, `Tools/Build/story/`, measuring what playtesters return to; the first `TrailerShoot.cs`), `claude/project-thread-0yymx9` (the 2026-11-07 trailer cut, `Tools/Build/trailer/`). | Superseded by the footage loop; mine them for ideas only. |

## 4. How a reel was made (the pipeline that worked)

1. **Shoot list.** `loop.py` writes a shoot request with a draft director script for the lever it wants to try
   (`experiments/ENNN/shoot-request.md`); a person or session turns it into director scripts
   (`gbox/director-scripts/` has real examples).
2. **Film on Gbox.** Unity with a window (batchmode has no volume stack, so no post): `Unity -projectPath <worktree>
   -executeMethod CosmicShore.Editor.Trailer.TrailerShoot.Run -trailerDir D:/FootageLoop/trailer-eNNN -trailerScale 150`,
   with `CS_FMOD_NRT=D:/FootageLoop/trailer-eNNN/session.wav` set for audio. Scripts go into `inbox/`; answers come back in
   `director.log`; frames land in `raw/NAME/`. `gbox/run.sh` sends scripts one by one and encodes each take in the
   background; `gbox/aud.py` cuts that take's audio out of `session.wav` by the master DSP clock the director logged.
3. **Encode.** `gbox/enc20.sh`: 1280x720 60 fps x264 crf 19, AAC 192k loudness-normalised, plus a 4x4 contact sheet.
4. **Add to the loop.** `loop.py add-footage ROOT clip.mp4 --exp ENNN`, `loop.py pool-tags ROOT` (the critic tags
   elements and shot kinds), `loop.py recut ROOT --exp ENNN`.
5. **Judge and decide.** `loop.py next ROOT` until it says DECIDE; the critic writes `judgments.json` from phone-size
   sheets and a blind A/B `answers.json`; guards veto any change that makes a shot look cheaper.

What reliably worked on screen: the Photic colour set with `sky _CellOverlayStrength 0` (other sets repaint the sky
milky); filming inside real matches (Headlong, Breach, Warpline, Cleave, DogFight, Joust), not the menu sea; big hulls
chased 60-100 units back; packs ploughing walls as the hook; close cameras for blasts; `steal.py` (a Squirrel's skimmer
turns an enemy trail its colour: the best readable PvP); trail impacts on the Joust floor (they hit every time); the
Ark voyage shots `orbit ark`, `arkcam` and the nucleus guard ring. What failed: Multiplayer2v2CoOpVsAI and Elimination
never start from the director; many modes force their vessel; only ~1 in 4 open-space trail crossings hit.

## 5. Where it meets your pipeline

| Your piece | Our piece | Fit |
|---|---|---|
| Replay Uploader and live MP4 recording (real players, any camera the player saw) | The director films staged, scripted moments with stepped frames and game audio | Complementary. The loop's biggest open gap was **real player footage** (the story flywheel's analytics never connected). Your `original-videos/` are exactly that. |
| `raw-replays/` kept "for re-rendering with other cameras later" | The director's `replay FILE [SECONDS]` verb opens a `.cstheater` in its real scene and films it with any director camera (`chase`, `orbit`, `ots`, `tq`, `rail`, `crane`) and `slowmo N` | This is the re-render with other cameras. One extra step: stepped capture plus FMOD NRT audio. |
| The replay app's `analysis/` (scores, feedback) | `measure.py` (19 measured criteria, no AI needed) and `judge.py` packets (critic prompt with 0-3 anchors, the shipped-trailer bar) | `measure.py` runs on any MP4 with ffmpeg and numpy; its JSON could be written straight to `analysis/<replayId>.json`. |
| `reference-trailers/`, `generated-trailers/` | `cut.py` (recipe to reel: beat-cast cuts, bar-aligned slots, slow motion, grade, end card, two-pass loudness) and the tagline briefs | A generated trailer is a `cut.py` recipe over a pool of your videos; the blind comparison is how to tell whether a new one is better. |
| Amoebius `amoebius_scenes.py render --clip` (autopilot clips per Atlas scene) | The loop's critic | Fine for the Atlas; for public footage Garrett chose Unity (rule 1). |

Suggested first step if you want it: point `loop.py brief` at a pool built from a handful of your replay MP4s
(`add-footage` each), run one judge pass, and see which gates real play passes that staged footage never did (crowd,
readable PvP, real stakes).

## 6. What the footage exposed in the game (and what was done)

| Gap | State |
|---|---|
| Squads never took a cell (only the Squirrel role cultivated) | Fixed: `ArkEscortRun.Claim.cs`, the flare on pacify. Before/after filmed. |
| The Ark's wounds never regrew on screen | Fixed: `ArkReactor.WoundEmpty` (heals the biggest hole rim-inward). |
| Frenzy never came down | One rule for every cell (whole-cell load, 85% exit), vessel rules during a Frenzy, no exceptions outside Party games (#2954, #2968, #3007, #3009, merged). Measured frame cost per prism and fauna count on Gbox to ground the next step. |
| Squad roles don't read; a squad never holds a flank | Open. |
| The Ark pitches 35 degrees in flight; Boneyard and Maw run at 4-6 fps | Open. |
| Pirates are not in the game | Open (rival Arks proposed). |
| Trail hits "smash through" instead of stopping; shield capsules; pale, unlit hulls; milky non-Photic skies; hex overlay behind small hulls; flat blasts; PvP has no visible result; no impact sounds | The eight ranked game changes doc; none started as its own thread yet. |

Per-take ratings and what each shoot learned: `Docs/FootageLoop/state/findings/e017-e020-NOTES.md`. The loop's own
lessons (which levers won or lost, and why) are in `state/ledger.json` and the boards.

## 7. Open threads you could pick up

- The galactic adventure reel: the only brief that can pass Garrett's story bar, and it needs the open game gaps
  above (take a cell on screen, squad roles, pirates, sailing into a new cell).
- Real-play footage into the loop (section 5).
- The nightly shoot ran as a scheduled task in Garrett's project; it is his to keep or stop, and it never needs to run
  while you use Gbox.
- `TrailerShoot.cs` was written against bleeding-edge of 2026-12-15 and has not been compiled against today's tree.
  Before moving it into `Assets/_Scripts/Editor/`, run `bash Tools/Build/unity_refcompile/run.sh` (the verify rule).
