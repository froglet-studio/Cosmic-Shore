"""A sidewinder crossing hot sand, over the core and not round it.

It is looking at you. That is not the way it is going.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sidewinder"
SEED = 1144
NAME = "That Is Not the Way It Is Going"
DESCRIPTION = "The sand is too hot to lie on, so it does not. It puts down two small pieces of itself and throws the rest over them, and then picks up the first two. It goes along like that, sideways, quite fast, looking at something else. It leaves a row of marks, all the same, none of them joined, and people have stood over those for some time. The core was in the way. Fly under the loops, along the marks to see where it has been, and look it in the horns."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Headinthesand", "cytoplasm": ("Drought", "layers"), "sky": "Oasis"}
ORIGIN = {
    "maker": "a living sidewinder on a dune",
    "today": "a creature goes the way it is pointing",
    "needs": "a creature that touches the ground in two places only, and goes off to one side",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNAKE, SAND, SADDLE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def ground(x, z):
    return -712 + 46 * math.sin(x * 0.0052 + 0.8 * math.sin(z * 0.004)) - 0.00004 * (x * x + z * z)


def dune(w):
    for i in range(-15, 16):
        for q in range(-11, 12):
            x, z = i * 72 + 36 * (q % 2), q * 86
            y = ground(x, z)
            if math.sqrt(x * x + y * y + z * z) > 1105:
                continue
            u = W.unit(at(72, ground(x + 72, z) - y, 0)); v = W.unit(at(0, ground(x, z + 86) - y, 86))
            w.part = "sand"
            w.plate(at(x, y, z), W.unit(np.cross(v, u)), v, (60, 13, 74), W.BLUE if q % 4 == 0 else SAND)


def marks(w):
    """One for each step, and every one of them a J."""
    for k in range(7):
        x0 = -820 + 215 * k
        for i in range(15):
            t = i / 14
            x = x0 + 150 * t - 60
            z = -470 + 900 * t
            if t < 0.12:
                x += 70 * (0.12 - t) / 0.12
            p = at(x, ground(x, z) + 40, z)
            if np.linalg.norm(p) > 1115 or np.linalg.norm(p) < 480:
                continue
            w.part = "mark"
            w.plate(p, Y, W.unit(at(150, 0, 900)), (50, 24, 52), W.BLUE)


def snake(w):
    P = [at(-330, -640, 380), at(-660, -590, 200), at(-960, -350, -60), at(-880, 330, -90), at(-470, 860, 40), at(20, 930, 130), at(420, 820, 60), at(760, 480, -60), at(900, 0, -20), at(880, -430, 120), at(700, -590, 330), at(460, -640, 480), at(120, -640, 560), at(-90, -500, 600)]

    C = []                                                                 # a smooth line through all of them
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    R = W.resample(np.array([hold(p, 610, 1000) for p in C]), 40)
    b = B.Body(B.path(R), [(0, 16), (0.12, 44), (0.35, 92), (0.7, 98), (0.92, 60), (1, 52)], [(0, 15), (0.12, 40), (0.35, 84), (0.7, 88), (0.92, 54), (1, 46)], back=Z)
    N = len(R)
    skin(w, b, N, 40, 15, lambda s, f, i, q: ("snake", (W.BLUE if i % 9 in (0, 6) else SADDLE) if (abs(f) < 1.65 and i % 9 < 7) else SNAKE))
    for i in range(8):                                                     # it has one of those, but it is a small one
        w.part = "rattle"
        g = W.unit(R[0] - R[1])
        w.plate(hold(R[0] + g * (18 + 26 * i), 520, 1134), g, Y, (52 - 3 * i, 20, 40 - 2 * i), W.BLUE if i % 2 else SADDLE)
    return R


def head(w, R):
    h = R[-1] + W.unit(R[-1] - R[-4]) * 40
    F = W.unit(at(0.42, 0.26, 0.86)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    h = hold(h, 700, 900)
    w.part = "head"
    for i in range(6):                                                     # flat, and three-cornered
        t = i / 5
        hw = 150 * (1 - 0.55 * t) * (0.75 if i == 0 else 1); hh = 62 * (1 - 0.35 * t)
        n = max(2, int(round(2 * hw / 44)))
        for q in range(n):
            v = (q + 0.5) / n * 2 - 1
            for u in (1, -1):
                w.plate(hold(h + F * (-70 + 40 * i) + S_ * v * hw + V * u * hh * (1 - 0.4 * v * v), 480, 1138), W.unit(V * u + S_ * v * 0.5), F, (2 * hw / n * 0.9, 24, 36), SNAKE if i < 5 else W.BLUE)
    for m in (-1, 1):
        c = h + S_ * m * 98 + V * 48 + F * 10
        w.part = "eye"
        w.plate(hold(c + S_ * m * 16, 480, 1140), W.unit(S_ * m + V * 0.4 + F * 0.4), V, (56, 28, 56), SADDLE)
        w.plate(hold(c + S_ * m * 38 + F * 12, 480, 1140), W.unit(S_ * m + V * 0.4 + F * 0.4), V, (18, 18, 44), W.BLUE)
        d = W.unit(V + S_ * m * 0.45 - F * 0.1)
        w.part = "horn"
        w.rod([hold(c + V * 26 + d * (14 + 32 * j), 480, 1140) for j in range(5)], 58, 34, 31, SADDLE, normal=F, taper=lambda t: 1.4 - 1.1 * t)
        g = W.unit(F + S_ * m * 0.30 - V * 0.1)
        w.part = "tongue"
        w.rod([hold(h + F * 230 - V * 20 + g * (14 + 28 * j), 480, 1140) for j in range(3)], 16, 14, 26, SADDLE, normal=V)
    w.part = "tongue"
    w.rod([hold(h + F * (150 + 30 * j) - V * 18, 480, 1140) for j in range(3)], 18, 14, 28, SADDLE, normal=V)


def build(w):
    R = snake(w)
    head(w, R)
    marks(w)
    dune(w)
    B.first(w, "eye", "horn", "head", "tongue", "rattle", "snake", "mark", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, -160, 1080).tolist(), "target": at(-60, -440, 640).tolist(), "fov": 84},
    "marks": {"pos": at(-560, 500, 980).tolist(), "target": at(0, -560, 0).tolist(), "fov": 112},
    "over": {"pos": at(1040, 420, -300).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Cholla", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Welwitschia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sidewinder", "Mass"), ("Jerboa", "Charge"), ("Beetle", "Time"), ("Solifuge", "Space"))]
HIVES = []
