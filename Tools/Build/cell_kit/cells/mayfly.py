"""A mayfly on the evening it has been waiting for, with the core between its wings.

It was two years at the bottom of a river. It has got until about nine.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mayfly"
SEED = 1217
NAME = "It Had Plans for Tomorrow"
DESCRIPTION = "It has no mouth, because it was never going to need one. It came up through the water this afternoon and put on wings, and then, because it is the only insect that does this, it changed its mind about them and put on a better pair. There are about four thousand others here and they are all dancing, and it is the best evening any of them has ever had. Come up from the river, in between the wings, go round the core, over the enormous eyes, and away along one of the three long tails."
PARTS = {"nucleus": "Paddlefaster", "membrane": "Runningout", "cytoplasm": ("Waiting", "even"), "sky": "Theywillallwantone"}
ORIGIN = {
    "maker": "living mayflies over a river at dusk",
    "today": "a creature lives until something eats it",
    "needs": "a creature that has one evening and dances all of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIVER, VEIN, WING = W.TEAMS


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


def wings(w):
    """Two tall sails, held up, drawn as their veins with a pane here and there."""
    for m in (-1, 1):
        root = at(m * 250, -520, 160)

        def pt(u, v, m=m):                                                 # u along the wing, v from the front edge to the back one
            a = math.radians(40 + 62 * v); L = (1420 - 640 * v ** 1.2) * u
            p = root + at(m * math.cos(a) * L * 0.92, math.sin(a) * L, -120 * v * u - 40 + 160 * u * (1 - v))
            return p
        for i in range(10):                                                # long veins
            v = i / 9; runs = [[]]                                         # broken where the core is in the way
            for q in (pt(u, v) for u in np.linspace(0.06, 1, 80)):
                if 486 < np.linalg.norm(q) < 1128:
                    runs[-1].append(q)
                elif runs[-1]:
                    runs.append([])
            for R in runs:
                if len(R) < 6:
                    continue
                w.part = "edge" if i in (0, 9) else "long vein"
                w.rod(W.resample(R, 38), 32 if i == 0 else 22, 26, 34, lambda j, *_, i=i: W.BLUE if j % 7 == 6 else VEIN if i in (0, 9) else WING)
        for k in range(1, 24):                                             # and short ones across
            u = k / 23
            for i in range(9):
                if (i * 3 + k * 5) % 4 == 0:
                    continue
                a, b = pt(u, (i + 0.14) / 9), pt(u, (i + 0.86) / 9); c = (a + b) / 2; L = np.linalg.norm(b - a)
                if not 490 < np.linalg.norm(c) < 1120 or L < 22:
                    continue
                g = W.unit(b - a); n = W.unit(np.cross(g, pt(min(1, u + 0.02), i / 9 + 0.05) - pt(u - 0.02, i / 9 + 0.05)))
                w.part = "pane" if (i + 2 * k) % 9 == 0 else "cross vein"
                w.plate(c, n, g, (34 if w.part == "pane" else 15, 16, L * 0.80), VEIN if w.part == "pane" else WING)


def fly(w):
    P = curve([at(0, -520, 420), at(0, -600, 280), at(0, -640, 40), at(0, -640, -240), at(0, -580, -500), at(0, -470, -720)], 530, 960, 34)
    r = [(0, 100), (0.2, 146), (0.4, 112), (0.7, 84), (1, 46)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 38, 22, lambda s, f, i, q: ("body", W.BLUE if i % 3 == 2 else VEIN))
    for k in (-1, 0, 1):                                                   # three tails, longer than the rest of it
        Q = curve([P[-1], at(240 * k, -420, -860), at(620 * k, -160, -860 + 60 * abs(k)), at(930 * k, 40 + 500 * (1 - abs(k)), -500 + 60 * abs(k)), at(1050 * k, 130 + 850 * (1 - abs(k)), -160)], 560, 1118, 36)
        w.part = "tail"
        w.rod(Q, 24, 22, 32, lambda j, *_: W.BLUE if j % 4 == 3 else WING)
    c = at(0, -470, 560); w.part = "head"
    ball(w, c, (X, Y, Z), (112, 80, 90), 80, (34, 22, 34), lambda q, d: W.BLUE if q % 8 == 0 else VEIN)
    for m in (-1, 1):
        t = c + at(m * 84, 96, 10); A = W.unit(at(m * 0.45, 1, 0.12)); S = W.unit(np.cross(A, Z)); U = np.cross(S, A)
        for j in range(4):                                                 # a second pair of eyes, stood on the first like two cakes
            rad = (58, 66, 82, 92)[j]; n = int(math.tau * rad / 33)
            for q in range(n):
                a = (q + 0.5 * (j % 2)) / n * math.tau; o = S * math.cos(a) + U * math.sin(a); w.part = "turban"
                w.plate(hold(t + A * 32 * j + o * rad, 486, 1130), o, A, (30, 24, 29), W.BLUE if j == 0 else WING)
        for q, (x, z) in enumerate(((0, 0), (46, 0), (-46, 0), (0, 46), (0, -46), (34, 34), (-34, 34), (34, -34), (-34, -34))):
            w.part = "turban"
            w.plate(hold(t + A * 124 + S * x + U * z, 486, 1130), A, S, (30, 22, 30), WING)
        w.part = "eye"
        ball(w, c + at(m * 118, 0, 40), (X, Y, Z), (46, 50, 46), 24, (28, 24, 28), RIVER, keep=lambda d, m=m: d[0] * m > -0.2)
        Q = curve([c + at(m * 60, -40, 60), at(m * 300, -640, 600), at(m * 520, -600, 560), at(m * 680, -400, 520), at(m * 740, -180, 500)], 520, 1000, 32)   # front legs, held out
        w.part = "leg"
        w.rod(Q, 28, 26, 28, lambda j, *_: W.BLUE if j % 4 == 3 else VEIN)


def others(w):
    """Some of the four thousand."""
    for q in range(15):
        a = q * W.GOLDEN; y = -0.62 + 1.34 * ((q * 0.7549) % 1); r = math.sqrt(1 - y * y); d = at(math.cos(a) * r, y, math.sin(a) * r)
        if d @ Z > 0.45:
            continue
        c = d * 1010; F = W.unit(at(math.sin(q), 0.6, math.cos(q))); F = W.unit(F - d * (F @ d) * 0.8); S = W.unit(np.cross(d, F)); w.part = "small body"
        w.rod([hold(c + F * 32 * j, 500, 1125) for j in range(-2, 3)], 28, 28, 29, VEIN)
        for m in (-1, 1):
            g = W.unit(S * m + F * 0.4 - d * 0.5); w.part = "small wing"
            for j in range(3):
                w.plate(hold(c + F * 26 + g * (34 + 36 * j), 500, 1130), W.unit(np.cross(g, F)), g, ((30, 50, 42)[j], 18, 33), W.BLUE if j == 0 else WING)
        for m in (-1, 0, 1):
            w.part = "small tail"
            w.rod([hold(c - F * (90 + 30 * j) + S * m * 12 * j, 500, 1130) for j in range(4)], 12, 12, 27, WING)
    for q, d in enumerate(W.fibonacci(2700)):                              # the river, going past
        if d @ Y > -0.74:
            continue
        k = math.sin(15 * (d @ Z) + 1.6 * math.sin(4 * (d @ X)))
        if k < -0.55:
            continue
        w.part = "river"
        w.plate(d * (1102 + 14 * k), -d, W.unit(np.cross(d, Z)), (50, 40, 66), W.BLUE if k > 0.86 else RIVER)


def build(w):
    fly(w)
    wings(w)
    others(w)
    B.first(w, "turban", "eye", "head", "leg", "body", "edge", "long vein", "tail", "cross vein", "pane", "small body", "small wing", "small tail", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, -120, 1090).tolist(), "target": at(0, -420, 560).tolist(), "fov": 96},
    "wing": {"pos": at(-760, -300, 700).tolist(), "target": at(-420, 120, 60).tolist(), "fov": 110},
    "behind": {"pos": at(240, 560, -740).tolist(), "target": at(0, 60, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mayfly", "Mass"), ("Krill", "Charge"), ("Flittermouse", "Time"), ("Minnow", "Space"))]
HIVES = []
