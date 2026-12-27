"""A giant ground sloth with both arms round an avocado, and the core is the avocado.

It was the only one who could swallow the stone.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "groundsloth"
SEED = 1347
NAME = "Somebody Had to Swallow the Stone"
DESCRIPTION = "There was a time when an avocado was nearly all stone, with a bit of green on it, and the tree had a plan. Somebody very large would come and eat the whole thing, in one, and walk about for a day, and then leave the stone a long way off with a good deal of manure. It was as big as an elephant and it stood up on its back legs and its tail and pulled the branch down. It went ten thousand years ago. Nobody told the tree. It goes on making them, every year, with a stone in the middle that is far too big for anybody, and it drops them on the ground, and it waits."
SUBJECT = "A giant ground sloth, Megatherium, eating an avocado and carrying its seed away."
PARTS = {"nucleus": "Husk", "membrane": "Sittinggiant", "cytoplasm": ("Windfalls", "even"), "sky": "Longnecks"}
ORIGIN = {
    "maker": "living ground sloths, of which there are none left",
    "today": "a plant whose seed only a giant can carry",
    "needs": "a plant that is still waiting for a creature that has gone",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FRUIT, CLAW, COAT = W.TEAMS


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


def sloth(w):
    P = curve([at(0, -860, -330), at(0, -560, -520), at(0, -180, -600), at(0, 220, -590), at(0, 530, -480), at(0, 700, -300)], 560, 1000, 27); n = len(P); W_ = [(0, 300), (0.25, 430), (0.55, 400), (0.82, 300), (1, 170)]
    b = B.Body(B.path(P), W_, [(s, r * 0.72) for s, r in W_], back=at(0, 0, -1)); skin(w, b, n, 54, 6, lambda s, f, i, q: ("body", W.BLUE if (i + (q % 3)) % 7 == 0 else COAT))
    c = at(0, 800, 120); f = W.unit(at(0, -0.42, 1)); u = W.unit(Y - f * (Y @ f)); w.part = "head"
    ball(w, c, (X, u, f), (185, 170, 210), 300, (36, 24, 36), lambda i, d: W.BLUE if i % 11 == 0 else COAT)
    for i in range(6):                                                     # a long soft nose
        r = [104, 100, 94, 86, 76, 60][i]
        for q in range(11):
            t = q / 11 * math.tau; o = X * math.cos(t) + u * math.sin(t) * 0.86; w.part = "nose"
            w.plate(hold(c + f * (200 + 29 * i) - u * 26 + o * r, 474, 1140), o, f, (math.tau * r / 11 * 0.88, 20, 26), W.BLUE if i == 3 else COAT if i < 2 else CLAW)
    for m in (-1, 1):
        w.part = "eye"
        for r, C in ((0, W.BLUE), (30, CLAW)):
            for q in range(1 if r == 0 else 7):
                t = q / 7 * math.tau; w.plate(hold(c + X * m * 128 + f * 150 + u * 62 + (X * math.cos(t) + u * math.sin(t)) * r + f * (22 if r == 0 else 6), 474, 1145), W.unit(f + X * m * 0.5), u, (26, 24, 26), C)
            w.plate(hold(c + f * 366 + X * m * 26 - u * 20, 474, 1145), f, u, (20, 22, 24), CLAW)
        w.part = "ear"; w.plate(hold(c + X * m * 196 + u * 70 - f * 30, 474, 1140), W.unit(X * m + f), u, (44, 26, 58), COAT)
        A = curve([at(m * 330, 560, -330), at(m * 640, 420, -160), at(m * 800, 90, 60), at(m * 690, -230, 260), at(m * 470, -350, 380)], 560, 1080, 28); k = len(A)
        V = [(0, 150), (0.4, 128), (0.75, 118), (1, 104)]; a = B.Body(B.path(A), V, V, back=at(m, 0, 0)); skin(w, a, k, 46, 7, lambda s, f_, i, q: ("arm", W.BLUE if i % 6 == 5 else COAT))
        for j in range(4):                                                 # claws as long as your arm
            q0 = A[-1] + Y * (76 - 50 * j) + Z * 40; w.part = "claw"
            w.rod([hold(q0 + at(-m * (26 + 27 * i), -0.9 * i * i, 34 + 13 * i - 2.0 * i * i), 452, 1130) for i in range(10)], 46, 40, 27, lambda i, *_: W.BLUE if i == 9 else CLAW, taper=lambda t: 1.25 - 0.85 * t)
        L = curve([at(m * 330, -640, -260), at(m * 600, -640, 40), at(m * 640, -800, 260), at(m * 560, -860, 420)], 560, 1080, 28); k = len(L); V = [(0, 190), (0.5, 150), (1, 110)]
        a = B.Body(B.path(L), V, V, back=Y); skin(w, a, k, 46, 7, lambda s, f_, i, q: ("leg", W.BLUE if i % 6 == 5 else COAT))
        for j in range(3):
            w.part = "claw"; w.rod([hold(L[-1] + at(m * (46 * (j - 1)), 26 - 4 * i, 70 + 25 * i), 474, 1130) for i in range(5)], 34, 28, 24, lambda i, *_: W.BLUE if i == 4 else CLAW, taper=lambda t: 1.2 - 0.7 * t)


def fruit(w):
    """Half of it is gone already, so you can see the stone."""
    for i in range(21):
        y = 560 - 56 * i; g = (560 - y) / 1120; R = 545 * math.sin(math.pi * min(1, max(0.02, g ** 0.80))) ** 0.62
        if R < 90:
            continue
        k = int(math.tau * R / 60)
        for q in range(k):
            t = q / k * math.tau; o = at(math.cos(t), 0, math.sin(t)); p = o * R + Y * y; w.part = "peel"
            if o @ Z > 0.10 or not 480 < np.linalg.norm(p) < 1120:
                continue
            w.plate(p, o, Y, (math.tau * R / k * 0.9, 20, 50), W.BLUE if (q + i) % 6 == 0 else FRUIT)
    for ring_ in range(3):                                                 # the cut face, a pear shape round the stone
        for q in range(60):
            t = (q + 0.5 * (ring_ % 2)) / 60 * math.tau; r = (482 + 48 * ring_) * (1 + 0.13 * max(0, math.sin(t)) ** 3); p = at(r * math.cos(t), r * math.sin(t), 62); w.part = "flesh"
            w.plate(hold(p, 474, 1125), Z, at(-math.sin(t), math.cos(t), 0), (42, 24, math.tau * r / 60 * 0.88), W.BLUE if ring_ == 2 and q % 2 else FRUIT)


def tree(w):
    for q in range(8):                                                     # the tree, still trying
        m = 1 if q % 2 else -1; P = curve([at(m * (1040 - 30 * q), 60 + 60 * q, -330 + 50 * q), at(m * (930 - 40 * q), 420 + 50 * q, -200 + 40 * q), at(m * (600 - 40 * q), 800 + 14 * q, -120 + 30 * q)], 620, 1105, 29); w.part = "branch"
        w.rod(P, 28, 26, 28, lambda i, *_: W.BLUE if i % 5 == 4 else CLAW)
        for i in range(2, len(P), 2):
            for s in (-1, 1):
                p = P[i] + at(0.3 * s, 0.5, 0.8 * s) * 52; w.part = "leaf"
                if np.linalg.norm(p) < 1125:
                    w.plate(p, W.unit(at(m * 0.4, 0.8, 0.5)), W.unit(at(m * 0.6, 0.2 * s, 0.7 * s)), (38, 15, 74), W.BLUE if i % 6 == 0 else FRUIT)
    for q in range(5):                                                     # and some that nobody came for
        w.part = "windfall"
        ball(w, at(-510 + 255 * q, -970 + 26 * abs(q - 2), 180 + 40 * (q % 2)), (X, Y, Z), (52, 66, 52), 26, (30, 24, 30), lambda i, d: W.BLUE if i % 7 == 0 else FRUIT)


def build(w):
    sloth(w)
    fruit(w)
    tree(w)
    B.first(w, "eye", "claw", "nose", "ear", "head", "flesh", "arm", "leg", "peel", "body", "windfall", "branch", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-360, 860, 1060).tolist(), "target": at(0, 740, 240).tolist(), "fov": 80},
    "claws": {"pos": at(560, -520, 1000).tolist(), "target": at(120, -300, 380).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Macaw", "Space"))]
HIVES = []
