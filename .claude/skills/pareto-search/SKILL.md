---
name: "pareto-search"
description: "Choose, set up, run and A/B a search that trades fidelity against size or complexity in any Froglet project, and run the steward loop that turns what a search learns into tested changes. Use for evolutionary, GP, symbolic-regression or architecture searches, or when asked which optimizer to use."
---
<!-- Shared from froglet-studio/froglet-tools (.claude/skills/pareto-search). Edit it there: tools/froglet_sync.py overwrites this copy. In a game other than Cosmic Shore, read .froglet/RULES.md section 3 first: this game's trunk, checks and team come from .froglet/game.json. -->


# Pareto search: fidelity against complexity, with Claude in the loop

Froglet's searches all trade a loss (how far from the target) against a size (how much structure it took): the NCA
lab's capacity search, the .kkrieger -> Amoebius genome, GA-racing genomes, SimFarm. One engine design serves them
all, and one routine improves it: measure, explain, change one thing, measure again.

## The engine
1. **Survival: a band plus hypervolume** (default). Keep the candidates within `span` (5%) of the best loss and
   under the size budget; inside that band rank by non-dominated front, each front by exclusive hypervolume
   contribution (SMS-EMOA); outside it by loss; the best candidate always first. Both ends of the front live in
   every generation, so there is no regime switch to tune (no patience, no floor).
2. **Parameters inside the loop** (default where a structure has parameters). A quarter of each generation tunes
   the leader's parameters with a separable CMA-ES emitter, or the problem's own inner optimiser (gradient
   training, least squares). Blocks of whole operators' parameters beat random ones for the tuner alone near the
   seeds but were a wash beside the band (genome ledger L7), so random blocks are the default.
   **Never run it without the band**: tuning the leader alone won near the seeds and lost every seed far from
   them, where it polishes a leader of the wrong structure; with the band beside it, it held up on both.
