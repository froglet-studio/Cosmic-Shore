"""A prion: one badly folded thing touching well folded ones and turning each of them into another like itself, stacked up in a long stiff ladder.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "asmallmisunderstanding"
SEED = 2682
NAME = "It Has Gone in the Wrong Way and Taught the Rest"
DESCRIPTION = "There is nothing in it. It is not a germ. It has got no orders and it does not want anything. It is one of your own, folded up like all the others are folded, only this one got folded wrong. That would not matter. But when it leans on one of the good ones, that one looks at it, and thinks, oh, is that how, and goes the same. And then there are two. They fit on top of one another, that is the trouble, as neat as chairs, and it gets longer, and it is stiff, and it snaps, and then there are two ends. It started with one, having a bad day."
ORIGIN = {
    "maker": "one of your own, having a bad day",
    "today": "about four hundred long, and still explaining",
    "needs": "to lean on somebody",
}
GOOD, WRONG, HOW = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AXIS = W.unit([0.16, 0.95, -0.12])
A, B = W.tangent_pair(AXIS)


def good(w, c, s, dom, part, seed, going=0.0):
    """One that is folded as it ought to be: three soft coils leaning together, and a loop from each to the next. When it is going, one of its coils has come undone."""
    d = W.fibonacci(23)[seed % 23]
    a, b = W.tangent_pair(d)
    for k in range(3):
        f0 = math.tau * k / 3 + seed
        base = c + (a * math.cos(f0) + b * math.sin(f0)) * s * 0.62
        way = W.unit(d + (a * math.cos(f0 + 1.2) + b * math.sin(f0 + 1.2)) * 0.45)
        p, q = W.tangent_pair(way)
        undone = going > 0 and k == 0
        n = 20
        for j in range(n):
            t = j / (n - 1) * 2 - 1
            f = t * 2.6 * math.pi
            if undone:
                e = base + way * s * 1.35 * t + p * 13 * (-1) ** j
                w.part = "going"
                w.plate(e, q, way + p * 0.8 * (-1) ** j, (30, 12, s * 0.16), WRONG)
                continue
            e = base + way * s * 1.05 * t + (p * math.cos(f) + q * math.sin(f)) * s * 0.36
            if 450 < np.linalg.norm(e) < 1130:
                w.part = part
                tang = W.unit((-p * math.sin(f) + q * math.cos(f)) * s * 0.36 * 2.6 * math.pi + way * s * 1.05)
                w.plate(e, p * math.cos(f) + q * math.sin(f), tang, (s * 0.34, 9, s * 0.33), dom if j % 7 else W.BLUE)


def ladder(w):
    """The ladder: the wrong ones, flat and stiff, fitted on top of one another as neat as chairs, and turning a little each time, so that it winds up round the core."""
    n = 74
    for k in range(n):
        t = k / (n - 1)
        f = -2.5 + 6.6 * t
        y = -860 + 1720 * t
        r = math.sqrt(max(560.0 ** 2, 690.0 ** 2 - 0.16 * y * y))
        o = A * math.cos(f) + B * math.sin(f)
        c = AXIS * y + o * r
        if not 520 < np.linalg.norm(c) < 1040:
            continue
        along = W.unit((-A * math.sin(f) + B * math.cos(f)) * 6.6 * r + AXIS * 1720)
        g = 0.10 * k
        s = np.cross(along, o)
        x = o * math.cos(g) + s * math.sin(g)
        y2 = np.cross(along, x)
        shape = ((-104, 34, 0), (-62, -30, 1), (-14, 30, 0), (34, -30, 1), (82, 32, 0), (112, -20, 1))      # one wrong one, seen from the end: a flat zigzag
        for m in range(len(shape) - 1):
            u0, v0, _ = shape[m]
            u1, v1, _ = shape[m + 1]
            p, q = c + x * u0 + y2 * v0, c + x * u1 + y2 * v1
            w.part = "ladder"
            w.plate((p + q) / 2, along, q - p, (25, 22, np.linalg.norm(q - p) * 0.92), HOW if k > n - 5 and m % 2 else WRONG if (k + m) % 8 else W.BLUE)


def oh(w):
    """The place where it is happening: the end of the ladder, and somebody leaning in, and thinking, oh, is that how."""
    f = -2.5 + 6.6 * 0.93
    o = A * math.cos(f) + B * math.sin(f)
    for m in range(4):
        r = 170 + 44 * m
        c = W.unit(AXIS * 740 + o * 560) * 860
        look = W.unit(c)
        a, b = W.tangent_pair(look)
        n = 20 + 4 * m
        for i in range(n):
            g = math.tau * i / n
            q = c + (a * math.cos(g) + b * math.sin(g)) * r
            if (i + m) % 4 and 460 < np.linalg.norm(q) < 1125:
                w.part = "oh"
                w.plate(q, look, -a * math.sin(g) + b * math.cos(g), (23, 19, math.tau * r / n * 0.6), HOW)


def everybody(w):
    """Everybody else, who is folded perfectly well, so far."""
    m = 0
    for i, d in enumerate(W.fibonacci(46)):
        h = d @ AXIS
        flat = d - AXIS * h
        f = math.atan2(flat @ B, flat @ A)
        r = 890 + 90 * math.sin(i * 1.9)
        c = d * r
        near = min(abs(((-2.5 + 6.6 * (c @ AXIS + 860) / 1720) - f + math.pi) % math.tau - math.pi), 9)
        if near < 0.52 or d @ W.unit([-0.10, 0.12, -0.99]) > 0.93:
            continue
        m += 1
        good(w, c, 74, GOOD, "good ones", i, 1.0 if near < 0.80 else 0.0)


def build(w):
    ladder(w)
    oh(w)
    everybody(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ladder", "going", "oh", "good ones")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, -620, -880], [0, -30, 0], 112),
    "the end of it": eye([420, 960, -760], [200, 520, -100], 98),
    "ladder": eye([760, -200, -820], [0, -60, 0], 104),
    "front": eye([-160, 200, -1130], [0, 0, 0], 114),
}
PARTS = {"nucleus": "Bottomrow", "membrane": "Whereistherestofme", "cytoplasm": ("Infection", "clumps"), "sky": "Drifters"}
FLORA = [
    {"species": "Coccolith", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "Asterionella", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Crab", "Mass", 3), ("Moth", "Space", 3), ("Firefly", "Charge", 4))]
HIVES = []
