"""A chipmunk that has got everything else in and is now trying to get the core in as well.

It can carry seventy sunflower seeds at once. It has counted.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "chipmunk"
SEED = 1204
NAME = "It Can Come Out Again Later"
DESCRIPTION = "It is putting things by for the winter, and it does not see why it should make two journeys. There is a pocket in each cheek and each pocket goes back as far as the shoulder. It has got the nuts in, and the pips, and most of a toadstool. This is only one more. It has gone a very odd shape. Come in under the big front teeth, round the core, out into one cheek and back through the other, over the nose, and down the stripes to its tail."
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Autumn", "cytoplasm": ("Leaf", "even"), "sky": "Itisforthewinter"}
ORIGIN = {
    "maker": "a living chipmunk in autumn",
    "today": "a creature eats when it finds something",
    "needs": "a creature that carries more than itself home in its face",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WOOD, FUR, STRIPE = W.TEAMS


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


def head(w):
    c = at(0, 610, 170); F = W.unit(at(0, -0.10, 1)); U = W.unit(at(0, 1, 0.10))

    def coat(q, d):
        x = abs(d[0])
        if x < 0.10 or 0.34 < x < 0.46:
            return STRIPE
        return W.BLUE if 0.20 < x < 0.25 else FUR
    w.part = "head"
    ball(w, c, (X, U, F), (330, 240, 320), 560, (40, 22, 40), coat, keep=lambda d: np.linalg.norm(c + X * d[0] * 330 + U * d[1] * 240 + F * d[2] * 320) > 490)
    m_ = c + F * 330 - U * 84                                              # the muzzle
    w.part = "muzzle"
    ball(w, m_, (X, U, F), (128, 86, 90), 70, (36, 24, 36), lambda q, d: W.BLUE if q % 8 == 0 else FUR, keep=lambda d: d[2] > -0.3)
    w.part = "nose"
    ball(w, m_ + F * 96 + U * 40, (X, U, F), (48, 34, 30), 18, (27, 22, 27), STRIPE)
    for m in (-1, 1):
        n_ = W.unit(X * m * 0.62 + F * 0.72 + U * 0.25); e = c + X * m * 178 + F * 292 + U * 70
        u = W.unit(np.cross(n_, Y)); v = np.cross(n_, u)
        w.part = "eye"
        for q in range(11):
            a = q / 11 * math.tau; o = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(e + o * 74, 480, 1134), n_, o, (37, 30, 30), WOOD)
        w.plate(hold(e + n_ * 12, 480, 1134), n_, u, (92, 34, 92), W.BLUE)
        for r in range(5):                                                 # round ears
            for q in range(5):
                a = (q / 4 - 0.5) * 2.2; o = W.unit(X * m * 0.45 + U * 0.9) * math.cos(a) + W.unit(X * 0.9 * m - U * 0.45) * math.sin(a)
                w.part = "ear"
                w.plate(hold(c + X * m * 200 + U * 205 - F * 30 + o * (24 + 26 * r), 480, 1130), W.unit(F + U * 0.2), o, (18 + 10 * r, 22, 25), W.BLUE if r == 4 else STRIPE if r < 2 else FUR)
        w.part = "tooth"                                                   # the two in front
        for j in range(5):
            w.plate(hold(at(m * 47, 392 - 36 * j, 520 + 7 * j), 480, 1130), Z, Y, (84, 32, 34), W.BLUE if j == 4 else STRIPE)
        for j in range(4):                                                 # whiskers
            g = W.unit(X * m + U * (0.30 - 0.22 * j) + F * 0.25)
            w.part = "whisker"
            w.rod([hold(m_ + X * m * 120 + F * 30 - U * (10 + 16 * j) + g * 42 * i, 480, 1134) for i in range(8)], 15, 15, 40, STRIPE)


def cheeks(w):
    """Two bags, one each side, and the lips stretched right round the core."""
    for m in (-1, 1):
        c = at(m * 700, -40, 40)

        def bag(q, d):
            y = d[1] * 1.0 + 0.25 * d[2]
            return STRIPE if 0.42 < y < 0.60 or 0.02 < y < 0.14 else W.BLUE if q % 9 == 0 else FUR
        w.part = "cheek"
        ball(w, c, (X * m, Y, Z), (300, 440, 390), 620, (52, 20, 52), bag, keep=lambda d: np.linalg.norm(c + at(d[0] * 300 * m, d[1] * 440, d[2] * 390)) > 560 and np.linalg.norm(c + at(d[0] * 300 * m, d[1] * 440, d[2] * 390)) < 1125 and d[0] > -0.62)
    for ring, (r, z) in enumerate(((455, 235), (476, 175))):
        m = 44
        for q in range(m):
            a = q / m * math.tau; o = at(math.sin(a), math.cos(a), 0)
            if o @ Y > 0.86:
                continue
            w.part = "lip"
            w.plate(hold(o * r + Z * z, 482, 1130), W.unit(o * 0.5 + Z), at(math.cos(a), -math.sin(a), 0), (44, 34, math.tau * r / m * 0.86), W.BLUE if ring else STRIPE)


def body(w):
    P = curve([at(0, 560, -160), at(0, 420, -480), at(0, 60, -760), at(0, -330, -800), at(0, -640, -560)], 640, 900, 38)
    r = [(0, 210), (0.4, 250), (0.8, 260), (1, 170)]

    def coat(s, f, i, q):
        x = abs(f)
        return "body", STRIPE if x < 0.22 or 0.60 < x < 0.86 else W.BLUE if i % 5 == 4 else FUR
    skin(w, B.Body(B.path(P), r, r, back=W.unit(at(0, 0.3, -1))), len(P), 50, 20, coat)
    T = curve([at(120, -700, -560), at(420, -700, -540), at(720, -480, -460), at(850, -40, -420), at(800, 380, -400), at(620, 680, -330)], 640, 1000, 36)
    r = [(0, 70), (0.4, 128), (0.8, 118), (1, 40)]
    skin(w, B.Body(B.path(T), r, r, back=-Z), len(T), 44, 20, lambda s, f, i, q: ("tail", STRIPE if abs(f) < 0.3 else W.BLUE if i % 4 == 3 else FUR))
    for m in (-1, 1):                                                      # hands under it, pushing
        Q = curve([at(m * 380, -480, -340), at(m * 440, -640, 40), at(m * 330, -640, 330), at(m * 170, -520, 420)], 590, 960, 32)
        r = [(0, 88), (1, 50)]
        skin(w, B.Body(B.path(Q), r, r, back=Z), len(Q), 40, 20, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else FUR))
        for e in range(4):
            w.part = "finger"
            w.rod([hold(at(m * (190 - 44 * e), -500 + 33 * j - 6 * abs(e - 1.5), 440 + 6 * j), 486, 1130) for j in range(4)], 24, 24, 28, lambda j, *_: W.BLUE if j == 3 else STRIPE)


def wood(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.84 + 0.03 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1108 + 10 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 34, 60), W.BLUE if q % 6 == 0 else WOOD)
    for q in range(34):                                                    # acorns and leaves
        a = q * W.GOLDEN; r = 0.55 * math.sqrt((q * 0.7549) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r); g = W.unit(-d + at(math.sin(q * 2.0), 0, math.cos(q * 2.0)) * 0.9); s_ = W.unit(np.cross(g, X)); u = np.cross(g, s_)
        w.part = "acorn"
        ball(w, d * 1025, (s_, u, g), (44, 44, 56), 30, (29, 24, 29), lambda i, e: W.BLUE if -0.35 < e[2] < -0.1 else WOOD)


def build(w):
    head(w)
    cheeks(w)
    body(w)
    wood(w)
    B.first(w, "tooth", "eye", "nose", "whisker", "muzzle", "lip", "finger", "ear", "head", "cheek", "arm", "body", "tail", "acorn", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 640, 1040).tolist(), "target": at(0, 540, 300).tolist(), "fov": 100},
    "cheek": {"pos": at(900, -420, 660).tolist(), "target": at(200, 0, 60).tolist(), "fov": 112},
    "behind": {"pos": at(-560, 320, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Mass"), ("Ladybird", "Charge"), ("Owl", "Time"), ("Fox", "Space"))]
HIVES = []
