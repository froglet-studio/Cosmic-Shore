"""A sea krait curled round the core on the beach, having a drink of water.

It lives in the sea and it can't drink it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seakrait"
SEED = 1340
NAME = "Water, Water, Everywhere"
DESCRIPTION = "It lives in the sea, and catches eels in it, and has a tail like an oar, and there is nothing whatever there to drink. If it drinks the sea it gets ill, the same as you would. So it waits for rain. When it rains hard the fresh water lies on the top of the salt for a while, very thin, and it comes up and drinks the top off the sea. If it doesn't rain it comes up the beach and looks for a puddle. It is about the most poisonous thing on the island, and it's so polite about it that nobody has moved their towel. It would just like a glass of water."
SUBJECT = "A banded sea krait, a sea snake, drinking fresh rain water from a puddle on a beach."
PARTS = {"nucleus": "Seahorses", "membrane": "Fathoms", "cytoplasm": ("Tideline", "swell"), "sky": "Seaside"}
ORIGIN = {
    "maker": "living sea snakes, and some rain",
    "today": "a creature that lives in water and is thirsty",
    "needs": "a sea with something thin and different on the top of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RAIN, BAND, SKIN = W.TEAMS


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


def snake(w):
    P = []
    for i in range(64):                                                    # out from its nose, twice round and a bit more
        t = i / 63; a = math.radians(70 + 292 * t); r = 665 + 150 * t ** 2 - 60 * math.exp(-(t / 0.06) ** 2); P.append(at(r * math.cos(a), r * math.sin(a), 210 - 250 * t))
    P = [hold(p, 540, 1080) for p in W.resample(np.array(P), 30)]; n = len(P)
    W_ = [(0, 78), (0.05, 96), (0.13, 76), (0.45, 128), (0.80, 100), (1, 44)]
    b = B.Body(B.path(P), W_, W_, back=Z)
    skin(w, b, n, 36, 13, lambda s, f, i, q: ("body", BAND if i % 8 in (0, 1, 2, 3) else W.BLUE if i % 8 in (4, 7) else SKIN))
    f = W.unit(P[0] - P[3]); u = Z; s = np.cross(u, f); c = P[0] + f * 40; w.part = "head"
    ball(w, c, (s, u, f), (98, 78, 128), 130, (30, 21, 30), lambda i, d: SKIN if d[2] > 0.35 else BAND if d[2] > -0.2 else W.BLUE)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s * m * 94 + u * 24 + f * 30, 474, 1140), W.unit(s * m + u * 0.5), f, (24, 22, 24), RAIN)
        w.part = "tongue"
        w.rod([hold(c + f * (112 + 22 * i) + s * m * max(0, i - 2) * 13, 474, 1140) for i in range(6)], 13, 13, 22, RAIN)
    g = W.unit(P[-1] - P[-3]); s = np.cross(Z, g)                          # an oar on the end
    for i in range(10):
        hw = [1, 1, 2, 2, 3, 3, 3, 3, 2, 1][i]
        for j in range(-hw, hw + 1):
            v = P[-1] + g * (18 + 28 * i) + s * 28 * j; w.part = "oar"
            if np.linalg.norm(v) < 1140:
                w.plate(v, Z, g, (25, 19, 25), W.BLUE if i % 4 == 3 else BAND if i % 4 < 2 else SKIN)


def beach(w):
    for ring_ in range(11):                                                # sand in ripples, going down into the sea
        r = 540 + 54 * ring_; k = int(math.tau * r / 60); z = -150 - 0.00016 * r * r + 14 * math.cos(ring_ * 1.7)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; p = at(r * math.cos(t), r * math.sin(t), z); w.part = "sand"
            if np.linalg.norm(p) < 1118:
                sea = math.sin(t) < -0.35 - 0.08 * math.sin(6 * t); w.plate(p, W.unit(Z + at(math.cos(t), math.sin(t), 0) * 0.25 * math.cos(ring_ * 1.7)), at(-math.sin(t), math.cos(t), 0), (47, 14, math.tau * r / k * 0.88), W.BLUE if (ring_ % 3 == 2) else RAIN if sea or (q + ring_) % 3 == 0 else W.BLUE)
    for r in (446, 466, 486):                                              # the puddle that it found
        k = int(math.tau * r / 40)
        for q in range(k):
            t = q / k * math.tau; w.part = "puddle"
            w.plate(hold(at(r * math.cos(t), r * math.sin(t), 40 + 20 * (r > 460)), 440, 1100), W.unit(Z - at(math.cos(t), math.sin(t), 0) * 0.4), at(-math.sin(t), math.cos(t), 0), (17, 18, 36), RAIN if r != 466 else W.BLUE)
    for q in range(120):                                                   # it has just come on to rain again
        a = q * W.GOLDEN; r = 520 + 520 * math.sqrt((q * 0.7549) % 1); z = 260 + 500 * ((q * 0.5698) % 1); p = at(r * math.cos(a), r * math.sin(a), z); w.part = "rain"
        if r > 560 and np.linalg.norm(p) < 1110:
            for h in range(2):
                w.plate(p - Z * 27 * h, X, Z, (15 + 9 * h, 15 + 9 * h, 24), RAIN if h else W.BLUE)
    for q in range(7):
        a = 0.5 + q * 0.42; c = at(math.cos(a) * 1000, math.sin(a) * 1000, -230); w.part = "shell"
        for i in range(12):
            t = 0.62 * i; rr = 46 - 3.2 * i; v = c + at(rr * math.cos(t), rr * math.sin(t), 2 * i)
            if np.linalg.norm(v) < 1130:
                w.plate(v, Z, at(-math.sin(t), math.cos(t), 0), (26, 20, 22), W.BLUE if i % 4 == 3 else SKIN)


def build(w):
    snake(w)
    beach(w)
    B.first(w, "eye", "tongue", "head", "oar", "body", "puddle", "rain", "shell", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 760, 860).tolist(), "target": at(-40, 560, 140).tolist(), "fov": 80},
    "oar": {"pos": at(-760, -420, 820).tolist(), "target": at(-820, -160, -60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Tern", "Space"))]
HIVES = []
