"""A small bare tree in the middle of a car park with the core in its branches, and twenty-four wagtails in it, all being quiet.

There's six more on the trolleys. They can't decide.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wagtailtree"
SEED = 1563
NAME = "They Like It Next to the Trolleys"
DESCRIPTION = "There's a wood. It's just over there, it's got oaks in, it's been there since the Normans. And there's a tree outside the supermarket about as thick as your arm, with a bit of wire round it, between the trolleys and the disabled bays. And at four o'clock in December they start coming in. They come in one at a time, bouncing, and they land on the roof of somebody's car and run about on it, and then they all go up at once and they're in the tree. There's five hundred. It looks as if it's got its leaves back. It's two degrees warmer, it's the lights, and it's the bakery. And an owl won't come here, it doesn't like the tannoy. There's a woman with her bags who's been standing there for ten minutes. She's stopped looking for her keys. They've all gone quiet. And then one of them moves up a bit and they have to start again."
SUBJECT = "pied wagtails roosting together in a small tree in a supermarket car park in winter, Motacilla alba"
PARTS = {"nucleus": "Bonsai", "membrane": "Motorworks", "cytoplasm": ("Sundayclub", "even"), "sky": "Treehouses"}
ORIGIN = {
    "maker": "living wagtails, and a tree nobody asked",
    "today": "somebody who's stopped looking for their keys",
    "needs": "a supermarket car park in Leicester, at four o'clock",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, TREE, BIRD = W.TEAMS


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


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def tree(w):
    S = []; T = curve([at(0, -900, 0), at(-20, -760, -20), at(10, -640, -30), at(0, -540, -60)], 520, 960, 24); w.part = "trunk"; w.rod(list(T), 84, 60, 24, lambda i, *_: W.BLUE if i % 5 == 4 else TREE, taper=lambda t: 1.2 - 0.2 * t)
    for q in range(9):                                                     # about as thick as your arm
        a = q / 9 * math.tau + 0.17; K = [at(0, -560, -50)]
        for th, r in ((-52, 560), (-22, 600), (12, 640), (44, 690), (70, 760)):
            t = math.radians(th); e = a + 0.24 * math.sin(2.1 * th / 20 + q); K.append(at(r * math.cos(t) * math.cos(e), r * math.sin(t), r * math.cos(t) * math.sin(e)))
        C = curve(K, 530, 860, 27); w.part = "bough"; w.rod(list(C), 36, 27, 27, lambda i, *_: W.BLUE if i % 7 == 6 else TREE, taper=lambda t: 1.4 - 0.9 * t); S.append(C)
        for j in range(6):
            i0 = int(len(C) * (0.25 + 0.13 * j)); b = C[min(i0, len(C) - 2)]; o = W.unit(b); d = W.unit(o * 0.8 + W.unit(np.cross(o, Y)) * (0.8 if j % 2 else -0.8) + Y * 0.5); w.part = "twig"; V = [b + d * 30 * i + Y * 1.3 * i * i for i in range(1, 9)]; w.rod([v for v in V if np.linalg.norm(v) < 1095], 18, 17, 31, lambda i, *_: W.BLUE if i % 5 == 4 else TREE, taper=lambda t: 1.3 - 0.7 * t); S.append(V)
    return S


def wagtail(w, p, f, k):
    f = W.unit(at(f @ X, 0.0, f @ Z)); s = np.cross(Y, f); c = p + Y * k * 0.55
    P = curve([c - f * k * 0.45 + Y * k * 0.02, c, c + f * k * 0.36 + Y * k * 0.20], 520, 1090, 16); tube_(w, P, [(0, k * 0.16), (0.45, k * 0.33), (1, k * 0.24)], "wagtail", k * 0.19, 18, lambda t, g, i, q: W.BLUE if math.cos(g) < -0.25 else BIRD, Y)
    h = c + f * k * 0.52 + Y * k * 0.42; w.part = "wagtailhead"; ball(w, h, (s, Y, f), (k * 0.24, k * 0.23, k * 0.26), 34, (k * 0.16, 13, k * 0.16), lambda i, d: W.BLUE if abs(d[0]) > 0.45 and d[1] > -0.3 else BIRD); w.rod([h + f * k * (0.30 + 0.09 * i) for i in range(2)], 15, 14, k * 0.09, BIRD)
    w.part = "wagtailtail"; w.rod([v for v in [c - f * k * (0.52 + 0.17 * i) - Y * k * 0.05 * i for i in range(6)] if 500 < np.linalg.norm(v) < 1108], k * 0.17, 14, k * 0.16, lambda i, *_: W.BLUE if i == 5 else BIRD, normal=Y)


def carpark(w):
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(88 * i, -900, 88 * j); w.part = "park"
            if np.linalg.norm(p) < 1100 and math.hypot(i, j) > 1.0:
                w.plate(p, Y, X, (80, 14, 80), W.BLUE if i % 3 == 0 and abs(j) > 1 else PARK)
    for q in range(7):                                                     # between the trolleys and the disabled bays
        z = 330 - 74 * q; o = at(590, -790, z); w.part = "trolley"
        for y, r in ((0, 1.0), (70, 1.12), (130, 1.24)):
            K = [o + at(sx * 74 * r, y, sz * 62 * r) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
            for a, b in zip(K, K[1:]):
                L = b - a; w.plate((a + b) / 2, Y, L / np.linalg.norm(L), (14, 14, np.linalg.norm(L) * 0.84), W.BLUE if y == 130 else PARK)
        w.rod([o + at(-110, 150 + 0 * i, -56 + 28 * i) for i in range(5)], 20, 20, 27, TREE)


def build(w):
    S = tree(w)
    carpark(w)
    n = 0
    seat = []
    for q in range(400):
        C = S[(q * 7) % len(S)]; p = C[int(((q * 0.7549) % 1) * (len(C) - 1))]; o = W.unit(p)
        if p @ Y < -380 or not 580 < np.linalg.norm(p) < 960 or any(np.linalg.norm(p - v) < 215 for v in seat):
            continue
        seat.append(p); wagtail(w, p + Y * 18, W.unit(at(o @ Z, 0, -(o @ X)) * (1 if q % 2 else -1) + o * 0.4), 108); n += 1
        if n == 24:
            break
    for q in range(6):
        wagtail(w, at(590 + 20 * math.sin(q), -640, 320 - 88 * q), at(-1 if q % 2 else 1, 0, 0.5), 96)
    B.first(w, "wagtailhead", "wagtail", "wagtailtail", "trunk", "bough", "twig", "trolley", "park")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "birds": {"pos": at(-560, 520, 900).tolist(), "target": at(-380, 340, 300).tolist(), "fov": 82},
    "trolleys": {"pos": at(-120, -560, 980).tolist(), "target": at(420, -740, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Gull", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
