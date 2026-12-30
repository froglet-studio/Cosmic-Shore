"""Every wall is somebody's floor: flights of stairs joined so that three different downs are all right at once.

Landings sit where the squares of one colour would on a board in three dimensions, and each flight runs corner to corner between two of
them. A step then has a tread for one down and a riser that is a tread for another. Each of the three ways a face can look has its own
colour, so a pilot can always tell which way is up, for them.
"""
import itertools
import math

import numpy as np

import world as W

KEY = "threedowns"
SEED = 353
NAME = "Three Downs"
DESCRIPTION = "Stairs climb over stairs in every direction and all of them are the right way up. Pick a colour to be your floor and follow it from landing to landing."
ORIGIN = {
    "maker": "colonies that build steps toward food, each keeping to the down it was hatched with",
    "today": "nothing in a cell has a down, and a colony has one shape (ECOSYSTEM 41.3.3)",
    "needs": "a colony that remembers a direction, and three of them that share what they build",
}
F = W.frame([0.36, 0.86, 0.36], [0.91, -0.30, -0.28])
AX = [F[:, 0], F[:, 1], F[:, 2]]
STEP = 252.0                                                     # half the side of the board's cube
HALF = 37.0                                                      # half a landing


def nodes():
    out = []
    for q in itertools.product(range(-5, 6), repeat=3):
        if sum(q) % 2 == 0 and 560 < STEP * math.dist(q, (0, 0, 0)) < 1085:
            out.append(q)
    return out


def flights():
    """Two flights or three to a landing, and every landing reached: a tree first, then some rings closed."""
    rng = np.random.default_rng(SEED)
    seats = nodes()
    have = set(seats)
    ways = [d for d in itertools.product((-1, 0, 1), repeat=3) if sum(map(abs, d)) == 2]
    edges = []
    for a in seats:
        for d in ways:
            b = tuple(x + y for x, y in zip(a, d))
            if b in have and a < b:
                mid = STEP * np.linalg.norm((np.array(a) + np.array(b)) / 2)
                if mid > 480:
                    edges.append((a, b))
    rng.shuffle(edges)
    edges = [(tuple(int(v) for v in a), tuple(int(v) for v in b)) for a, b in edges]
    root = {s: s for s in seats}

    def find(x):
        while root[x] != x:
            x = root[x]
        return x
    load, keep, middles = {s: 0 for s in seats}, [], set()
    for closing in (False, True):
        for a, b in edges:
            if (a, b) in keep:
                continue
            m = tuple(x + y for x, y in zip(a, b))               # the other diagonal of the same square passes through this one
            if m in middles:
                continue
            if closing and (load[a] > 2 or load[b] > 2):
                continue
            if not closing and find(a) == find(b):
                continue
            root[find(a)] = find(b)
            keep.append((a, b))
            middles.add(m)
            load[a] += 1
            load[b] += 1
    return seats, keep, load


def build(w):
    seats, keep, load = flights()
    used = {}
    for a, b in keep:
        d = np.array(b) - np.array(a)
        i, j = [k for k in range(3) if d[k]]
        k = 3 - i - j
        u, v, side = AX[i] * d[i], AX[j] * d[j], AX[k]
        pa = F @ (np.array(a, float) * STEP)
        used.setdefault(a, set()).update({(i, d[i]), (j, d[j])})
        used.setdefault(b, set()).update({(i, -d[i]), (j, -d[j])})
        run = STEP - 2 * HALF
        n = 7
        s = run / n
        start = pa + (u + v) * HALF
        w.part = "step"
        for q in range(n):                                       # up one riser, along one tread
            p = start + (u + v) * s * q
            w.plate(p + v * s / 2, u, side, (s * 0.90, 7, 74), W.TEAMS[i])
            w.plate(p + v * s + u * s / 2, v, side, (s * 0.90, 7, 74), W.TEAMS[j])
        w.part = "rail"
        lift = W.unit(v - u)
        for e in (-1, 1):
            for f in (e,):                                       # one rail for those who walk on this side, one for those on that
                r0, r1 = start + side * e * 42 + lift * f * 38, start + (u + v) * run + side * e * 42 + lift * f * 38
                w.rod([r0, r1], 5, 5, 72, W.BLUE)
                if e == f:
                    for q in (1, 3, 5):
                        c = start + (u + v) * s * (q + 0.5) + side * e * 42
                        w.plate(c + lift * f * 25, side, lift, (4, 4, 22), W.BLUE)
    w.part = "landing"
    for t, q in enumerate(seats):
        c = F @ (np.array(q, float) * STEP)
        for i in range(3):
            for s in (-1, 1):
                n = AX[i] * s
                a, b = AX[(i + 1) % 3], AX[(i + 2) % 3]
                for e in (-1, 1):
                    w.plate(c + n * HALF + a * e * 17.5, n, b, (32, 7, 66), W.TEAMS[i])
                if (i, s) not in used.get(q, set()) and np.linalg.norm(c + n * 130) < 1150:
                    if (t + i) % 3 == 0:                         # a doorway, standing up from whichever floor is free
                        for e in (-1, 1):
                            w.rod([c + n * 44 + a * e * 24, c + n * 104 + a * e * 24], 8, 12, 60, W.TEAMS[(i + 1) % 3])
                        w.plate(c + n * 111 + a * 0, n, a, (14, 9, 66), W.TEAMS[(i + 1) % 3])
                        for e in (-1, 1):
                            w.plate(c + n * 124 + a * e * 17, W.unit(n + a * e * 0.7), W.unit(a * e - 0.7 * n), (16, 7, 38), W.BLUE)
                    else:
                        w.sow(c + n * 42, n, (W.LEDGE, W.CLIMB, W.BASKET, W.BED)[(t + i) % 4])
    floor(w)


def floor(w):
    """The ground below them all is a chequered floor, or six of them, one for each way to fall."""
    w.part = "floor"
    m = 8
    for i in range(3):
        for s in (-1, 1):
            n, a, b = AX[i] * s, AX[(i + 1) % 3], AX[(i + 2) % 3]
            for x in range(m):
                for y in range(m):
                    p, q = [math.tan(((z + 0.5) / m - 0.5) * math.pi / 2) for z in (x, y)]
                    d = W.unit(n + a * p + b * q)
                    g = W.unit(np.cross(d, a + 0.001 * n))
                    k = 1.0 / math.sqrt((1 + p * p + q * q)) ** 0.5
                    w.plate(d * 468, d, g, (72 * k * 0.90, 6, 72 * k * 0.92), W.TEAMS[i] if (x + y) % 2 else W.BLUE)
                    if (3 * x + 5 * y + i) % 13 == 0:
                        w.sow(d * 475, d, W.WATER)


def look(q, off, to, fov=86):
    p = F @ (np.array(q, float) * STEP + np.array(off, float))
    return {"pos": p.tolist(), "target": (F @ (np.array(to, float) * STEP)).tolist(), "fov": fov, "up": AX[1].tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "hall": look((1, 1, 2), (60, 130, 90), (-2, 0, 3)),
    "flight": look((2, 1, 1), (-100, 120, 130), (3, -1, 0)),
    "under": look((-1, 2, 1), (90, -110, 120), (-3, 3, 0)),
    "floor": look((0, 2, 1), (110, 30, -90), (1, 1, -2), 92),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Grandhotel", "cytoplasm": ("Endgame", "streams"), "sky": "Topfloor"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.4},
    {"species": "Snowflake", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("FrilledLizard", "Charge", 4), ("Swift", "Charge", 4), ("Glasscud", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
