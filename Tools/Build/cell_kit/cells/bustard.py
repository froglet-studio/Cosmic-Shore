"""A great bustard who has turned himself inside out, with the core in the middle of the froth.

He weighs as much as a seven-year-old, and this is his best side.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bustard"
SEED = 1287
NAME = "He Has Turned Himself Inside Out"
DESCRIPTION = "A minute ago he was a brown bird as big as a dog, walking about on a plain. Then he saw her. He has laid his tail along his back and turned both of his wings over, so that all the white is on the outside, and pulled his head in and put his whiskers up. From a mile off he looks like somebody's washing. He can't see a thing in there. He goes round slowly on the spot, in case she is on the other side."
PARTS = {"nucleus": "Ballelephant", "membrane": "Geese", "cytoplasm": ("Feather", "even"), "sky": "Longgrass"}
ORIGIN = {
    "maker": "a living bustard in the middle of a very large field",
    "today": "a creature that shows off by turning over",
    "needs": "a lot of flat ground to be seen from",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FROTH, FIELD, BIRD = W.TEAMS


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


def quill(w, o, g, n_, L, wide, tag, col, tip=2, curl=0.0):
    """One feather: o its root, g along it, n_ the way its face looks."""
    g = W.unit(g); n_ = W.unit(n_ - g * (n_ @ g)); w.part = tag
    w.rod([hold(o + g * 31 * (i + 0.5) + n_ * curl * i * i, 482, 1130) for i in range(L)], wide, 17, 31, lambda i, *_: W.BLUE if i >= L - tip else col, normal=n_, taper=lambda t: 0.75 + 0.55 * math.sin(math.pi * min(1, 0.15 + 0.8 * t)))


def bustard(w):
    for m in (-1, 1):                                                      # each wing, turned over, a great white rose
        c = at(m * 640, -10, 190)
        for r in range(5):
            R = 60 + 68 * r; k = int(5 + 5.6 * r)
            for q in range(k):
                a = (q + 0.5 * (r % 2)) / k * math.tau; d = at(math.cos(a), math.sin(a), 0)
                if d[0] * m < -0.55 and r > 2:                             # room for the core
                    continue
                quill(w, c + d * R + Z * (90 - 34 * r), W.unit(d + Z * (0.75 - 0.20 * r)), Z - d * 0.5, 4 + (r > 2), 52 + 5 * r, "rose", FROTH, 1, 3.0)
        for q in range(13):                                                # with the brown ones just showing behind
            a = -1.15 + q / 12 * 2.3; d = at(m * math.cos(a), math.sin(a), 0)
            quill(w, c + d * 300 - Z * 100, W.unit(d - Z * 0.18), Z, 6, 62, "primary", BIRD, 1)
    for row in range(3):                                                   # his tail, laid along his back
        k = 15 - 2 * row
        for q in range(k):
            a = (q - (k - 1) / 2) * 0.165; d = at(math.sin(a), math.cos(a), 0)
            quill(w, d * (500 + 20 * row) + Z * (-150 + 120 * row), W.unit(d + Z * (0.05 + 0.30 * row)), Z, [15, 10, 6][row], [64, 58, 52][row], "tail", BIRD if row == 0 else FROTH, [3, 2, 2][row], [0, 1.0, 2.0][row])
    c = at(0, 560, 420); f = W.unit(at(0.05, -0.30, 0.95)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"      # a head, more or less put away
    ball(w, c, (s, u, f), (134, 134, 150), 220, (36, 24, 36), lambda q, d: W.BLUE if abs(d[0]) < 0.22 and d[1] > 0.2 else BIRD)
    w.part = "bill"
    w.rod([hold(c + f * (148 + 24 * i) - u * (12 + 4 * i), 474, 1145) for i in range(5)], 56, 40, 24, lambda i, *_: W.BLUE if i == 3 else FIELD, normal=u, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.72 + f * 0.62 + u * 0.24); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 130, 474, 1140), (a_, b_, n_), (36, 36, 26), 16, (25, 20, 25), FIELD)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 132 + (a_ * math.cos(t) + b_ * math.sin(t)) * 55, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), W.BLUE)
        for q in range(6):                                                 # whiskers, up past his ears
            w.part = "whisker"
            C = W.resample(np.array([c + f * 96 - u * 58 + s * m * 60, c + s * m * (170 + 8 * q) - u * (50 - 16 * q) + f * 90, c + s * m * (250 + 5 * q) + u * (20 + 34 * q) + f * 40, c + s * m * (290 - 6 * q) + u * (110 + 42 * q)]), 29)
            w.rod([hold(p, 474, 1140) for p in C], 15, 16, 29, lambda i, *_: W.BLUE if i % 4 == 3 else FROTH, taper=lambda t: 1.15 - 0.5 * t)
        L = curve([at(m * 170, -470, 60), at(m * 215, -640, 90), at(m * 190, -850, 60)], 500, 1000, 28); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 82), (0.5, 46), (1, 36)], [(0, 82), (0.5, 46), (1, 36)], back=Z), k, 30, 19, lambda s_, f_, i, q: ("leg", BIRD if i < 5 else FIELD if i % 4 else W.BLUE))
        for d in (-0.5, 0, 0.5):
            w.part = "toe"
            w.rod([hold(L[-1] + W.unit(at(math.sin(d) + 0.1 * m, -0.12, math.cos(d))) * (20 + 26 * j), 500, 1130) for j in range(5)], 30, 26, 25, lambda j, *_: W.BLUE if j == 4 else BIRD)
    for r in range(3):                                                     # and all the small feathers underneath
        k = 17 - r
        for q in range(k):
            a = math.pi + (q - (k - 1) / 2) * 0.145; d = at(math.sin(a), math.cos(a), 0)
            quill(w, d * (440 + 46 * r) + Z * (190 - 90 * r), W.unit(d * 0.8 + Z * (0.55 - 0.3 * r)), Z, 5, 54, "under", FROTH, 1, 2.0)


def field(w):
    """A great deal of field."""
    for i in range(-19, 20):
        for j in range(-19, 20):
            x, z = 56 * (i + 0.5 * (j % 2)), 56 * j; p = at(x, -905 + 16 * math.sin(0.011 * x + 0.004 * z), z); r = np.linalg.norm(p)
            if r > 1130:
                continue
            w.part = "field"
            w.plate(p, Y, X, (50, 17, 50), W.BLUE if (i - 2 * j) % 9 == 0 else FIELD)
    for q in range(60):
        a = q * 2.39996; R = 380 + 330 * ((q * 0.7549) % 1); g = W.unit(at(0.25 * math.cos(q), 1, 0.25 * math.sin(q * 1.7))); w.part = "corn"
        if R * math.sin(a) > 300 and abs(R * math.cos(a)) < 420:
            continue
        k = 4 + q % 5
        w.rod([hold(at(R * math.cos(a), -880, R * math.sin(a)) + g * 31 * i, 560, 1138) for i in range(k)], 18, 15, 31, lambda i, *_, k=k: W.BLUE if i == k - 1 else FIELD)


def build(w):
    bustard(w)
    field(w)
    B.first(w, "eye", "bill", "ring", "head", "whisker", "toe", "leg", "rose", "under", "tail", "primary", "corn", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 640, 1090).tolist(), "target": at(0, 560, 420).tolist(), "fov": 84},
    "rose": {"pos": at(880, 120, 820).tolist(), "target": at(560, 0, 180).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Grasshopper", "Charge"), ("Mouse", "Space"))]
HIVES = []
