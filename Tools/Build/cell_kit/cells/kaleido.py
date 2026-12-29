"""One handful of ribbons, seen in three mirrors that meet at the core. The mirrors make a hundred and twenty of it, so
every way you turn there is a rosette, and every rosette is the same few ribbons.
"""
import itertools
import math

import numpy as np

import quilt as Q
import world as W

KEY = "kaleido"
SEED = 251
NAME = "Kaleidoscope"
DESCRIPTION = "Seven ribbons and three mirrors make a hundred and twenty of everything. Stars of five open on roads to the core, and wherever you turn another rosette closes round you, always the same and never from the same side."
ORIGIN = {
    "maker": "woven by weavers that copy each other across a mirror, a hundred and twenty at once",
    "today": "weavers each keep their own pattern; none copies a neighbour",
    "needs": "a weaver that watches the one across from it and does the same, the other way round",
}
G = (1 + math.sqrt(5)) / 2
A, B, C = W.unit(np.array([0.0, 1, G])), W.unit(np.array([0.0, 1 / G, G])), W.unit(np.array([0.0, 0, 1.0]))
# the corners of one mirror triangle: a five fold axis, a three fold one and a two fold one
B = W.unit(np.array([1 / G, 0, G])) if abs(np.linalg.det([A, B, C])) < 1e-6 else B
TURN = W.frame([0.33, 0.52, 0.79])


def group():
    """Every way the three mirrors can be combined: 120 matrices."""
    mirror = [np.eye(3) - 2 * np.outer(n, n) for n in (W.unit(np.cross(A, B)), W.unit(np.cross(B, C)), W.unit(np.cross(C, A)))]
    seen, front = {tuple(np.round(np.eye(3), 4).ravel() + 0.0): np.eye(3)}, [np.eye(3)]
    while front:
        front, last = [], front
        for m, r in itertools.product(last, mirror):
            g = r @ m
            key = tuple(np.round(g, 4).ravel() + 0.0)
            if key not in seen:
                seen[key] = g
                front.append(g)
        assert len(seen) <= 120, "the mirrors do not close"
    return np.array(list(seen.values()))


ALL = group()
# each ribbon: three points (how much of each corner, and how far out), its colour, its width, how far it twists
RIBBONS = (
    (((.52, .48, .00, 1090), (.55, .20, .25, 1010), (.62, .00, .38, 900)), W.GOLD, 44, 0.9),
    (((.00, .62, .38, 1070), (.22, .50, .28, 960), (.36, .64, .00, 830)), W.RUBY, 44, -1.1),
    (((.42, .00, .58, 1040), (.30, .30, .40, 780), (.00, .52, .48, 620)), W.JADE, 44, 1.4),
    (((.68, .32, .00, 640), (.52, .20, .28, 730), (.70, .00, .30, 570)), W.RUBY, 40, 0.8),
    (((.60, .22, .18, 1100), (.34, .44, .22, 860), (.56, .22, .22, 640)), W.JADE, 36, 2.2),
    (((.24, .76, .00, 710), (.16, .62, .22, 640), (.00, .66, .34, 556)), W.GOLD, 48, -0.8),
    (((.36, .64, .00, 930), (.26, .44, .30, 1000), (.00, .56, .44, 950)), W.GOLD, 44, 0.6),
)

STARTS = ((7, 960, 75),)                                       # seven pilots have room here, for 31 pieces


def at(a, b, c, r):
    return W.unit(a * A + b * B + c * C) * r


