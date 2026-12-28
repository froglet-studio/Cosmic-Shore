"""A ring of locusts, green ones on their own at the bottom and more and more of them as they go round, and the core is what's for lunch.

It only takes somebody bumping into its leg.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "locusts"
SEED = 1367
NAME = "It Was Very Shy Before"
DESCRIPTION = "It is a grasshopper. It's green, and it lives by itself, and if it sees another one it goes the other way. It's shy. Then there is a dry year and they all end up on the same bit of grass, and somebody bumps into the back of its leg, and says sorry. And again. When that's happened about every ten seconds for a couple of hours it stops minding. It starts to like it. It turns yellow and black and its brain gets bigger, and it goes and finds some more, and now there are forty thousand million of them and they're over Kenya. It's the same grasshopper. It would tell you that it has always been very sociable."
SUBJECT = "Desert locusts changing from the solitary to the gregarious phase and forming a swarm."
PARTS = {"nucleus": "Boxingring", "membrane": "Wheat", "cytoplasm": ("Threshing", "streams"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "living locusts, and a dry year",
    "today": "a creature that turns into somebody else in a crowd",
    "needs": "a place that gets louder all the way round",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WHEAT, WING, LOCUST = W.TEAMS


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


def one(w, c, f, u, k, shy, ph):
    s = np.cross(u, f); C = WHEAT if shy else LOCUST
    def p(x, y, z): return c + (f * x + u * y + s * z) * k
    for i in range(10):                                                    # a long body with a square face
        x = 96 - 27 * i; r = [30, 36, 38, 35, 31, 29, 27, 24, 20, 14][i]; n = 7
        for q in range(n):
            t = q / n * math.tau; o = u * math.cos(t) * 1.1 + s * math.sin(t); w.part = "body"; w.plate(c + (f * x + o * r) * k, W.unit(o), f, (math.tau * r * k / n * 0.9, 15, 25 * k), W.BLUE if i in (2, 5, 8) else C)
    for q in range(5):
        for j in (-1, 0, 1):
            w.part = "face"; w.plate(p(112 + 4 * math.sin(q), 34 - 19 * q, 19 * j), W.unit(f + s * 0.5 * j), u, (18 * k, 16, 18 * k), W.BLUE if q == 4 else C)
    for m in (-1, 1):
        w.part = "eye"; w.plate(p(100, 26, 38 * m), W.unit(s * m + f * 0.3), u, (22 * k, 20, 27 * k), W.BLUE if shy else WING)
        w.part = "feeler"; w.rod([p(116 + 17 * i, 48 + 9 * i, (10 + 7 * i) * m) for i in range(4)], 11, 11, 18 * k, C)
        K = [np.array([-6, 6, 32]), np.array([-96, 104, 58]), np.array([-150, -58, 64])]      # the big back legs
        for a, b_, wd in ((K[0], K[1], 30), (K[1], K[2], 14)):
            w.part = "leg"; w.rod([p(*((a + (b_ - a) * t) * np.array([1, 1, m]))) for t in np.linspace(0.08, 1, 6)], wd * k, 15, 24 * k, lambda i, *_: W.BLUE if i == 5 else C)
        for x in (60, 26):
            w.rod([p(x + 7 * i, -24 - 17 * i, (32 + 13 * i) * m) for i in range(4)], 12, 12, 18 * k, C)
        if not shy:                                                        # and wings
            a0 = 0.50 + 0.32 * math.sin(ph)
            for L, h, off in ((8, 0, 0), (7, 1, 22)):
                d = W.unit(s * m + u * math.tan(a0) * 0.8 - f * (0.20 + 0.45 * h)); w.part = "wing"
                w.rod([p(40 - off * 1.6, 34, 22 * m) + d * (10 + 25 * i) * k for i in range(L)], [30, 46][h] * k, 13, 24 * k, lambda i, *_, h=h: W.BLUE if i % 3 == 2 else WING, normal=W.unit(np.cross(d, f)))


def swarm(w):
    a = -1.35; q = 0
    while a < -1.35 + math.tau - 0.30 and q < 40:                          # further and further apart, or nearer and nearer
        t = (a + 1.35) / math.tau; shy = t < 0.30; lanes = 1 if t < 0.36 else 2 if t < 0.62 else 3
        for l in range(lanes):
            b = a + 0.10 * l; r = 690 + (0 if lanes == 1 else [-90, 130, 250][l] if lanes == 3 else [-70, 150][l]); z = 90 + (0 if lanes == 1 else [130, -130, -330][l] if lanes == 3 else [110, -160][l]) + 30 * math.sin(q * 2.1 + l); o = at(math.cos(b), math.sin(b), 0); g = at(-math.sin(b), math.cos(b), 0)
            c = o * r + Z * z
            if np.linalg.norm(c) < 960:
                one(w, c, W.unit(g - o * (0.05 if shy else 0.16 * math.sin(q))), W.unit(Z * 0.75 - o * 0.55 if not shy else -o + Z * 0.3), 1.34 if shy else 1.16, shy, q * 1.7 + l)
        a += 0.52 - 0.16 * min(1, t / 0.6); q += 1


def field(w):
    for i in range(72):                                                   # wheat, and then where the wheat was
        a = i / 72 * math.tau; t = ((a + 1.35) % math.tau) / math.tau; o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0); L = max(1, int(7 * (1 - 1.5 * t) + 1.5)) if t < 0.66 else 1
        for j in range(4):
            c = o * (1075 - 0.00025 * (90 * j) ** 2) + Z * (150 - 150 * j); w.part = "wheat"; Q = [c - o * 26 * h + g * 8 * math.sin(h + i) for h in range(L)]; Q = [v for v in Q if 500 < np.linalg.norm(v) < 1115]
            if len(Q) > 1:
                w.rod(Q, 17, 15, 25, lambda h, *_, L=len(Q): W.BLUE if h >= L - 1 else WHEAT)
        if i % 2 == 0:
            for j in range(5):
                p = o * (1100 - 0.00022 * (100 * j) ** 2) + Z * (200 - 130 * j); w.part = "earth"
                if np.linalg.norm(p) < 1124:
                    w.plate(p, o, g, (118, 14, 58), W.BLUE if (i // 2 + j) % 3 == 0 else WING)


def build(w):
    swarm(w)
    field(w)
    B.first(w, "eye", "face", "feeler", "leg", "wing", "body", "wheat", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "shy": {"pos": at(160, -500, 900).tolist(), "target": at(130, -680, 90).tolist(), "fov": 80},
    "crowd": {"pos": at(-300, 420, 1060).tolist(), "target": at(-520, 300, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Kestrel", "Space"))]
HIVES = []
