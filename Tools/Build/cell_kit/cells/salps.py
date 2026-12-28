"""A chain of salps going round and round the core, smallest first.

Each one is a clear barrel with its dinner showing, and every one of them is a copy of the one before.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "salps"
SEED = 1110
NAME = "They Are All the Same One"
DESCRIPTION = "A salp is a clear barrel that swims by swallowing the sea at one end and letting it out of the other. When it wants company it makes some, out of itself, one after another, and they stay holding on. The big ones came first. There are dozens of them here and they are all the same person. The core is something they are going round. Fly along the chain, or in at the front of one and out of the back."
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Funfair", "cytoplasm": ("Eelgrass", "even"), "sky": "Upwelling"}
ORIGIN = {
    "maker": "a living chain of salps, a day after it was one salp",
    "today": "a creature is one creature",
    "needs": "a creature that is one or fifty, that grows along a line and comes apart in lengths, each of which carries on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAND, LIP, DINNER = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


TURNS = 2.7


def way(t):
    """Up round the core, from under it to over it."""
    lat = math.radians(-64 + 128 * t)
    a = math.radians(70) + TURNS * math.tau * t
    r = 735 + 30 * math.sin(5 * math.pi * t)
    return at(r * math.cos(lat) * math.cos(a), r * math.sin(lat), r * math.cos(lat) * math.sin(a))


def salp(w, c, g, k, size):
    """A barrel with its hoops on, its ends open, and its dinner at the back."""
    o = W.unit(c)
    ax = W.unit(o * 0.80 + g * 0.45 + Y * 0.12)                            # leaning back along the chain
    L, R = 250 * size, 88 * size
    n = 6
    for j in range(n):
        u = j / (n - 1)
        r = R * (0.70 + 0.62 * math.sin(math.pi * (0.10 + 0.80 * u)) ** 0.9 * 0.55)
        p = c + ax * L * (u - 0.5)
        if not 440 < np.linalg.norm(p) < 1120:
            continue
        end = j in (0, n - 1)
        w.part = "lip" if end else "band"
        w.ring(p, ax, r, 20 if end else 25, 20 if end else 11, max(7, int(math.tau * r / 44)), LIP if end else W.BLUE if j == 2 and k % 2 else BAND)
    s = W.unit(np.cross(ax, g)); u_ = np.cross(s, ax)
    d = c - ax * L * 0.22 - u_ * R * 0.42
    w.part = "dinner"
    ball(w, d, (s, u_, ax), (44 * size, 44 * size, 58 * size), 18, (33 * size, 34, 33 * size), DINNER)
    w.part = "gill"                                                        # one bar across the middle of it
    w.rod([c + ax * L * v - u_ * R * v * 0.9 for v in (-0.12, 0.05, 0.22)], 15, 14, 40 * size, W.BLUE, normal=s)


def chain(w):
    P = W.resample(np.array([way(t) for t in np.linspace(0, 1, 900)]), 12)
    s = 0.0
    k = 0
    total = len(P) * 12
    while s < total - 60:
        t = s / total
        size = 0.46 + 0.50 * t
        i = min(len(P) - 2, int(s / 12))
        g = W.unit(P[i + 1] - P[i])
        salp(w, P[i], g, k, size)
        s += 205 * size
        k += 1
    T = W.resample(P, 40)
    for q in (0,):                                                         # what they hold on to one another by
        w.part = "thread"
        w.rod([hold(p * 0.865, 480, 1100) for p in T], 24, 20, 36, LIP, normal=lambda p: W.unit(p))


def mother(w):
    """And the one that the next lot will come out of."""
    for c, ax, size in ((at(930, 420, -300), at(0.5, 0.2, 0.8), 1.9), (at(-900, -480, 280), at(0.75, 0.35, 0.55), 1.7)):
        ax = W.unit(ax); s = W.unit(np.cross(ax, Y)); u = np.cross(s, ax)
        c = hold(c, 700, 960)
        L, R = 300 * size * 0.72, 104 * size
        for j in range(8):
            v = j / 7
            r = R * (0.62 + 0.42 * math.sin(math.pi * v))
            p = c + ax * L * (v - 0.5)
            end = j in (0, 7)
            n = max(8, int(math.tau * r / 46))
            for q in range(n):
                a = (q + 0.5) / n * math.tau
                e = s * math.cos(a) + u * math.sin(a)
                x = p + e * r
                if not 474 < np.linalg.norm(x) < 1135:
                    continue
                w.part = "lip" if end else "band"
                w.plate(x, e, W.unit(np.cross(ax, e)), (26, 18, math.tau * r / n * 0.86), LIP if end else W.BLUE if j % 3 == 1 else BAND)
        w.part = "dinner"
        ball(w, hold(c - ax * L * 0.2, 520, 1080), (s, u, ax), (50, 50, 66), 40, (28, 34, 28), DINNER)


def build(w):
    chain(w)
    mother(w)
    B.first(w, "dinner", "lip", "band", "gill", "thread")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "along": {"pos": at(780, 60, 700).tolist(), "target": at(100, -160, 100).tolist(), "fov": 112},
    "under": {"pos": at(200, -1040, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "over": {"pos": at(-420, 1000, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salp", "Time"), ("Turtle", "Mass"), ("Mola", "Space"), ("CombJelly", "Charge"))]
HIVES = []
