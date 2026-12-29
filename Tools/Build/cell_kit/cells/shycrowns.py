"""A forest whose crowns never touch: each stops growing a wing's width short of the next, and the gaps join up.

Real canopies do this (crown shyness): a twig that keeps being bitten or rubbed stops. Seen from outside the cell is a
cracked mosaic; seen from inside it is a hall of trunks under a ceiling of light. The crowns are not drawn: a tree owns
the directions nearer to it than to any other, less half a gap, and its boughs reach for that ground.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "shycrowns"
SEED = 11
NAME = "Shy Crowns"
DESCRIPTION = "Twenty trees whose crowns never touch. Fly the bright rivers between the crowns, then drop through and weave the trunks below."
ORIGIN = {
    "maker": "living plants: every crown grew toward open light and stopped where its neighbour's twigs were being bitten",
    "today": "a flora tip that is bitten withers and regrows, and a plant yields where a prism already stands (ECOSYSTEM.md, growth); the old wood is laid by the world",
    "needs": "a growing tip that turns away from another plant's mass before it touches, for every plant",
}
N = 20
TREES = T.spread(N, 4, jitter=0.62)
TOP = 1118.0
GAP = 96.0


def territory():
    """For many directions: whose they are, and how far (units at the crown) they are from that tree's border."""
    D = W.fibonacci(9000)
    dots = D @ TREES.T
    own = dots.argmax(1)
    edge = np.full(len(D), np.inf)
    for j in range(N):
        n = W.unit(TREES[own] - TREES[j] + 1e-9)
        q = np.where(own == j, np.inf, np.arcsin(np.clip((D * n).sum(1), -1, 1)) * TOP)
        edge = np.minimum(edge, q)
    return D, own, edge - GAP / 2


def height(edge):
    return TOP - 92 * np.exp(-np.maximum(edge, 0) / 62.0)


def rim(i, D, own, edge):
    """The crown's outline, a closed curve half a gap inside its border."""
    d = TREES[i]
    a = np.arange(120) * math.tau / 120
    O = np.array([T.round_about(d, x) for x in a])
    walls = W.unit(d - np.delete(TREES, i, 0))
    lo, hi = np.zeros(120), np.full(120, 0.9)
    for _ in range(24):
        m = (lo + hi) / 2
        q = d * np.cos(m)[:, None] + O * np.sin(m)[:, None]
        inside = np.arcsin(np.clip(q @ walls.T, -1, 1)).min(1) * TOP > GAP / 2
        lo, hi = np.where(inside, m, lo), np.where(inside, hi, m)
    P = d * np.cos(lo)[:, None] + O * np.sin(lo)[:, None]
    for _ in range(3):
        P = W.unit(P * 2 + np.roll(P, 1, 0) + np.roll(P, -1, 0))
    return P


def tree(w, i, D, own, edge):
    d, dom = TREES[i], W.TEAMS[COLOUR[i]]
    mine = np.where((own == i) & (edge > 6))[0]
    goals = D[mine] * height(edge[mine])[:, None]
    lean = T.round_about(d, i * 2.4)
    trunk = [d * (T.FLOOR + 30 * k) + lean * 15 * math.sin(k * 0.42 + i) for k in range(12)]
    pick = w.rng.permutation(len(goals))[:104]
    g = T.reach(w.rng, trunk, goals[pick], 38, kill=0.8, hold=0.2)
    w.part = "trunk"
    r0 = 15 + 1.4 * math.sqrt(len(mine) / 9)
    T.stem(w, trunk[:10], lambda t: r0 * (1.30 - 0.55 * t + 0.9 * math.exp(-t / 0.09)), 8, 40, lambda k, j: W.BLUE if j == k % 8 else dom, thick=5, twist=0.8, stagger=0.0)
    w.part = "bough"
    T.limbs(w, g, lambda q: 3.6 + 2.0 * q ** 0.5, dom, first=10)
    w.part = "rim"
    P = rim(i, D, own, edge)
    Q = W.resample(np.vstack([P, P[:1]]) * (TOP - 78), 31)
    for a, b in zip(Q[:-1], Q[1:]):                    # the last leaves of the crown, all turned to the gap
        up = W.unit(a + b)
        out = W.unit(np.cross(b - a, up)) * (1 if np.dot(np.cross(b - a, up), a - d * np.dot(a, d)) > 0 else -1)
        w.plate((a + b) / 2, up + out * 0.45, W.unit(out - up * 0.45) + W.unit(b - a) * 0.55, (13, 2.5, 30 + 9 * math.sin(a[0] * 0.05 + a[1] * 0.07)), W.BLUE)
    w.part = "leaf"
    for k, (p, v) in enumerate(T.ends(g)):
        up = W.unit(p)
        flat = W.unit(v - up * np.dot(v, up) * 0.75)
        for m in (-1, 0, 1):
            side = np.cross(up, flat)
            go = W.unit(flat + side * m * 1.25 + up * 0.12)
            T.leaf(w, p + go * (6 + 5 * abs(m)), go, up, 40 - 6 * abs(m), 25, dom, fold=0.3)
        if k % 7 == 0:
            w.sow(p + up * 6, up, W.LEDGE)
        elif k % 7 == 3:
            w.sow(p - up * 10, up, W.WATER)
    w.part = "root"
    for k in range(7):
        a = k * math.tau / 7 + i
        o, s = T.round_about(d, a), np.cross(d, T.round_about(d, a))
        w.rod([T.ground(d, o * 1.0 + s * 0.22 * math.sin(3 * t + k), r0 * 1.9 + 105 * t, 4 + 34 * (1 - t) ** 3) for t in np.linspace(0, 1, 8)], 11, 8, 17, dom, normal=W.unit, taper=lambda t: 1.25 - 0.85 * t)
        if k % 2 == 0:
            at = T.ground(d, o, r0 * 1.9 + 60, 2)
            w.sow(at, at, W.BED)
    for z, a in ((560, 0.4), (650, 2.6)):
        o = T.round_about(d, a + i)
        w.sow(d * z + o * (r0 + 14), W.unit(o + d * 0.4), W.CLIMB)