def ribbon(row, step=46.0):
    """Points along one ribbon and the way each pane faces."""
    ends, colour, wide, twist = row
    p, q, s = (at(*e) for e in ends)
    t = np.linspace(0, 1, 200)[:, None]
    q = 2 * q - (p + s) / 2                                    # so that it passes through the middle point
    L = W.resample((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t ** 2 * s, step)
    out = []
    for k in range(len(L) - 1):
        m, run = (L[k] + L[k + 1]) / 2, L[k + 1] - L[k]
        go = W.unit(run)
        n = W.unit(m - go * (m @ go))
        f = twist * ((k + 0.5) / (len(L) - 1) - 0.5) * 2
        out.append((m, W.unit(n * math.cos(f) + np.cross(go, n) * math.sin(f)), run))
    return out, colour, wide


def build(w):
    for g in ALL:
        M = TURN @ g
        for j, row in enumerate(RIBBONS):
            panes, colour, wide = ribbon(row)
            for k, (m, n, run) in enumerate(panes):
                w.part = f"ribbon {j}"
                side = W.unit(np.cross(run, n))
                long = np.linalg.norm(run) * 0.9
                w.plate(M @ m, M @ n, M @ run, (wide, 19 if colour == W.GOLD else 12 if colour == W.RUBY else 9, long), colour)
                if k % 2 == 0:
                    w.part = "edge"
                    w.plate(M @ (m + side * (wide / 2 + 9)), M @ n, M @ run, (8, 15, long), W.BLUE)
            if j in (0, 1, 2) and np.linalg.det(g) > 0:
                m, n, run = panes[len(panes) // 2]
                w.sow(M @ (m + n * 8), M @ n, (W.CLIMB, W.BASKET, W.CLIMB)[j])
    w.part = "eye"                                             # a jewel on every three fold axis, and a star of studs round every five
    fives, threes = {}, {}
    for g in ALL:
        fives.setdefault(tuple(np.round(g @ A, 3) + 0.0), g @ A)
        threes.setdefault(tuple(np.round(g @ B, 3) + 0.0), g @ B)
    for x in fives.values():
        x = TURN @ x
        for r, h, n in ((150, 1096, 20), (122, 1118, 15)):
            w.ring(x * h, x, r, 22, 14, n, W.BLUE)
    for i, x in enumerate(threes.values()):
        x = TURN @ x
        for h, r, n in ((1075, 15, 3), (1052, 26, 6), (1030, 15, 3)):
            w.ring(x * h, x, r, 17, 18, n, W.BLUE if n == 6 else W.TEAMS[i % 3])
    w.part = "floor"                                           # the floor is the same pattern pressed flat: its colours come from the mirrors too
    inv = np.array([(TURN @ g).T for g in ALL])
    corner = np.linalg.inv(np.array([A, B, C]).T)
    for x in W.fibonacci(1200):
        bary = inv @ x @ corner.T
        a, b, c = bary[int(np.argmax(bary.min(1)))]
        s = a + b + c
        a, b = a / s, b / s
        five = TURN @ min(fives.values(), key=lambda y: -(TURN @ y) @ x)
        o = W.unit(five - x * (x @ five)) if x @ five < 0.999 else W.tangent_pair(x)[0]
        wave = math.sin(9 * a) + math.sin(11 * b + 2 * a)
        w.plate(x * (468 + 6 * wave), x, o, (39, 10, 39), W.BLUE if abs(wave) < 0.14 else W.RUBY if wave > 0.9 else W.GOLD if wave > 0 else W.JADE)
        if abs(a - 0.42) < 0.015:
            w.sow(x * 484, x, (W.BED, W.LEDGE)[int(b * 20) % 2])
    Q.open_lane(w, STARTS)


def eye(at_, to, fov=84):
    return {"pos": np.asarray(at_, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a, _b, _c = TURN @ A, TURN @ B, TURN @ C
SHOTS = {
    "whole": eye(_b * 1000 + (_a - _b) * 150, [0, 0, 0], 110),
    "star": eye(_a * 1118, [0, 0, 0], 100),
    "up": eye(_a * 540, _a * 1100, 104),
    "rosette": eye(_c * 760, _b * 860, 100),
}
PARTS = {"nucleus": "Radiolarian", "cytoplasm": ("Redskirts", "even"), "sky": "Toedancers"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GhostBells", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Time"), ("Glasscud", "Time"), ("Copepod", "Space"), ("Harvestman", "Mass"))]
HIVES = []
