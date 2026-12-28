"""A bagworm in its house of sticks, hanging from a twig, with the core indoors and the bagworm leaning out of the top.

It had nobody to show it how. It got the corners right.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bagworm"
SEED = 1223
NAME = "It Did the Corners Last"
DESCRIPTION = "It bites off a twig, measures it against the others, and ties it on across the ends, and then it goes round and does the next one, and as it grows it cuts the house open and lets in a bit more. It will not leave. When it wants to go somewhere it puts its head and its first six feet out of the top and drags the house along after it. Come in through the gap in the wall where it has not put the next twig yet, round the core, up the inside of the corners as they turn, past six small feet, and out over its head to the leaf it is having."
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Itpicksupeverything", "cytoplasm": ("Samara", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living bagworm on a hedge",
    "today": "a creature is given its house or finds one",
    "needs": "a creature that builds its house round itself and wears it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, WORM, STICK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def house(w):
    """Square courses of sticks, each turned a little on the last, so that the corners climb round it in four spirals."""
    n = 27
    for i in range(n):
        t = i / (n - 1); y = -930 + 1500 * t; half = 560 * math.sin(math.pi * (0.13 + 0.72 * t)) ** 0.8 + 40; a0 = 0.115 * i
        for e in range(4):
            a = a0 + e * math.pi / 2; o = at(math.sin(a), 0, math.cos(a)); s = at(math.cos(a), 0, -math.sin(a)); L = half * 1.22 + 40 * math.sin(2.4 * i + e)
            m = max(3, int(2 * L / 52))
            for q in range(m):
                x = -L + 2 * L * (q + 0.5) / m; p = o * half + s * x + Y * (y + 14 * (e % 2) * 2 - 14)
                if not 462 < np.linalg.norm(p) < 1122 or (p @ Z > 0 and abs(p @ X) < 330 and -330 < y < 300):
                    continue                                               # the gap in the wall
                w.part = "stick"
                w.plate(p, o, s, (33, 15, 2 * L / m * 0.90), LEAF if q in (0, m - 1) else W.BLUE if (q + i) % 6 == 0 else STICK)


def worm(w):
    P = curve([at(0, 470, -140), at(-10, 640, -90), at(-10, 790, 40), at(0, 860, 230), at(10, 830, 420)], 500, 1080, 36)
    r = [(0, 150), (0.5, 146), (1, 112)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 40, 44, lambda s, f, i, q: ("worm", W.BLUE if i % 3 == 2 else WORM))
    c = P[-1] + at(0, -34, 100); w.part = "head"
    ball(w, c, (X, Y, Z), (128, 118, 112), 110, (36, 24, 36), lambda q, d: STICK if abs(abs(d[0]) - 0.42) < 0.13 else W.BLUE if q % 9 == 0 else WORM, keep=lambda d: np.linalg.norm(c + X * d[0] * 128 + Y * d[1] * 118 + Z * d[2] * 112) < 1126)
    for m in (-1, 1):
        w.part = "eye"
        for j in range(3):
            n_ = W.unit(at(m * (0.72 + 0.12 * j), -0.02 - 0.26 * j, 0.66 - 0.10 * j)); w.plate(hold(c + n_ * 138, 500, 1132), n_, Y, (42 - 8 * j, 28, 42 - 8 * j), W.BLUE)
        w.part = "jaw"
        for j in range(3):
            w.plate(hold(c + at(m * (62 - 19 * j), -96 - 22 * j, 72 + 8 * j), 500, 1132), Z, W.unit(at(-m * 0.6, -1, 0)), (44 - 9 * j, 30, 32), STICK)
        for k in range(3):                                                 # six small feet
            b = P[int((0.50 + 0.17 * k) * (len(P) - 1))]; w.part = "foot"
            Q = curve([b + at(m * 140, -30, 0), b + at(m * 250, -70, 40), b + at(m * 290, -190, 80), b + at(m * 236, -262, 90)], 500, 1120, 32)
            w.rod(Q, 40, 36, 29, lambda j, *_: W.BLUE if j % 4 == 3 else STICK)


def twig(w):
    P = curve([at(-900, 560, -200), at(-560, 830, -260), at(-140, 985, -250), at(300, 1000, -240), at(720, 800, -260), at(960, 480, -260)], 700, 1090, 38)
    skin(w, B.Body(B.path(P), [(0, 60), (1, 40)], [(0, 60), (1, 40)], back=Y), len(P), 38, 28, lambda s, f, i, q: ("twig", W.BLUE if i % 6 == 5 else STICK))
    for m in (-1, 1):                                                      # the silk that it hangs by
        w.part = "silk"
        w.rod(curve([at(m * 190, 560, -210), at(m * 120, 780, -250), at(m * 50, 940, -250)], 500, 1090, 34), 20, 20, 30, W.BLUE)
    for q in range(20):
        b = P[int((q + 0.5) / 20 * (len(P) - 1))]; m = 1 if q % 2 else -1
        g = W.unit(at(0.45 * math.sin(2.2 * q), -0.35 if m < 0 else 0.05, m * 0.9)); s = W.unit(np.cross(Y, g)); nn = np.cross(g, s); w.part = "leaf"
        for j in range(8):
            h = (34, 62, 84, 96, 92, 74, 46, 20)[j]; p = b + g * (78 + 40 * j) - Y * 2.2 * j * j
            for e in (-1, 1):
                if (q in (9, 10)) and j > 4 and e > 0 or not 480 < np.linalg.norm(p + s * e * h) < 1108:
                    continue                                               # it has had some of that one
                w.plate(p + s * e * (h * 0.55 + 7), W.unit(nn + s * e * 0.3), g, (h, 22, 36), LEAF)
            if j < 7 and np.linalg.norm(p) < 1126:
                w.plate(p, nn, g, (14, 24, 36), W.BLUE)


def hedge(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.80 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1108 + 9 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 30, 60), W.BLUE if q % 6 == 0 else WORM)


def build(w):
    worm(w)
    house(w)
    twig(w)
    hedge(w)
    B.first(w, "eye", "jaw", "head", "foot", "worm", "silk", "stick", "twig", "leaf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(-330, 640, 1020).tolist(), "target": at(0, 800, 300).tolist(), "fov": 92},
    "corner": {"pos": at(820, -260, 780).tolist(), "target": at(120, -120, 0).tolist(), "fov": 112},
    "below": {"pos": at(-240, -700, 860).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Ladybird", "Charge"), ("Beetle", "Time"), ("Mouse", "Space"))]
HIVES = []
