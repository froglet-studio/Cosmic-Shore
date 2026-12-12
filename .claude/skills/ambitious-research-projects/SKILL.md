---
name: ambitious-research-projects
description: Use when taking on an ambitious, open-ended research or R&D project, to plan how to calibrate, verify, prune ideas, and split work across agents and threads.
---
<!-- Shared from froglet-studio/froglet-tools (.claude/skills/ambitious-research-projects). Edit it there: tools/froglet_sync.py overwrites this copy. In a game other than Cosmic Shore, read .froglet/RULES.md section 3 first: this game's trunk, checks and team come from .froglet/game.json. -->


# Running ambitious research projects

High-level practice for long, open-ended discovery work (drawn from a transcript on AI prompting for scientific discovery, refined in Froglet's lifeform research).

## Principles
1. **Calibrate first.** Before a model claims anything new, make it reproduce a known textbook or ground-truth result, and report how close it came.
2. **Set bars before running.** Each bar is a number with a floor that must pass and a stretch goal. Report pass or fail against it, not impressions.
3. **Verify independently.** The check must be separate from what produced the work: held-out or cross-validated data, headless tests, conservation or invariant asserts. An in-sample fit proves nothing when the model has enough freedom to fit anything.
4. **Generate wide, then prune hard.** Produce many candidates, filter on novelty and on the bars, and record which ideas died and why.
5. **Cheap proof of concept, then scale.** Try a tiny slice (one part, three samples) before the full corpus or long run.
6. **Bound resources.** Give every run a time or compute budget; do cheaper work while long jobs run.
7. **Report cost and failures.** State what each improvement cost elsewhere and name the worst cases.
8. **Bimodal fidelity.** Each element is either rigorous science (with a real oracle and calibration) or deliberately bonkers and judged on being striking. Never aim for almost-real; that is the uncanny valley.

## Splitting work across agents and threads
- One goal and one owner per thread. Fan out only independent work, and give each worker its own bar and verifier.
- Hand a reviewer the output and the bar, not your conclusion.
- Briefs state the goal, the bars, what has been ruled out, and where the data lives.
- Keep long runs in-turn with bounded check-ins, since idle sessions can be reclaimed. Save checkpoints and data to shared project files so another thread can resume.