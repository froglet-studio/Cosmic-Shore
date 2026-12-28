"""Greyhounds going round and round the core after a hare that isn't one.

They caught it once.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "greyhounds"
SEED = 1353
NAME = "They Did Catch It Once"
DESCRIPTION = "There are six of them, and a hare, and the hare is a bit of old sheepskin on a rail. They go round it at forty miles an hour. They've got all four feet off the ground twice in every stride. They have thin coats on with numbers and they've not read them. It always goes just a little bit faster than the fastest one, there is a person whose job that is. Then one night the motor stopped. They all caught it at once. And they stood there, and looked at it, and one of them looked round at the people, and they didn't know what you were supposed to do next. It was mended by the Thursday. They were so pleased."
SUBJECT = "Racing greyhounds chasing a mechanical hare round a dog track."
PARTS = {"nucleus": "Hareandtortoise", "membrane": "Hares", "cytoplasm": ("Wager", "streams"), "sky": "Pulledrightback"}
ORIGIN = {
    "maker": "living greyhounds, and something for them to run after",
    "today": "a creature that only knows about the chase and not the end of it",
    "needs": "a thing that is always just ahead of whoever follows it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RAIL, SAND, HOUND = W.TEAMS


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


def hound(w, d, r, z, k, ph):
    """One long bow of a dog, inside the hoop, going round: stretched out or folded up, by ph."""
    a = math.radians(d); T = [None]
    def p(x, y, s):                                                        # x along the track, y up off it, s across
        b = a + (x * k) / r; o = at(math.cos(b), math.sin(b), 0); return o * (r - y * k) + Z * (z + s * k)
    def fr(x):
        b = a + (x * k) / r; o = at(math.cos(b), math.sin(b), 0); return at(-math.sin(b), math.cos(b), 0), -o
    st = math.cos(ph); arch = 22 - 26 * st; L = 1 + 0.10 * st
    spine = [(-132, 104 + 10 * st, 30), (-104, 116 + 0.5 * arch, 38), (-72, 118 + arch, 36), (-40, 116 + arch, 30), (-8, 110 + 0.8 * arch, 34), (26, 104 + 0.4 * arch, 46), (58, 104, 50), (88, 110, 40), (112, 128, 26), (134, 144, 24), (156, 156, 27), (180, 156, 25), (203, 150, 18), (224, 145, 14), (243, 141, 11)]
    for i, (x, y, h) in enumerate(spine):
        g, u = fr(x * L); n = max(5, int(math.tau * h * 0.8 * k / 27))
        for q in range(n):
            t = q / n * math.tau; w.part = "hound"; jacket = 4 <= i <= 6
            w.plate(p(x * L, y + h * math.sin(t), 0.62 * h * math.cos(t)), W.unit(u * math.sin(t) * 0.7 + Z * math.cos(t)), g, (math.tau * h * 0.8 * k / n * 0.92, 14, 30 * k if i < 8 else 24 * k), W.BLUE if i == 14 else RAIL if jacket and i != 5 else W.BLUE if jacket and q % 2 else SAND if jacket else HOUND)
    g, u = fr(170 * L)
    for m in (-1, 1):
        w.part = "eye"; w.plate(p(176 * L, 164, 24 * m), Z * m, g, (15, 17, 17), RAIL)
        w.part = "ear"; w.rod([p((158 - 15 * i) * L, 176 + 4 * i, 14 * m) for i in range(3)], 14, 13, 15 * k, HOUND)
        for x0, y0, f_, b_ in ((-104, 96, 0.0, 1), (62, 74, 0.35, -1)):
            s_ = math.cos(ph + f_ * m) * (1 if b_ < 0 else -1); w.part = "leg"
            foot = (x0 + 104 * s_ + 8 * m, 30 + 18 * (1 - abs(s_)) + 10 * m); knee = (x0 + 46 * s_ + (26 if b_ > 0 else -14), 66)
            V = [np.array([x0, y0]), np.array(knee), np.array(foot)]; Q = [V[0] + (V[1] - V[0]) * t for t in (0.1, 0.5, 0.9)] + [V[1] + (V[2] - V[1]) * t for t in (0.3, 0.65, 1.0)]
            w.rod([p(q_[0] * L, q_[1], (15 + 3 * m) * m) for q_ in Q], 17 * k, 17, 22 * k, lambda i, *_: W.BLUE if i == 5 else HOUND)
    w.part = "tail"; w.rod([p((-146 - 20 * i) * L, 96 - 9 * i + 1.6 * i * i, 0) for i in range(7)], 14, 13, 20 * k, lambda i, *_: W.BLUE if i == 6 else HOUND)


def track(w):
    for i in range(110):
        t = i / 110 * math.tau; o = at(math.cos(t), math.sin(t), 0); g = at(-math.sin(t), math.cos(t), 0)
        for j in range(-3, 4):
            w.part = "sand"; p = o * (968 - 0.00005 * (80 * j) ** 2) + Z * (68 * j - 60)
            if np.linalg.norm(p) < 1122:
                w.plate(p, o, g, (61, 15, 50), W.BLUE if j in (-3, 3) or (i * 5 + j * 3) % 13 == 0 else SAND)
        for h in (0, 1):                                                   # the rail that it runs on
            w.part = "rail"; w.plate(o * (905 - 34 * h) + Z * 222, -o, g, (20, 20, 48), W.BLUE if i % 5 == 0 else RAIL)
        if i % 5 == 0:
            w.rod([o * (928 + 8 * q) + Z * 222 for q in range(2)], 18, 18, 20, RAIL)
        if i % 10 == 5:                                                    # and the lamps
            w.part = "lamp"; w.rod([hold(o * (940 - 27 * q) - Z * 330, 474, 1125) for q in range(9)], 17, 17, 25, lambda i_, *_: W.BLUE if i_ % 4 == 3 else RAIL)
            w.plate(hold(o * 690 - Z * 306, 474, 1125), W.unit(Z - o * 0.6), g, (62, 24, 40), RAIL)


def hare(w, d):
    """Sheepskin, on a stick, with two ears sewn on."""
    a = math.radians(d); o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0); c = o * 790 + Z * 150
    w.part = "hare"; ball(w, c, (o, Z, g), (54, 44, 92), 60, (27, 19, 27), lambda i, d_: W.BLUE if i % 5 == 0 else RAIL)
    ball(w, c + g * 112 - o * 26, (o, Z, g), (36, 32, 42), 24, (22, 19, 22), lambda i, d_: RAIL)
    for m in (-1, 1):
        w.rod([c + g * (92 - 17 * i) - o * (60 + 17 * i) + Z * m * (13 + 4 * i) for i in range(5)], 21, 13, 23, lambda i, *_: W.BLUE if i == 4 else RAIL)
    w.rod([c + o * (60 + 22 * i) + Z * 12 * i for i in range(4)], 18, 18, 21, RAIL)


def build(w):
    hare(w, 20)
    for q in range(6):
        hound(w, -22 - 52 * q + (5 if q % 2 else 0), 930, (-1 if q % 2 else 1) * 66 - 40, 1.76, 2.1 * q)
    track(w)
    B.first(w, "eye", "ear", "hare", "leg", "tail", "hound", "rail", "lamp", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "nose": {"pos": at(520, 300, 860).tolist(), "target": at(800, -120, 60).tolist(), "fov": 84},
    "line": {"pos": at(-900, -260, 620).tolist(), "target": at(-680, -500, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []
