#!/usr/bin/env python3
"""
grazer_lab.py -- learned ground fauna (grazers + burrowers) that co-evolve with a flora field.

Each species is a tiny neural controller (sensors -> turn/speed/eat/dig/deposit) evolved with the lab's
ParetoSearch over (ecological score up, controller params down). The world is a two-layer torus:
  surface:      F  flora biomass (logistic growth + spread, boosted by soil fertility)
  underground:  R  root biomass (tracks F), T tunnels (persist, decay slowly), S soil fertility/aeration
Agents live on the surface (z=0) or underground (z=1). Surface agents graze F; underground agents eat R,
dig tunnels (aerating S, which feeds regrowth above), and may cache seeds or deposit dung.

A species = body traits + a niche-specific score (survival, flora sustainability, and a signature metric).
"""
from __future__ import annotations

import json
import math
import random
import sys
import time

import numpy as np

import os  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '.froglet', 'tools'))
from pareto_complexity import ParetoSearch, SearchConfig  # noqa: E402  (shared from froglet-tools, .froglet/tools)

G = 48
N_IN, N_OUT = 11, 5   # inputs incl. bias; outputs: turn, speed, eat, dig, deposit
STEPS = 160


# ------------------------------------------------------------------ species roster
BASE = dict(n=24, speed=0.9, metab=0.012, eat=0.18, dig_cost=0.02, tunnel_speed=1.0, under_diet=0.0,
            surface_diet=1.0, seeds=0.0, dung=0.0, home=False, social=0.0)

SPECIES = {
    "rootvole_tunneler": dict(desc="Small blind vole that lives in tunnels and eats roots from below; "
                                   "its tunnels aerate soil so flora above regrows thicker.",
                              traits=dict(under_diet=1.0, surface_diet=0.2, dig_cost=0.012),
                              w=dict(survival=1, sustain=1, tunnels=1.5)),
    "loamback_aerator": dict(desc="Slow segmented loam-swimmer; barely eats, churns soil into rich loam.",
                             traits=dict(speed=0.5, metab=0.006, under_diet=0.6, surface_diet=0.0, dig_cost=0.006, eat=0.08),
                             w=dict(survival=1, sustain=0.5, fertility=2)),
    "glasscud_herd": dict(desc="Herd ruminant with crystalline cud-plates; grazes in tight herds that move on "
                               "before a patch collapses.",
                          traits=dict(n=32, speed=1.1, social=1.0),
                          w=dict(survival=1, sustain=1.5, cohesion=1.5)),
    "ringmouth_grazer": dict(desc="Grazes in an expanding ring around its burrow, leaving fairy-ring "
                                  "annuli of fresh growth.",
                             traits=dict(home=True, dig_cost=0.01),
                             w=dict(survival=1, sustain=1, ring=2)),
    "prairie_sentinel": dict(desc="Colonial burrower that forages near the colony mouth and dives "
                                  "underground to rest; colonies form grazing lawns.",
                             traits=dict(n=30, home=True, social=0.5, under_diet=0.3),
                             w=dict(survival=1.5, sustain=1, fidelity=1.5)),
    "seedcache_squirrow": dict(desc="Burrowing seed-hoarder: eats flora, pockets seeds, buries caches that "
                                    "sprout into new meadows on bare ground.",
                               traits=dict(seeds=1.0, under_diet=0.2),
                               w=dict(survival=1, sustain=1, spread=2)),
    "dunghopper": dict(desc="Hopping surface grazer whose dung piles become fertility hotspots that "
                            "flora rushes to colonise.",
                       traits=dict(speed=1.3, dung=1.0, metab=0.016),
                       w=dict(survival=1, sustain=1, hotspots=2)),
    "plowsnout_swarm": dict(desc="Ground murmuration: a swarm of snouted grazers that sweeps across the "
                                 "map as a moving grazing front.",
                            traits=dict(n=40, speed=1.2, social=1.0, metab=0.014),
                            w=dict(survival=1, sustain=1, front=2, cohesion=0.5)),
    "lattice_digger": dict(desc="Engineer burrower that tunnels specifically beneath flora patches, "
                                "stitching them into a root-tunnel lattice.",
                           traits=dict(under_diet=0.8, surface_diet=0.3, dig_cost=0.01),
                           w=dict(survival=1, sustain=1, lattice=2)),
    "moss_sifter": dict(desc="Amphibious-in-soil sifter that switches layers constantly, grazing moss "
                             "on top and roots below.",
                        traits=dict(under_diet=0.7, surface_diet=0.7, dig_cost=0.008),
                        w=dict(survival=1.5, sustain=1, switching=1.5)),
    "crystal_molerat": dict(desc="Pruner that only bites the densest flora, keeping prismscape "
                                 "meadows even and stable.",
                            traits=dict(under_diet=0.5, eat=0.25),
                            w=dict(survival=1, sustain=1, evenness=2)),
    "furrow_ox": dict(desc="Heavy plough-beast that digs long straight furrows; flora grows in rows along them.",
                      traits=dict(n=16, speed=0.8, metab=0.01, dig_cost=0.006, tunnel_speed=1.4, under_diet=0.3),
                      w=dict(survival=1, sustain=1, furrows=2, tunnels=0.5)),
}


def traits_of(name):
    t = dict(BASE)
    t.update(SPECIES[name]["traits"])
    return t


# ------------------------------------------------------------------ world
def lap(a):
    return (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4 - a


def init_world(rng):
    F = np.zeros((G, G))
    for _ in range(7):  # flora patches
        cx, cy, r = rng.uniform(0, G), rng.uniform(0, G), rng.uniform(4, 9)
        yy, xx = np.mgrid[0:G, 0:G]
        dx = np.minimum(abs(xx - cx), G - abs(xx - cx)); dy = np.minimum(abs(yy - cy), G - abs(yy - cy))
        F = np.maximum(F, np.clip(1 - np.hypot(dx, dy) / r, 0, 1) * rng.uniform(0.6, 1.0))
    return dict(F=F, R=F * 0.8, S=np.full((G, G), 0.3), T=np.zeros((G, G)), D=np.zeros((G, G)),
                SEED=np.zeros((G, G)), bare0=(F < 0.05))


def step_world(w):
    F, S = w["F"], w["S"]
    grow = 0.05 * F * (1 - F) * (0.4 + 1.6 * S) + 0.12 * lap(F) * (0.5 + S)
    sprout = 0.25 * w["SEED"] * (0.3 + S)
    F = np.clip(F + grow + sprout, 0, 1)
    w["SEED"] *= 0.9
    w["R"] += 0.06 * (F - w["R"])
    w["S"] = np.clip(S + 0.004 * (0.3 - S) + 0.02 * lap(S), 0, 1)
    w["T"] *= 0.995
    w["D"] *= 0.97
    w["F"] = F


def sample(a, x, y):
    return a[y.astype(int) % G, x.astype(int) % G]


# ------------------------------------------------------------------ controller
def n_params(H):
    return (N_IN * H + (H + 1) * N_OUT) if H > 0 else N_IN * N_OUT


def rule_policy(p, X):
    # designed (non-learned) controller: interpretable steering rules, p = 9 params in [-1, 1]
    here, ahead, lr, z, E, cf, cl, cd, hf, hl, _ = X.T
    turn = np.tanh(3 * p[0] * lr + 2 * p[1] * cl + 2 * p[2] * hl + 0.4 * p[3] * np.sin(7 * here + 13 * E))
    spd = np.tanh(2 * p[4] * (0.3 - here) + p[5] * (1 - E) + 0.2)
    eat = np.tanh(3 * (E < 1.0 + 0.3 * p[6]) - 1 + 2 * here)
    dig = np.tanh(4 * p[7] * (0.35 - here) + 2 * p[7] * (z - 0.5) + p[8])
    dep = np.tanh(2 * E - 1 + p[6])
    return np.stack([turn, spd, eat, dig, dep], 1)


def forward(genome, X):
    if genome[0] == "rule":
        return rule_policy(genome[1], X)
    H, W = genome
    W = np.asarray(W)
    if H == 0:
        return np.tanh(X @ W.reshape(N_IN, N_OUT))
    W1 = W[:N_IN * H].reshape(N_IN, H)
    W2 = W[N_IN * H:].reshape(H + 1, N_OUT)
    h = np.tanh(X @ W1)
    h = np.concatenate([h, np.ones((len(h), 1))], 1)
    return np.tanh(h @ W2)


# ------------------------------------------------------------------ episode
def run_episode(name, genome, seed, record=False, traits=None):
    t = traits if traits is not None else traits_of(name)
    rng = np.random.default_rng(seed)
    w = init_world(rng)
    for _ in range(20):
        step_world(w)
    n = t["n"]
    home = rng.uniform(0, G, 2)
    if t["home"]:
        x = (home[0] + rng.normal(0, 2, n)) % G; y = (home[1] + rng.normal(0, 2, n)) % G
    else:
        x = rng.uniform(0, G, n); y = rng.uniform(0, G, n)
    th = rng.uniform(0, 2 * math.pi, n)
    z = np.zeros(n); E = np.full(n, 0.6); carry = np.zeros(n)
    F0 = w["F"].mean(); S0 = w["S"].mean()
    minF = 1.0; depth = []; switches = 0; cohes = []; homed = []; graze_cm = []
    eaten_map = np.zeros((G, G))
    frames = []
    for s in range(STEPS):
        alive = E > 0
        fwd = 2.0
        xa, ya = x + fwd * np.cos(th), y + fwd * np.sin(th)
        xl, yl = x + fwd * np.cos(th + 1.2), y + fwd * np.sin(th + 1.2)
        xr, yr = x + fwd * np.cos(th - 1.2), y + fwd * np.sin(th - 1.2)
        layer = np.where(z > 0.5, 1, 0)
        food = lambda xx, yy: np.where(layer == 1, sample(w["R"], xx, yy), sample(w["F"], xx, yy))
        here = food(x, y)
        # crowding / social vector
        if t["social"] > 0 or True:
            cx = np.angle(np.exp(1j * x[alive] * 2 * math.pi / G).mean()) * G / (2 * math.pi) if alive.any() else 0
            cy = np.angle(np.exp(1j * y[alive] * 2 * math.pi / G).mean()) * G / (2 * math.pi) if alive.any() else 0
            dxc = (cx - x + G / 2) % G - G / 2; dyc = (cy - y + G / 2) % G - G / 2
        hx = (home[0] - x + G / 2) % G - G / 2; hy = (home[1] - y + G / 2) % G - G / 2
        def proj(dx, dy):
            d = np.hypot(dx, dy) + 1e-6
            return (dx * np.cos(th) + dy * np.sin(th)) / d, (-dx * np.sin(th) + dy * np.cos(th)) / d, d
        cf, cl, cd = proj(dxc, dyc)
        hf, hl, hd = proj(hx, hy)
        X = np.stack([here, food(xa, ya) - here, food(xl, yl) - food(xr, yr), z, E,
                      cf * t["social"], cl * t["social"], np.tanh(cd / 10) * t["social"],
                      (hf if t["home"] else 0 * hf), (hl if t["home"] else 0 * hl), np.ones(n)], 1)
        O = forward(genome, X)
        turn, spd, eat, dig, dep = O.T
        th = th + 0.6 * turn
        newz = (dig > 0).astype(float)
        if t["under_diet"] == 0:
            newz[:] = 0
        switches += int(((newz != z) & alive).sum())
        dig_mask = (newz > 0.5) & alive
        tun = sample(w["T"], x, y)
        v = t["speed"] * (spd + 1) / 2 * np.where(dig_mask, 0.4 + 0.6 * tun * t["tunnel_speed"], 1.0)
        x = (x + v * np.cos(th) * alive) % G; y = (y + v * np.sin(th) * alive) % G
        z = newz
        ix, iy = x.astype(int) % G, y.astype(int) % G
        # digging
        E -= dig_mask * t["dig_cost"] * (1 - 0.7 * tun)
        np.add.at(w["T"], (iy[dig_mask], ix[dig_mask]), 0.35)
        np.add.at(w["S"], (iy[dig_mask], ix[dig_mask]), 0.03)
        # eating
        bite = t["eat"] * (eat + 1) / 2 * alive
        surf = (~dig_mask) & alive
        bs = np.minimum(bite * t["surface_diet"], w["F"][iy, ix]) * surf
        bu = np.minimum(bite * t["under_diet"], w["R"][iy, ix]) * dig_mask
        if name == "crystal_molerat":  # only bites dense flora
            dense = w["F"][iy, ix] > 0.6
            bs *= dense; bu *= dense
        np.subtract.at(w["F"], (iy, ix), bs)
        np.subtract.at(w["R"], (iy, ix), bu)
        np.add.at(w["F"], (iy, ix), -0.5 * bu)  # root damage hurts the plant above
        np.add.at(eaten_map, (iy, ix), bs + bu)
        w["F"] = np.clip(w["F"], 0, 1); w["R"] = np.clip(w["R"], 0, 1)
        E += 1.2 * (bs + bu)
        # seeds
        if t["seeds"] > 0:
            carry = np.minimum(carry + bs * 2, 1.0)
            drop = (dep > 0.3) & (carry > 0.2) & alive
            np.add.at(w["SEED"], (iy[drop], ix[drop]), carry[drop] * 0.5)
            carry[drop] = 0
        if t["dung"] > 0:
            drop = (dep > 0.3) & alive & (E > 0.3)
            np.add.at(w["S"], (iy[drop], ix[drop]), 0.15)
            np.add.at(w["D"], (iy[drop], ix[drop]), 1.0)
            E -= drop * 0.01
        E = np.clip(E - t["metab"] * alive, -1, 1.5)
        w["S"] = np.clip(w["S"], 0, 1)
        step_world(w)
        minF = min(minF, w["F"].mean() / max(F0, 1e-6))
        depth.append(float(z[E > 0].mean()) if (E > 0).any() else 0.0)
        if alive.sum() > 1:
            cohes.append(np.median(cd[alive]))
            homed.append(np.median(hd[alive]))
            if (bs + bu).sum() > 0:
                wts = (bs + bu)
                gx = np.angle((wts * np.exp(1j * x * 2 * math.pi / G)).sum()) * G / (2 * math.pi)
                gy = np.angle((wts * np.exp(1j * y * 2 * math.pi / G)).sum()) * G / (2 * math.pi)
                graze_cm.append((gx, gy))
        if record and s % 2 == 0:
            frames.append(dict(F=w["F"].copy(), T=w["T"].copy(), S=w["S"].copy(), x=x.copy(), y=y.copy(),
                               z=z.copy(), alive=(E > 0).copy()))
    alive = E > 0
    m = {"depth": float(np.mean(depth)), "cohesion_raw": float(np.mean(cohes)) if cohes else 99.0}
    m["survival"] = float(alive.mean() * np.clip(E[alive].mean() if alive.any() else 0, 0, 1) ** 0.5)
    m["sustain"] = float(np.clip(minF, 0, 1) * np.clip(w["F"].mean() / max(F0, 1e-6), 0, 1.2) / 1.2)
    m["tunnels"] = float(np.clip((w["T"] > 0.3).mean() * 4, 0, 1))
    m["fertility"] = float(np.clip((w["S"].mean() - S0) * 5, 0, 1))
    m["cohesion"] = float(np.clip(1 - np.mean(cohes) / 14, 0, 1)) if cohes else 0.0
    m["fidelity"] = float(np.clip(1 - np.mean(homed) / 14, 0, 1) * (eaten_map > 0.05).mean() * 8) if homed else 0.0
    m["fidelity"] = min(m["fidelity"], 1.0)
    # ring: grazing concentrated at an annulus around home
    yy, xx = np.mgrid[0:G, 0:G]
    rd = np.hypot((xx - home[0] + G / 2) % G - G / 2, (yy - home[1] + G / 2) % G - G / 2)
    if eaten_map.sum() > 0:
        prof = np.array([eaten_map[(rd >= r) & (rd < r + 2)].mean() for r in range(0, 20, 2)])
        m["ring"] = float(np.clip((prof[2:].max() - prof[:2].mean()) / (prof.max() + 1e-9), 0, 1) * min(1, eaten_map.sum() / 8))
    else:
        m["ring"] = 0.0
    m["spread"] = float(np.clip((w["F"][w["bare0"]] > 0.2).mean() * 3, 0, 1))
    if w["D"].sum() > 0:
        hot = w["D"] > np.percentile(w["D"], 90)
        m["hotspots"] = float(np.clip((w["F"][hot].mean() - w["F"].mean()) * 3 + (w["S"][hot].mean() - w["S"].mean()) * 3, 0, 1))
    else:
        m["hotspots"] = 0.0
    if len(graze_cm) > 10:
        g = np.array(graze_cm); d = (np.diff(g, axis=0) + G / 2) % G - G / 2
        net = np.hypot(*d.sum(0)); path = np.hypot(d[:, 0], d[:, 1]).sum() + 1e-6
        m["front"] = float(np.clip(net / 40, 0, 1) * (0.5 + 0.5 * net / path))
    else:
        m["front"] = 0.0
    m["lattice"] = float(np.clip(((w["T"] > 0.3) & (w["F"] > 0.3)).sum() / max(1, (w["T"] > 0.3).sum()) *
                                 min(1, (w["T"] > 0.3).mean() * 8), 0, 1))
    m["switching"] = float(np.clip(switches / (STEPS * n) * 4, 0, 1))
    Fm = w["F"][w["F"] > 0.1]
    m["evenness"] = float(np.clip(1 - Fm.std() / 0.35, 0, 1) * min(1, (w["F"] > 0.1).mean() * 2)) if Fm.size else 0.0
    gx, gy = np.gradient(w["T"])
    m["furrows"] = float(np.clip(np.hypot((gx**2 - gy**2).mean(), 2 * (gx * gy).mean()) / ((gx**2 + gy**2).mean() + 1e-9), 0, 1)
                         * min(1, (w["T"] > 0.3).mean() * 8))
    return m, frames


def score_of(name, m):
    wts = SPECIES[name]["w"]
    return sum(wts[k] * m[k] for k in wts) / sum(wts.values())


# ------------------------------------------------------------------ Problem for ParetoSearch
class GrazerProblem:
    def __init__(self, name, seeds=(1, 2)):
        self.name, self.seeds = name, seeds

    def seed(self, rng):
        return (0, tuple(rng.gauss(0, 0.6) for _ in range(n_params(0))))

    def evaluate(self, g):
        ms = [run_episode(self.name, g, s)[0] for s in self.seeds]
        sc = [score_of(self.name, m) for m in ms]
        keys = list(SPECIES[self.name]["w"])
        cases = [1 - float(np.mean([m[k] for m in ms])) for k in keys] + [1 - s for s in sc]
        return float(np.mean(sc)), n_params(g[0]), cases

    def mutate(self, g, rng):
        H, W = g
        return (H, tuple(w + rng.gauss(0, 0.25) if rng.random() < 0.3 else w for w in W))

    def grow(self, g, rng):
        H, W = g
        if H == 0:  # linear -> 2 hidden, seed from linear map
            return (2, tuple(rng.gauss(0, 0.6) for _ in range(n_params(2))))
        W = np.array(W); W1 = W[:N_IN * H].reshape(N_IN, H); W2 = W[N_IN * H:].reshape(H + 1, N_OUT)
        W1 = np.concatenate([W1, np.random.default_rng(rng.randrange(1 << 30)).normal(0, 0.5, (N_IN, 1))], 1)
        W2 = np.concatenate([W2[:H], np.random.default_rng(rng.randrange(1 << 30)).normal(0, 0.2, (1, N_OUT)), W2[H:]], 0)
        return (H + 1, tuple(np.concatenate([W1.ravel(), W2.ravel()]).tolist()))

    def shrink(self, g, rng):
        H, W = g
        if H <= 1:
            return self.mutate(g, rng)
        W = np.array(W); W1 = W[:N_IN * H].reshape(N_IN, H); W2 = W[N_IN * H:].reshape(H + 1, N_OUT)
        k = int(np.argmin(np.abs(W2[:H]).sum(1)))
        keep = [i for i in range(H) if i != k]
        W1 = W1[:, keep]; W2 = np.concatenate([W2[keep], W2[H:]], 0)
        return (H - 1, tuple(np.concatenate([W1.ravel(), W2.ravel()]).tolist()))

    def crossover(self, a, b, rng):
        if a[0] != b[0]:
            return self.mutate(a, rng)
        return (a[0], tuple(x if rng.random() < 0.5 else y for x, y in zip(a[1], b[1])))

    def key(self, g):
        return (g[0], tuple(round(v, 4) for v in g[1]))


def evolve(name, gens, seed, outdir):
    t0 = time.time()
    prob = GrazerProblem(name)
    ps = ParetoSearch(prob, SearchConfig(generations=gens, mu=10, lam=10, n_seeds=6, seed=seed, tune_share=0))
    arch = ps.run()
    best = ps.leader()
    front = sorted(arch.items if hasattr(arch, "items") else [], key=lambda c: c.complexity) if False else None
    # held-out check on fresh worlds
    held = [run_episode(name, best.genome, s)[0] for s in (101, 102, 103)]
    hm = {k: float(np.mean([m[k] for m in held])) for k in held[0]}
    res = dict(species=name, desc=SPECIES[name]["desc"], traits=traits_of(name), weights=SPECIES[name]["w"],
               train_score=best.score, params=best.complexity, hidden=best.genome[0],
               heldout_score=score_of(name, hm), heldout_metrics={k: round(v, 3) for k, v in hm.items()},
               evals=ps.evals, wall_s=round(time.time() - t0, 1), history=ps.history[-1],
               curve=[h["best_score"] for h in ps.history], genome=list(best.genome[1]))
    with open(f"{outdir}/{name}.json", "w") as f:
        json.dump(res, f)
    return res


if __name__ == "__main__":
    name, gens, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    r = evolve(name, gens, 0, outdir)
    print(json.dumps({k: r[k] for k in ("species", "train_score", "heldout_score", "params", "evals", "wall_s")}))
