"""An emperor tamarin looking down at the core over its own moustache.

The moustache is longer than the face. All of them have one, the mothers and the babies too.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tamarin"
SEED = 1194
NAME = "All of Them Have One"
DESCRIPTION = "It is a monkey you could keep in a teapot, and it has the moustache of a general. It hangs down on both sides as far as the elbows and turns out at the ends. His wife has one. The baby has one. They were named after an emperor, for a joke, and then the joke went in a book and now it is official. It is looking at you as if you had come about the job. Come up between the two halves of it, past the core, over the nose and into the leaves."
PARTS = {"nucleus": "Octopus", "membrane": "Oldshoe", "cytoplasm": ("Waxed", "layers"), "sky": "Nursery"}
ORIGIN = {
    "maker": "a living emperor tamarin in a tree",
    "today": "you can tell who is in charge by looking",
    "needs": "a very small creature with something very large on its face",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, COAT, WHISKER = W.TEAMS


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


H = at(0, 660, 330)
F = W.unit(at(0, -0.42, 0.91)); U = W.unit(at(0, 0.91, 0.42))              # it looks down at you


def face(w):
    w.part = "skull"
    ball(w, H, (X, U, F), (232, 214, 190), 230, (46, 26, 46), lambda q, d: W.BLUE if q % 9 == 0 else COAT, keep=lambda d: d[2] < 0.52)
    c = H + F * 128
    for r in range(1, 5):                                                  # a flat bare face, in rings
        R = 38 * r
        m = int(math.tau * R / 42)
        for q in range(m):
            a = q / m * math.tau; o = X * math.sin(a) + U * math.cos(a)
            w.part = "face"
            w.plate(hold(c + o * R * 1.04 + F * (40 - 8 * r), 480, 1130), W.unit(F + o * 0.12 * r), o, (math.tau * R / m * 0.88, 24, 34), W.BLUE if r == 4 else COAT)
    for m in (-1, 1):
        w.part = "eye"
        e = c + X * m * 84 + U * 46 + F * 62
        ball(w, e, (X, U, F), (58, 58, 40), 34, (31, 22, 31), LEAF, keep=lambda d: d[2] > -0.3)
        w.plate(hold(e + F * 58, 480, 1134), F, X, (44, 24, 44), W.BLUE)
        for r in range(4):                                                 # ears
            for q in range(5):
                a = (q / 4 - 0.5) * 2.2
                o = X * m * math.cos(a) + U * math.sin(a)
                w.part = "ear"
                w.plate(hold(H + X * m * 212 + U * 20 + o * (30 + 26 * r), 480, 1130), W.unit(F + X * m * 0.3), o, (24 + 6 * r, 18, 25), W.BLUE if r == 3 else COAT)
    w.part = "nose"
    for i in range(4):
        for m in (-1, 1):
            w.plate(hold(c + F * (70 + 9 * i) + U * (22 - 26 * i) + X * m * (12 + 5 * i), 480, 1134), W.unit(F + X * m * 0.5), U, (24 + 6 * i, 26, 26), W.BLUE if i == 3 else COAT)


def whiskers(w):
    """Out from under the nose, down either side of the core, and out again at the ends."""
    c = H + F * 215 - U * 92
    for m in (-1, 1):
        for q in range(9):
            t = q / 8
            L_ = 1 - 0.55 * abs(t - 0.45)
            T = [c + X * m * (22 + 16 * t) - U * 14 * t, c + X * m * (190 + 40 * t) + U * (-20 + 190 * t) + F * 6,
                 at(m * (400 + 170 * t), 330 + 230 * t, 470 - 30 * t), at(m * (500 + 190 * t), -20, 430 - 60 * t),
                 at(m * (480 + 210 * t), -370, 400 - 60 * t), at(m * (500 + 330 * t), -650 + 90 * t, 340 - 60 * t), at(m * (590 + 330 * t + 130 * L_), -800 + 250 * t + 60 * L_, 260), at(m * (640 + 300 * t + 260 * L_), -800 + 330 * t + 190 * L_, 220)]
            P = curve(T, 482, 1100, 34)
            w.part = "whisker"
            w.rod(list(P), 40, 34, 32, lambda j, *_, q=q: W.BLUE if (j + 2 * q) % 9 == 8 else WHISKER, taper=lambda s: 1.15 - 0.6 * s)
    for q in range(-4, 5):                                                 # and a small beard, for good measure
        L = 5 - abs(q) // 2
        w.part = "beard"
        w.rod([hold(H + F * 190 - U * (150 + 32 * j) + X * q * 24, 480, 1130) for j in range(L)], 22, 22, 30, lambda j, *_, L=L: W.BLUE if j == L - 1 else WHISKER, normal=F)


def body(w):
    P = curve([H - F * 120 - U * 40, at(0, 700, -20), at(30, 640, -330), at(60, 480, -620), at(60, 220, -800)], 600, 960, 40)
    n = len(P)
    k = [(0, 150), (0.3, 200), (0.7, 190), (1, 110)]
    skin(w, B.Body(B.path(P), k, k, back=Y), n, 56, 18, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else COAT))
    T = curve([P[-1], at(180, -60, -900), at(420, -420, -760), at(640, -640, -420), at(560, -860, -120), at(280, -960, 60)], 700, 1060, 36)
    k = [(0, 70), (0.8, 50), (1, 30)]
    skin(w, B.Body(B.path(T), k, k, back=Z), len(T), 40, 18, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 3 else COAT))
    for m in (-1, 1):                                                      # hands on the branch
        for a, b_, c in ((at(m * 160, 640, 60), at(m * 440, 640, 160), at(m * 560, 800, 200)), (at(m * 150, 560, -480), at(m * 420, 560, -520), at(m * 520, 740, -460))):
            Q = curve([a, b_, c], 560, 1060, 32)
            k = [(0, 62), (1, 40)]
            skin(w, B.Body(B.path(Q), k, k, back=Z), len(Q), 40, 18, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else COAT))
            for e in range(-2, 3):
                w.part = "finger"
                w.rod([hold(Q[-1] + Z * e * 22 + Y * (20 + 26 * j) - X * m * 5 * j * j, 480, 1130) for j in range(4)], 18, 18, 25, lambda j, *_: W.BLUE if j == 3 else COAT)


def tree(w):
    for z, y in ((200, 860), (-460, 800)):                                 # two boughs overhead
        Q = curve([at(-900, y - 330, z), at(-560, y, z), at(0, y + 90, z - 20), at(560, y, z), at(900, y - 330, z)], 700, 1105, 40)
        Q = [q for q in Q if abs(q @ X) > 330 or z < 0]
        for q0, q1 in zip(Q, Q[1:]):
            if np.linalg.norm(q1 - q0) > 80:
                continue
            g = W.unit(q1 - q0); u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
            for k in range(6):
                a = k / 6 * math.tau; o = u * math.cos(a) + v * math.sin(a)
                w.part = "bough"
                w.plate(hold(q0 + o * 40, 480, 1134), o, g, (38, 22, 36), W.BLUE if k == 0 else LEAF)
    for q in range(46):                                                    # leaves, hanging in from the wall
        a = q * W.GOLDEN; h = -0.9 + 1.7 * ((q * 0.7549) % 1)
        d = at(math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))
        if d @ Z > 0.45:
            continue
        c = d * 1090; g = W.unit(-Y * 0.8 - d * 0.5 + X * 0.3 * math.sin(q)); n_ = W.unit(-d - g * (-d @ g)); s_ = np.cross(g, n_)
        for r in range(7):
            wd = (30, 74, 100, 104, 86, 54, 22)[r]
            for m in (-1, 1):
                p = c + g * 38 * r + s_ * m * wd / 4 + n_ * abs(m) * 6
                if 600 < np.linalg.norm(p) < 1130:
                    w.part = "leaf"
                    w.plate(p, W.unit(n_ + s_ * m * 0.35), g, (wd / 2 * 0.9, 20, 34), W.BLUE if r % 3 == 2 else LEAF)


def build(w):
    face(w)
    whiskers(w)
    body(w)
    tree(w)
    B.first(w, "nose", "eye", "whisker", "face", "ear", "beard", "skull", "finger", "arm", "body", "tail", "bough", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 420, 1050).tolist(), "target": at(0, 620, 430).tolist(), "fov": 100},
    "whisker": {"pos": at(-240, -560, 980).tolist(), "target": at(420, 60, 300).tolist(), "fov": 110},
    "behind": {"pos": at(-460, 560, -900).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sloth", "Mass"), ("Hummingbird", "Charge"), ("TreeFrog", "Time"), ("Toucan", "Space"))]
HIVES = []
