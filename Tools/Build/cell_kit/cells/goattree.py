"""Nine goats standing about in the top of a tree, with the core among them for the fruit.

Nobody lifted them up there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goattree"
SEED = 1315
NAME = "They Are Not Stuck"
DESCRIPTION = "People stop the car. They think that somebody has done it for a joke, or there's been a flood. There are nine goats in that tree, standing on the ends of the branches as if it was a field. They went up by themselves, after the fruit. It is a thorn tree, it is thirty feet, and they have hooves. They eat the fruit and spit out the stones later on, and the stones have oil in them, and people pay a great deal of money to put it on their hair. The goats have not been told what it is for."
SUBJECT = "Goats that climb argan trees in Morocco to eat the fruit, argan oil."
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Thistles", "cytoplasm": ("Perry", "even"), "sky": "Nextcounty"}
ORIGIN = {
    "maker": "living goats and one tree with fruit on it",
    "today": "a creature that goes up the plants instead of round them",
    "needs": "a plant whose fruit is worth climbing for",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, TREE, GOAT = W.TEAMS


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


STAND = [((-600, -270, 420), -1), ((610, -210, 400), 1), ((-860, 60, 190), -1), ((860, 130, 160), 1), ((-420, 500, 310), -1), ((360, 560, 280), 1), ((-30, 540, -420), 1), ((-620, 80, -560), -1), ((620, 20, -560), 1)]


def goat(w, o, way, q, k=1.0):
    f = W.unit(at(-way * 0.92, 0.0, 0.40 if o @ Z > 0 else -0.40)); u = Y; s = np.cross(u, f); P = lambda x, y, z: o + (s * x + u * y + f * z) * k
    pale = q % 3 == 1; w.part = "barrel"
    ball(w, P(0, 158, 0), (s, u, f), (68 * k, 76 * k, 128 * k), int(116 * k * k), (32, 21, 32), lambda i, d: W.BLUE if d[1] < -0.55 or (pale and d[2] > 0.1) else GOAT)
    w.part = "neck"
    for i in range(4):
        c = P(0, 196 + 28 * i, 112 + 17 * i); r = (52 - 5 * i) * k
        for j in range(8):
            t = j / 8 * math.tau; e = s * math.cos(t) + W.unit(u * 0.5 - f * 0.86) * math.sin(t)
            w.plate(hold(c + e * r, 474, 1130), e, W.unit(u * 0.86 + f * 0.5), (r * 0.72, 20, 29 * k), W.BLUE if pale and i % 2 else GOAT)
    h = P(0, 316, 196); g = W.unit(f - u * 0.42); v = W.unit(u + f * 0.42); w.part = "face"
    ball(w, h, (s, v, g), (42 * k, 44 * k, 78 * k), int(48 * k * k), (25, 20, 27), lambda i, d: W.BLUE if d[2] > 0.72 or i % 7 == 0 else GOAT)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(h + (s * m * 47 + v * 14 + g * 8) * k, 474, 1140), s * m, g, (15, 22, 27), LEAF)
        w.part = "horn"                                                    # up, back and out
        w.rod([hold(h + (v * (40 + 27 * i - 1.8 * i * i) - g * (18 + 7 * i + 3.0 * i * i) + s * m * (18 + 5 * i)) * k, 474, 1145) for i in range(6)], 24, 24, 29 * k, lambda i, *_: W.BLUE if i % 2 else TREE, taper=lambda t: 1.15 - 0.6 * t)
        w.part = "ear"
        w.rod([hold(h + (s * m * (50 + 24 * i) - v * 8 * i - g * 30) * k, 474, 1140) for i in range(3)], 26, 16, 24 * k, GOAT, normal=v)
        for z, sw in ((84, 26 * m), (-86, -26 * m)):
            w.part = "shank"
            w.rod([hold(P(m * 40, 100 - 27 * i, z + sw * i / 3), 474, 1130) for i in range(4)], 25, 26, 28 * k, lambda i, *_: W.BLUE if i == 3 else GOAT)
    for i in range(3):
        w.part = "beard"
        w.plate(hold(h + (g * 48 - v * (52 + 20 * i)) * k, 474, 1140), g, v, (27 - 7 * i, 18, 19), W.BLUE)
        w.part = "scut"
        w.plate(hold(P(0, 210 + 22 * i, -128 - 9 * i), 474, 1140), f, u, (25, 18, 21), W.BLUE if i == 2 else GOAT)


def tree(w):
    T = [at(60, -1080, -40), at(-30, -900, 0), at(30, -720, 20), at(0, -540, 0)]; P = curve(T, 500, 1130, 30); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 200), (0.3, 130), (1, 118)], [(0, 200), (0.3, 130), (1, 118)], back=Z), n, 40, 18, lambda s, f, i, q: ("trunk", W.BLUE if (q + i // 3) % 6 == 0 else TREE))
    for j, (p, way) in enumerate(STAND):                                   # one bough to each of them
        p = at(*p); lo = W.unit(at(p @ X * 0.8, -560, p @ Z * 0.8)); g = W.unit(at(-way * 0.92, 0.0, 0.40 if p @ Z > 0 else -0.40)); q0 = p - Y * 34
        mid = W.unit(W.unit(lo * 1.0 + W.unit(p) * 0.9)) * 690; a, b = q0 - g * 150, q0 + g * 150
        if np.linalg.norm(a) < np.linalg.norm(b) or a @ Y < b @ Y - 1:
            a, b = a, b
        near, far = (a, b) if np.linalg.norm(a - mid) < np.linalg.norm(b - mid) else (b, a); tip = far + W.unit(far - near) * 60 + W.unit(far) * 130 + Y * 60
        B_ = curve([lo * 545, mid, near, q0, far, tip], 500, 1090, 29); k = len(B_)
        skin(w, B.Body(B.path(B_), [(0, 66), (0.5, 40), (1, 20)], [(0, 66), (0.5, 40), (1, 20)], back=Y), k, 29, 9, lambda s, f, i, q: ("bough", W.BLUE if (i + 2 * q) % 9 == 0 else TREE))
        for i in range(22):                                                # leaves along it, but not where it is being stood on
            x = B_[min(k - 1, int(k * (0.16 + 0.84 * i / 21)))]
            if abs((x - q0) @ g) < 165 and np.linalg.norm(x - q0) < 190 and i % 3:
                e = -Y
            else:
                t = i * 2.4; e = W.unit(at(math.cos(t), 0.7 * math.sin(1.7 * t), math.sin(t)))
            for h in range(3):
                w.part = "leaf"
                w.plate(hold(x + e * (58 + 33 * h) + W.unit(np.cross(e, g)) * 15 * (h % 2), 474, 1150), W.unit(np.cross(e, g + 0.1 * Y)), e, (36 - 7 * (h == 2), 16, 30), W.BLUE if h == 2 and i % 2 else LEAF)
        for i in range(4):
            x = B_[min(k - 1, int(k * (0.3 + 0.2 * i)))] - Y * 78; w.part = "fruit"
            ball(w, hold(x, 480, 1120), (X, Y, Z), (27, 33, 27), 11, (21, 20, 21), lambda i_, d: W.BLUE if i_ == 0 else LEAF)


def build(w):
    for q, (p, way) in enumerate(STAND):
        goat(w, at(*p), way, q, 1.10)
    tree(w)
    B.first(w, "eye", "horn", "face", "beard", "ear", "neck", "shank", "scut", "barrel", "trunk", "bough", "fruit", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 260, 1140).tolist(), "target": at(-560, 260, 300).tolist(), "fov": 90},
    "up": {"pos": at(180, -640, 900).tolist(), "target": at(100, 100, 0).tolist(), "fov": 96},
    "behind": {"pos": at(60, 160, -1130).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rupicola", "Mass"), ("Bee", "Time"), ("Gecko", "Charge"), ("Swallow", "Space"))]
HIVES = []
