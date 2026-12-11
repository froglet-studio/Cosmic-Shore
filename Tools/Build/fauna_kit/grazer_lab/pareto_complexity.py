#!/usr/bin/env python3
"""
pareto_complexity.py -- the lab's Pareto search engine (pure stdlib).

Finds solutions that score high with little structure, and keeps the whole (score up, complexity down) front.
Two engines drive the same Problem protocol (seed / evaluate / grow / shrink, plus optional extras):

  ParetoSearch       (v2, the default since 2026-11-10) a population search in which four current best-practice
                     pieces do the work the regime switch used to do:
    survival         non-dominated fronts inside a BAND near the best (score within `span` of the best score,
                     complexity under the budget), each front ordered by exclusive hypervolume contribution
                     (SMS-EMOA, Beume et al. 2007); everything outside the band by score. The best solution and
                     the simplest solution near it survive in the same generation, so growth never waits for a
                     compression phase and compression never waits for a growth phase.
    parents          epsilon-lexicase (La Cava et al. 2016) over the per-case errors evaluate() may return, with
                     complexity as one more case; a tournament otherwise.
    operators        adaptive operator selection: probability matching with a floor per operator (Thierens 2005),
                     credited by the child's relative score gain over its parent. Operators: grow, shrink, and
                     mutate / crossover when the problem has them. (Credit by survival was measured paying shrink for
                     filling the compact end of the band while the best score stalled.)
    parameters       when the problem exposes continuous parameters (params / with_params), a share of every
                     generation comes from a separable CMA-ES emitter on the current leader's parameters
                     (Ros and Hansen 2008), the way PySR and Operon optimise constants inside the structural search.
  DiamondController  (v1) the COMPLEXIFY / COMPRESS regime switch with a leaky-ReLU floor, a (1+lambda) climber.
                     Kept unchanged as the A/B baseline; `python3 pareto_complexity.py` races the two.

Problem protocol (only the first four are required):
    seed(rng) -> genome
    evaluate(genome) -> (score, complexity) or (score, complexity, cases)   cases: per-case errors, lower is better
    grow(genome, rng) -> genome        a complexity-increasing edit
    shrink(genome, rng) -> genome      a complexity-decreasing edit
    mutate(genome, rng) -> genome      optional: an edit that keeps the complexity
    crossover(a, b, rng) -> genome     optional
    params(genome) -> list[float]      optional, with with_params(genome, x) -> genome and
    param_bounds(genome) -> (lo, hi)   optional: floats or lists (default unbounded)
    structure(genome) -> hashable      optional: the genome without its parameters (the emitter re-anchors when a
                                       different structure leads; default: number of parameters and complexity)
    key(genome) -> hashable            optional: identity for de-duplication (default: the genome if hashable)

Scores of either sign work: the band is best - span * |best| (v1's floor, retain_fraction * peak, is inverted for
negative scores; ParetoSearch has no floor to invert).

Lineage: Pareto selection over (performance, complexity) as in Eureqa / symbolic regression (Schmidt & Lipson,
Cornell) and Age-Fitness Pareto Optimization; hypervolume selection (SMS-EMOA); lexicase selection (Spector,
La Cava); open-ended complexification (NEAT, POET).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Optional, Protocol


def leaky_relu(x: float, leak: float = 0.1) -> float:
    """Standard leaky ReLU. Used on (floor - score): positive => performance is
    below the floor and is penalized at full weight; negative => we're above the
    floor and only a small 'leak' of reward flows, so complexity dominates."""
    return x if x > 0.0 else leak * x


@dataclass
class Candidate:
    genome: Any
    score: float = float("-inf")       # performance, higher is better
    complexity: float = float("inf")   # structural cost, lower is better
    meta: dict = field(default_factory=dict)


def dominates(a: Candidate, b: Candidate) -> bool:
    """Pareto domination for (maximize score, minimize complexity)."""
    return (
        a.score >= b.score
        and a.complexity <= b.complexity
        and (a.score > b.score or a.complexity < b.complexity)
    )


class ParetoArchive:
    """Non-dominated set over (score up, complexity down) -- the Pareto front."""

    def __init__(self) -> None:
        self.members: list[Candidate] = []

    def add(self, c: Candidate) -> bool:
        for m in self.members:
            if dominates(m, c) or (m.score == c.score and m.complexity == c.complexity):
                return False
        self.members = [m for m in self.members if not dominates(c, m)]
        self.members.append(c)
        return True

    def best_score(self) -> Candidate:
        return max(self.members, key=lambda m: (m.score, -m.complexity))

    def simplest_at_or_above(self, floor: float) -> Optional[Candidate]:
        above = [m for m in self.members if m.score >= floor]
        return min(above, key=lambda m: m.complexity) if above else None

    def min_complexity(self) -> float:
        return min(m.complexity for m in self.members)

    def __len__(self) -> int:
        return len(self.members)


class Problem(Protocol):
    """A search problem. Keep genomes hashable/cloneable; return plain floats."""

    def seed(self, rng: random.Random) -> Any: ...
    def evaluate(self, genome: Any) -> tuple: ...  # (score, complexity[, cases])
    def grow(self, genome: Any, rng: random.Random) -> Any: ...  # complexity-increasing edit
    def shrink(self, genome: Any, rng: random.Random) -> Any: ...  # complexity-decreasing edit


# =========================================================================== #
# v2 building blocks: band + hypervolume survival, lexicase, operator choice,   #
# separable CMA-ES. Objectives here are (f1, f2) both MINIMISED (f1 = -score). #
# =========================================================================== #
def _dom(a, b) -> bool:
    return a[0] <= b[0] and a[1] <= b[1] and (a[0] < b[0] or a[1] < b[1])


def fronts(points: list) -> list:
    """Non-dominated fronts of [(f1, f2)] as lists of indices, each sorted by f1 then f2."""
    left = list(range(len(points)))
    out = []
    while left:
        cur = [i for i in left if not any(_dom(points[j], points[i]) for j in left if j != i)]
        cur.sort(key=lambda i: (points[i][0], points[i][1]))
        out.append(cur)
        gone = set(cur)
        left = [i for i in left if i not in gone]
    return out


def hv_contributions(front: list, ref: tuple) -> list:
    """Exclusive hypervolume contribution of each point of one front (sorted by f1 ascending)."""
    n, out = len(front), []
    for k in range(n):
        right = front[k + 1][0] if k + 1 < n else ref[0]
        up = front[k - 1][1] if k > 0 else ref[1]
        out.append(max(0.0, min(right, ref[0]) - front[k][0]) * max(0.0, min(up, ref[1]) - front[k][1]))
    return out


def hv_order(points: list, ref: tuple) -> list:
    """One front's indices, most worth keeping first: repeatedly drop the least contributor (SMS-EMOA)."""
    idx = sorted(range(len(points)), key=lambda i: (points[i][0], points[i][1]))
    dropped = []
    while idx:
        P = [points[i] for i in idx]
        c = hv_contributions(P, ref)
        k = min(range(len(idx)), key=lambda k: (c[k], -P[k][0], -P[k][1]))
        dropped.append(idx.pop(k))
    return dropped[::-1]


