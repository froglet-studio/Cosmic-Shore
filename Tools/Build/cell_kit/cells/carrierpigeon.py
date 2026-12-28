"""A pigeon coming down through the smoke with a small tube tied to its leg, and the core in front of its chest.

It has been a long way, and it was not a nice way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "carrierpigeon"
SEED = 1295
NAME = "That Was the Last One in the Basket"
DESCRIPTION = "There were five hundred men in a ravine and nobody knew where they were, and their own side was dropping things on them. They wrote it on a piece of paper as big as a stamp. They had three pigeons in the basket. Then two. Then they had this one, and it went up and sat in a tree. They threw stones at it. Then it went. It got there with one eye and one leg and a hole through the middle, and the note still on. They gave it a medal and a very small wooden foot."
PARTS = {"nucleus": "Cucumberslices", "membrane": "Doorstomanual", "cytoplasm": ("Noongun", "streams"), "sky": "Hewasageneral"}
ORIGIN = {
    "maker": "a living pigeon on its way home",
    "today": "a creature that always goes home",
    "needs": "something small that has to be carried somewhere",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PAPER, SMOKE, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(120, 330, -760), at(110, 480, -620), at(80, 680, -330), at(20, 730, -20), at(0, 700, 190)], 600, 1010, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 80), (0.35, 176), (0.70, 184), (1, 118)], [(0, 70), (0.35, 150), (0.70, 164), (1, 112)], back=Y)
    skin(w, b, n, 40, 19, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 8 == 0 else BIRD))
    c = at(-20, 690, 330); f = W.unit(at(-0.10, -0.34, 0.93)); u = W.unit(at(0.14, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (128, 132, 140), 220, (36, 24, 36), lambda q, d: W.BLUE if d[1] < -0.55 or q % 11 == 0 else BIRD)
    for i in range(6):
        w.part = "bill"
        w.plate(hold(c + f * (138 + 24 * i) - u * (22 + 2.2 * i * i), 474, 1148), W.unit(u + f * 0.2), f, (50 - 6 * i, 34 - 3 * i, 24), W.BLUE if i == 1 else SMOKE)
    for m in (-1, 1):
        w.part = "cere"
        w.plate(hold(c + f * 146 + u * 16 + s * m * 22, 474, 1148), W.unit(u + s * m * 0.5), f, (32, 26, 38), W.BLUE)
        n_ = W.unit(s * m * 0.76 + f * 0.60 + u * 0.22); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        if m > 0:
            ball(w, hold(c + n_ * 124, 474, 1140), (a_, b_, n_), (40, 40, 28), 20, (26, 20, 26), PAPER)
        else:                                                              # one of them is shut
            for i in range(-2, 3):
                w.plate(hold(c + n_ * 134 + a_ * 23 * i - b_ * (12 - 4 * i * i), 474, 1140), n_, a_, (22, 24, 22), SMOKE)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 126 + (a_ * math.cos(t) + b_ * math.sin(t)) * 60, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (31, 22, 20), W.BLUE)
        A = curve([at(m * 130, 730, 20), at(m * 420, 790, 110), at(m * 720, 640, 130), at(m * 960, 330, 60)], 640, 1070, 28); k = len(A); w.part = "wrist"       # both wings down round the core
        w.rod([hold(p, 560, 1120) for p in A], 78, 60, 28, lambda i, *_: W.BLUE if i % 6 == 5 else BIRD, taper=lambda t: 1.15 - 0.5 * t)
        for row in range(3):
            for j in range(17):
                t = j / 16; p = A[int(t * (k - 1))]; g = W.unit(at(m * (-0.30 + 0.55 * t), -0.92, -0.20 - 0.12 * t)); L = [13, 7, 4][row] - int(4 * abs(t - 0.62) * (row == 0))
                if row == 0 and m < 0 and j in (6, 7):                     # and a hole in one of them
                    L = 4
                w.part = "wing"
                w.rod([hold(p + g * (34 + 32 * i) + Z * 26 * row, 500, 1140) for i in range(L)], 46, 17, 32, lambda i, *_, row=row, L=L: W.BLUE if i == L - 1 or (row == 1 and i in (3, 4)) else BIRD, normal=W.unit(at(0, 0.1, 1)), taper=lambda t: 1.1 - 0.4 * t)
    for j in range(11):
        a = (j - 5) * 0.17; w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(math.sin(a) * 1.5, -0.55, -0.72 + 0.1 * abs(a))) * (60 + 32 * i), 560, 1140) for i in range(9)], 38, 17, 32, lambda i, *_: W.BLUE if i == 7 else BIRD, normal=W.unit(at(0, 0.7, -0.5)))
    L_ = curve([at(110, 560, 250), at(170, 470, 330), at(190, 440, 420), at(180, 380, 480)], 520, 1060, 27); w.part = "leg"
    w.rod([hold(p, 474, 1130) for p in L_], 34, 34, 27, lambda i, *_: W.BLUE if i % 4 == 3 else SMOKE)
    for d in (-0.6, 0, 0.6):
        w.part = "toe"
        w.rod([hold(L_[-1] + W.unit(at(math.sin(d), -0.55, 0.7 * math.cos(d))) * (18 + 23 * j), 474, 1130) for j in range(3)], 20, 22, 23, SMOKE)
    o = L_[len(L_) // 2] + at(-86, -6, 60); g = W.unit(at(0.12, 1, 0.18)); a_ = W.unit(np.cross(g, Z)); b_ = np.cross(g, a_)       # the tube, and what is in it
    for h in range(5):
        for q in range(9):
            t = q / 9 * math.tau; e = a_ * math.cos(t) + b_ * math.sin(t); w.part = "tube"
            w.plate(hold(o + g * 30 * (h - 2) + e * 40, 474, 1140), e, g, (28, 24, 29), W.BLUE if h in (0, 4) else PAPER)
    for q in range(26):                                                    # unrolled, which it hasn't been yet
        t = q / 25; p = o - g * 88 + at(-560 * t - 40, -40 - 250 * math.sin(2.4 * t) + 60 * math.sin(9 * t), 40 - 60 * t)
        for j in range(-2, 3):
            w.part = "note"
            w.plate(hold(p + at(0, 26 * j, 10 * j), 478, 1140), W.unit(at(0.2 * math.cos(9 * t), 0.2, 1)), X, (24, 17, 25), W.BLUE if j in (-1, 1) and q % 5 not in (0, 4) else PAPER)


def ravine(w):
    """Smoke going up, and what is left of a wood."""
    for q in range(15):
        a = 0.35 + q * 0.62; e = at(math.cos(a), 0, math.sin(a)); R = 860 + 90 * (q % 3); y0 = -620
        if e @ Z > 0.55:
            continue
        k = 9 + (q * 5) % 8; w.part = "stump"
        for h in range(k):                                                 # trunks with their tops gone
            for j in range(6):
                t = j / 6 * math.tau; d = at(math.cos(t), 0, math.sin(t)); r = 46 - 1.4 * h
                if h > k - 3 and (j + q) % 3 == 0:
                    continue
                w.plate(hold(e * R + Y * (y0 + 36 * h) + d * r + X * 2 * h, 640, 1140), d, Y, (r * 1.02, 20, 35), W.BLUE if (h + j) % 7 == 0 else PAPER)
    for q in range(9):                                                     # and smoke
        a = 0.1 + q * 0.71; e = at(math.cos(a), 0, math.sin(a)); R = 700 + 130 * (q % 3)
        if e @ Z > 0.35:
            continue
        for h in range(15):
            r = 40 + 9 * h; c = e * R + Y * (-640 + 74 * h) + np.cross(Y, e) * (70 * math.sin(0.5 * h + q)); k = 5 + h // 4
            for j in range(k):
                t = j / k * math.tau + 0.7 * h; d = W.unit(at(math.cos(t), 0.5, math.sin(t))); p = c + d * r; w.part = "smoke"
                if 640 < np.linalg.norm(p) < 1135:
                    w.plate(p, d, W.unit(np.cross(d, Y)), (r * 0.62, 20, r * 0.5), W.BLUE if (h + j) % 6 == 0 else SMOKE)
    for q, d in enumerate(W.fibonacci(1700)):
        if d @ Y > -0.56:
            continue
        w.part = "mud"
        w.plate(d * (1130 - 34 * abs(math.sin(7 * d[0] + 3 * math.sin(6 * d[2])))), -d, W.unit(np.cross(d, Z)), (62, 17, 62), W.BLUE if q % 8 == 0 else PAPER if q % 3 else SMOKE)


def build(w):
    bird(w)
    ravine(w)
    B.first(w, "eye", "bill", "cere", "ring", "tube", "head", "leg", "toe", "note", "wrist", "wing", "tail", "body", "stump", "smoke", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-200, 760, 1090).tolist(), "target": at(-20, 670, 330).tolist(), "fov": 76},
    "note": {"pos": at(260, 60, 1130).tolist(), "target": at(-80, 330, 470).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 520, -960).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bramble", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Swallow", "Space"))]
HIVES = []
