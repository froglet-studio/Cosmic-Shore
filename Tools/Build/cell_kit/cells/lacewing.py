"""A lacewing with her wings folded over the core like a tent, laying each egg on the end of its own thread.

The young are so hungry that the first one out would eat the rest, if it could reach them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lacewing"
SEED = 947
NAME = "So They Cannot Eat Each Other"
DESCRIPTION = "A lacewing puts every egg on the end of its own thread. The first one to hatch is always hungry, and this way it cannot get at the others. She has done the bottom half of the core and is still going. Fly up the ridge of her back between the wings, then down underneath, in and out among the eggs, without touching any."
PARTS = {"nucleus": "Cannotreach", "membrane": "Museum", "cytoplasm": ("Hatchery", "even"), "sky": "Cygnets"}
ORIGIN = {
    "maker": "a living lacewing and her eggs",
    "today": "a creature leaves its young where they fall",
    "needs": "a clutch on threads: a creature that hangs each egg on a stalk of its own, out of reach of the others, all over whatever it has landed on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, BODY, EGG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def wing(a, e, r):
    """A point on the tent: a along the ridge from her shoulders back, e down the side."""
    d = at(math.sin(a) * math.cos(e * 0.0) , math.cos(a), 0)
    return (d * math.cos(e) + Z * math.sin(e)) * r


def pane(w, m, a0, a1, deep, r, dom, rows):
    """One wing: long veins, short veins between them, and nothing in the holes."""
    def p(u, v):                                                           # u from the shoulder to the tip, v from ridge to hem
        a = a0 + (a1 - a0) * u + 0.10 * v * (1 - u)
        e = m * (0.09 + deep * v * math.sin(math.pi * (0.20 + 0.68 * u)) ** 0.62)
        return wing(a, e, r + 44 * math.sin(math.pi * v) + 60 * u * (1 - v))
    for i in range(rows + 1):
        v = i / rows
        P = np.array([p(u, v) for u in np.linspace(0, 1, 60)])
        R = W.resample(P, 50)
        edge = i in (0, rows)
        w.part = "hem" if edge else "vein"
        w.rod(R, 34 if edge else 20, 16, 48, dom if edge or i % 2 else W.BLUE, normal=lambda q: q)
    L = np.linalg.norm(np.diff(np.array([p(u, 0.5) for u in np.linspace(0, 1, 40)]), axis=0), axis=1).sum()
    n = int(L / 78)
    for i in range(1, n + 1):
        for j in range(rows):
            u = (i + 0.5 * (j % 2)) / (n + 1)
            A, C = p(u, (j + 0.16) / rows), p(u, (j + 0.84) / rows)
            d = C - A
            l = np.linalg.norm(d)
            if l < 20:
                continue
            k = max(1, int(l / 52))
            for q in range(k):
                w.part = "cross"
                w.plate(A + d * (q + 0.5) / k, W.unit(A), W.unit(d), (15, 12, l / k * 0.88), dom if (i + j) % 4 else W.BLUE)


def her(w):
    P = [wing(a, 0.0, r) for a, r in ((-1.02, 610), (-0.80, 700), (-0.40, 735), (0.05, 750), (0.38, 770))]
    b = tube(w, P, [(0, 26), (0.3, 54), (0.62, 62), (0.72, 50), (0.86, 86), (1, 60)], [(0, 26), (0.3, 50), (0.62, 58), (0.72, 48), (0.86, 82), (1, 56)], 26, 36,
             lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else BODY), lo=560, hi=1100)
    h = wing(0.50, 0.0, 775)
    g = W.unit(wing(0.62, 0.0, 760) - wing(0.45, 0.0, 780))
    o = W.unit(h - g * (h @ g))
    w.part = "head"
    ball(w, h + g * 18, (Z, o, g), (84, 74, 70), 62, (36, 17, 36), BODY)
    for m in (-1, 1):
        w.part = "eye"                                                     # like gold
        ball(w, h + g * 32 + Z * m * 84 + o * 12, (Z, o, g), (56, 64, 64), 48, (28, 19, 28), EGG)
        w.part = "feeler"
        A = B.bezier([h + g * 70 + Z * m * 30, h + g * 210 + Z * m * 90 + o * 190, h + g * 420 + Z * m * 240 + o * 60, h + g * 480 + Z * m * 470 - o * 130], 40)
        w.rod(W.resample(np.array([hold(q, 560, 1112) for q in A]), 36), 19, 17, 32, BODY, normal=lambda q: q, taper=lambda t: 1.2 - 0.5 * t)
        for j, a in enumerate((0.40, 0.26, 0.10)):                         # she stands on the core
            r = wing(a, m * 0.07, 720)
            k = wing(a + (0.34, 0.05, -0.24)[j], m * (0.42 + 0.05 * j), 860 - 30 * j)
            f = wing(a + (0.52, 0.10, -0.40)[j], m * (0.74 + 0.05 * j), 520)
            w.part = "leg"
            for A, C in ((r, k), (k, f)):
                n = max(3, int(np.linalg.norm(C - A) / 38))
                w.rod([A + (C - A) * (q + 0.5) / n for q in range(n)], 30, 26, 34, BODY, normal=Z)
        pane(w, m, 0.24, -1.42, 1.02, 850, WING, 6)
        pane(w, m, 0.04, -1.16, 1.24, 655, WING, 5)


def eggs(w):
    n = 0
    for q, d in enumerate(W.fibonacci(96)):
        if d @ Y > -0.02 and not (d @ X < -0.80 and d @ Y < 0.30):
            continue
        L = 640 + 60 * math.sin(q * 2.3) + 130 * max(0.0, -d @ Y)
        a, b = W.tangent_pair(d)
        w.part = "stalk"
        R = [d * r + a * 10 * math.sin(r * 0.012 + q) for r in np.arange(498, L - 24, 40)]
        w.rod(R, 13, 13, 38, W.BLUE, normal=a)
        w.part = "egg"
        c = d * (L + 40)
        ball(w, c, (a, b, d), (34, 34, 52), 20, (27, 17, 27), EGG)
        n += 1


def build(w):
    her(w)
    eggs(w)
    B.first(w, "eye", "head", "body", "leg", "egg", "hem", "vein", "cross", "stalk", "feeler")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(120, 200, 1150).tolist(), "target": at(-20, 20, 0).tolist(), "fov": 116},
    "face": {"pos": at(860, 620, 520).tolist(), "target": at(200, 420, 0).tolist(), "fov": 100},
    "eggs": {"pos": at(-420, -900, 560).tolist(), "target": at(0, -60, 0).tolist(), "fov": 108},
    "ridge": {"pos": at(-560, 960, 160).tolist(), "target": at(0, 200, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lacewing", "Space"), ("Lacewing", "Time"), ("Ladybird", "Mass"), ("Mayfly", "Charge"))]
HIVES = []