def hypervolume(points: list, ref: tuple) -> float:
    """Area dominated by [(f1, f2)] (minimised) below ref."""
    pts = sorted((p for p in points if p[0] < ref[0] and p[1] < ref[1]), key=lambda p: (p[0], p[1]))
    stair, low = [], ref[1]
    for p in pts:
        if p[1] < low:
            low = p[1]
            stair.append((p[0], low))
    return sum(((stair[k + 1][0] if k + 1 < len(stair) else ref[0]) - x) * (ref[1] - y)
               for k, (x, y) in enumerate(stair))


def band_bound(best: float, span: float) -> float:
    """Worst f1 inside the band: best + span * |best| (absolute span at 0), right for either sign."""
    return best + span * abs(best) if best != 0 else span


def band_order(points: list, span: float = 0.05, size_ref: Optional[float] = None) -> list:
    """Survival order of [(f1, f2)], best first: inside the band (f1 <= band_bound, f2 < size_ref) fronts in turn,
    each by hv_order; then the rest by f1. The best f1 is always first."""
    n = len(points)
    if n == 0:
        return []
    r1 = band_bound(min(p[0] for p in points), span)
    inside = [i for i in range(n) if points[i][0] <= r1 and (size_ref is None or points[i][1] < size_ref)]
    if size_ref is None:
        size_ref = 1.1 * max(points[i][1] for i in inside) + 1.0 if inside else 1.0
    ref = (r1 + 1e-9 + 1e-6 * abs(r1), float(size_ref))
    order = []
    if inside:
        sub = [points[i] for i in inside]
        for fr in fronts(sub):
            order += [inside[fr[k]] for k in hv_order([sub[j] for j in fr], ref)]
    seen = set(order)
    order += sorted((i for i in range(n) if i not in seen), key=lambda i: (points[i][0], points[i][1]))
    b = min(range(n), key=lambda i: (points[i][0], points[i][1]))
    order.remove(b)
    order.insert(0, b)
    return order


def _median(xs: list) -> float:
    s = sorted(xs)
    n = len(s)
    return 0.0 if n == 0 else (s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2]))