3. **Parents**: epsilon-lexicase (MAD epsilon, size as one more case) when the per-case errors are separable
   subproblems (data points, target features: on the lab's feature toy it halved the evaluations); a tournament on
   loss when the cases are parts of one aggregate (the genome's 8 feature-group distances: a wash).
4. **Operators**: probability matching over the edits (grow, shrink, mutate, crossover), credited by the child's
   relative gain over its parent on the primary loss, 10% floor each, prior rescaled to the first rewards. It
   helped on the lab toys and was a wash on the genome; it misleads when parents come from a far-off archive.
5. **Islands and archives**: a Pareto archive of everything evaluated, a MAP-Elites side archive, a lineage cap,
   islands trading fronts.

## Where the code is
- **Every Froglet repo**: `.froglet/tools/pareto_complexity.py` (froglet-tools `shared/tools/`, synced into each
  game), the engine below, pure stdlib: `from pareto_complexity import ParetoSearch, SearchConfig` with
  `.froglet/tools` on `sys.path`. Improve it in froglet-tools, never in a game's copy.
- `pareto_complexity.py`, NCA Ecology Lab Drive folder (`1eY5zmfeK5mnseN-eh1YydC6IV5MLwvWj`), pure stdlib:
  `ParetoSearch` (v2) and `DiamondController` (v1, COMPLEXIFY/COMPRESS, the comparison arm) over one `Problem`
  protocol: `seed`, `evaluate` -> (score, complexity[, cases]), `grow`, `shrink`, optional `mutate`, `crossover`,
  `params`/`with_params`, `param_bounds`, `structure`, `key`. `python pareto_complexity.py` races both.
- froglet-studio/cosmic-shore `Tools/Genome/agenome/selection.py` (PR #1887 into `claude/amoebius-genome`): the
  same pieces in numpy, behind `--survival / --parents / --operators / --tuner` in `agenome/search.py`;
  `Tools/Genome/SEARCH.md` holds the A/B that chose the genome's defaults (band + CMA), and
  `Tools/Genome/bench/ab_search.py` re-runs it.
- The steward loop's pieces (`agenome/steward.py`, `improvements.jsonl` from the search, `LEDGER.md`,
  `--cma-blocks op`) are on `claude/amoebius-genome-steward` (PR #1890, stacked on #1887).

## The steward loop: Claude in the loop
A search is a fast loop that renders around the clock and remembers nothing about why. Run a slow loop on top of
it: a Claude session every few hours (a scheduled task where the run folders live) that
1. **Observes**: the evidence pack (`python3 -m agenome.steward RUN_DIR ...` for the genome; any search can log the
   same): which operator and which edit made each child that beat its parent and survived
   (`improvements.jsonl`), what the leader's loss is made of, what never works, how diverse the survivors are.
   Where the fitness is visual, look at the leader's frames beside the target's.
2. **Explains**: hypotheses that account for it, each with a prediction that could fail.
3. **Condenses**: each one made usable by the search: priors on which operators and bytes to mutate and in what
   ranges, recurring subgraphs promoted to operators, a genome written by hand, a fitness fix where a measure is
   being gamed.
4. **Tests**: every change is an A/B arm against a control at equal evaluations, cheapest check first (genome
   ledger L8 died in a minute of counting before anyone built it).
5. **Records**: the ledger (`Tools/Genome/LEDGER.md`): claim, evidence, test, verdict. Read it before proposing;
   a killed claim is not retried without new evidence.
The product is an understood generator (what works, in which ranges, and why), not only a best genome: it can be
read, edited and carried to the next target, where a blind search starts over. Expect to be wrong: on 2026-11-10
two confident predictions (small CMA blocks; lexicase) lost their tests, and two winners lost when combined on one
target. That is why step 4 is not optional.

## Plateaus: analyse, prune, expand, hold (Garrett's loop, measured 2026-12-12)
When a search or a training run heads for a plateau, alternate:
1. **Detect it honestly.** Judge the plateau on the MEDIAN of the last ~5 checks, over a window longer than the
   gaps between improvements, never on the best-so-far: with noisy checks the best-so-far stalls between lucky
   draws, and the loop expands mid-climb. Calibrate the window on one fixed run first (find the stair spacing).
2. **Analyse why**: is capacity unused (dead units, unused fields)? Is it timing or shape? Is the loss being met
   by a cheat (blur, a short horizon)? Write the reason down before you change anything.
3. **Prune only on evidence** (Garrett, 2026-12-12): prune only when the analysis shows room (unused capacity
   among MATURE units), and only the units or dimensions that have been shown to give no utility: unused at two
   analyses in a row, old enough to have had two full stages since they were added, and whose removal costs
   under 2% of the held score (ablate, then check). Never prune capacity added at the last expansion; it starts
   with zero output weights, so it always looks dead. Measured (lizard, 5 seeds each): the old rule pruned new
   units and re-added them (6-9 expansions, up to 68 units removed per run); the evidence rule pruned once in
   5 runs and ended no worse (median 0.80x vs 0.94x still, 3 of 5 passing for both), but with bigger rules
   (cost 4-7.8k vs 2-5.3k) and a weaker 16-stroke score (1.39x vs 1.01x).
4. **Expand** the dimension the analysis points to. Mark an axis whose last expansion bought < 3% as a dead end
   for a few plateaus, then re-evaluate it.
5. **Hold**: start the bigger space as an exact copy of the held best (function-preserving widening) and keep the
   best. A leaky-ReLU transform of the score alone changes no ranking; a leaky pull-back of the parameters
   toward the held best (slope 0.1) HURT in every round on noisy checks.
6. **Re-evaluate the loss** at each plateau: lengthen the check horizon when the held best overfits it.
Measured on the field-equation lizard (`/mnt/project-files/field-lizard/xh/REPORT.md`, 84 runs, equal
multiply-adds): with the median detector, expand-and-hold reached 1.5x still in 10 of 11 runs at ~1-1.6k
origin-step equivalents, and passed in 5 of 11. Training today's size for the same budget reached 1.5x in 1 of 5
and passed in 1 of 5. Every run got past 1 or 2 plateaus. Expansions beyond 12x64 bought nothing in 8 of 9 tries:
the loop stops paying about 2 doublings above where it starts. The next plateau there was the loss's horizon
(8-stroke passes slip at 16), not size.

## Before switching anything: the A/B
- Equal evaluation budgets, never equal wall time; 3+ seeds per arm.
- Forward ablation first: the current search plus ONE new piece per arm. A leave-one-out from a combination that
  holds several bad pieces says little.
- Then the combination you will actually run: pieces interact.
- Two targets at least: one the seeds start near, one no seed resembles. Exploitation wins near and loses far.
- Report the best loss at the budget, the anytime mean (best-so-far averaged over the run), a held-out loss, the
  hypervolume against one fixed reference per target, and the smallest size within 5% of the best.
- When the real fitness is expensive or noisy, use a target whose optimum is known: the genome A/B
  (`Tools/Genome/bench/ab_search.py`) renders a hidden genome and searches for its statistics.
- Change a default only on a consistent win; keep the old behaviour one flag away.

## Pitfalls already paid for
- Survival credit for operators rewarded shrinking (it fills the compact end of the band) while the best stalled;
  gain credit then rewarded crossover from poor archive parents. Credit what moves the leader.
- A step-size rule that halved on every restart collapsed the emitter (12 to 1.7 bytes in 40 generations): judge
  the step only on blocks that ran their course.
- A floor written as a fraction of the peak (0.98 x peak) inverts for negative scores: best + span x |best|.
- Mixed units in one weighted objective (bytes + beta x loss) need beta per problem; let survival trade them.
- A regime switch idles: the genome's diamond never left COMPLEXIFY in 14 runs of 40 generations.
- Noisy fitness (random render windows, a retrained critic): re-evaluate survivors on fresh cases and audit the
  best on cases selection never sees.
- Two knobs, one name: the genome's island script already used SPAN for the window span, so the band became BAND.
- A 300-step / 3% plateau window on best-so-far fired on false plateaus in 100% of lizard runs: expand-and-hold then
  lost to training the start size (3.1-5.1x vs 2.0x). Same seed, same code diverges after ~200 CPU steps, so seeds
  are not paired across arms: use 3-5 per arm and report the spread.
- A held best chosen on a short check (4 strokes) was 1.5-2.3x worse on the real one (8): select on the horizon you
  report, and audit on a longer one.

## Frontier, not adopted yet
- Model-proposed edits (FunSearch, AlphaEvolve, GigaEvo): a small island where Claude edits the top genomes each
  cycle, scored by the same fitness.
- A critic that reads renders and writes a structured diagnosis for the editor (REFLEX, 2026), and a library of
  skills and insights with credit assignment (EvoLib, 2026): the steward loop is the scheduled version of both.
- For image targets, a judge on self-supervised features (DINOv2, CLIP-MMD) beside the ImageNet KID judge,
  calibrated on held-out footage first.