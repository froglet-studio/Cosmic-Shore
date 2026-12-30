"""Looking straight down on a beach at night, with baby turtles running away from the core in every direction.

The core is the hole they came up out of.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turtlehatch"
SEED = 1378
NAME = "It Is That Way, I Think"
DESCRIPTION = "They've been waiting under the sand for one another. It takes two days to dig up, and nobody can do it by themselves, so they all go at once, and then they stop just under the top until it feels cold, because cold means dark. And then the whole beach boils. There's a hundred and ten of them and each one is about as big as a biscuit. They've never seen the sea. They've never seen anything. They go for wherever is brightest and lowest down, as fast as they can, on arms that were meant for something else, over footprints as deep as a bath. There are crabs. One has gone the wrong way, toward a hotel. If she gets there she'll be back, in thirty years or so, on this same beach, and very much slower."
SUBJECT = "Baby sea turtles hatching and running down the beach to the sea at night."
PARTS = {"nucleus": "Tortoises", "membrane": "Headinthesand", "cytoplasm": ("Seabed", "even"), "sky": "Moonroad"}
ORIGIN = {
    "maker": "living turtles, and a dark beach",
    "today": "a hundred small creatures all in a hurry to begin",
    "needs": "a shore that has to be crossed the first time out",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOAM, SAND, TURTLE = W.TEAMS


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


def turtle(w, a, r, k, turn, ph):
    o = at(math.cos(a), math.sin(a), 0); e = at(-math.sin(a), math.cos(a), 0); f = W.unit(o * math.cos(turn) + e * math.sin(turn)); s = np.cross(Z, f); c = o * r + Z * (150 - 0.00030 * (r - 480) ** 2)
    for i in range(6):                                                     # a shell, in rows, coming to a point
        x = 62 - 27 * i; h = [26, 46, 56, 54, 42, 22][i]
        for j in (-1, 0, 1):
            w.part = "shell"; w.plate(hold(c + (f * x + s * h * 0.70 * j + Z * (26 - 14 * abs(j))) * k, 474, 1125), W.unit(Z + s * 0.7 * j + f * (0.2 - 0.09 * i)), f, (h * 0.64 * k, 15, 25 * k), W.BLUE if j == 0 and i % 2 else TURTLE)
    w.part = "head"; w.plate(hold(c + f * 104 * k + Z * 6, 474, 1125), Z, f, (34 * k, 24, 40 * k), TURTLE)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + (f * 108 + s * 14 * m + Z * 30) * k, 474, 1130), W.unit(Z + s * m), f, (13, 14, 13), W.BLUE)
        b = 0.55 * math.sin(ph) * m; d = W.unit(s * m + f * (0.35 + b)); w.part = "arm"
        w.rod([hold(c + (f * 40 + s * m * 34) * k + d * 24 * k * i, 474, 1125) for i in range(5)], 32 * k, 14, 23 * k, lambda i, *_: W.BLUE if i == 4 else FOAM, taper=lambda t: 1.15 - 0.5 * t, normal=Z)
        d = W.unit(s * m - f * (0.7 - b)); w.rod([hold(c + (f * -66 + s * m * 26) * k + d * 22 * k * i, 474, 1125) for i in range(3)], 25 * k, 14, 21 * k, FOAM, normal=Z)
    for i in range(3, 12):                                                 # and their tracks, all the way back to the hole
        q0 = c - f * (62 + 24 * i) * k
        if np.linalg.norm(q0) > 505 and i % 2:
            for m in (-1, 1):
                w.part = "track"; w.plate(hold(q0 + s * m * 34 * k - Z * 22, 474, 1125), Z, W.unit(s * m + f * 0.6), (12, 14, 26), W.BLUE)


def hatch(w):
    n = 0
    for r, N, k in ((575, 9, 0.86), (745, 13, 1.0), (930, 15, 1.12)):
        for q in range(N):
            a = (q + 0.5 * (n % 2)) / N * math.tau + 0.13 * math.sin(5.1 * q + r); turtle(w, a, r + 32 * math.sin(3.7 * q + r), k, 2.7 if (r, q) == (745, 4) else 0.28 * math.sin(2.9 * q + r), 1.9 * q + r)
        n += 1


def beach(w):
    for ring_ in range(9):                                                 # sand, with a slope to it, and foam at the edge
        r = 500 + 68 * ring_; k = int(math.tau * r / 82)
        for q in range(k):
            a = (q + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(a), math.sin(a), 0); wv = 34 * math.sin(6 * a) + 20 * math.sin(11 * a + 1); foam = r + wv > 985; p = o * r + Z * (82 - 0.00032 * (r - 480) ** 2 - 30 * foam); w.part = "foam" if foam else "sand"
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(Z + o * 0.2), at(-math.sin(a), math.cos(a), 0), (56, 13, math.tau * r / k * 0.86), (W.BLUE if (q + ring_) % 3 == 0 else FOAM) if foam else (W.BLUE if (q * 3 + ring_ * 5) % 11 == 0 else SAND))
    for ring_ in range(4):                                                 # and the hole
        for q in range(36):
            a = (q + 0.5 * (ring_ % 2)) / 36 * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "hole"
            if (q + 3 * ring_) % 9:
                w.plate(o * 488 + Z * (20 - 82 * ring_), o, Z, (72, 14, 68), W.BLUE if (q + ring_) % 5 == 0 else SAND)


def build(w):
    hatch(w)
    beach(w)
    B.first(w, "head", "eye", "shell", "arm", "track", "foam", "sand", "hole")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "near": {"pos": at(-520, 560, 960).tolist(), "target": at(-430, 470, 150).tolist(), "fov": 84},
    "wrong": {"pos": at(420, -820, 900).tolist(), "target": at(380, -560, 120).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Tern", "Time"), ("Isopod", "Charge"), ("Gull", "Space"))]
HIVES = []
