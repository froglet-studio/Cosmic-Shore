"""Two damselflies holding on to each other, and what they make is a heart, with the core in it.

It isn't meant to be one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "damselfly"
SEED = 1349
NAME = "It Only Looks Like a Heart to Us"
DESCRIPTION = "He holds her by the back of the neck, with the end of his tail, which has a special pair of tongs on it for that. Then she curls the end of hers all the way round to the front of him. There isn't any other way of doing it, for a damselfly. It takes about twenty minutes, and they can fly like that if they've got to, with eight wings going, not very well. It isn't a present for anybody. They don't know what shape they are. A person came along the river who had been having a bad week, and looked, and went and sat down on the bank for a bit, and then went home and rang somebody up."
SUBJECT = "Two banded demoiselle damselflies mating in the wheel position, which makes the shape of a heart."
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Nearlyhadit", "cytoplasm": ("Reedbed", "streams"), "sky": "Hecameoverfaint"}
ORIGIN = {
    "maker": "living damselflies, and a river with reeds",
    "today": "two creatures that fly as one while they're joined",
    "needs": "a shape that is only there when two creatures meet",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, HER, HIM = W.TEAMS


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


def one(w, P, W_, C, part, rings):
    n = len(P); b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 27, 17, lambda t, f, i, q: (part, W.BLUE if i % rings == rings - 1 else C)); return b


def front(w, c, f, C, part):
    """Its head and shoulders: two round eyes a long way apart, legs, and four wings on stalks."""
    s = np.cross(Z, f)
    for i in range(9):                                                     # shoulders
        r = [46, 62, 74, 80, 80, 74, 64, 52, 42][i]; n = max(8, int(math.tau * r / 29))
        for q in range(n):
            t = q / n * math.tau; o = Z * math.cos(t) + s * math.sin(t); w.part = part
            w.plate(hold(c - f * (30 + 24 * i) + o * r, 474, 1135), o, f, (math.tau * r / n * 0.88, 19, 21), W.BLUE if q % 4 == 0 else C)
    for m in (-1, 1):
        w.part = "eye"; ball(w, hold(c + f * 46 + s * 78 * m, 520, 1090), (Z, s, f), (46, 46, 46), 34, (25, 21, 25), lambda i, d: W.BLUE if i % 6 == 0 else WING)
        w.part = part; w.rod([hold(c + f * 46 + s * m * (-34 + 24 * i), 474, 1130) for i in range(3)], 40, 34, 22, C)
        for k in range(3):
            w.part = "leg"; w.rod([hold(c - f * (30 + 40 * k) + s * m * (92 + 20 * i) + f * (18 * i - 3 * i * i) * (1 - 0.6 * k), 474, 1130) for i in range(6)], 15, 15, 21, lambda i, *_, C=C: W.BLUE if i == 5 else C)


def wing(w, root, d, L, wide):
    """A wing on a stalk, with its dark band across it, flat to you."""
    s = np.cross(Z, d)
    for i in range(int(L / 31)):
        t = (i + 0.5) / int(L / 31); h = wide * (0.16 + 0.84 * math.sin(math.pi * min(1, t ** 0.8)) ** 0.7) * (0.3 if t < 0.14 else 1); k = max(1, int(2 * h / 30))
        for j in range(k):
            p = root + d * 31 * (i + 0.5) + s * (-h + 2 * h * (j + 0.5) / k) + Z * 24 * math.sin(math.pi * t); w.part = "wing"
            if 480 < np.linalg.norm(p) < 1130 and (0.42 < t < 0.78 or j in (0, k - 1) or (i + j) % 3 == 0 or t < 0.14):
                w.plate(p, Z, d, (2 * h / k * 0.88, 17, 28), WING if 0.42 < t < 0.78 else W.BLUE)


def pair(w):
    M = curve([at(-560, 640, 60), at(-400, 780, 60), at(-210, 800, 60), at(0, 610, 60), at(210, 800, 60), at(430, 800, 60), at(640, 610, 60), at(700, 300, 60), at(600, -80, 60), at(420, -400, 60)], 540, 1080, 26)
    F = curve([at(60, -800, 60), at(-140, -740, 60), at(-400, -500, 60), at(-600, -160, 60), at(-720, 180, 60), at(-690, 430, 60)], 540, 1080, 26)
    one(w, M, [(0, 40), (0.06, 30), (0.9, 30), (0.97, 40), (1, 34)], HIM, "him", 6); one(w, F, [(0, 40), (0.1, 32), (0.86, 34), (1, 42)], HER, "her", 6)
    a = at(-670, 670, 60); f = W.unit(at(-0.70, 0.62, 0)); front(w, a + f * 100, f, HIM, "him")
    g = W.unit(at(0.55, 0.62, 0)); c = at(300, -550, 60); front(w, c, g, HER, "her")
    for d, L, h in ((at(-0.98, 0.10, 0), 400, 100), (at(-0.80, -0.55, 0), 380, 92)):
        wing(w, at(-700, 560, 110), W.unit(d), L, h)
    for d, L, h in ((at(0.12, 1.0, 0), 330, 88), (at(0.45, 0.88, 0), 360, 92)):
        wing(w, at(-560, 740, -30), W.unit(d), L, h)
    for d, L, h in ((at(1.0, -0.05, 0), 560, 112), (at(0.80, -0.60, 0), 540, 104), (at(0.30, -0.95, 0), 380, 84), (at(-0.25, -0.97, 0), 320, 80)):
        wing(w, at(250, -660, 110 if d @ X > 0.5 else -20), W.unit(d), L, h)


def river(w):
    for q in range(15):                                                    # reeds, both banks
        m = 1 if q % 2 else -1; x = m * (820 + 21 * (q % 7)); z = -640 + 34 * q; P = [at(x - m * 0.10 * i * i, -640 + 30 * i, z) for i in range(30 + 4 * (q % 4))]; P = [v for v in P if 620 < np.linalg.norm(v) < 1120]; w.part = "reed"
        if len(P) > 4 and z < 40:
            w.rod(P, 22, 13, 29, lambda i, *_: W.BLUE if i % 3 else HER)
    for i in range(-12, 13):
        for j in range(-12, 8):
            p = at(82 * i + 41 * (j % 2), -1000 + 10 * math.sin(i + 0.7 * j), 78 * j); w.part = "water"
            if np.linalg.norm(p) < 1122 and (i + 2 * j) % 5:
                w.plate(p, Y, X, (70, 14, 40), W.BLUE if (i + j) % 3 == 0 else WING)


def build(w):
    pair(w)
    river(w)
    B.first(w, "eye", "her", "him", "leg", "wing", "reed", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "him": {"pos": at(-760, 860, 860).tolist(), "target": at(-640, 660, 60).tolist(), "fov": 80},
    "her": {"pos": at(620, -560, 900).tolist(), "target": at(320, -560, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Mayfly", "Time"), ("Dragonfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
