"""Shells carved inside one another, all from one piece, like a turner's puzzle ball. Each has twelve round doors and lace
between them, and each has been turned a little, so that the doors line up along one road only.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "puzzleball"
SEED = 173
NAME = "Puzzle Ball"
DESCRIPTION = "Three carved shells, one inside another, each turned a little from the last. Find the one road where the round doors line up and dive straight to the core, or slip through the lace and fly between the shells."
ORIGIN = {
    "maker": "carved from the outside in by borers that each turned round when they met the last one's shell",
    "today": "the world lays the shells; borers in the game eat a way in but do not carve",
    "needs": "a borer that eats round a pattern and leaves the rest standing",
}
AXIS = W.unit(np.array([0.5, 0.45, 0.74]))
SHELLS = ((1108.0, 0.0, W.RUBY), (862.0, 24.0, W.GOLD), (636.0, 48.0, W.JADE))   # how far out, how far turned, colour
DOOR = 0.215                                                   # radians from the middle of a door to its edge


def doors(turn):
    """The twelve corners of an icosahedron about AXIS, turned round it by some degrees."""
    u, v = W.tangent_pair(AXIS)
    out = [AXIS, -AXIS]
    for s, half in ((1, 0.0), (-1, 36.0)):
        for k in range(5):
            f = math.radians(turn + half + 72 * k)
            z = s / math.sqrt(5)
            out.append(AXIS * z + (u * math.cos(f) + v * math.sin(f)) * math.sqrt(1 - z * z))
    return np.array(out)


def boss(w, x, R, colour):
    """A small flower where three carvings meet, to fill the corner that whole rings leave."""
    u, v = W.tangent_pair(x)
    a = 0.030 * R
    w.plate(x * (R + 6), x, u, (a, 20, a), W.BLUE)
    for q in range(6):
        f = math.tau * q / 6
        o = u * math.cos(f) + v * math.sin(f)
        w.plate(x * R + o * a * 1.45, x, o, (a * 1.05, 11, a * 1.5), colour)


STARTS = ((3, 800, 30), (5, 1020, 30), (7, 1020, 240))      # room between the shells for these fields, for a few panes


def build(w):
    for n, (R, turn, colour) in enumerate(SHELLS):
        D = doors(turn)
        rows = int(((0.553 - DOOR) * R - 37) / 58 + 0.25)     # whole rings only, as far as the seam
        for i, d in enumerate(D):
            u, v = W.tangent_pair(d)
            near = D[np.argsort(-(D @ d))[1]]                  # start counting at a neighbour, so the lace matches all round
            a0 = math.atan2(near @ v, near @ u)
            w.part = "door"
            many = round(math.tau * math.sin(DOOR) * R / 46)
            w.ring(d * math.cos(DOOR) * R, d, math.sin(DOOR) * R, 26, 20, many, W.BLUE)
            w.ring(d * math.cos(DOOR) * (R - 36), d, math.sin(DOOR) * (R - 36), 26, 9, many, colour)
            w.part = "lace"
            for j in range(rows):
                t = DOOR + (j + 0.75) * 58 / R
                many = 10 * max(1, round(math.tau * math.sin(t) * R / 580))
                for q in range(many):
                    f = a0 + math.tau * (q + 0.5) / many
                    o = u * math.cos(f) + v * math.sin(f)
                    x = d * math.cos(t) + o * math.sin(t)
                    petal = 0.5 + 0.5 * math.cos(10 * (f - a0) + (math.pi if n % 2 else 0))
                    if 1 <= j <= rows - 2 and petal > (0.62, 0.70, 0.80)[n]:
                        continue                               # the openings in the lace: ten petals round every door
                    rib = petal < 0.22 and j >= 1
                    w.plate(x * (R + (9 if rib else 0)), x, o - x * (o @ x), (math.tau * math.sin(t) * R / many * 0.88, 16 if rib else 9, 50), W.BLUE if j == 0 else colour)
                    if (q + j) % 9 == 0:
                        w.sow(x * (R - 8), -x, (W.CLIMB, W.WATER)[n % 2])
                    elif (q + j) % 13 == 0 and n < 3:
                        w.sow(x * (R + 10), x, (W.BASKET, W.LEDGE)[q % 2])
        w.part = "seam"                                        # pale beads along the seams, where three carvings meet
        S = [(a, b) for a in range(12) for b in range(a) if D[a] @ D[b] > 0.4]
        for a, b in S:
            m, across = W.unit(D[a] + D[b]), W.unit(D[a] - D[b])
            along = np.cross(across, m)
            L = 0.365 * R
            c = max(3, round(2 * L / 54))
            for k in range(c):
                t = (2 * (k + 0.5) / c - 1) * 0.365
                x = m * math.cos(t) + along * math.sin(t)
                w.plate(x * (R + 4), x, along * math.cos(t) - m * math.sin(t), (17, 22, 2 * L / c * 0.86), W.BLUE)
    w.part = "stud"                                            # pins between the shells at the corners of the carving, waisted like turned wood
    for (R, turn, colour), (r, _, c2) in zip(SHELLS[:-1], SHELLS[1:]):
        D = doors(turn)
        for a in range(12):
            for b in range(a):
                for c in range(b):
                    if D[a] @ D[b] > 0.4 and D[b] @ D[c] > 0.4 and D[a] @ D[c] > 0.4:
                        x = W.unit(D[a] + D[b] + D[c])
                        u, v = W.tangent_pair(x)
                        boss(w, x, R, colour)
                        for k in range(3):
                            f = math.tau * k / 3
                            o = u * math.cos(f) + v * math.sin(f)
                            s = np.linspace(0, 1, 30)[:, None]
                            w.rod(x * (R - 16 - (R - r - 34) * s) + o * (10 + 26 * (2 * s - 1) ** 2), 15, 15, 38, colour if k else c2, normal=o, fill=0.86)
    w.part = "heart"                                           # the last ball has no doors: a rosette under each one, in low steps
    D = doors(72)
    for x in W.fibonacci(960):
        i = int(np.argmax(D @ x))
        a = math.acos(np.clip(D[i] @ x, -1, 1)) * 480
        j = int(a // 52)
        o = W.unit(D[i] - x * (x @ D[i])) if a > 6 else W.tangent_pair(x)[0]
        w.plate(x * (482 - 7 * (j % 2)), x, o, (46, 14, 46), (W.RUBY, W.BLUE, W.GOLD, W.JADE, W.BLUE, W.RUBY, W.GOLD)[j % 7])
        if j in (1, 4) and int(a) % 3 == 0:
            w.sow(x * 490, x, W.BED)
    Q.open_lane(w, STARTS)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_u, _v = W.tangent_pair(AXIS)
_d = doors(0.0)[3]
SHOTS = {
    "whole": {"azimuth": -147, "elevation": -25, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "road": eye(AXIS * 1168 + _u * 70, AXIS * 400 - _u * 30, 92),
    "between": eye(W.unit(_d + 0.45 * _v) * 985, W.unit(_d * 0.6 - _v) * 960, 96),
    "deep": eye(W.unit(_u + 0.2 * AXIS) * 745, W.unit(_v + 0.4 * _u) * 700, 96),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Keys", "cytoplasm": ("Lastpiece", "layers"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.3},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.3},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Space"), ("Beetle", "Charge"), ("Wisp", "Mass"), ("Copepod", "Time"), ("Glasscud", "Mass"))]
HIVES = []
