"""A bare wood the morning after a freezing fog: every twig has grown feathers of ice, all on the windward side.

Hoarfrost builds outward into the wind that feeds it, needle on needle, so the ice is bigger than the tree it hangs on and
all of it points one way. The trees are plain dark forks. The ice is what you see.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "hoarfrost"
SEED = 307
NAME = "Hoarfrost"
DESCRIPTION = "Freezing fog has grown a feather of ice on every twig, all pointing into the wind. Skim the bare lee of the wood, then turn and dive in through the plumes."
ORIGIN = {
    "maker": "cold itself: crystals that grow on living trees out of the air that passes them",
    "today": "Snowflake grows crystal arms from its own heart; nothing grows on the body of something else",
    "needs": "a crystal growth that seeds on any standing prism, faces the current, and breaks off when a vessel brushes by",
}
TREES = T.spread(15, 83, jitter=0.4)
SPIN = W.unit(np.array([0.30, 0.86, -0.41]))


def wind(p):
    """The fog came round one axis, so windward turns smoothly over the whole cell."""
    d = W.unit(p)
    v = np.cross(SPIN, d) + SPIN * 0.42 - d * 0.10
    return W.unit(v - d * np.dot(v, d) * 0.7)


def feather(w, at, go, face, L, dom, k):
    """A plume of ice: a spine and needles that sweep forward, longest near the middle."""
    s = W.unit(np.cross(face, go))
    f = np.cross(go, s)
    w.part = "spine"
    w.rod([at + go * L * t + f * L * 0.08 * math.sin(math.pi * t) for t in np.linspace(0.02, 1, 7)], 4.6, 4, 21, dom, normal=f, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "needle"
    n = max(4, int(L / 13))
    for j in range(n):
        t = 0.12 + 0.82 * (j + 0.5) / n
        size = L * 0.42 * math.sin(math.pi * (0.14 + 0.74 * t))
        for m in (-1, 1):
            h = W.unit(s * m + go * 0.85 + f * 0.12)
            w.plate(at + go * L * t + f * L * 0.08 * math.sin(math.pi * t) + h * (3 + size / 2), f, h, (6.6, 2.0, size), W.BLUE if (j + k) % 6 == 0 else dom)


def tree(w, d, k, dom):
    rng = np.random.default_rng(400 + k)
    H = 420 + 90 * math.sin(k * 2.1)
    o = T.round_about(d, k * 2.4)
    foot = d * (T.FLOOR + 6)
    bark = W.TEAMS[(W.TEAMS.index(dom) + 1) % 3]
    start = [foot + d * H * 0.40 * t + o * 22 * math.sin(2.4 * t) for t in np.linspace(0, 1, 8)]
    c = d * (T.FLOOR + H * 0.80)
    goals = []
    while len(goals) < 62:
        q = W.unit(rng.normal(size=3)) * rng.uniform(0.35, 1) ** 0.5
        g = c + q * 160 + d * np.dot(q, d) * 45
        if np.dot(q, d) > -0.65 and np.linalg.norm(g) < 1075:
            goals.append(g)
    wood = T.reach(rng, start, goals, 27, hold=0.45, pull=d * 0.18)
    w.part = "branch"
    T.limbs(w, wood, lambda l: 4.5 + 4.2 * l ** 0.52, bark)
    w.part = "root"
    for i in range(6):
        b = T.round_about(d, i * math.tau / 6 + k)
        w.rod([T.ground(d, b, 26 + 92 * t, 5 + 20 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)], 12, 9, 22, bark, normal=W.unit, taper=lambda t: 1.2 - 0.85 * t)
        e = T.ground(d, T.round_about(d, i * math.tau / 6 + k + 0.5), 112, 2)
        w.sow(e, e, W.BED)
    order = rng.permutation(np.arange(8, len(wood.P)))
    grown = 0
    taken = []
    for n in order:                                             # a feather wherever a twig has room to windward
        at = wood.P[n]
        v = wind(at)
        if grown == 34:
            break
        if taken and np.linalg.norm(np.array(taken) - at, axis=1).min() < 40:
            continue
        taken.append(at)
        L = 62 + 40 * rng.random() + (22 if wood.kids[n] == 0 else 0)
        go = W.unit(v + W.unit(at - c) * 0.34)
        if np.linalg.norm(at + go * L) < 1120:
            feather(w, at + go * 5, go, W.unit(d + rng.normal(size=3) * 0.35), L, dom, int(n))
            grown += 1
    for n in order[-3:]:
        w.sow(wood.P[n] - wind(wood.P[n]) * 12, -wind(wood.P[n]), W.LEDGE)
    w.sow(start[4] - wind(start[4]) * 32, -wind(start[4]), W.CLIMB)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[(k // 3 + k) % 3])
    w.part = "rime"                                             # the ground has grown it too: low combs, all leaning to windward
    for k, d in enumerate(W.fibonacci(150)):
        if (TREES @ d).max() > math.cos(0.20):
            continue
        b = d * (T.FLOOR + 5)
        v = wind(b)
        for i in range(4):
            g = W.unit(v * (0.5 + 0.22 * i) + d * (1.0 - 0.18 * i))
            L = 40 - 6 * i
            w.plate(b + np.cross(d, v) * (i - 1.5) * 10 + g * L / 2, v, g, (7.5, 2.4, L), W.BLUE if i == 1 else W.TEAMS[k % 3])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, branch=W.TEAMS[1], needle=W.TEAMS[0], rime=W.TEAMS[0], spine=W.TEAMS[2], root=W.TEAMS[2])


D0 = TREES[5]
V0 = wind(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "windward": {"pos": (D0 * 780 + V0 * 420).tolist(), "target": (D0 * 770).tolist(), "fov": 76},
    "lee": {"pos": (D0 * 620 - V0 * 260).tolist(), "target": (D0 * 780).tolist(), "fov": 84},
    "plume": {"pos": (D0 * 850 + V0 * 215 + np.cross(D0, V0) * 60).tolist(), "target": (D0 * 780 + V0 * 60).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Halfanhourround", "membrane": "Biggestsnowman", "cytoplasm": ("Snowmen", "streams"), "sky": "Whatisleft"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 0.7},
    {"species": "FrostFlower", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "CottonGrass", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "MapLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "GhostBells", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Charge"), ("BarnOwl", "Time"), ("BarnOwl", "Mass"), ("Silkmoth", "Space"), ("Wisp", "Time"))]
HIVES = []
