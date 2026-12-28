"""The face of a blobfish that has been brought up to the top, with the core for its nose.

It was a perfectly ordinary fish until this happened.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "blobfish"
SEED = 1156
NAME = "It Does Not Look Like This at Home"
DESCRIPTION = "It lives a very long way down, where the water leans on it from every side, and there it looks like a fish. It has never needed bones, much, or muscle. The water holds it in. Then somebody fetched it up, and the water let go, and it all slid, and that was when they took the photograph. They voted for it, afterwards. It has seen the photograph. The core is about where its nose has got to. Go in at the corner of the mouth, up behind the nose, and out over the top, and do not stare."
PARTS = {"nucleus": "Neutralexpression", "membrane": "Whereistherestofme", "cytoplasm": ("Drop", "streams"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "a living blobfish, a long way down",
    "today": "a creature has a shape of its own, and takes it along",
    "needs": "a creature that is kept in shape by where it lives, and comes undone anywhere else",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SLAB, FACE, LIP = W.TEAMS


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


def flesh(t, u):
    """A slope of face. `t` runs down it from the top to the chin; `u` runs across, and it is all wider lower down."""
    wd = 560 + 340 * math.sin(math.pi * min(1.0, 0.12 + 0.80 * t)) ** 1.4 * (0.72 + 0.5 * t)
    a = u * 1.38
    y = 780 - 1480 * t + 70 * math.cos(u * math.pi) * t
    sag = 90 * math.sin(math.pi * t) + 70 * math.sin(t * 9.0 + 2 * abs(u)) * t
    x = wd * math.sin(a)
    z = -300 + (330 + sag) * math.cos(a) + 170 * t
    return at(x, y, z)


MOUTH = 0.66


def face(w):
    rows, cols = 26, 30
    for j in range(rows):
        t = (j + 0.5) / rows
        for i in range(cols):
            u = (i + 0.5) / cols * 2 - 1
            p = flesh(t, u)
            if np.linalg.norm(p) < 500:
                continue
            du = flesh(t, u + 1 / cols) - flesh(t, u - 1 / cols); dv = flesh(t + 0.5 / rows, u) - flesh(t - 0.5 / rows, u)
            n = W.unit(np.cross(dv, du)); n = n if n[2] > -0.2 else -n
            my = 0.76 + 0.36 * u * u                                 # the mouth, which goes down at the ends
            if abs(u) < 0.70 and abs(t - my) < 0.030:
                continue
            w.part = "face"
            w.plate(hold(p, 480, 1125), n, W.unit(dv), (np.linalg.norm(du) * 0.88, 13, np.linalg.norm(dv) * 0.86), W.BLUE if (j % 5 == 4 and (i + j) % 3) else FACE)
    for e in (-1, 1):                                                      # two long thick lips
        L = np.array([flesh(0.76 + 0.36 * u * u + 0.036 * e, u) + at(0, 0, 60 + 26 * (e > 0)) for u in np.linspace(-0.74, 0.74, 60)])
        L = W.resample(np.array([hold(p, 520, 1100) for p in L]), 44)
        b = B.Body(B.path(L), [(0, 24), (0.2, 54), (0.5, 66), (0.8, 54), (1, 24)], [(0, 22), (0.2, 46), (0.5, 56), (0.8, 46), (1, 22)], back=Z)
        skin(w, b, len(L), 38, 22, lambda s, f, i, q: ("lip", W.BLUE if i % 6 == 5 else LIP))
    for m in (-1, 1):
        c = at(m * 500, 330, 230); o = W.unit(at(m * 0.16, 0.02, 0.98)); s_ = W.unit(np.cross(Y, o)); v = np.cross(o, s_)
        w.part = "eye"
        ball(w, c, (s_, v, o), (140, 140, 76), 100, (40, 24, 40), lambda q, d: W.BLUE if d[2] < 0.80 else SLAB, keep=lambda d: d[2] > -0.1)
        w.plate(hold(c + o * 92, 480, 1138), o, v, (100, 24, 100), SLAB)
        w.plate(hold(c + o * 114 - v * 16, 480, 1138), o, v, (40, 18, 40), W.BLUE)
        w.part = "lid"                                                     # tired
        for k in range(7):
            a = (k + 0.5) / 7 * math.pi
            w.plate(hold(c + (s_ * math.cos(a) * 160 + v * (math.sin(a) * 120 + 14)) + o * 58, 480, 1138), W.unit(o + v * 0.5), s_ * -math.sin(a) + v * math.cos(a), (66, 34, 76), FACE)
        for k in range(2):                                                 # bags under them
            for q in range(6):
                a = math.pi + (q + 0.5) / 6 * math.pi
                w.plate(hold(c + s_ * math.cos(a) * (156 + 24 * k) + v * (math.sin(a) * (150 + 46 * k)) + o * 40, 480, 1138), o, s_ * -math.sin(a) + v * math.cos(a), (28, 26, 78), LIP if k else W.BLUE)
        P = curve([flesh(0.52, m * 0.90) + at(m * 30, 0, 0), at(m * 960, -250, -120), at(m * 1000, -470, 0), at(m * 900, -640, 160)], 700, 1090)
        n = len(P)                                                         # and a fin on each side, that has given up
        for i in range(n):
            g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
            for q in range(5):
                d = W.unit(at(-m * 0.25, -0.75, 0.55 - 0.1 * q))
                w.part = "fin"
                w.plate(hold(P[i] + d * (20 + 42 * q), 480, 1130), W.unit(np.cross(g, d)), d, (34, 14, 38), W.BLUE if i % 3 == 2 else LIP)
    for q in range(9):                                                     # nostril flaps, either side of the core
        for m in (-1, 1):
            a = -0.9 + 1.5 * q / 8
            c = at(m * 470 * math.cos(a), 470 * math.sin(a) - 30, 190)
            w.part = "nose"
            for k in range(2):
                w.plate(hold(c * (1 + 0.09 * k) + Z * -40 * k, 480, 1130), W.unit(c), W.unit(np.cross(c, Z)), (70, 28, 82), FACE if k else LIP)


def slab(w):
    """The deck. It is wet, and there is a rope on it."""
    for i in range(-12, 13):
        for q in range(-9, 10):
            x, z = i * 74, 100 + q * 92 + 46 * (i % 2)
            p = at(x, -838, z)
            if np.linalg.norm(p) > 1112:
                continue
            w.part = "slab"
            w.plate(p, Y, Z, (62, 18, 84), W.BLUE if i % 4 == 0 else SLAB)
    R = np.array([at((90 + 7 * k) * math.cos(k * 0.36), -770, 470 + (70 + 5 * k) * math.sin(k * 0.36)) for k in range(40)])
    w.part = "rope"
    w.rod(np.array([hold(p, 560, 1110) for p in R]), 36, 34, 40, lambda i, *_: W.BLUE if i % 3 == 2 else LIP, normal=Y)
    for i in range(60):                                                    # it is still dripping
        a = i * W.GOLDEN; u = 2 * ((i * 0.7549) % 1) - 1
        p = flesh(0.9, u) + at(0, -40 - 90 * ((i * 0.5698) % 1), 60)
        w.part = "drip"
        w.plate(hold(p, 560, 1110), W.unit(at(math.sin(i), 0, math.cos(i))), Y, (24, 18, 46), SLAB)


def build(w):
    face(w)
    slab(w)
    B.first(w, "eye", "lid", "lip", "nose", "fin", "face", "rope", "drip", "slab")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, -40, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 160, 1020).tolist(), "target": at(0, -60, 60).tolist(), "fov": 104},
    "lip": {"pos": at(-720, -520, 780).tolist(), "target": at(-100, -240, 100).tolist(), "fov": 104},
    "over": {"pos": at(240, 1020, 520).tolist(), "target": at(0, 60, -60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SpiderCrab", "Mass"), ("Isopod", "Charge"), ("SeaSpider", "Time"), ("Brittlestar", "Space"))]
HIVES = []