class Lexicase:
    """Semi-dynamic epsilon-lexicase over E[candidate][case] (lower is better; None or nan = missing, never best).
    Epsilon per case = median absolute deviation over the pool."""

    def __init__(self, E: list) -> None:
        self.E = [[math.inf if (v is None or v != v) else float(v) for v in row] for row in E]
        m = len(self.E[0]) if self.E else 0
        self.eps = []
        for j in range(m):
            col = [r[j] for r in self.E if math.isfinite(r[j])]
            med = _median(col)
            self.eps.append(_median([abs(v - med) for v in col]) if col else 0.0)

    def select(self, rng: random.Random) -> int:
        cand = list(range(len(self.E)))
        cases = list(range(len(self.eps)))
        rng.shuffle(cases)
        for j in cases:
            best = min(self.E[i][j] for i in cand)
            if not math.isfinite(best):
                continue
            cand = [i for i in cand if self.E[i][j] <= best + self.eps[j]]
            if len(cand) == 1:
                break
        return rng.choice(cand)


class Matching:
    """Adaptive operator selection by probability matching: p = p_min + (1 - K p_min) Q / sum(Q), Q = a
    recency-weighted mean of each operator's rewards. Starts at the prior mix p0 (uniform by default), rescaled to the
    first rewards seen so rewards of any scale take over at the same pace."""

    def __init__(self, arms: list, p0: Optional[dict] = None, p_min: float = 0.1, alpha: float = 0.2) -> None:
        self.arms, K = list(arms), len(arms)
        if not 0 <= p_min * K < 1:
            raise ValueError("p_min * operators must be below 1")
        self.p_min, self.alpha = p_min, alpha
        p0 = p0 or {a: 1.0 / K for a in self.arms}
        tot = sum(p0[a] for a in self.arms)
        self.Q = {a: max(0.0, p0[a] / tot - p_min) / (1 - K * p_min) for a in self.arms}
        self.scaled = False
        self.p = self._probs()

    def _probs(self) -> dict:
        K, s = len(self.arms), sum(self.Q.values())
        if s <= 0:
            return {a: 1.0 / K for a in self.arms}
        return {a: self.p_min + (1 - K * self.p_min) * self.Q[a] / s for a in self.arms}

    def pick(self, rng: random.Random) -> str:
        r, acc = rng.random(), 0.0
        for a in self.arms:
            acc += self.p[a]
            if r < acc:
                return a
        return self.arms[-1]

    def update(self, rewards: dict) -> None:
        if not self.scaled:
            seen = [r for a, rs in rewards.items() if a in self.Q for r in rs]
            m = sum(seen) / len(seen) if seen else 0.0
            if m > 0:
                tot = sum(self.Q.values()) or 1.0
                self.Q = {a: q / tot * len(self.arms) * m for a, q in self.Q.items()}
                self.scaled = True
        for a, rs in rewards.items():
            if a in self.Q and rs:
                self.Q[a] = (1 - self.alpha) * self.Q[a] + self.alpha * sum(rs) / len(rs)
        self.p = self._probs()


