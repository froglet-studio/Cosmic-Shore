"""A mongoose and a cobra, nose to nose over the core.

One of them has been bitten before.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mongoose"
SEED = 1352
NAME = "It Isn't Brave, It's Just Quicker"
DESCRIPTION = "The snake has a hood, and a stare, and enough poison for an elephant. The mongoose has got a tail that it fluffs up so there's more of it to miss. People say that the mongoose has a special herb that it goes off and eats. It hasn't. It has a very fast think. It goes in, and it's gone, and the snake has bitten the place where it was, and every time it does that it is a little bit more tired. This can go on for an hour. They both know how it ends if nobody slips. The snake would honestly rather go home. It was here first, it was only lying on the path."
SUBJECT = "An Indian grey mongoose fighting a cobra with its hood spread."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Snakesladders", "cytoplasm": ("Oakfall", "even"), "sky": "Pagodas"}
ORIGIN = {
    "maker": "living mongooses, and a cobra that would rather not",
    "today": "a fight that's all about being somewhere else in time",
    "needs": "two creatures that go round each other for an hour",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOOD, SNAKE, FUR = W.TEAMS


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
    P = curve([at(-60, -760, 240), at(-460, -760, 60), at(-640, -800, -260), at(-880, -560, -160), at(-900, -200, 60), at(-730, 80, 140), at(-690, 360, 130), at(-560, 640, 130), at(-380, 760, 160)], 600, 1070, 28); n = len(P)
    W_ = [(0, 26), (0.25, 82), (0.5, 100), (0.72, 84), (1, 62)]; b = B.Body(B.path(P), W_, W_, back=at(-1, 0, 0)); skin(w, b, n, 32, 14, lambda t, f, i, q: ("snake", W.BLUE if i % 5 == 4 else HOOD if i % 10 in (0, 1) else SNAKE))
    for i in range(17):                                                    # the hood, spread flat to you
        t = 0.70 + 0.27 * i / 16; j0 = min(n - 2, int(t * (n - 1))); c = P[j0]; g = W.unit(P[j0 + 1] - P[j0]); s = np.cross(Z, g); hw = 60 + 165 * math.sin(math.pi * (i + 0.8) / 18) ** 0.8; k = int(2 * hw / 33)
        for j in range(k + 1):
            y = -hw + 2 * hw * j / k; p = c + s * y + Z * (74 - 0.0010 * y * y); w.part = "hood"
            if 480 < np.linalg.norm(p) < 1130:
                w.plate(p, W.unit(Z + s * y * 0.002), g, (29, 17, 27), W.BLUE if j in (0, k) else SNAKE if (abs(abs(y) - 95) < 24 and 6 < i < 11) else HOOD)
    c = P[-1] + at(56, 6, 26); f = W.unit(at(0.96, -0.12, 0.25)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (74, 56, 104), 80, (28, 21, 28), lambda i, d: W.BLUE if i % 8 == 0 else SNAKE)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + s * m * 70 + u * 26 + f * 34, 474, 1140), W.unit(s * m + u * 0.4), f, (26, 24, 26), HOOD)
        w.part = "tongue"; w.rod([hold(c + f * (118 + 21 * i) + s * m * max(0, i - 2) * 11 - u * 8, 474, 1140) for i in range(5)], 13, 13, 21, HOOD)


def mongoose(w):
    """Up on its back legs, with every hair on end."""
    P = curve([at(700, -640, 60), at(800, -380, 40), at(800, -60, 50), at(730, 250, 80), at(610, 530, 110), at(480, 700, 140)], 600, 1040, 26); n = len(P); W_ = [(0, 130), (0.25, 160), (0.55, 128), (0.8, 98), (1, 84)]
    b = B.Body(B.path(P), W_, W_, back=X); skin(w, b, n, 34, 14, lambda t, f, i, q: ("body", W.BLUE if i % 4 == 3 else FUR))
    for i in range(150):                                                   # hackles
        t = 0.05 + 0.86 * ((i * 0.618) % 1); fi = 2.6 * (((i * 0.7549) % 1) * 2 - 1); q0 = b.at(t, fi, 10); o = W.unit(q0 - P[int(t * (n - 1))]); g = W.unit(P[int(t * (n - 1))] - P[min(n - 1, int(t * (n - 1)) + 1)]); d = W.unit(o + g * 0.7); w.part = "hackle"
        if o @ X > -0.35:
            w.rod([hold(q0 + d * (10 + 23 * j), 474, 1140) for j in range(2)], 19, 14, 22, lambda j, *_: W.BLUE if j else FUR)
    c = P[-1] + at(-50, 22, 24); f = W.unit(at(-0.98, 0.02, 0.18)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (84, 78, 104), 110, (28, 21, 28), lambda i, d: W.BLUE if i % 9 == 0 else FUR)
    for i in range(4):
        w.part = "nose"
        for m in (-1, 1):
            w.plate(hold(c + f * (104 + 23 * i) + s * m * (28 - 5 * i) - u * 8, 474, 1140), W.unit(s * m + u * 0.5), f, (56 - 8 * i, 26, 21), HOOD if i == 3 else FUR)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + s * m * 80 + u * 26 + f * 42, 474, 1140), W.unit(s * m + f * 0.3), f, (28, 26, 28), HOOD)
        w.part = "ear"; w.plate(hold(c + s * m * 70 + u * 62 - f * 30, 474, 1140), W.unit(f + s * m), u, (42, 22, 36), FUR)
        A = W.resample(np.array([at(660, 360, 110 + 70 * m), at(530, 300 - 40 * m, 190 + 70 * m), at(470, 400 - 60 * m, 230 + 50 * m)]), 23); w.part = "paw"
        w.rod([hold(v, 474, 1130) for v in A], 42, 38, 22, lambda i, *_, L=len(A): W.BLUE if i > L - 3 else FUR)
        G = W.resample(np.array([at(720, -560, 60 + 110 * m), at(610, -720, 90 + 130 * m), at(500, -830, 120 + 130 * m)]), 24); w.part = "paw"
        w.rod([hold(v, 474, 1130) for v in G], 62, 50, 23, lambda i, *_, L=len(G): W.BLUE if i > L - 3 else FUR)
    T = curve([at(770, -650, 10), at(960, -470, -120), at(1000, -100, -220), at(940, 260, -260)], 640, 1060, 27)
    for i, v in enumerate(T):                                              # and a tail like a bottle brush
        g = W.unit(T[min(len(T) - 1, i + 1)] - T[max(0, i - 1)]); a = W.unit(np.cross(g, Z)); b_ = np.cross(g, a); R = 26 + 66 * math.sin(math.pi * min(1, (i + 2) / (len(T) + 1))) ** 0.7
        for q in range(9):
            t = (q + 0.5 * (i % 2)) / 9 * math.tau; o = a * math.cos(t) + b_ * math.sin(t); w.part = "tail"
            w.plate(hold(v + o * R, 474, 1135), W.unit(np.cross(o, g)), W.unit(o - g * 0.5), (18, 15, 52), W.BLUE if (i + q) % 4 == 0 else FUR)


def path(w):
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i, 78 * j; p = at(x, -905 + 16 * math.sin(0.9 * i + 0.6 * j), z); w.part = "path"
            if np.linalg.norm(p) < 1122:
                w.plate(p, Y, X, (66, 16, 66), W.BLUE if (i * 3 + j * 5) % 7 == 0 else HOOD if abs(z + 0.5 * x) > 260 else SNAKE)
    for q in range(26):                                                    # dry grass along the edges
        x = -780 + 62 * q; z = (-0.5 * x + (300 if q % 2 else -340)); L = 6 + q % 5; w.part = "grass"
        for k in range(3):
            Q = [at(x + 18 * k + (k - 1) * 3 * i * i * 0.4, -880 + 27 * i, z) for i in range(L)]; Q = [v for v in Q if 480 < np.linalg.norm(v) < 1120]
            if len(Q) > 3:
                w.rod(Q, 14, 14, 26, lambda i, *_: W.BLUE if i % 3 == 2 else HOOD)


def build(w):
    snake(w)
    mongoose(w)
    path(w)
    B.first(w, "eye", "tongue", "nose", "ear", "head", "paw", "hood", "hackle", "body", "snake", "tail", "grass", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "noses": {"pos": at(60, 860, 900).tolist(), "target": at(40, 700, 150).tolist(), "fov": 80},
    "hood": {"pos": at(-900, 420, 860).tolist(), "target": at(-660, 420, 140).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Kestrel", "Space"))]
HIVES = []
