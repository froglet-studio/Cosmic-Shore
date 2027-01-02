"""A sage grouse in the middle of his dance, with the core for the middle of his chest.

It goes plop. He does it eight times a minute until June.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "sagegrouse"
SEED = 1209
NAME = "That Noise Is His Chest"
DESCRIPTION = "He has swallowed a great deal of air, and now he is letting it out through two bags in the front of his coat, and it goes plop. He has put on a white fur collar for it and stood every feather in his tail on end. There are twenty others out here doing the same thing in the dark before breakfast. The two ladies have seen him and they are discussing somebody else. Go in between the bags, round the core, up under his chin, over his head and out between two feathers of the tail."
PARTS = {"nucleus": "Accordion", "membrane": "Onlysomuch", "cytoplasm": ("Sweethearts", "layers"), "sky": "Longgrass"}
ORIGIN = {
    "maker": "a living sage grouse on his own patch of the plain",
    "today": "a creature calls with its throat",
    "needs": "a creature that plays its own chest like a drum",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAGE, COAT, BAG = W.TEAMS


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


def fan(w):
    """The tail: nineteen spikes."""
    c = at(0, -20, -40)
    for q in range(19):
        a = (q - 9) / 9 * 1.92; o = at(math.sin(a), math.cos(a), 0); L = 19 if q % 2 == 0 else 17
        for j in range(L):
            t = j / (L - 1); p = c + o * (500 + 32.5 * j) - Z * 90 * t
            if np.linalg.norm(p) > 1126:
                break
            wd = 92 * (1 - t) ** 0.55 + 18
            w.part = "tail"
            w.plate(p, Z, o, (wd, 24, 30), W.BLUE if j % 7 == 6 else COAT if 0.45 < t < 0.62 else BAG)


def chest(w):
    for m in (-1, 1):
        c = at(m * 640, -30, 150); A = W.unit(at(m * 0.72, 0.05, 0.70)); S = W.unit(np.cross(Y, A)); V = np.cross(A, S)
        w.part = "bag"
        ball(w, c, (S, V, A), (205, 262, 205), 300, (46, 24, 46), lambda q, d: W.BLUE if abs(abs(d[0]) - 0.42) < 0.07 else BAG, keep=lambda d, c=c, S=S, V=V, A=A: np.linalg.norm(c + S * d[0] * 205 + V * d[1] * 262 + A * d[2] * 205) > 486)
        n = 26
        for k in range(5):                                                 # white feathers round each bag
            for q in range(n):
                a = (q + 0.5 * (k % 2)) / n * math.tau; o = S * math.cos(a) + V * math.sin(a) * 1.12
                p = c - A * (70 + 34 * k) + o * (258 + 44 * k)
                if np.linalg.norm(p) < 486 or np.linalg.norm(p) > 1120:
                    continue
                w.part = "ruff"
                w.plate(p, W.unit(A + o * 0.5), W.unit(o - A * 0.4), (50 + 5 * k, 22, 56), W.BLUE if k == 4 and q % 2 else SAGE)
    P = curve([at(0, -560, 230), at(0, -640, 60), at(0, -560, -240), at(0, -380, -480), at(0, -60, -560)], 600, 900, 38)
    r = [(0, 190), (0.4, 300), (0.8, 260), (1, 130)]
    skin(w, B.Body(B.path(P), r, r, back=-Y), len(P), 50, 20, lambda s, f, i, q: ("body", W.BLUE if (i + q) % 5 == 0 else COAT))
    for m in (-1, 1):                                                      # wings held down and forward
        for e in range(6):
            Q = curve([at(m * (330 + 30 * e), -380 + 20 * e, -430), at(m * (640 + 26 * e), -420 - 10 * e, -260), at(m * (700 + 8 * e), -560 - 16 * e, 60 - 30 * e)], 600, 1090, 40)
            for j in range(len(Q) - 1):
                g = W.unit(Q[j + 1] - Q[j]); w.part = "wing"
                w.plate(hold(Q[j] - Z * 26 * e, 520, 1120), W.unit(np.cross(g, W.unit(Q[j]))), g, (44, 22, 36), W.BLUE if j % 5 == 4 else SAGE if e % 2 else COAT)
        Q = [hold(at(m * 210, -700 - 36 * i, 100 + 10 * i), 600, 1110) for i in range(9)]
        w.part = "leg"
        w.rod(Q, 62, 60, 34, lambda j, *_: W.BLUE if j % 3 == 2 else COAT)
        for e in (-1, 0, 1):
            w.part = "toe"
            w.rod([hold(at(m * 210 + e * 46 * j * 0.8, -985, 185 + 34 * j), 600, 1110) for j in range(1, 5)], 30, 28, 32, BAG)


def head(w):
    P = curve([at(0, 470, -120), at(0, 560, 60), at(0, 640, 200)], 520, 760, 34)
    r = [(0, 210), (0.6, 170), (1, 120)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 44, 20, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 3 else SAGE))
    c = at(0, 690, 290); w = Bigger(w, c, 1.30); F = W.unit(at(0.22, -0.18, 1)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
    w.part = "head"
    ball(w, c, (S, V, F), (124, 122, 152), 170, (36, 22, 36), lambda q, d: W.BLUE if abs(d[1] + 0.1) < 0.08 else SAGE, keep=lambda d: d[2] > -0.8)
    for m in (-1, 1):
        n_ = W.unit(S * m * 0.78 + F * 0.6); e = c + S * m * 96 + F * 84 + V * 34
        w.part = "eye"
        w.plate(hold(e + n_ * 34, 486, 1134), n_, V, (58, 30, 58), W.BLUE)
        w.part = "comb"                                                    # a yellow eyebrow
        u = W.unit(np.cross(n_, V))
        for q in range(-2, 3):
            w.plate(hold(e + n_ * 34 + V * (68 - 7 * q * q) + u * q * 34, 486, 1134), n_, u, (34, 32, 31), BAG)
        for j in range(5):                                                 # thin plumes at the back of the neck
            g = W.unit(at(m * (0.35 + 0.17 * j), 1, -0.25)); w.part = "plume"
            w.rod([hold(c + S * m * 70 - F * 110 + V * 60 + g * 40 * i, 486, 1130) for i in range(1, 8)], 14, 14, 38, lambda j_, *_: BAG if j_ == 6 else SAGE)
    w.part = "beak"
    for j in range(4):
        w.plate(hold(c + F * (150 + 26 * j) - V * (4 + 5 * j * j), 486, 1134), V, F, (74 - 17 * j, 46 - 8 * j, 25), BAG)


def hen(w, b, y):
    """Not looking."""
    F = W.unit(at(math.sin(y), 0, math.cos(y))); S = W.unit(np.cross(Y, F))
    rad = (92, 90, 142); w.part = "hen"
    ball(w, b, (S, Y, F), rad, 100, (38, 22, 38), lambda q, d: W.BLUE if q % 5 == 0 else COAT, keep=lambda d: np.linalg.norm(b + S * d[0] * 92 + Y * d[1] * 90 + F * d[2] * 142) < 1125)
    P = [b + F * (100 + 9 * i) + Y * (50 + 34 * i) for i in range(4)]
    skin(w, B.Body(B.path(P), [(0, 52), (1, 38)], [(0, 52), (1, 38)], back=-F), 4, 32, 22, lambda s, f, i, q: ("hen neck", W.BLUE if i == 2 else COAT))
    h = P[-1] + Y * 48 + F * 12
    ball(w, h, (S, Y, F), (46, 44, 56), 26, (28, 22, 28), COAT)
    for j in range(2):
        w.part = "hen beak"
        w.plate(h + F * (66 + 24 * j), Y, F, (30 - 10 * j, 24, 23), BAG)
    for j in range(5):
        w.part = "hen tail"
        w.plate(hold(b - F * (140 + 34 * j) + Y * (20 + 8 * j), 500, 1125), Y, F, (70 - 9 * j, 22, 32), COAT)


def plain(w):
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.86 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * (1112 + 8 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 30, 60), W.BLUE if q % 7 == 0 else SAGE)
    for q in range(26):                                                    # sagebrush
        a = 0.8 + q * 0.19 + (q % 2) * 0.05; r = 0.52 + 0.16 * ((q * 0.7549) % 1)
        d = W.unit(at(math.sin(a) * r, -math.sqrt(1 - r * r), math.cos(a) * r)); b = d * 1080
        for e in range(5):
            g = W.unit(at(math.cos(e * 1.26 + q) * 0.6, 1, math.sin(e * 1.26 + q) * 0.6))
            w.part = "brush"
            w.rod([hold(b + g * (30 + 34 * j), 600, 1130) for j in range(4)], 24, 22, 32, lambda j, *_: W.BLUE if j == 0 else SAGE)


def build(w):
    fan(w)
    chest(w)
    head(w)
    hen(w, at(-640, -640, 420), 2.6)
    hen(w, at(-420, -800, 520), -2.2)
    plain(w)
    B.first(w, "eye", "comb", "beak", "plume", "head", "neck", "bag", "ruff", "tail", "toe", "leg", "hen beak", "hen neck", "hen", "hen tail", "wing", "body", "brush", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 520, 1010).tolist(), "target": at(0, 480, 150).tolist(), "fov": 104},
    "hens": {"pos": at(-240, -420, 1080).tolist(), "target": at(-420, -560, 300).tolist(), "fov": 100},
    "behind": {"pos": at(640, 460, -800).tolist(), "target": at(0, 60, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Ladybird", "Charge"), ("Owl", "Time"), ("Fox", "Space"))]
HIVES = []
