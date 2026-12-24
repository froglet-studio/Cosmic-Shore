---
name: footage-loop
description: Run Cosmic Shore's footage quality loop - critique a reel against explicit criteria, detect what keeps failing, try one change (cut, re-shoot or game look), critique it blind against the best so far, keep only what made it better and never what made it look cheaper, and log every experiment so the next one builds on it. Use on "/footage-loop", "make the footage better", "improve the reel", "the trailer still looks amateur", "iterate on the video", or before cutting any new reel.
---

# /footage-loop

Garrett, 2026-12-09: not another try, a system that improves the footage with each experiment. Read
`Docs/FootageLoop/README.md` first; it is the full method. This skill is the operating card.

## Every session

1. `python3 Tools/Build/footage_loop/loop.py next /mnt/project-files/footage-loop` and do what it says. Repeat until
   it says WAITING or READY, or you run out of budget. Never skip a step it asks for.
2. **JUDGE** an iteration: read every sheet in `iterations/N/judge/` (phone-size frames) with the footage critique's
   ten tests (`/mnt/project-files/critique/SKILL.md`), answer each question on its 0-3 anchors, name the shot and time
   that decides it, tag each shot's elements (pvp, maneuvering, destruction, creation), list the cheap tells. Do not
   read the ledger or the lever first; judge the frames.
3. **COMPARE** blind: read `experiments/E/pair/*.jpg`, answer L, R or = per pair and X, Y or = for the video, without
   opening `.key.json`. If you could tell which side was which from content, say so in `why`.
4. **DECIDE** with `loop.py decide`. Never overrule a guard by hand; if a guard is wrong, fix the guard in a separate
   commit with the evidence.
5. A run broken by a bug in the tools: fix the bug, `loop.py void ROOT E --why "..."`, and try again. A void is not a
   rejection.
6. When a rejection teaches something the levers do not know, change the tool or add a lever with `learned_from`.
7. Report to the person with the video and `board.md`, leading with what moved and what is blocked, never a score
   alone.

## Gbox (shoot and look levers)

Shooting needs Unity on Garrett's machine through a Remote Control session. First find any other Claude or Unity
running there and never share its checkout, branch or Unity project; use a separate worktree. Never touch
`C:\Claude\parity-golden`. The director is `Tools/Build/footage_loop/unity/TrailerShoot.cs` (copy it into the shoot worktree's `Assets/_Scripts/Editor/Trailer/`; staging scripts in `gbox/`; hand-off: `Docs/FootageLoop/HANDOFF_SHOMBITH.md`); the loop writes a draft script per shoot
experiment. Measure each take before adding it; phone uploads cap at 30 MiB.

## Rules that do not bend

- Every reel shows the four elements; wide and slow over close-ups; end card "EVERY TRAIL TELLS A TALE".
- A change is kept only on evidence: guards, gates, the blind comparison and the score.
- One lever per experiment, so the ledger can say what helped.
