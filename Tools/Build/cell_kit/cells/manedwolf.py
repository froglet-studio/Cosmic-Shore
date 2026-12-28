"""A maned wolf standing over the core in tall grass, on legs that were meant for something else.

It isn't a wolf. It isn't a fox either. It is the only one there is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "manedwolf"
SEED = 1259
NAME = "It Has Somebody Else's Legs On"
DESCRIPTION = "It looks like a fox that has been out in the rain and dried on a hanger. The legs are so that it can see over the grass, and the black stockings came with them. It walks both feet on one side and then both feet on the other. For half the year it lives mostly on a fruit like a tomato, which it plants again wherever it happens to be, and it barks once at bedtime so that everybody knows where not to stand."
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Justthefringe", "cytoplasm": ("Boxingmatch", "even"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "a living maned wolf on open grassland",
    "today": "a creature that lives in tall grass",
    "needs": "a creature that has been made tall enough to see out",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, STOCKING, COAT = W.TEAMS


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


def wolf(w):
    P = curve([at(-590, 480, -40), at(-420, 590, -20), at(-60, 640, 0), at(300, 640, 30), at(520, 560, 80)], 560, 1050, 32); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 104), (0.2, 146), (0.5, 130), (0.8, 160), (1, 116)], [(0, 108), (0.2, 150), (0.5, 126), (0.8, 176), (1, 128)], back=Y), n, 40, 18, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 5 else COAT))
    N = curve([at(500, 610, 80), at(580, 640, 180), at(590, 640, 260)], 560, 1080, 28); k = len(N)
    skin(w, B.Body(B.path(N), [(0, 136), (1, 104)], [(0, 144), (1, 108)], back=Y), k, 38, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 5 == 4 else COAT))
    for i in range(24):                                                    # the mane, which stands up when it has had a fright
        t = i / 23; p = N[min(k - 1, int(t * k * 0.9))] if i > 9 else P[n - 1 - int((9 - i) * 0.7)]; o = W.unit(Y - X * 0.55 - Z * 0.35 * t)
        for m in (-1, 0, 1):
            w.part = "mane"
            w.rod([hold(p + o * (116 + 30 * j) + Z * m * (26 + 3 * j) - X * 5 * i * 0.3, 470, 1140) for j in range(4 + (m == 0))], 24, 20, 29, lambda j, *_: W.BLUE if j == 4 else STOCKING, normal=X)
    c = at(530, 580, 400); f = W.unit(at(0.46, -0.30, 0.82)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    H = [c - f * 90 + f * 28 * i for i in range(14)]
    skin(w, B.Body(B.path(np.array([hold(p, 480, 1130) for p in H])), [(0, 84), (0.22, 118), (0.45, 74), (1, 30)], [(0, 84), (0.22, 104), (0.45, 62), (1, 28)], back=u), 14, 32, 18, lambda s_, f_, i, q: ("head", STOCKING if i > 9 else W.BLUE if i > 6 and abs(f_) > 1.8 else COAT))
    w.part = "nose"
    w.plate(hold(c + f * 290 + u * 10, 470, 1150), f, u, (46, 26, 36), W.BLUE)
    for m in (-1, 1):
        n_ = W.unit(f * 0.62 + s * m * 0.70 + u * 0.34); w.part = "eye"
        w.plate(hold(c + f * 52 + s * m * 84 + u * 58, 470, 1140), n_, u, (34, 40, 34), W.BLUE)
        for j in range(8):                                                 # ears like two sails
            wd = (52, 74, 86, 88, 80, 64, 44, 20)[j]; o = c - f * (48 + 9 * j) + s * m * (74 + 7 * j) + u * (92 + 29 * j)
            for dm, z, k_ in ((COAT, 0, 1.25), (W.BLUE, 26, 0.6)):
                w.part = "ear"
                w.plate(o + f * z, f, W.unit(u * 29 + s * m * 13), (wd * k_, 16, 29), dm)
    for x, z in ((470, 190), (560, -170), (-520, 200), (-600, -190)):
        fore = x > 0; L = curve([at(x * 0.98, 520, z * 0.8), at(x, 250, z), at(x + (-10 if fore else -90), 10, z * 1.1), at(x + (10 if fore else 20), -420, z), at(x * 0.95, -850, z)], 500, 1080, 30); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 124 if fore else 142), (0.18, 74), (0.42, 46), (0.55, 52), (0.7, 38), (1, 46)], [(0, 110 if fore else 134), (0.18, 74), (0.42, 46), (0.55, 52), (0.7, 38), (1, 46)], back=Z), k, 30, 17, lambda s_, f_, i, q: ("leg", COAT if i < k * 0.24 else W.BLUE if i % 7 == 6 else STOCKING))
        for d in (-1, 0, 1):
            w.part = "paw"
            w.rod([hold(L[-1] + W.unit(X + Z * 0.4 * d) * (10 + 25 * j) + Z * d * 24 - Y * (20 + 3 * j), 470, 1135) for j in range(4)], 25, 26, 24, lambda j, *_: W.BLUE if j == 3 else STOCKING, normal=Y)
    T = curve([at(-600, 500, -40), at(-790, 400, 10), at(-880, 160, 60), at(-860, -60, 90)], 560, 1080, 28); k = len(T)
    skin(w, B.Body(B.path(T), [(0, 58), (0.45, 104), (0.8, 90), (1, 30)], [(0, 58), (0.45, 104), (0.8, 90), (1, 30)], back=X), k, 34, 17, lambda s_, f_, i, q: ("tail", W.BLUE if i > k * 0.55 else COAT))


def grass(w):
    for q in range(230):
        a = q * W.GOLDEN; h = -0.52 - 0.42 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); L = 9 + int(11 * ((q * 0.5698) % 1)); b = W.unit(at(0.9, 0, 0.3 * math.sin(q))); w.part = "blade"
        w.rod([hold(d * 1120 + Y * 30 * j + b * (0.7 * j * j), 640, 1130) for j in range(L)], 24, 17, 32, lambda j, *_, L=L: W.BLUE if j >= L - 2 else GRASS, normal=Z, taper=lambda t: 1.15 - 0.7 * t)
    for q in range(9):                                                     # wolf's apples
        a = 0.7 * q + 0.3; d = W.unit(at(math.sin(a) * 0.62, -0.80, math.cos(a) * 0.62)); c = d * (930 + 40 * math.sin(3 * q)); s = W.unit(np.cross(Y, d)); f = np.cross(s, Y); w.part = "apple"
        ball(w, c, (s, Y, f), (58, 52, 58), 30, (33, 20, 33), lambda i, e: W.BLUE if e[1] > 0.75 else COAT)
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.62 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (54, 18, 56), W.BLUE if q % 9 == 0 else STOCKING)


def build(w):
    wolf(w)
    grass(w)
    B.first(w, "eye", "nose", "ear", "head", "mane", "neck", "paw", "leg", "body", "tail", "apple", "blade", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 600, 1000).tolist(), "target": at(680, 620, 460).tolist(), "fov": 92},
    "under": {"pos": at(120, -420, 1080).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-760, 260, -820).tolist(), "target": at(0, 120, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Armadillo", "Mass"), ("Anteater", "Charge"), ("Mouse", "Time"), ("Macaw", "Space"))]
HIVES = []