def light(w):
    """Under every river the light comes down, so that is where the young trees stand; and vines cross the hall."""
    near = [(i, j) for i in range(N) for j in range(i) if (TREES[i] + TREES[j]) @ TREES.T @ np.eye(N)[i] >= ((TREES[i] + TREES[j]) @ TREES.T).max() - 1e-9]
    for k, (i, j) in enumerate(near):
        m, s = W.unit(TREES[i] + TREES[j]), W.unit(np.cross(TREES[i], TREES[j]))
        for q, z in enumerate((-0.13, 0.13)):
            d = W.unit(m + s * (z + 0.05 * math.sin(k * 2.7 + q)))
            w.part = "sapling"
            T.sapling(w, d * (T.FLOOR + 4), 150 + 130 * (0.5 + 0.5 * math.sin(k * 1.9 + q * 2.2)), W.TEAMS[(k + q) % 3], whorls=3, spread_=70)
        if k % 2 == 0:
            w.part = "vine"
            a, b = (d * (760 + 60 * math.sin(k)) + W.unit(m - d * np.dot(m, d)) * 26 for d in (TREES[i], TREES[j]))
            T.liana(w, a, b, 70 + 40 * math.sin(k * 1.3), W.TEAMS[(k + 1) % 3], leaves=0.34, wave=18)


def colours():
    """Three colours so that neighbours differ where they can."""
    out = -np.ones(N, int)
    near = np.argsort(-(TREES @ TREES.T), axis=1)[:, 1:6]
    count = np.zeros(3)
    for i in range(N):
        cost = [sum(1.0 / (k + 1) for k, j in enumerate(near[i]) if out[j] == c) + 0.12 * count[c] for c in range(3)]
        out[i] = int(np.argmin(cost))
        count[out[i]] += 1
    return out


COLOUR = colours()


def build(w):
    D, own, edge = territory()
    for i in range(N):
        tree(w, i, D, own, edge)
    light(w)


A = TREES[3]
SHOTS = {
    "whole": {"pos": (W.unit(TREES[3] + TREES[8]) * 1160).tolist(), "target": (np.cross(TREES[3], TREES[8]) * 260).tolist(), "fov": 96},
    "river": {"pos": (W.unit(TREES[3] + TREES[8]) * 1175).tolist(), "target": (W.unit(TREES[8] + TREES[3] * .4 + np.cross(TREES[3], TREES[8]) * .8) * 1060).tolist(), "fov": 80},
    "hall": {"pos": (W.unit(TREES[12] + TREES[9] * .8) * 740).tolist(), "target": (W.unit(TREES[13] + TREES[12]) * 640).tolist(), "fov": 84},
    "up": {"pos": (W.unit(TREES[5] + TREES[8]) * 560).tolist(), "target": (W.unit(TREES[5] * 1.3 + TREES[8]) * 1100).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Onewilldoit", "membrane": "Nextplease", "cytoplasm": ("Treeline", "even"), "sky": "Wasburied"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 30, "cap": 40, "sites": W.BED, "scale": 1.6},
    {"species": "Rosette", "element": "Space", "count": 20, "cap": 30, "sites": W.CLIMB, "scale": 1.5},
    {"species": "BeardLichen", "element": "Time", "count": 26, "cap": 36, "sites": W.WATER, "scale": 2.6},
    {"species": "Trumpet", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.4},
    {"species": "Thistledown", "element": "Space", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.6},
    {"species": "Saxifrage", "element": "Charge", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 1.5},
    {"species": "LanternCap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Time"), ("Toucan", "Space"), ("Silkmoth", "Space"), ("Swift", "Time"), ("Beetle", "Mass"), ("Wisp", "Charge"))]
HIVES = [("Bee Hive", "Time")]
