# The footage quality loop

Garrett, 2026-12-09: "your plan should be to create a loop that can use your ability to critique ... addresses those
issues, tries again. sets criteria that you need to pass and works to detect the ongoing problems, try new
solutions, and critique those solutions to determine whether things are getting higher quality or cheaper looking.
i don't just want another try. i want a new system that can solve the issues and improve the quality with each
iteration on its experimentation."

This is that system. It does not make a reel; it makes each reel better than the last one, and writes down why.

## The parts (`Tools/Build/footage_loop/`)

| File | What it does |
|---|---|
| `criteria.json` | The bar: 19 measured criteria (from the trailer taste guide) and 13 judged ones (the footage critique's ten tests and the four elements), each with a threshold, a weight, and whether it is a **gate** (must pass before anyone sees the video) or a **guard** (vetoes a change that makes the picture cheaper). |
| `measure.py` | Measures a video with ffmpeg and numpy: cuts, shot lengths and escalation, opening motion, empty space ("ship on black"), subject size and contrast (saliency), focal jumps, palette, loudness and true peak, cuts on beats, the quiet hole, frozen frames, end card, and per-shot sharpness, banding and clipping. |
| `judge.py` | Builds what the critic looks at (phone-size sheets, the first 3 s, a prompt with the 0-3 anchors) and checks its answers; builds a **blind** A/B of two iterations (left and right shuffled, key hidden) and unblinds the answers. |
| `levers.json` | Every change the loop knows, in three layers: **cut** (an edit of footage we have, runs in the cloud), **shoot** (new footage from the Unity trailer director on Gbox, with draft director scripts) and **look** (a change to the game). Each lever names the criteria it should move, the guards it risks, a cost and a prior. |
| `cut.py` | Renders the cut layer of the recipe over the shot pool: drop, order, bar-aligned slots, trims, punch-in, grade, deband, interpolated slow motion, end card, music hole, two-pass loudness. Writes the cut list, so measuring and judging see its cuts. |
| `loop.py` | The state machine: `init`, `next`, `score`, `detect`, `propose`, `try`, `decide`, `add-footage`, `recut`, `void`, `status`. |

## One turn

1. **Score** the best iteration: measured criteria by `measure.py`, judged ones by a critic reading the packet.
2. **Detect**: every failing criterion, its gap, the shots that fail it, how many iterations it has failed, and which
   layer can still move it. A problem whose cut levers are used up goes to a re-shoot; one whose shoot levers are used
   up goes to the game (a look thread). A problem with no lever at all asks for a new idea in `levers.json`.
3. **Propose** levers by expected gain per cost, where the expected gain uses the ledger: a Beta posterior over each
   lever's prior, updated by every keep and reject.
4. **Try** one lever on top of the current best recipe. Cut levers render a new iteration; shoot and look levers write a
   request (and a draft director script) and wait for footage.
5. **Critique** the result: measured, judged without being told what changed, and compared blind with the best.
6. **Decide**: kept only if no guard trips (each shot against the same moment of its source: sharpness, banding,
   crushed or blown pixels), no passing gate fails, the blind comparison does not prefer the old frames, and the score
   or the targets went up. Kept changes join the recipe, so experiments compound; a rejected variant is retired, and an
   escalating lever's stronger variants go with it. A run broken by a bug is voided, not counted.

Lessons become levers: when E005 (`c_drop_empty`) lost the only destruction and creation shots, the cutter learned
to keep the only shot of each element the critic tagged, and that became a new lever (`c_drop_empty_keep_elements`,
kept in E006). That is the loop improving itself, not only the video.

## Running it

```
python3 Tools/Build/footage_loop/loop.py init ROOT --video reel.mp4 --bpm 123
python3 Tools/Build/footage_loop/loop.py next ROOT        # says exactly what to do now; repeat
```

`next` answers one of: JUDGE (write `judgments.json` from the packet), COMPARE (write the blind `answers.json`),
DECIDE, TRY (the best lever), WAITING (footage or a game change), or READY (every gate passes and the score is at
least `pass_score`). The project's live loop is at `/mnt/project-files/footage-loop/` (`board.md` is the summary).

Re-shoots: run the shoot request on Gbox through the trailer director (`TrailerShoot.cs` on the story branch; never
share a checkout or Unity project with another running instance), encode each take, drop takes `measure.py` calls
mostly empty, then `loop.py add-footage ROOT clip.mp4 --exp EXP` and `loop.py recut ROOT --exp EXP`.

## Honest limits

- The critic is a Claude session; the blind comparison hides which side is which, but the critic can sometimes tell
  from content. The measured guards do not depend on the critic.
- Measured criteria are proxies (saliency is not "the subject"); the judged criteria carry the taste. When they
  disagree, the screen wins, as in the footage critique.
- Cut levers can only rearrange what was filmed. The first loop run (2026-12-09) shows the ceiling: the reel has 34 s
  of gameplay, no staged teach shot, no crowd and no readable PvP, so those gates wait for shoot and look levers.

Self-tests: `python3 Tools/Build/footage_loop/{measure,cut,judge,loop}.py --self-test`.
