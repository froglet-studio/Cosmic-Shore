"""A fox in the air over the core, coming down head first into the snow, and a mouse underneath with other plans.

He likes to face north east.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foxdive"
SEED = 1394
NAME = "He Does Better Facing North East"
DESCRIPTION = "There's three feet of snow and there's a mouse under it, going along a corridor. He can't see it. He heard it, he stood there with his head going one way and then the other for about a minute, and now he's gone straight up in the air like something coming out of a toaster. He'll go in up to the tail. He gets one time in five, mostly, but if he's pointing north east it's nearly three in four, and nobody knows why, he may have a compass in him somewhere. He's never mentioned it. The mouse has heard something too. It heard nothing, very suddenly, where there had been a fox. It has turned left. That's north west, if you're keeping count."
SUBJECT = "A red fox mousing, diving head first into snow after a vole."
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Hares", "cytoplasm": ("Advent", "even"), "sky": "Hadathought"}
ORIGIN = {
    "maker": "living foxes, and snow with corridors in it",
    "today": "a creature that jumps on a sound",
    "needs": "a white field with somebody living in the bottom of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, MOUSE, FOX = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def fox(w):
    P = curve([at(-420, 660, -30), at(-160, 780, -10), at(140, 790, 10), at(410, 680, 30), at(610, 480, 50)], 640, 960, 26); n = len(P)
    tube_(w, P, [(0, 112), (0.25, 128), (0.55, 118), (0.8, 134), (1, 104)], "fox", 37, 14, lambda t, f, i, q: SNOW if abs(f) > 2.2 else W.BLUE if i % 6 == 5 else FOX)
    N = curve([P[-1], at(700, 330, 70), at(730, 200, 90)], 600, 960, 25); tube_(w, N, [(0, 108), (1, 82)], "neck", 32, 15, lambda t, f, i, q: SNOW if abs(f) > 2.0 else W.BLUE if i % 5 == 4 else FOX, X)
    c = at(738, 110, 100); f = W.unit(at(-0.10, -0.98, 0.10)); s = Z; u = W.unit(np.cross(f, s)); u = u if u @ X > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (112, 96, 112), 104, (32, 18, 32), lambda i, d: SNOW if d[1] < -0.35 else W.BLUE if i % 9 == 0 else FOX)
    w.part = "nose"; w.rod([hold(c + f * (112 + 23 * i) - u * 10, 474, 1140) for i in range(8)], 74, 62, 22, lambda i, *_: MOUSE if i == 7 else SNOW if i % 3 == 2 else FOX, taper=lambda t: 1.2 - 0.75 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.80 + u * 0.35 + f * 0.5) * 114; o = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), o, f, (30, 22, 48), SNOW); w.plate(hold(e + o * 21, 474, 1145), o, f, (15, 16, 30), W.BLUE)
        for h in range(7):
            w.part = "ear"; w.plate(hold(c + s * m * (64 + 5 * h) + u * (84 + 20 * h) - f * (34 + 13 * h), 474, 1140), W.unit(s * m + f * 0.6), u, (92 - 12 * h, 17, 23), MOUSE if h > 4 else W.BLUE if h == 1 else FOX)
        A = curve([P[-3] + Z * m * 66, at(560, 300, 160 * m), at(600, 120, 170 * m), at(560, -60, 150 * m)], 520, 1000, 25); tube_(w, A, [(0, 66), (0.5, 40), (1, 34)], "arm", 26, 16, lambda t, f_, i, q: MOUSE if t > 0.45 else W.BLUE if i % 5 == 4 else FOX, X)
        L = curve([P[2] + Z * m * 70, at(-520, 540, 120 * m), at(-690, 480, 130 * m), at(-830, 560, 120 * m), at(-960, 480, 110 * m)], 560, 1105, 25); tube_(w, L, [(0, 88), (0.4, 50), (1, 34)], "leg", 27, 16, lambda t, f_, i, q: MOUSE if t > 0.55 else W.BLUE if i % 5 == 4 else FOX, Y)
    T = curve([P[0] + at(-30, 20, 0), at(-560, 820, -40), at(-740, 760, -70), at(-900, 620, -90)], 640, 1040, 26); tube_(w, T, [(0, 46), (0.3, 88), (0.65, 104), (1, 32)], "tail", 34, 15, lambda t, f, i, q: SNOW if t > 0.76 else W.BLUE if i % 5 == 4 else FOX)


def snow(w):
    top = lambda x, z: -470 - 0.00017 * (x * x + z * z) + 16 * math.sin(0.008 * x) + 60 * math.exp(-((x - 740) ** 2 + (z - 100) ** 2) / 26000)
    for i in range(-15, 16):
        for j in range(-14, 15):
            x, z = 70 * i + 35 * (j % 2), 70 * j; p = at(x, top(x, z), z); cut = z > 40 and x < 420; w.part = "snow"
            if 520 < np.linalg.norm(p) < 1112 and not cut:
                w.plate(p, Y, X, (64, 6.5, 64), W.BLUE if (i * 2 + j) % 8 == 0 else SNOW)
    for h in range(6):                                                     # and a slice through it, so that you can see
        for i in range(-14, 7):
            p = at(68 * i, -510 - 62 * h, 30 - 14 * h); w.part = "slice"
            if 520 < np.linalg.norm(p) < 1112 and h not in (2,) and not (h > 2 and i % 5 == 0):
                w.plate(p, Z, X, (62, 10, 55), W.BLUE if h == 0 and i % 2 else SNOW)
    c = at(-60, -650, 110); f = W.unit(at(-0.96, 0.05, 0.28)); tube_(w, curve([c - f * 90, c, c + f * 70], 480, 1000, 23), [(0, 48), (0.5, 62), (1, 44)], "mouse", 25, 17, lambda t, f_, i, q: W.BLUE if i % 4 == 3 else MOUSE); s = np.cross(Y, f)
    w.part = "mouse"; w.rod([c + f * (100 + 22 * i) for i in range(4)], 54, 48, 21, lambda i, *_: FOX if i == 3 else MOUSE, taper=lambda t: 1.1 - 0.7 * t); w.rod([c - f * (110 + 23 * i) + Y * 7 * math.sin(i) for i in range(9)], 14, 14, 22, FOX)
    for m in (-1, 1):
        w.part = "mouse ear"; w.plate(c + f * 78 + Y * 62 + s * m * 34, W.unit(f + s * m * 0.4), Y, (44, 17, 44), FOX); w.part = "mouse eye"; w.plate(c + f * 118 + Y * 20 + s * m * 34, W.unit(s * m + f * 0.5), Y, (17, 17, 17), W.BLUE)
    for q in range(12):                                                    # roots, and a store
        w.part = "seed"; w.plate(at(-420 - 26 * (q % 4), -700 + 25 * (q // 4), 120 + 13 * (q % 2)), Z, Y, (21, 18, 21), FOX if q % 3 else W.BLUE)
    for q in range(9):                                                     # grass that's had enough
        a = 2.2 + 0.42 * q; r = 760 + 90 * math.sin(3 * q); x, z = r * math.cos(a), -abs(r * math.sin(a)) * 0.8 - 60; w.part = "stalk"; w.rod([v for v in [at(x + 0.9 * i * i, top(x, z) + 24 + 24 * i, z) for i in range(8)] if 500 < np.linalg.norm(v) < 1112], 16, 16, 23, lambda i, *_: SNOW if i == 7 else MOUSE)


def build(w):
    fox(w)
    snow(w)
    B.first(w, "eye", "nose", "ear", "head", "neck", "arm", "leg", "fox", "tail", "mouse eye", "mouse ear", "mouse", "seed", "snow", "slice", "stalk")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 80, 1040).tolist(), "target": at(720, 60, 90).tolist(), "fov": 80},
    "mouse": {"pos": at(-120, -560, 1000).tolist(), "target": at(-120, -630, 100).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Rootvole", "Time"), ("Hare", "Charge"), ("Mouse", "Space"))]
HIVES = []
