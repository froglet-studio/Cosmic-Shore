"""A bobbit worm coming out of the sand with its jaws open round the core.

There was sand. There was nothing in it. That was a moment ago.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bobbitworm"
SEED = 1171
NAME = "The Sand Moved"
DESCRIPTION = "There are nine feet of it down there, in a hole no wider than a drainpipe, with only five striped feelers showing, and it has not got eyes that are good for anything. It waits until something treads on a feeler. Then it comes out of the ground like a jack in a box, with jaws that are wider than its own head, and it has been known to cut the fish in two by accident. Come up out of the hole, along the rings, and down between the jaws past the core."
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Whereistherestofme", "cytoplasm": ("Seabed", "hourglass"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living bobbit worm in a sandy sea bed",
    "today": "you can see what is about to eat you",
    "needs": "a hunter that lives in a hole in the floor and is mostly jaw when it is not",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JAW, SAND, WORM = W.TEAMS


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


H = at(20, 740, 30)
F = W.unit(at(0.05, -1, 0.22))                                             # straight down at it
V = W.unit(Z - F * (Z @ F))
S_ = np.cross(V, F)
HOLE = at(-520, -860, -120)


def worm(w):
    P = curve([HOLE * 1.02, HOLE + at(-110, 170, 40), at(-880, -330, -20), at(-985, 60, -60), at(-850, 480, -90), at(-480, 850, -100), at(-130, 950, -40), H - F * 70], 640, 1000, 34)
    n = len(P)
    r = [(0, 92), (0.3, 112), (0.7, 118), (0.94, 122), (1, 108)]
    b = B.Body(B.path(P), r, [(s, x * 0.82) for s, x in r])
    skin(w, b, n, 46, 20, lambda s, f, i, q: ("worm", W.BLUE if i % 4 == 3 else WORM))
    for i in range(3, n - 2, 2):                                           # a foot, a gill and a tuft of bristle on every ring
        s = (i + 0.5) / n
        g = W.unit(P[i + 1] - P[i - 1])
        for m in (-1, 1):
            o = b.out(s, m * 1.9); p = b.at(s, m * 1.9, 0)
            w.part = "foot"
            for k in range(3):
                w.plate(hold(p + o * (26 + 34 * k), 480, 1132), g, o, (40 - 10 * k, 20, 32), WORM if k < 2 else W.BLUE)
            o2 = b.out(s, m * 1.25); p2 = b.at(s, m * 1.25, 0)
            for t in (-0.4, 0, 0.4):
                d = W.unit(o2 + b.out(s, m * 1.25 + math.pi / 2) * t)
                w.part = "gill"
                w.plate(hold(p2 + d * 46, 480, 1132), g, d, (12, 12, 58), JAW)


def head(w):
    w.part = "head"
    ball(w, H, (S_, V, F), (138, 112, 104), 120, (42, 22, 42), lambda q, d: W.BLUE if abs(d[2] - 0.35) < 0.10 else WORM)
    for q in range(5):                                                     # five feelers in stripes
        a = (q - 2) * 0.42
        A = [H + V * 60 + S_ * 50 * (q - 2) - F * 40, H + V * 220 + S_ * math.sin(a) * 230 - F * 70, H + V * 390 + S_ * math.sin(a) * 430 + F * 90, H + V * 420 + S_ * math.sin(a) * 560 + F * 330]
        T = W.resample(np.array([hold(p, 520, 1134) for p in B.bezier(A, 40)]), 34)
        w.part = "feeler"
        w.rod(T, 34, 28, 31, lambda j, *_: JAW if j % 3 else W.BLUE, normal=V, taper=lambda t: 1.15 - 0.6 * t)
    for m in (-1, 1):                                                      # the two big jaws, thrown right open
        C = [H + S_ * m * 90 + F * 60, H + S_ * m * 370 + F * 90, H + S_ * m * 590 + F * 430, H + S_ * m * 600 + F * 790, H + S_ * m * 450 + F * 1090, H + S_ * m * 150 + F * 1290]
        J = curve(C, 570, 1040, 32)
        n = len(J)
        for i in range(n - 1):
            t = i / (n - 2)
            c = (J[i] + J[i + 1]) / 2; g = W.unit(J[i + 1] - J[i])
            o = W.unit(c); o = W.unit(o - g * (o @ g)); x_ = np.cross(g, o)
            wd = float(np.interp(t, [0, 0.12, 0.45, 0.8, 1], [64, 88, 96, 62, 20]))
            for e in (-1, 1):
                w.part = "jaw"
                w.plate(c + x_ * e * wd * 0.34, W.unit(x_ * e + o * 0.25), g, (wd * 1.1, 26, 31), JAW)
                w.plate(c + o * wd * 0.62 + x_ * e * wd * 0.17, W.unit(o + x_ * e * 0.5), g, (wd * 0.36, 24, 31), W.BLUE if i % 4 == 0 else JAW)
            if i > n * 0.30 and i % 3 == 0:                                # and what is along the inside of them
                L = 84 * (1 - 0.5 * t)
                w.part = "tooth"
                for k in range(2):
                    q_ = c - o * (wd * 0.62 + 18 + L * 0.45 * k)
                    if np.linalg.norm(q_) > 452:
                        w.plate(q_, x_, W.unit(-o + g * 0.35), (46 - 22 * k, 24, L * 0.46), W.BLUE)
        K = W.resample(np.array([hold(p, 470, 1100) for p in B.bezier([H + S_ * m * 60 + F * 90 + V * 60, H + S_ * m * 230 + F * 110 + V * 150, H + S_ * m * 330 + F * 260 + V * 200, H + S_ * m * 230 + F * 400 + V * 250], 24)]), 28)
        w.part = "small jaw"                                               # and a spare pair
        w.rod(K, 52, 30, 26, lambda j, *_: W.BLUE if j % 3 == 2 else JAW, normal=V, taper=lambda t: 1.2 - 0.8 * t)


def sand(w):
    h = HOLE / np.linalg.norm(HOLE)
    u = W.unit(np.cross(h, Z)); v = np.cross(h, u)
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.52:
            continue
        r = 1000 * math.acos(max(-1, min(1, d @ h)))
        if r < 150:
            continue
        p = d * (1078 - 130 * math.exp(-((r - 210) / 70) ** 2) + 16 * math.sin(d @ X * 34 + 2 * math.sin(d @ Z * 9)))
        w.part = "sand"
        w.plate(p, -d, W.unit(np.cross(d, X)), (62, 24, 62), W.BLUE if math.sin(d @ X * 34 + 2 * math.sin(d @ Z * 9)) > 0.55 else SAND)
    for q in range(70):                                                    # what it threw up on the way
        a = q * W.GOLDEN; r = 190 + 260 * ((q * 0.7549) % 1); up = 120 + 330 * ((q * 0.5698) % 1)
        p = HOLE * 1.0 + (u * math.cos(a) + v * math.sin(a)) * r * (0.5 + up / 500) - h * up
        if 520 < np.linalg.norm(p) < 1110:
            w.part = "thrown"
            w.plate(p, W.unit(at(math.sin(q), math.cos(2.0 * q), math.sin(3.1 * q))), W.unit(at(math.cos(q), 0.4, 0.2)), (34, 22, 34), W.BLUE if q % 4 == 0 else SAND)


def build(w):
    head(w)
    worm(w)
    sand(w)
    B.first(w, "tooth", "small jaw", "jaw", "feeler", "head", "worm", "foot", "gill", "thrown", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "jaws": {"pos": at(420, -260, 960).tolist(), "target": at(0, 240, 0).tolist(), "fov": 112},
    "hole": {"pos": at(-60, -160, 960).tolist(), "target": at(-560, -480, -120).tolist(), "fov": 108},
    "over": {"pos": at(420, 980, -420).tolist(), "target": at(-60, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flounder", "Mass"), ("Minnow", "Charge"), ("Seahorse", "Time"), ("Guitarfish", "Space"))]
HIVES = []
