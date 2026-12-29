"""One wall that folds through the whole cell and parts it into two caves that wind round each other.

The wall is a gyroid. Its three colours lie one inside another, so a pilot always knows how deep
a passage has gone. A string of lamps lights one cave from end to end; the other has none, and things that like the dark.
They meet only at a few windows worn through the wall, which are also what gives nine pilots room to start.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "twocaves"
SEED = 41
NAME = "Two Caves"
DESCRIPTION = "Two caves wind round each other with one wall between them. Follow the lamps through the first. The second has none. In a few places the wall has worn through. Its colour tells how deep you are."
ORIGIN = {
    "maker": "a living plant: a Gyroid that was never eaten, one sheet folding on until it filled the cell",
    "today": "the Gyroid species tiles this very surface from its crystal outward (AssembledFlora, Docs/ECOSYSTEM.md); here it is laid by the world, forty times the size",
    "needs": "PlantScale read by the lattice plants, so that one Gyroid can be planted at the size of a cell",
}
PERIOD = 800.0
_t = W.frame([0.41, 0.77, 0.49], [0.8, -0.2, 0.55])          # turned, so that no tunnel lies along an axis of the cell
SHIFT = np.array([0.9, 2.1, 0.4])
# Where each count of pilots starts, chosen to open the fewest panes: 77 of 9,314, in 18 windows
STARTS = ((9, 600, 165), (8, 1020, 210), (7, 1040, 210), (6, 900, 225), (5, 600, 345), (4, 880, 0), (3, 700, 45), (2, 680, 165), (1, 700, 0))


def gyroid(P):
    q = np.asarray(P) @ _t * (math.tau / PERIOD) + SHIFT
    s, c = np.sin(q), np.cos(q)
    return s[:, 0] * c[:, 1] + s[:, 1] * c[:, 2] + s[:, 2] * c[:, 0]


def net(sign):
    """The middle line of one cave: its forks, and which fork joins which."""
    P = W.fibonacci(260)
    P = np.concatenate([P * r for r in range(380, 1260, 60)])
    for _ in range(260):
        P = P + sign * Q.gradient(gyroid, P) * 2600
    P = P[np.linalg.norm(P, axis=1) < 1330]
    P = P[Q.spaced(P, 60)]
    D = np.linalg.norm(P[:, None] - P[None], axis=2)
    return P, [(i, j) for i in range(len(P)) for j in range(i + 1, len(P)) if D[i, j] < 0.38 * PERIOD]


def build(w):
    q = Q.kept(KEY, gyroid, (50, 50), seed=SEED, mark=(PERIOD, SHIFT.tolist()))
    deep = lambda p: float(np.linalg.norm(p)) + 38 * math.sin(p[0] / 130 + 1) * math.sin(p[1] / 150) + 24 * math.sin(p[2] / 90)
    lo, hi = np.quantile([deep(p) for p in q["pos"] if 446 < np.linalg.norm(p) < 1146], (1 / 3, 2 / 3))
    way = lambda p: W.TEAMS[int(deep(p) > lo) + int(deep(p) > hi)]
    w.part = "lip"
    for r in (1152, 438):
        Q.lip(w, gyroid, r, 13, 13, 34)
    lit, roads = net(1)
    dark, _ = net(-1)
    worn = Q.lane(STARTS)
    w.part = "lamp"
    for p in lit:
        w.add(p, W.frame(p), (11, 11, 11), W.BLUE, W.SHIELDED)
        w.sow(p + W.unit(p) * 30, W.unit(p), W.CLIMB)
    w.part = "string"
    for i, j in roads:
        a, b = lit[i], lit[j]
        go = W.unit(b - a)
        for s in np.arange(51, np.linalg.norm(b - a) - 50, 34):
            if not worn(a + go * s):
                w.add(a + go * s, W.frame(go), (5, 5, 17), W.BLUE)
    w.part = "wall"
    Q.lay(w, q, 5, lambda p, n: way(p), 0.88, skip=worn)
    P, N = (q[k][[not worn(p) for p in q["pos"]]] for k in ("pos", "normal"))    # the normal points into the lit cave
    order = w.rng.permutation(len(P))
    for side, kinds in ((1, (W.BED, W.LEDGE)), (-1, (W.BASKET, W.WATER))):
        for k, i in enumerate(Q.spaced(P[order], 150, 44)):
            i = order[i]
            w.sow(P[i] + side * N[i] * 4, side * N[i], kinds[k % 2])


def view(p, q, up=0.0, fov=84):
    return {"pos": np.asarray(p, float).tolist(), "target": np.asarray(q, float).tolist(), "fov": fov}


_L, _E = net(1)
_D, _F = net(-1)


def along(P, E, r):
    """A place in a passage near radius r, looking down it."""
    i, j = min(E, key=lambda e: abs(np.linalg.norm(P[e[0]] + P[e[1]]) / 2 - r) + 0.4 * abs(np.linalg.norm(P[e[0]]) - np.linalg.norm(P[e[1]])))
    return P[i], P[j]


_a, _b = along(_L, _E, 800)
_c, _d = along(_D, _F, 800)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "lit": view(_a + (_a - _b) * 0.2 + 25 * W.unit(_a), _b),
    "dark": view(_c + (_c - _d) * 0.2, _d),
    "mouth": view(W.unit(_a) * 1290, W.unit(_a) * 600 + (_b - _a) * 0.4, fov=70),
}
CUT = ("lamp", "string")                                       # the caves run on past the wall, and their lamps with them
PARTS = {"nucleus": "Gyroid", "cytoplasm": ("Roost", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "CaveFlower", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 2.17},
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 2.32},
    {"species": "Rosette", "element": "Space", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 2.17},
    {"species": "Anemone", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.89},
    {"species": "GlowThreads", "element": "Time", "count": 11, "cap": 14, "sites": W.WATER, "scale": 2.17},
    {"species": "GhostBells", "element": "Time", "count": 10, "cap": 12, "sites": W.BASKET, "scale": 2.17},
    {"species": "LanternCap", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 1.3},
    {"species": "Snowflake", "element": "Mass", "count": 8, "cap": 10, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Wisp", "Space"), ("Ammon", "Mass"), ("Salp", "Time"), ("Brittlestar", "Time"), ("Olm", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
