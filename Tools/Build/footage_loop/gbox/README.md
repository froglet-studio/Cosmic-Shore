# Gbox staging scripts (footage loop shoots, 2026-12-11 to 2026-12-19)

Copied as they ran on Gbox (Windows, Git Bash, Python 3) for the hand-off to Shombith
(`Docs/FootageLoop/HANDOFF_SHOMBITH.md`). Paths are hard-coded to the shoot folders of that night
(`D:/FootageLoop/trailer-eNNN`, `C:/Claude/footage-loop/...`): change `D`, `LOG` and `IN` at the top before reuse.
Every script talks to a running `TrailerShoot` director (`../unity/TrailerShoot.cs`) only by dropping a text script
into its `inbox/` and waiting for `=== end NAME.txt` in `director.log`.

| Script | What it does |
|---|---|
| `run.sh NAME..` | Sends `NAME.txt` director scripts one at a time, waits for each, keeps its log, encodes each recorded take in the background; refuses to start a take after 06:20 (the 2-7 AM window). |
| `lib.sh` | The same for a library list (`order.txt`), with a 10 min cap per take. |
| `enc20.sh NAME` | Raw PNG frames + the take's audio -> 1280x720 60 fps x264 crf 19, AAC loudness-normalised, plus a 4x4 contact sheet. |
| `aud.py NAME` | Cuts a take's audio out of the FMOD non-realtime `session.wav` by the master DSP clock the director logged (`raw/NAME/audio.txt`), exactly 1/60 s per filmed frame. Needs `../unity/fmod_nrt_audio.patch`. |
| `steal.py` | PvP with a visible result: a Squirrel's skimmer drives down an enemy's fresh trail so the wall turns its colour. The best PvP take. |
| `cross2.py` | "A trail stops someone": reads where the trail layer is, sets a victim beside a fresh trail point and drives it across on the exact line, camera placed beside the crossing. |
| `ram.py` | Overtake staging: slows ai0, drives the local hull up its tail. |
| `ref.py` | Reference shot: a fixed mass (crystal, flora, fauna) streams past a level hull 5-20 units away. |
| `prefs.py` | Snapshots the shared PlayerPrefs / EditorPrefs a shoot touches and restores any that differ (the director runs in Garrett's editor prefs). |
| `measure_run.py` | Runs `measure.py` on a machine with no ffprobe (set `FFMPEG_DIR`). |
| `gen_ass.py`, `sbs04.sh` | Burned-in labels and the side-by-side render of a before/after game-fix video. |
| `director-scripts/` | Real director scripts from the Ark voyage shoot (E020): `look.inc` is the look header, `e2*`/`e3*`/`e4*` launch, flank and orbit shots, `s1`/`p1` single shots. |

Lessons that cost a night each: the first boot can hang on the "Play test" picker (set the editor pref
`CosmicShore.TestPurpose.AskEveryPlay` to 0 and restore it to 1 after); an unattended Remote Control session needs
write permission allowed in advance or it stalls on a prompt; Gbox has no ffprobe.
