"""A white ibis with its head in a bin, and the core is the best thing in the bin.

It used to be a god.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ibis"
SEED = 1366
NAME = "It Used to Be a God"
DESCRIPTION = "It invented writing. It did the sums at the end of the world, it stood beside the scales when they weighed your heart, and it wrote down the answer. People who wanted something would buy one, and have it wrapped in linen, and leave it in a jar underground, and there are four million of them still down there waiting for a reply. Then nothing happened for two thousand years. Now it lives in the park. It has got a beak like a pair of tongs and it can get right down past the coffee cups. It has got a chip. Somebody on the next bench says a word for what it is. It turns its head, and looks at them, and it writes it down."
SUBJECT = "An Australian white ibis, the bin chicken, scavenging in a litter bin; the sacred ibis of Thoth in ancient Egypt."
PARTS = {"nucleus": "Kusudama", "membrane": "Bottles", "cytoplasm": ("Breakfast", "even"), "sky": "Downtown"}
ORIGIN = {
    "maker": "living ibises, and somebody's lunch",
    "today": "a creature that was worshipped once and doesn't mention it",
    "needs": "a heap where good things are at the bottom",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIN, LITTER, IBIS = W.TEAMS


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


def ibis(w):
    P = curve([at(-840, 60, -60), at(-700, 380, -40), at(-440, 640, -20), at(-160, 740, 0), at(60, 760, 20)], 650, 980, 27); n = len(P); W_ = [(0, 64), (0.25, 160), (0.55, 196), (0.85, 128), (1, 76)]
    b = B.Body(B.path(P), W_, W_, back=Y); skin(w, b, n, 40, 14, lambda t, f, i, q: ("ibis", W.BLUE if (i * 3 + q) % 14 == 0 else IBIS))
    N = curve([P[-1] + at(10, 0, 0), at(260, 860, 60), at(460, 830, 120), at(560, 690, 170)], 640, 1040, 24); k = len(N); V = [(0, 74), (0.4, 52), (1, 50)]
    a = B.Body(B.path(N), V, V, back=Y); skin(w, a, k, 27, 17, lambda t, f, i, q: ("neck", W.BLUE if i % 4 == 3 else LITTER))    # bald and black, with wrinkles
    f = W.unit(at(0.42, -0.90, 0.10)); c = N[-1] + f * 30; w.part = "head"; ball(w, c, (Z, X, f), (74, 76, 92), 74, (28, 20, 28), lambda i, d: W.BLUE if i % 9 == 0 else LITTER)
    L = curve([c + f * 70, at(700, 400, 230), at(700, 120, 260), at(620, -140, 280), at(470, -330, 290)], 490, 1090, 25); w.part = "bill"      # the tongs
    w.rod(L, 58, 46, 24, lambda i, *_: W.BLUE if i % 6 == 5 else LITTER, taper=lambda t: 1.15 - 0.65 * t)
    for i in range(6):                                                     # a chip
        w.part = "chip"; w.plate(hold(L[-1] + at(-26 - 25 * i, -20 + 6 * i, 0), 474, 1130), Z, X, (34, 34, 23), W.BLUE if i == 5 else IBIS)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + Z * m * 74 + X * 10, 474, 1140), Z * m, X, (28, 24, 28), IBIS); w.plate(hold(c + Z * m * 92 + X * 10, 474, 1140), Z * m, X, (14, 15, 14), W.BLUE)
        for row in range(3):                                               # folded wings, with dirty ends
            for j in range(8 - row):
                q0 = b.at(0.78 - 0.07 * j, m * (0.75 + 0.42 * row), 20); g = W.unit(at(-0.86, -0.45 - 0.08 * row, 0.06 * m)); T = [9, 8, 6][row]; w.part = "wing"
                w.rod([hold(q0 + g * (6 + 27 * i), 474, 1130) for i in range(T)], 29, 14, 26, lambda i, *_, T=T: LITTER if i >= T - 2 else W.BLUE if i == T - 3 else IBIS, normal=W.unit(at(0.2, 0.5, 0.9 * m)))
        K = W.resample(np.array([at(-430 - 60 * m, 470, 70 * m), at(-600 - 70 * m, 130, 120 * m), at(-540 - 60 * m, -190, 110 * m), at(-640 - 60 * m, -640, 120 * m)]), 26); w.part = "leg"
        w.rod([hold(v, 500, 1110) for v in K], 40, 38, 25, lambda i, *_: W.BLUE if i % 7 == 6 else LITTER)
        for t in (-0.7, 0, 0.7, 3.1):
            d = at(math.cos(t), -0.06, math.sin(t)); w.part = "toe"; w.rod([hold(K[-1] + d * (22 + 25 * i), 474, 1125) for i in range(7 if abs(t) < 1 else 3)], 26, 24, 24, lambda i, *_: W.BLUE if i == 6 else LITTER)
    for j in range(-3, 4):                                                 # black lace, at the back
        w.part = "plume"; w.rod([hold(P[0] + W.unit(at(-0.45, -0.88, 0.16 * j)) * (10 + 26 * i) + Z * 13 * j, 474, 1130) for i in range(9)], 23, 14, 25, lambda i, *_: W.BLUE if i > 6 else LITTER)


def bin_(w):
    """A wire one, that it can see into."""
    for i in range(36):
        t = i / 36 * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "wire"
        Q = [o * (510 + 0.05 * (y + 560)) + Y * y for y in range(-560, 281, 30)]
        w.rod([hold(v, 480, 1120) for v in Q], 21, 19, 28, lambda j, *_: W.BLUE if j % 7 == 6 else BIN)
    for y, r, h in ((300, 552, 46), (-140, 531, 24), (-570, 512, 50)):
        k = 56
        for q in range(k):
            t = q / k * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "rim"; w.plate(o * (r + 16) + Y * y, o, Y, (math.tau * r / k * 0.9, 26, h), W.BLUE if q % 7 == 0 else BIN)
    for q in range(70):                                                    # what's in it, and what's missed it
        inn = q % 3; a = q * W.GOLDEN; r = (60 + 390 * math.sqrt((q * 0.7549) % 1)) if inn else 640 + 340 * ((q * 0.7549) % 1); y = -520 - 60 * ((q * 0.5698) % 1) if inn else -800; c = at(r * math.cos(a), y, r * math.sin(a)); w.part = "litter"
        if not 500 < np.linalg.norm(c) < 1080:
            continue
        n_ = W.unit(at(math.sin(q), 1, math.cos(1.7 * q))); e = W.unit(np.cross(n_, X)); g = np.cross(n_, e); C = [IBIS, BIN, LITTER][q % 3]
        if q % 4 == 0:                                                     # cups
            for h in range(3):
                for j in range(7):
                    t = j / 7 * math.tau; o = e * math.cos(t) + g * math.sin(t); w.plate(hold(c + n_ * 26 * h + o * (28 + 5 * h), 474, 1125), o, n_, (26 + 4 * h, 13, 24), W.BLUE if h == 1 else C)
        else:                                                              # and wrappers
            for i in range(3):
                for j in range(3):
                    w.plate(hold(c + e * 36 * (i - 1) + g * 36 * (j - 1) + n_ * 12 * math.sin(i * 2 + j + q), 474, 1125), W.unit(n_ + e * 0.4 * math.sin(i + q)), e, (32, 14, 32), W.BLUE if i == j == 1 else C)
    for i in range(-13, 14):
        for j in range(-11, 12):
            p = at(80 * i, -880, 80 * j); w.part = "path"
            if np.linalg.norm(p) < 1120:
                w.plate(p, Y, X, (74, 17, 74), W.BLUE if (i * 2 + j * 3) % 7 == 0 else BIN)


def build(w):
    ibis(w)
    bin_(w)
    B.first(w, "eye", "chip", "bill", "head", "toe", "neck", "leg", "wing", "plume", "ibis", "rim", "wire", "litter", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 700, 860).tolist(), "target": at(600, 560, 180).tolist(), "fov": 80},
    "bin": {"pos": at(-300, 640, 1000).tolist(), "target": at(0, -200, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Gull", "Space"))]
HIVES = []
