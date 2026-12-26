"""A sheep that got out six years ago and has not had a haircut since, with the core for what is under the wool.

He had been living in a cave. When they found him he could hardly see.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheep"
SEED = 1203
NAME = "Nobody Has Caught Him Yet"
DESCRIPTION = "There was a gap in the wall, and that was six years ago. Wool does not know when to stop. It has got to be bigger than the sheep, and then a good deal bigger, and now there is a cloud with a face on the front and four small feet underneath it, and he is very hot, and he would not go back for anything. There is supposed to be enough on him for twenty suits. Go in at the parting under his chin, round the core in the warm, up through the curls, and out over his nose."
PARTS = {"nucleus": "Druse", "membrane": "Herds", "cytoplasm": ("Snowflake", "even"), "sky": "Foothills"}
ORIGIN = {
    "maker": "a living sheep on a high hill",
    "today": "a creature is as big as it is",
    "needs": "a creature that is mostly what it is wearing",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, SHEEP, WOOL = W.TEAMS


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


def wool(w):
    """A ball of curls round the core, parted down the front."""
    k = 0
    for q, d in enumerate(W.fibonacci(170)):
        ax, az = d @ X, d @ Z
        if az > 0.25 and abs(ax + 0.05 * math.sin(6 * (d @ Y))) < 0.20 + 0.10 * (0.4 - (d @ Y)) and d @ Y < 0.60:
            continue
        if az > 0.50 and d @ Y > 0.20 and abs(ax) < 0.34:                   # his face goes here
            continue
        if d @ Y < -0.90:
            continue
        k += 1
        u = W.unit(np.cross(d, at(math.sin(q), math.cos(q * 1.7), 0.3))); v = np.cross(d, u)
        big = 1.0 + 0.25 * ((q * 0.7549) % 1)
        w.part = "wool"                                                    # one tuft, round like a cloud, with a dark crease about it
        c = d * (588 + 70 * (big - 1))
        ball(w, c, (u, v, d), (92 * big, 92 * big, 104 * big), 34, (40, 13, 40), lambda q_, e: W.BLUE if 0.02 < e[2] < 0.24 else WOOL, keep=lambda e: e[2] > 0.0)
    for q, d in enumerate(W.fibonacci(420)):                               # an under coat to hold it together
        if d @ Z > 0.25 and abs(d @ X) < 0.44 and d @ Y < 0.6:
            continue
        w.part = "under"
        w.plate(d * 496, d, W.unit(np.cross(d, X)), (60, 9, 60), WOOL)


def face(w):
    c = at(0, 420, 560); F = W.unit(at(0, -0.30, 0.95)); U = W.unit(at(0, 0.95, 0.30))
    P = [c + U * 150 - F * 60, c + U * 70, c - U * 40 + F * 44, c - U * 150 + F * 66, c - U * 230 + F * 50]
    r = [(0, 96), (0.3, 122), (0.65, 88), (0.9, 78), (1, 48)]
    skin(w, B.Body(B.path(P), r, r, back=F), 12, 34, 40, lambda s, f, i, q: ("face", W.BLUE if i % 5 == 4 else SHEEP))
    for m in (-1, 1):
        n_ = W.unit(X * m * 0.75 + F * 0.65); e = c + X * m * 104 + U * 50 + F * 92
        w.part = "eye"
        w.plate(hold(e, 480, 1134), n_, U, (84, 30, 84), GRASS)
        w.plate(hold(e + n_ * 28, 480, 1134), n_, U, (60, 24, 24), W.BLUE)
        g = W.unit(X * m * 0.95 - U * 0.25 + F * 0.05)
        for j in range(6):                                                 # ears, out sideways
            wd = (40, 72, 84, 72, 48, 22)[j]
            w.part = "ear"
            w.plate(hold(c + X * m * 112 + U * 92 + g * (24 + 36 * j), 480, 1134), W.unit(F + U * 0.4), g, (wd, 24, 34), W.BLUE if j == 5 else SHEEP)
        H_ = [c + X * m * (84 + r_ * math.sin(a)) + U * (150 + 20 - r_ * (1 - math.cos(a)) * 0.9) + F * (-30 + 26 * a) for a, r_ in ((x * 0.42, 118 - 5 * x) for x in range(11))]
        w.part = "horn"
        w.rod([hold(p, 480, 1130) for p in B.bezier(H_[::2], 13)], 50, 44, 26, lambda j, *_: W.BLUE if j % 3 == 2 else SHEEP, taper=lambda t: 1.15 - 0.65 * t)
        w.part = "nostril"
        w.plate(hold(c - U * 206 + F * 122 + X * m * 26, 480, 1134), W.unit(F + X * m * 0.3), U, (22, 22, 16), W.BLUE)
    for q in range(-2, 3):                                                 # and a fringe in his eyes
        w.part = "fringe"
        w.rod([hold(c + U * (190 - 26 * j) + X * q * 40 + F * (30 + 24 * j - 1.5 * j * j), 480, 1134) for j in range(4)], 34, 24, 27, lambda j, *_: W.BLUE if j == 3 else WOOL)


def feet(w):
    for x, z in ((-250, 300), (250, 300), (-270, -260), (270, -260)):
        P = [at(x * (1 + 0.02 * j), -560 - 34 * j, z) for j in range(11)]
        r = [(0, 62), (0.8, 46), (1, 60)]
        skin(w, B.Body(B.path(P), r, r, back=Z), 11, 36, 44, lambda s, f, i, q: ("foot", W.BLUE if i >= 9 else SHEEP))


def hill(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.78 + 0.05 * math.sin(3 * math.atan2(d @ X, d @ Z) + 1):
            continue
        w.part = "hill"
        w.plate(d * (1092 - 22 * round(1 + math.sin(5 * (d @ X)) + math.cos(6 * (d @ Z)))), Y, W.unit(np.cross(Y, d)), (60, 32, 60), W.BLUE if q % 7 == 0 else GRASS)
    for q in range(54):
        a = q * W.GOLDEN; r = 0.62 * math.sqrt((q * 0.7549) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        for k in range(4):
            o = W.unit(-d + at(math.cos(k * 1.57 + q), 0, math.sin(k * 1.57 + q)) * 0.4)
            w.part = "grass"
            w.rod([hold(d * 1030 + o * 31 * (j + 0.6), 560, 1130) for j in range(3 + q % 3)], 26, 24, 29, GRASS, taper=lambda t: 1.1 - 0.5 * t)


def build(w):
    face(w)
    wool(w)
    feet(w)
    hill(w)
    B.first(w, "eye", "nostril", "fringe", "horn", "face", "ear", "foot", "wool", "under", "hill", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 420, 1090).tolist(), "target": at(0, 420, 640).tolist(), "fov": 100},
    "under": {"pos": at(-260, -460, 1000).tolist(), "target": at(0, -40, 0).tolist(), "fov": 112},
    "side": {"pos": at(1120, 160, -60).tolist(), "target": at(0, 0, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ram", "Mass"), ("Bee", "Charge"), ("Hare", "Time"), ("Egret", "Space"))]
HIVES = []
