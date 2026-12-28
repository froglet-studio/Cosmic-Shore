"""A harvest mouse half way up the corn, with the core in the nest.

The nest is made of leaves that are still growing. She split them with her teeth and wove them where they stood.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "harvestmouse"
SEED = 1264
NAME = "She Weighs the Same as a Twopence"
DESCRIPTION = "She lives upstairs. She splits the leaves lengthwise without picking them, and weaves them into a ball as big as a tennis ball, so that the house stays green as long as the field does. The tail is a fifth hand and goes round the banister. She has nine at home and there is no front door. When she wants to go in she pushes, and when she comes out she pulls it to behind her."
PARTS = {"nucleus": "Scarecrow", "membrane": "Nobodysneeze", "cytoplasm": ("Threshing", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "a living harvest mouse in a corn field",
    "today": "a creature that lives in tall grass",
    "needs": "a creature so light that it can live on top of the grass",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NEST, CORN, MOUSE = W.TEAMS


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


ROOTS = [(-620, 330), (-300, 560), (250, 590), (640, 300), (-700, -260), (-200, -640), (330, -600), (720, -200), (-880, 60), (880, 60), (40, -760), (-480, -520), (520, -500)]


def stalk(i):
    x, z = ROOTS[i]
    r = math.hypot(x, z); k = max(1.0, 640 / r)
    return curve([at(x * 0.7, -900, z * 0.7), at(x * k, -520, z * k), at(x * k * 1.02, 0, z * k * 1.02), at(x * k * 0.94, 430, z * k * 0.94), at(x * 0.80 + 60 * math.sin(i), 740 + 40 * math.sin(2 * i), z * 0.8)], 600, 1080, 32)


def corn(w):
    for i in range(len(ROOTS)):
        L = stalk(i); k = len(L)
        if i in (1, 2):
            L = L[:int(k * 0.42)]                                          # two that were bitten off, to see out
        k = len(L)
        skin(w, B.Body(B.path(L), [(0, 32), (1, 25)], [(0, 32), (1, 25)], back=Z), k, 30, 9, lambda s, f, j, q: ("stalk", W.BLUE if j % 7 == 6 else CORN))
        if i in (1, 2):
            continue
        g = W.unit(L[-1] - L[-3] + X * 0.25 * math.sin(i) - Y * 0.1); s = W.unit(np.cross(g, Z)); t = np.cross(s, g)
        for j in range(9):                                                 # the ear: grains in fours, and the long hairs
            p = L[-1] + g * (24 + 27 * j) - Y * 0.9 * j * j; m_ = 1.15 - 0.07 * j
            for q in range(4):
                a = q * math.pi / 2 + 0.785 * (j % 2); o = s * math.cos(a) + t * math.sin(a); w.part = "ear"
                w.plate(hold(p + o * 30 * m_, 600, 1140), W.unit(o + g * 0.3), g, (28 * m_, 24, 42 * m_), W.BLUE if q == j % 4 else CORN)
                if j % 2 and q % 2:
                    w.part = "awn"
                    w.rod([hold(p + o * (48 + 14 * h) + g * (34 + 25 * h), 600, 1140) for h in range(4)], 8, 9, 27, W.BLUE)
        for v, y in ((0.22, 1), (0.52, -1)):                               # a leaf or two
            p = L[int(k * v)]; o = W.unit(at(math.sin(3 * i + y), 0.8, math.cos(3 * i + y))); w.part = "leaf"
            w.rod([hold(p + o * (20 + 28 * h) - Y * 1.7 * h * h, 600, 1135) for h in range(10)], 34, 12, 29, lambda h, *_: W.BLUE if h % 5 == 4 else CORN, normal=W.unit(Y + o * 0.3), taper=lambda t: 1.1 - 0.7 * t)


def nest(w):
    """Woven where it stands: long split leaves, over and under, with one side pushed open."""
    door = W.unit(at(0.05, 0.05, 1))
    for q in range(46):
        n_ = W.fibonacci(46)[q]; a_ = W.unit(np.cross(n_, Y + 0.13 * X)); b_ = np.cross(n_, a_); w.part = "weave"
        for j in range(74):
            t = j / 74 * math.tau; d = a_ * math.cos(t) + b_ * math.sin(t); r = 500 + 26 * math.sin(3 * t + q) + 14 * (q % 4)
            if d @ door > 0.60 + 0.05 * math.sin(7 * math.atan2(d @ X, d @ Y)):
                continue
            if (j + 5 * q) % 74 > 50:
                continue
            w.plate(d * r, d, W.unit(np.cross(n_, d)), (30, 12, 42), W.BLUE if (j + q) % 9 == 0 else NEST)
    for q in range(40):                                                    # the edge of the door, all ends
        t = q / 40 * math.tau; e = X * math.cos(t) + Y * math.sin(t); d = W.unit(door * 0.62 + e * 0.78); w.part = "ends"
        w.rod([hold(d * 540 + (e * 0.8 + door * 0.7) * (8 + 22 * j) + np.cross(door, e) * 8 * j * math.sin(3 * q), 490, 1100) for j in range(4 + q % 4)], 20, 12, 23, lambda j, *_: W.BLUE if j > 4 else NEST, normal=door)


def mouse(w, P, wide, f, u, k, up, tail_, grip):
    """P is her back, f where she is looking."""
    n = len(P); b = B.Body(B.path(P), wide, wide, back=up); skin(w, b, n, 40, 34, lambda s, f_, i, q: ("mouse", W.BLUE if (3 * i + 5 * q) % 9 == 0 else MOUSE))
    c = P[-1] + f * 74 * k; u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    H = np.array([hold(c + f * (-80 + 26 * i) * k, 480, 1130) for i in range(10)])
    skin(w, B.Body(B.path(H), [(0, 78 * k), (0.35, 104 * k), (0.7, 62 * k), (1, 24 * k)], [(0, 78 * k), (0.35, 98 * k), (0.7, 56 * k), (1, 24 * k)], back=u), 10, 40, 34, lambda s_, f_, i, q: ("head", W.BLUE if abs(f_) > 2.75 else MOUSE))
    w.part = "nose"
    w.plate(hold(H[-1] + f * 22 * k, 474, 1145), f, u, (32 * k, 26, 28 * k), W.BLUE)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, hold(c + f * 52 * k + s * m * 78 * k + u * 42 * k, 480, 1140), (s, u, f), (32 * k, 32 * k, 32 * k), 16, (25 * k, 16, 25 * k), W.BLUE)
        e = W.unit(f * 0.55 + s * m * 0.5 + u * 0.3); a_ = W.unit(np.cross(e, u)); b_ = np.cross(a_, e); o = c - f * 36 * k + s * m * 84 * k + u * 92 * k
        for r in range(3):
            for q in range((1, 6, 12)[r]):
                t = q / (1, 6, 12)[r] * math.tau; w.part = "ears"
                w.plate(hold(o + (a_ * math.cos(t) + b_ * math.sin(t)) * 25 * r * k, 480, 1145), e, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (26 * k, 16, 27 * k), W.BLUE if r < 2 else MOUSE)
        for j in range(4):
            w.part = "whisker"
            w.rod([hold(H[-2] + s * m * (34 + 24 * i) * k + u * (16 * (j - 1.5)) * k * (1 + 0.3 * i) + f * 5 * i, 474, 1145) for i in range(6)], 7, 7, 23 * k, W.BLUE)
    for A, B_ in grip:
        w.part = "paw"; v = B_ - A
        w.rod([hold(A + v * j / 6, 474, 1140) for j in range(7)], 34 * k, 30 * k, np.linalg.norm(v) / 6, lambda j, *_: W.BLUE if j == 6 else MOUSE)
        for a in (-1, 0, 1):
            w.rod([hold(B_ + W.unit(v) * 16 * j + W.unit(np.cross(v, Z)) * a * (10 + 9 * j), 474, 1145) for j in range(3)], 11 * k, 11 * k, 16 * k, MOUSE)
    T = curve(tail_, 520, 1100, 24)
    skin(w, B.Body(B.path(T), [(0, 26 * k), (1, 10 * k)], [(0, 26 * k), (1, 10 * k)], back=Z), len(T), 17, 18, lambda s_, f_, i, q: ("tail", W.BLUE if i % 4 == 3 else MOUSE))


def family(w):
    A, C = stalk(3), stalk(0); k, n = len(A), len(C)                       # her, with a foot on each of two stalks
    G = [(at(220, 740, 150), A[int(k * 0.80)]), (at(-220, 740, 150), C[int(n * 0.80)]), (at(170, 900, -40), A[int(k * 0.94)]), (at(-170, 900, -40), C[int(n * 0.94)])]
    T = [at(40, 960, -150), at(330, 930, -40)] + [A[int(k * v)] + g * 58 for v, g in ((0.74, Z), (0.69, X), (0.64, -Z), (0.59, -X), (0.54, Z), (0.49, X), (0.44, -Z), (0.40, -X))]
    mouse(w, curve([at(0, 930, -200), at(0, 880, 0), at(0, 810, 130), at(0, 770, 210)], 640, 1060, 28), [(0, 110), (0.35, 236), (0.75, 200), (1, 140)], W.unit(at(0.08, -0.66, 0.75)), Y, 1.75, Y, T, G)
    S = stalk(4); q_ = len(S)                                              # and one who has gone up to look
    mouse(w, curve([at(-840, 330, -40), at(-860, 470, 20), at(-790, 560, 110)], 700, 1060, 26), [(0, 62), (0.4, 100), (1, 74)], W.unit(at(0.55, -0.1, 0.8)), Y, 0.9, W.unit(at(-0.6, 0.6, 0.3)), [at(-860, 250, -40), at(-960, 110, 20), at(-900, -40, 130), at(-780, -110, 220), at(-700, -240, 280)], [(at(-740, 460, 190), C[int(n * 0.66)]), (at(-820, 340, 40), C[int(n * 0.55)])])
    for i, (x, y) in enumerate(((-170, -330), (20, -380), (200, -320), (-60, -270))):                       # and some of the nine
        c = W.unit(at(x, y, 470)) * 560; f = W.unit(c + at(0, 100, 260)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "young"
        ball(w, c, (s, u, f), (58, 54, 62), 44, (26, 16, 26), lambda q, d: W.BLUE if d[2] > 0.93 else MOUSE)
        for m in (-1, 1):
            w.plate(hold(c + s * m * 34 + u * 24 + f * 56, 474, 1140), W.unit(f + s * m * 0.5), u, (15, 18, 15), W.BLUE)
            w.plate(hold(c + s * m * 48 + u * 56 + f * 6, 474, 1140), W.unit(f + s * m * 0.3), u, (36, 14, 36), MOUSE)


def ground(w):
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.70 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (56, 20, 56), W.BLUE if q % 8 == 0 else CORN)
    for q in range(60):
        a = q * W.GOLDEN; h = -0.74 - 0.2 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); w.part = "tuft"
        for j in range(3):
            g = W.unit(Y + 0.5 * at(math.sin(2.1 * j + q), 0, math.cos(2.1 * j + q)))
            w.rod([hold(d * 1110 + g * (12 + 27 * i), 640, 1130) for i in range(4 + q % 4)], 18, 14, 27, lambda i, *_: W.BLUE if i > 5 else NEST, taper=lambda t: 1.1 - 0.6 * t)


def build(w):
    family(w)
    nest(w)
    corn(w)
    ground(w)
    B.first(w, "eye", "nose", "ears", "young", "head", "paw", "mouse", "tail", "whisker", "ends", "weave", "stalk", "ear", "awn", "leaf", "tuft", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 520, 1100).tolist(), "target": at(0, 660, 400).tolist(), "fov": 100},
    "door": {"pos": at(-120, -160, 1060).tolist(), "target": at(0, -120, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-560, 420, -940).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Ladybird", "Charge"), ("Mouse", "Time"), ("BarnOwl", "Space"))]
HIVES = []