class SepCMA:
    """Separable CMA-ES (diagonal covariance), minimising, pure Python; box bounds by clipping. scale[i] sets the
    initial spread of coordinate i (its range), so sigma0 is a fraction of each range."""

    def __init__(self, x0, sigma0, lo=None, hi=None, scale=None, lam=None, seed=0) -> None:
        n = len(x0)
        self.n, self.rng = n, random.Random(seed)
        self.lo = [(-math.inf if lo is None else (lo[i] if isinstance(lo, (list, tuple)) else lo)) for i in range(n)]
        self.hi = [(math.inf if hi is None else (hi[i] if isinstance(hi, (list, tuple)) else hi)) for i in range(n)]
        self.m, self.sigma = [float(v) for v in x0], float(sigma0)
        self.lam = lam or 4 + int(3 * math.log(max(n, 2)))
        self.mu = max(1, self.lam // 2)
        w = [math.log(self.mu + 0.5) - math.log(i + 1) for i in range(self.mu)]
        self.w = [v / sum(w) for v in w]
        self.mueff = 1.0 / sum(v * v for v in self.w)
        self.cs = (self.mueff + 2) / (n + self.mueff + 5)
        self.ds = 1 + 2 * max(0.0, math.sqrt((self.mueff - 1) / (n + 1)) - 1) + self.cs
        self.cc = (4 + self.mueff / n) / (n + 4 + 2 * self.mueff / n)
        c1 = 2 / ((n + 1.3) ** 2 + self.mueff)
        cmu = min(1 - c1, 2 * (self.mueff - 2 + 1 / self.mueff) / ((n + 2) ** 2 + self.mueff))
        self.c1, self.cmu = c1 * (n + 2) / 3, cmu * (n + 2) / 3
        self.C = [float(s) ** 2 for s in (scale or [1.0] * n)]
        self.ps, self.pc = [0.0] * n, [0.0] * n
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.gen = 0

    def ask(self) -> list:
        self.z = [[self.rng.gauss(0, 1) for _ in range(self.n)] for _ in range(self.lam)]
        self.y = [[zi * math.sqrt(ci) for zi, ci in zip(z, self.C)] for z in self.z]
        return [[min(self.hi[i], max(self.lo[i], self.m[i] + self.sigma * y[i])) for i in range(self.n)]
                for y in self.y]

    def tell(self, f: list) -> None:
        order = sorted(range(self.lam), key=lambda k: f[k])[: self.mu]
        yw = [sum(self.w[r] * self.y[k][i] for r, k in enumerate(order)) for i in range(self.n)]
        zw = [sum(self.w[r] * self.z[k][i] for r, k in enumerate(order)) for i in range(self.n)]
        self.m = [min(self.hi[i], max(self.lo[i], self.m[i] + self.sigma * yw[i])) for i in range(self.n)]
        a = math.sqrt(self.cs * (2 - self.cs) * self.mueff)
        self.ps = [(1 - self.cs) * p + a * z for p, z in zip(self.ps, zw)]
        nps = math.sqrt(sum(p * p for p in self.ps))
        hs = nps / math.sqrt(1 - (1 - self.cs) ** (2 * (self.gen + 1))) < (1.4 + 2 / (self.n + 1)) * self.chi
        b = hs * math.sqrt(self.cc * (2 - self.cc) * self.mueff)
        self.pc = [(1 - self.cc) * p + b * y for p, y in zip(self.pc, yw)]
        for i in range(self.n):
            rank_mu = sum(self.w[r] * self.y[k][i] ** 2 for r, k in enumerate(order))
            self.C[i] = (1 - self.c1 - self.cmu) * self.C[i] + self.c1 * self.pc[i] ** 2 + self.cmu * rank_mu
            self.C[i] = min(1e12, max(1e-12, self.C[i]))
        self.sigma *= math.exp((self.cs / self.ds) * (nps / self.chi - 1))
        self.gen += 1


class ParamEmitter:
    """sep-CMA-ES on up to `block` of the leader's continuous parameters, k children per generation. A block runs
    `gens_per_block` generations from one anchor; the next block starts from the leader then. A block ends early
    when a different structure takes the lead. The start step is kept after a block that improved and halved (to
    sigma_min) after one that did not."""

    def __init__(self, problem, block=24, gens_per_block=8, sigma=0.1, sigma_min=0.01, seed=0) -> None:
        self.p, self.block, self.gens_per_block = problem, block, gens_per_block
        self.sigma0, self.sigma_min = sigma, sigma_min
        self.rng = random.Random(seed)
        self.es, self.anchor, self.best, self.gens, self.blocks = None, None, None, 0, 0

    def _start(self, leader: Candidate, k: int) -> None:
        if self.es is not None and self.gens >= self.gens_per_block:  # a block cut short judges nothing
            fruitful = self.best is not None and self.best < -self.anchor.score - 1e-12
            self.sigma0 = max(self.sigma0, self.es.sigma) if fruitful else max(self.sigma_min, 0.5 * self.sigma0)
        self.anchor, self.best, self.gens = leader, None, 0
        self.blocks += 1
        x = list(self.p.params(leader.genome))
        self.full = x
        idx = list(range(len(x)))
        self.rng.shuffle(idx)
        self.idx = sorted(idx[: self.block])
        if not self.idx:
            self.es = None
            return
        lo, hi = self.p.param_bounds(leader.genome) if hasattr(self.p, "param_bounds") else (None, None)
        pick = lambda b: None if b is None else ([b[i] for i in self.idx] if isinstance(b, (list, tuple)) else b)
        lo, hi = pick(lo), pick(hi)
        scale = [1.0 if (lo is None or hi is None) else
                 ((hi[j] if isinstance(hi, list) else hi) - (lo[j] if isinstance(lo, list) else lo))
                 for j in range(len(self.idx))]
        self.es = SepCMA([x[i] for i in self.idx], self.sigma0, lo, hi, scale, lam=max(2, k),
                         seed=self.rng.randrange(1 << 30))
        self.key = self._key(leader)

    def _key(self, c: Candidate):
        if hasattr(self.p, "structure"):
            return self.p.structure(c.genome)
        return len(self.p.params(c.genome)), c.complexity

    def ask(self, leader: Candidate, k: int) -> list:
        stale = self.es is None or self.gens >= self.gens_per_block or self.es.lam != max(2, k)
        if not stale and self._key(leader) != self.key:
            ref = self.best if self.best is not None else -self.anchor.score
            stale = -leader.score < ref - 1e-12
        if stale:
            self._start(leader, k)
        if self.es is None:
            return []
        out = []
        for v in self.es.ask()[:k]:
            x = list(self.full)
            for j, i in enumerate(self.idx):
                x[i] = v[j]
            out.append(self.p.with_params(self.anchor.genome, x))
        return out

    def tell(self, losses: list) -> None:
        if self.es is None:
            return
        f = list(losses) + [math.inf] * (self.es.lam - len(losses))
        f = [v if math.isfinite(v) else 1e300 for v in f]
        self.es.tell(f)
        self.best = min(f) if self.best is None else min(self.best, min(f))
        self.gens += 1


@dataclass
class SearchConfig:
    generations: int = 200
    mu: int = 8                               # survivors (small for expensive evaluations; 16-32 for rugged problems)
    lam: int = 8                              # children per generation
    span: float = 0.05                        # band: score within span * |best score| of the best
    complexity_budget: float = float("inf")   # band's complexity limit
    parents: str = "lexicase"                 # "lexicase" (needs cases) | "tournament"
    operators: str = "adaptive"               # "adaptive" | "fixed" (uniform)
    p_min: float = 0.1
    aos_rate: float = 0.2
    tune_share: float = 0.25                  # share of children from the parameter emitter (problems with params)
    emitter_block: int = 24
    emitter_gens: int = 8
    emitter_sigma: float = 0.1                # first step: a fraction of each bounded parameter's range
    n_seeds: int = 1
    seed: int = 0


class ParetoSearch:
    """The v2 engine (see the module docstring). run() returns the archive; `.history` holds one record per
    generation (best score, simplest in the band, operator probabilities, evaluations)."""

    def __init__(self, problem: Problem, cfg: SearchConfig = SearchConfig()) -> None:
        self.p, self.cfg = problem, cfg
        self.rng = random.Random(cfg.seed)
        self.archive = ParetoArchive()
        self.history: list[dict] = []
        self.evals = 0
        self.ops = ["grow", "shrink"] + [o for o in ("mutate", "crossover") if hasattr(problem, o)]
        self.aos = None
        if cfg.operators == "adaptive":
            self.aos = Matching(self.ops, p_min=min(cfg.p_min, 0.9 / len(self.ops)), alpha=cfg.aos_rate)
        self.emitter = None
        if cfg.tune_share > 0 and hasattr(problem, "params") and hasattr(problem, "with_params"):
            self.emitter = ParamEmitter(problem, cfg.emitter_block, cfg.emitter_gens, cfg.emitter_sigma,
                                        seed=cfg.seed + 1)
        self.pop: list[Candidate] = []

    def _key(self, g):
        if hasattr(self.p, "key"):
            return self.p.key(g)
        try:
            hash(g)
            return g
        except TypeError:
            return id(g)

    def _eval(self, genome, op: str) -> Candidate:
        r = self.p.evaluate(genome)
        self.evals += 1
        c = Candidate(genome, float(r[0]), float(r[1]), {"op": op, "cases": list(r[2]) if len(r) > 2 else None})
        self.archive.add(c)
        return c

    def _survive(self, cands: list) -> list:
        budget = self.cfg.complexity_budget if math.isfinite(self.cfg.complexity_budget) else None
        order = band_order([(-c.score, c.complexity) for c in cands], self.cfg.span, budget)
        out, seen = [], set()
        for i in order:
            k = self._key(cands[i].genome)
            if k in seen:
                continue
            seen.add(k)
            out.append(cands[i])
            if len(out) >= self.cfg.mu:
                break
        return out

    @staticmethod
    def gain(parent: Candidate, child: Candidate) -> float:
        """Relative score gain of child over parent, clipped to [0, 0.25]: the operators' credit."""
        return min(0.25, max(0.0, (child.score - parent.score) / max(abs(parent.score), 1e-9)))

    def _parent(self, lex) -> Candidate:
        if lex is not None:
            return self.pop[lex.select(self.rng)]
        return max(self.rng.sample(self.pop, min(3, len(self.pop))), key=lambda c: (c.score, -c.complexity))

    def _child(self, parent: Candidate):
        op = self.aos.pick(self.rng) if self.aos else self.rng.choice(self.ops)
        if op == "crossover":
            return self.p.crossover(parent.genome, self.rng.choice(self.pop).genome, self.rng), op
        return getattr(self.p, op)(parent.genome, self.rng), op

    def leader(self) -> Candidate:
        return max(self.pop, key=lambda c: (c.score, -c.complexity))

    def run(self) -> ParetoArchive:
        self.pop = self._survive([self._eval(self.p.seed(self.rng), "seed") for _ in range(max(1, self.cfg.n_seeds))])
        for gen in range(self.cfg.generations):
            self.step(gen)
        return self.archive

    def step(self, gen: int) -> None:
        kids, parents = [], []
        if self.emitter is not None:
            n_tune = int(round(self.cfg.lam * self.cfg.tune_share))
            if n_tune:
                lead = self.leader()
                gs = self.emitter.ask(lead, n_tune)
                tk = [self._eval(g, "tune") for g in gs]
                self.emitter.tell([-c.score for c in tk])
                kids += tk
                parents += [lead] * len(tk)
        lex = None
        if self.cfg.parents == "lexicase" and all(c.meta.get("cases") is not None for c in self.pop):
            lex = Lexicase([list(c.meta["cases"]) + [c.complexity] for c in self.pop])
        while len(kids) < self.cfg.lam:
            par = self._parent(lex)
            g, op = self._child(par)
            kids.append(self._eval(g, op))
            parents.append(par)
        self.pop = self._survive(self.pop + kids)
        if self.aos is not None:
            rewards: dict = {}
            for c, par in zip(kids, parents):
                if c.meta["op"] in self.ops:
                    rewards.setdefault(c.meta["op"], []).append(self.gain(par, c))
            self.aos.update(rewards)
        best = self.leader()
        bound = -band_bound(-best.score, self.cfg.span)
        simplest = self.archive.simplest_at_or_above(bound) or best
        self.history.append(dict(gen=gen, evals=self.evals, best_score=round(best.score, 6),
                                 best_complexity=best.complexity, band_simplest=simplest.complexity,
                                 archive=len(self.archive),
                                 **({"ops": {a: round(p, 3) for a, p in self.aos.p.items()}} if self.aos else {})))


COMPLEXIFY = "COMPLEXIFY"
COMPRESS = "COMPRESS"


@dataclass
class DiamondConfig:
    generations: int = 400
    children: int = 8                         # offspring evaluated per generation
    patience: int = 15                        # gens w/o progress => plateau/asymptote
    improve_eps: float = 1e-9
    complexity_budget: float = float("inf")   # hard cap; exceeding it forces COMPRESS
    retain_fraction: float = 0.98             # COMPRESS must keep >= frac * peak score
    leak: float = 0.1                         # leaky-ReLU slope below the floor
    beta: float = 4.0                         # weight on the performance-floor term
    seed: int = 0


class DiamondController:
    """Alternates COMPLEXIFY<->COMPRESS to trace a grow/shrink diamond trajectory (v1, the A/B baseline).

    Call run() to get the final Pareto archive; `.history` holds a per-generation
    record suitable for a Dispatch digest (regime, best score, min complexity...).
    Measured against ParetoSearch: see the module's __main__ and the lab README."""

    def __init__(self, problem: Problem, cfg: DiamondConfig = DiamondConfig()) -> None:
        self.p = problem
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        self.archive = ParetoArchive()
        self.regime = COMPLEXIFY
        self.peak_score = float("-inf")
        self.gens_since_progress = 0
        self.history: list[dict] = []

    def _eval(self, genome: Any) -> Candidate:
        r = self.p.evaluate(genome)
        return Candidate(genome, float(r[0]), float(r[1]))

    def _compress_objective(self, c: Candidate, floor: float) -> float:
        """Minimize: complexity, with a leaky floor protecting performance.
        Above the floor the floor-term is a small reward; below it, a full penalty."""
        return c.complexity + self.cfg.beta * leaky_relu(floor - c.score, self.cfg.leak)

    def run(self) -> ParetoArchive:
        start = self._eval(self.p.seed(self.rng))
        self.archive.add(start)
        self.peak_score = start.score
        cur = start
        for gen in range(self.cfg.generations):
            cur = self._step_complexify(cur) if self.regime == COMPLEXIFY else self._step_compress(cur)
            self._maybe_switch(cur)
            self._log(gen, cur)
        return self.archive

    def _step_complexify(self, cur: Candidate) -> Candidate:
        children = [self._eval(self.p.grow(cur.genome, self.rng)) for _ in range(self.cfg.children)]
        for ch in children:
            self.archive.add(ch)
        best_child = max(children, key=lambda c: c.score)  # climb score; structure rides along
        if best_child.score > self.peak_score + self.cfg.improve_eps:
            self.peak_score = best_child.score
            self.gens_since_progress = 0
        else:
            self.gens_since_progress += 1
        return best_child

    def _step_compress(self, cur: Candidate) -> Candidate:
        floor = self.cfg.retain_fraction * self.peak_score
        base = self.archive.simplest_at_or_above(floor) or self.archive.best_score()
        best, best_obj = base, self._compress_objective(base, floor)
        for _ in range(self.cfg.children):
            child = self._eval(self.p.shrink(base.genome, self.rng))
            self.archive.add(child)
            obj = self._compress_objective(child, floor)
            if obj < best_obj:
                best, best_obj = child, obj
        if best.complexity < base.complexity - self.cfg.improve_eps:
            self.gens_since_progress = 0
        else:
            self.gens_since_progress += 1
        return best

    def _maybe_switch(self, cur: Candidate) -> None:
        if self.regime == COMPLEXIFY:
            if cur.complexity > self.cfg.complexity_budget or self.gens_since_progress >= self.cfg.patience:
                self.regime = COMPRESS
                self.gens_since_progress = 0
        else:
            if self.gens_since_progress >= self.cfg.patience:
                self.regime = COMPLEXIFY
                self.gens_since_progress = 0

    def _log(self, gen: int, cur: Candidate) -> None:
        bs = self.archive.best_score()
        self.history.append(
            dict(
                gen=gen,
                regime=self.regime,
                best_score=round(bs.score, 4),
                cur_complexity=round(cur.complexity, 4),
                min_complexity=round(self.archive.min_complexity(), 4),
                peak_score=round(self.peak_score, 4),
                archive=len(self.archive),
            )
        )


# --------------------------------------------------------------------------- #
# Self-test problems.                                                          #
#  FeatureSelectionDemo: a hidden target subset of features must be "covered"; #
#    any extra active feature is pure complexity (the v1 diamond demo). Cases:  #
#    one per target feature (1 = missing).                                      #
#  SparseFit: Eureqa in miniature. y(x) is a sparse sum of basis functions with #
#    real weights; a genome is {basis: weight}; complexity = active terms; the  #
#    weights are continuous parameters for the emitter; cases = residuals at    #
#    each data point.                                                           #
# --------------------------------------------------------------------------- #
class FeatureSelectionDemo:
    def __init__(self, n_features: int = 60, target_size: int = 12, seed: int = 1, cases: bool = True) -> None:
        r = random.Random(seed)
        self.n = n_features
        self.target = frozenset(r.sample(range(n_features), target_size))
        self.cases = cases

    def seed(self, rng: random.Random) -> frozenset:
        return frozenset()

    def evaluate(self, g: frozenset) -> tuple:
        if not self.cases:
            return float(len(g & self.target)), float(len(g))
        return float(len(g & self.target)), float(len(g)), [0.0 if t in g else 1.0 for t in sorted(self.target)]

    def grow(self, g: frozenset, rng: random.Random) -> frozenset:
        inactive = [i for i in range(self.n) if i not in g]
        return frozenset(g | {rng.choice(inactive)}) if inactive else g

    def shrink(self, g: frozenset, rng: random.Random) -> frozenset:
        active = list(g)
        if not active:
            return g
        active.remove(rng.choice(active))
        return frozenset(active)


class SparseFit:
    def __init__(self, n_basis: int = 24, k: int = 4, n_points: int = 40, noise: float = 0.0, seed: int = 1) -> None:
        r = random.Random(seed)
        self.xs = [-2 + 4 * i / (n_points - 1) for i in range(n_points)]
        fs = []
        for j in range(n_basis):
            kind, a = j % 4, 0.5 + j // 4 * 0.5
            fs.append((kind, a))
        self.basis = fs
        self.true = {j: r.choice([-1, 1]) * r.uniform(0.5, 2.0) for j in r.sample(range(n_basis), k)}
        self.ys = [self._f(self.true, x) + r.gauss(0, noise) for x in self.xs]
        self.n, self.k = n_basis, k

    def _phi(self, j: int, x: float) -> float:
        kind, a = self.basis[j]
        return (math.sin(a * x), math.cos(a * x), x ** (1 + j // 4 % 3) / 4.0, math.tanh(a * x))[kind]

    def _f(self, g: dict, x: float) -> float:
        return sum(w * self._phi(j, x) for j, w in g.items())

    def seed(self, rng):
        return ()

    def key(self, g):
        return tuple(sorted((j, round(w, 6)) for j, w in g))

    def evaluate(self, g):
        d = dict(g)
        res = [self._f(d, x) - y for x, y in zip(self.xs, self.ys)]
        mse = sum(e * e for e in res) / len(res)
        return -math.log10(mse + 1e-12), float(len(d)), [abs(e) for e in res]

    def grow(self, g, rng):
        d = dict(g)
        free = [j for j in range(self.n) if j not in d]
        if free:
            d[rng.choice(free)] = rng.uniform(-2, 2)
        return tuple(sorted(d.items()))

    def shrink(self, g, rng):
        d = dict(g)
        if d:
            del d[rng.choice(list(d))]
        return tuple(sorted(d.items()))

    def mutate(self, g, rng):
        d = dict(g)
        if d:
            j = rng.choice(list(d))
            d[j] += rng.gauss(0, 0.3)
        return tuple(sorted(d.items()))

    def params(self, g):
        return [w for _, w in g]

    def with_params(self, g, x):
        return tuple((j, float(v)) for (j, _), v in zip(g, x))

    def param_bounds(self, g):
        return -4.0, 4.0

    def structure(self, g):
        return tuple(j for j, _ in g)


def _print_diamond(ctrl: DiamondController, every: int = 10) -> None:
    h = ctrl.history
    peak_c = max(r["cur_complexity"] for r in h)
    switch_gens = [h[i]["gen"] for i in range(1, len(h)) if h[i]["regime"] != h[i - 1]["regime"]]
    print(f"{'gen':>4} {'regime':<11} {'score':>6} {'cur_cplx':>9} {'min_cplx':>9}")
    for r in h:
        if r["gen"] % every == 0 or r["gen"] in switch_gens or r["gen"] == h[-1]["gen"]:
            mark = "  <- regime flip" if r["gen"] in switch_gens else ""
            print(f"{r['gen']:>4} {r['regime']:<11} {r['best_score']:>6} "
                  f"{r['cur_complexity']:>9} {r['min_complexity']:>9}{mark}")
    final = ctrl.archive.simplest_at_or_above(ctrl.peak_score) or ctrl.archive.best_score()
    print(f"\nregime flips at gens: {switch_gens}")
    print(f"peak complexity reached: {peak_c}")
    print(f"final: score={final.score} complexity={final.complexity} "
          f"(target size was {len(ctrl.p.target)})")  # type: ignore[attr-defined]
    print("diamond =",
          "YES (grew then shrank while holding score)"
          if peak_c > final.complexity and final.score >= 0.98 * ctrl.peak_score
          else "not observed")


def race(runs: int = 30, evals: int = 1600) -> dict:
    """Both engines on both self-test problems at the same evaluation budget. FeatureSelection: evaluations until the
    ideal (every target feature, nothing else) is first evaluated. SparseFit: evaluations until a fit with MSE <= 1e-3,
    and the best score (-log10 MSE). v1 has only grow and shrink; v2 also uses SparseFit's mutate and its weights."""
    out = {}

    class Count:
        def __init__(self, p, ideal):
            self.p, self.ideal, self.n, self.hit = p, ideal, 0, None
            for a in ("grow", "shrink", "mutate", "crossover", "params", "with_params", "param_bounds",
                      "structure", "key", "seed"):
                if hasattr(p, a):
                    setattr(self, a, getattr(p, a))

        def evaluate(self, g):
            self.n += 1
            r = self.p.evaluate(g)
            if self.hit is None and self.ideal(g, r):
                self.hit = self.n
            return r

    for name in ("features", "sparsefit"):
        res = {"diamond": [], "pareto": []}
        for s in range(runs):
            for eng in res:
                if name == "features":
                    P = FeatureSelectionDemo(seed=s + 1)
                    ideal = lambda g, r, P=P: g == P.target
                else:
                    P = SparseFit(seed=s + 1)
                    ideal = lambda g, r, P=P: r[0] >= 3  # MSE <= 1e-3, whatever terms it uses
                C = Count(P, ideal)
                if eng == "diamond":
                    e = DiamondController(C, DiamondConfig(generations=evals // 8, children=8, seed=s))
                else:
                    e = ParetoSearch(C, SearchConfig(generations=evals // 8 - 1, seed=s))
                arch = e.run()
                best = max(arch.members, key=lambda m: m.score)
                res[eng].append({"hit": C.hit, "best": best.score, "evals": C.n})
        out[name] = res
    return out


if __name__ == "__main__":
    import statistics
    import sys
    if "--diamond" in sys.argv:
        problem = FeatureSelectionDemo(n_features=60, target_size=12, seed=1, cases=False)
        ctrl = DiamondController(problem, DiamondConfig(generations=200, children=8, patience=15, seed=0))
        ctrl.run()
        _print_diamond(ctrl, every=10)
        raise SystemExit
    runs = 30
    print(f"Racing DiamondController (v1) and ParetoSearch (v2), {runs} runs each, 1600 evaluations per run")
    for name, res in race(runs).items():
        for eng, rows in res.items():
            hits = [r["hit"] for r in rows if r["hit"]]
            med = statistics.median(hits) if hits else None
            print(f"  {name:<10} {eng:<8} reached the goal in {len(hits):>2}/{runs} runs, median {med} evaluations;"
                  f" mean best score {statistics.mean(r['best'] for r in rows):.3f}")
