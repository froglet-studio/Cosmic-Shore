"""A godwit seen from underneath on the ninth night, with the core for its heart.

It can't land on water, and there is nothing else down there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "godwit"
SEED = 1312
NAME = "Eleven Days Without Sitting Down"
DESCRIPTION = "It ate until it was twice the size, and then it put away everything that it wouldn't be needing. The stomach, most of the liver. It won't be eating. Then it waited for a wind and went, and it hasn't stopped flapping since. It is on the ninth night now, over the middle of the Pacific, asleep in one half of its head. It can't float. It is five months old. Nobody showed it the way, the grown-ups went last month, and it's going to be right to within about a field."
SUBJECT = "A bar-tailed godwit migrating non-stop over the Pacific from Alaska to Tasmania in eleven days, seen from below with wings spread."
PARTS = {"nucleus": "Shipinabottle", "membrane": "Geese", "cytoplasm": ("Tadpole", "streams"), "sky": "Starchart"}
ORIGIN = {
    "maker": "living godwits that set off when the wind is behind them",
    "today": "a creature that spends all it has on one long flight",
    "needs": "a round in which nobody can stop",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, STAR, BIRD = W.TEAMS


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


def small(w, c, k, tilt):
    """One of the others, a long way off."""
    f = W.unit(at(math.sin(tilt), math.cos(tilt), 0.1)); s = W.unit(np.cross(f, Z)); w.part = "flock"
    for i in range(-3, 5):
        w.plate(hold(c + f * 27 * i * k, 480, 1140), Z, f, ([22, 34, 44, 46, 38, 28, 16, 12][i + 3] * k, 22, 26 * k), W.BLUE if i > 2 else STAR)
    for m in (-1, 1):
        for i in range(7):
            t = i / 6; w.part = "flock"
            w.plate(hold(c + (s * m * (34 + 30 * i) + f * (26 + 22 * math.sin(t * 2.6) - 60 * t * t)) * k + Z * 26 * math.sin(t * 2), 480, 1140), Z, W.unit(s * m - f * 0.5 * t), ((50 - 34 * t) * k, 18, 29 * k), W.BLUE if i == 6 else STAR)


def body(w):
    for ring_ in range(5):                                                 # the breast, laid round the core like a pan lid with no middle
        r = 392 + 36 * ring_; k = int(math.tau * r / 41)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(t) * (1 - 0.06 * ring_), math.sin(t) * (1 + 0.10 * ring_), 0); w.part = "breast"
            bar = abs(math.cos(t)) > 0.55 and (int((math.sin(t) + 1) * 9) + ring_) % 2 == 0
            w.plate(hold(o * r + Z * (262 - 20 * ring_), 446, 1140), W.unit(Z + W.unit(o) * 0.35 * ring_), W.unit(o), (36, 24, 33), W.BLUE if bar else BIRD)
    N = [at(0, 500 + 28 * i, 210 + 2 * i) for i in range(10)]
    b = B.Body(B.path(curve(N, 480, 1100, 28)), [(0, 150), (0.4, 92), (1, 72)], [(0, 100), (0.4, 80), (1, 66)], back=Z)
    skin(w, b, len(curve(N, 480, 1100, 28)), 32, 19, lambda s, f, i, q: ("neck", W.BLUE if (i + 2 * q) % 6 == 0 else BIRD))
    c = at(0, 805, 235); w.part = "head"
    ball(w, c, (X, Z, Y), (76, 68, 90), 104, (30, 21, 30), lambda q, d: W.BLUE if d[1] > 0.75 else BIRD)
    for m in (-1, 1):
        n_ = W.unit(X * m * 0.80 + Z * 0.6 + Y * 0.1); w.part = "eye"
        w.plate(hold(c + n_ * 86, 474, 1150), n_, Y, (30, 24, 30), STAR)
        for q in range(9):
            t = q / 9 * math.tau; a_ = W.unit(np.cross(Y, n_)); b_ = np.cross(n_, a_); w.part = "ring"
            w.plate(hold(c + n_ * 88 + (a_ * math.cos(t) + b_ * math.sin(t)) * 36, 474, 1150), n_, -a_ * math.sin(t) + b_ * math.cos(t), (13, 18, 23), W.BLUE)
    for i in range(9):                                                     # a bill that goes on, and turns up a little
        w.part = "bill"
        w.plate(hold(c + Y * (102 + 25 * i) - X * 0.7 * i * i, 474, 1165), Z, Y, (30 - 2.2 * i, 26, 25), W.BLUE if i > 6 else STAR)
    for j in range(-4, 5):
        g = W.unit(at(0.085 * j, -1, 0)); w.part = "tail"
        w.rod([hold(at(30 * j, -520, 180) + g * 30 * i, 480, 1140) for i in range(9)], 32, 17, 30, lambda i, *_: W.BLUE if i % 3 == 2 else BIRD, normal=Z)
    for m in (-1, 1):
        w.part = "leg"
        w.rod([hold(at(46 * m, -600 - 29 * i, 235), 480, 1150) for i in range(15)], 20, 20, 29, STAR)


def wings(w):
    for m in (-1, 1):                                                      # long, narrow and pointed, which is what it is for
        A = W.resample(np.array([at(m * 300, 360, 240), at(m * 480, 520, 270), at(m * 640, 560, 290), at(m * 800, 480, 300), at(m * 950, 330, 290), at(m * 1040, 190, 270)]), 29); n = len(A); w.part = "arm"
        w.rod([hold(p, 480, 1130) for p in A], 46, 38, 29, lambda i, *_: W.BLUE if i % 5 == 4 else BIRD, normal=Z)
        for i in range(n):
            t = i / (n - 1); a = math.radians(-96 + 48 * t ** 1.5); g = at(m * math.cos(a), math.sin(a), 0); L = round(8.5 - 2.0 * t + 1.5 * math.sin(t * math.pi)); w.part = "quill"
            Q = [A[i] + g * (36 + 30 * h) - Z * 24 for h in range(L)]; Q = [p for p in Q if 486 < np.linalg.norm(p) < 1140]
            if len(Q) > 1:
                w.rod(Q, 27, 15, 30, lambda h, *_, i=i, k=len(Q): W.BLUE if h == k - 1 or (h % 3 == 2 and i % 2) else BIRD, normal=Z)
            w.part = "covert"                                              # a row of short ones over the roots of the long ones
            w.rod([hold(A[i] + g * (34 + 27 * h) + Z * 16, 480, 1140) for h in range(2)], 25, 14, 27, lambda h, *_: W.BLUE if h == 1 else STAR, normal=Z)


def sea(w):
    for i in range(34):                                                    # the Pacific, all the way round, behind and below
        for j in range(9):
            a = i / 34 * math.tau; b = math.radians(-14 - 7.0 * j); r = 1090 + 14 * math.sin(3 * a + j) ; p = at(r * math.cos(b) * math.sin(a), r * math.sin(b), r * math.cos(b) * math.cos(a) * 1.0)
            if math.cos(a) > 0.1 or (i + j) % 2:
                continue
            o = W.unit(-p); s = W.unit(np.cross(Y, o)); w.part = "swell"
            for h in (-1, 0, 1):
                w.plate(p + s * 44 * h + Y * (12 if h == 0 else 0), o, s, (24, 20, 42), W.BLUE if h == 0 else SEA)


def build(w):
    body(w)
    wings(w)
    for q in range(5):
        for m in (-1, 1):
            c = at(m * (330 + 165 * q), 760 - 330 * q - (60 if m > 0 else 0), -620 + 40 * q)
            if 560 < np.linalg.norm(c) < 1060:
                small(w, c, 1.0, 0.1 * m)
    sea(w)
    B.first(w, "eye", "ring", "bill", "head", "leg", "neck", "arm", "covert", "quill", "tail", "breast", "flock", "swell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-430, 880, 640).tolist(), "target": at(0, 760, 220).tolist(), "fov": 84},
    "wing": {"pos": at(1010, -300, 560).tolist(), "target": at(700, 200, 20).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Goose", "Mass"), ("Swift", "Time"), ("Dragonfly", "Charge"), ("Minnow", "Space"))]
HIVES = []
