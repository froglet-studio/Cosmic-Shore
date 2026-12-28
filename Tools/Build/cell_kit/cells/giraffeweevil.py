"""A giraffe weevil at work, with its neck up over the core like a crane over a building site, and the leaf half rolled.

The neck has a hinge in the middle. It is only so long because the leaf is so wide.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giraffeweevil"
SEED = 1185
NAME = "He Has Brought His Own Crane"
DESCRIPTION = "It is a very small red beetle with the neck of something else. The neck goes up, and there is a hinge, and it goes along, and right at the end is the head, wondering how it got there. It is for rolling up leaves. You bite here, and fold there, and lean on it, and walk along, and you go on until you have a parcel, and there is one egg in it. Fly up the neck, over the hinge, along to the head, and down into the roll where the core is."
PARTS = {"nucleus": "Itonlygoesuptohere", "membrane": "Youmissedthecorner", "cytoplasm": ("Leaflitter", "clumps"), "sky": "Loweryet"}
ORIGIN = {
    "maker": "a living giraffe weevil and the leaf it is rolling",
    "today": "a neck is as long as it needs to be to reach the ground",
    "needs": "a creature with a crane on the front of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, LEG, CASE = W.TEAMS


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


def bar(w, tag, a, b, r0, r1, dom, band=5, pane=40, thick=22):
    n = max(2, int(np.linalg.norm(b - a) / 34))
    k = [(0, r0), (1, r1)]
    skin(w, B.Body(B.path([a + (b - a) * t for t in np.linspace(0, 1, 6)]), k, k, back=Z), n, pane, thick, lambda s, f, i, q: (tag, W.BLUE if i % band == band - 1 else dom))


def leaf(w):
    """A long strip, that comes in along the ground and is wound up round the core."""
    for i in range(62):
        s = i / 61
        if s < 0.34:                                                       # the flat part, coming toward us
            t = s / 0.34
            c = at(0, -600 - 150 * (1 - t) ** 2, 880 * (1 - t)); g = W.unit(at(0, 300 * (1 - t), -880)); n_ = W.unit(np.cross(X, g)) * -1
            if n_ @ Y < 0:
                n_ = -n_
            half = 480 - 130 * (1 - t)
        else:                                                              # the roll
            t = (s - 0.34) / 0.66
            a = -math.pi / 2 - t * 4.05
            R = 600 - 92 * t
            c = at(0, math.sin(a) * R, math.cos(a) * R); g = W.unit(at(0, -math.cos(a), math.sin(a))); n_ = -W.unit(c)
            half = 480 - 60 * t
        m = 17
        for q in range(m):
            f = (q + 0.5) / m * 2 - 1
            p = c + X * f * half
            if not 484 < np.linalg.norm(p) < 1128:
                continue
            rib = q == m // 2; vein = (i + abs(q - m // 2) * 0.7) % 7 < 1
            w.part = "leaf"
            w.plate(p + n_ * (10 if rib else 0), n_, g, (half * 2 / m * 0.9, 13 if not rib else 30, 41), W.BLUE if rib or vein else LEAF)


def weevil(w):
    c = at(-700, -330, 330)                                                # wing cases, a red box
    f_ = W.unit(at(0.16, 0.62, 0.05)); u = W.unit(at(-0.75, 0.16, 0.45) - f_ * (at(-0.75, 0.16, 0.45) @ f_)); s_ = np.cross(u, f_)
    w.part = "case"
    for i in range(9):
        t = i / 8
        for q in range(14):
            a = q / 14 * math.tau
            r = 155 * (0.62 + 0.38 * math.sin(math.pi * (0.12 + 0.76 * (1 - t))))
            o = s_ * math.cos(a) * 1.05 + u * math.sin(a) * 0.86
            w.plate(hold(c + f_ * (-190 + 40 * i) + o * r, 480, 1130), W.unit(o), f_, (60, 40, 37), W.BLUE if q == 3 or q == 4 and i % 2 else CASE)
    ball(w, c - f_ * 205, (s_, u, f_), (100, 80, 40), 22, (40, 26, 40), CASE, keep=lambda d: d[2] < 0.3)
    S = c + f_ * 190
    E1 = at(-810, 380, 440); E2 = at(-590, 830, 360); HD = at(110, 860, 560)
    bar(w, "chest", S, S + (E1 - S) * 0.42, 100, 62, CASE, 4)
    bar(w, "neck", S + (E1 - S) * 0.44, E1, 52, 44, LEG, 6, 34, 30)
    w.part = "hinge"
    ball(w, E1, (X, Y, Z), (66, 66, 66), 34, (34, 26, 34), CASE)
    bar(w, "neck", E1 + (E2 - E1) * 0.10, E2, 44, 40, LEG, 6, 34, 30)
    ball(w, E2, (X, Y, Z), (62, 62, 62), 34, (32, 26, 32), CASE)
    bar(w, "neck", E2 + (HD - E2) * 0.09, HD, 40, 56, LEG, 6, 34, 30)
    g = W.unit(HD - E2); d = W.unit(g * 0.8 - Y * 0.65)                    # and the head, which looks down at the work
    bar(w, "head", HD, HD + d * 210, 84, 48, CASE, 4, 40, 26)
    v = W.unit(np.cross(d, Z)); z_ = np.cross(v, d)
    for m in (-1, 1):
        w.part = "eye"
        o = W.unit(z_ * m * 0.8 - v * 0.6 * (1 if v @ Y < 0 else -1))
        ball(w, HD + d * 50 + o * 92, (v, z_, d), (36, 36, 36), 18, (24, 20, 24), LEAF)
        w.part = "feeler"
        e = W.unit(z_ * m * 0.9 + d * 0.5 + Y * 0.35)
        w.rod([hold(HD + d * 170 + e * (50 + 34 * j) + Y * 2.2 * j * j, 480, 1130) for j in range(6)], 18 , 18, 31, lambda j, *_: W.BLUE if j > 3 else LEG)
        w.part = "bite"
        w.plate(HD + d * 236 + z_ * m * 22, z_, d, (26, 18, 44), W.BLUE)
    legs = ((S - f_ * 20, 1, at(-400, -60, 640), at(-420, -560, 640)), (S - f_ * 20, -1, at(-960, 80, 40), at(-880, -560, -260)),
            (c + f_ * 60, 1, at(-470, -290, 760), at(-450, -740, 640)), (c + f_ * 40, -1, at(-1040, -250, 60), at(-820, -740, -120)),
            (c - f_ * 60, 1, at(-640, -470, 700), at(-560, -870, 440)), (c - f_ * 60, -1, at(-970, -520, 130), at(-660, -900, 60)))
    for a, m, k, e in legs:
        a = a + s_ * m * -0 + u * 40
        bar(w, "leg", hold(a, 480, 1100), hold(k, 480, 1085), 26, 32, LEG, 6, 34, 22)
        bar(w, "leg", hold(k, 480, 1085), hold(e, 480, 1100), 24, 16, LEG, 5, 32, 22)
        w.part = "toe"
        w.plate(hold(e - Y * 12, 480, 1120), Y, Z, (52, 24, 60), CASE)


def ground(w):
    for q, d in enumerate(W.fibonacci(1600)):
        if d @ Y > -0.78:
            continue
        w.part = "ground"
        w.plate(d * (1120 + 10 * math.sin(q * 1.9)), -d, W.unit(np.cross(d, X)), (72, 20, 72), W.BLUE if q % 3 == 0 else LEAF)


def build(w):
    weevil(w)
    leaf(w)
    ground(w)
    B.first(w, "bite", "eye", "head", "hinge", "case", "chest", "neck", "toe", "leg", "feeler", "leaf", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(640, 620, 840).tolist(), "target": at(60, 740, 500).tolist(), "fov": 100},
    "crane": {"pos": at(-300, -240, 1080).tolist(), "target": at(-560, 320, 340).tolist(), "fov": 112},
    "above": {"pos": at(860, 620, 160).tolist(), "target": at(-100, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Chameleon", "Mass"), ("Weevil", "Charge"), ("LeafInsect", "Time"), ("Lemur", "Space"))]
HIVES = []
