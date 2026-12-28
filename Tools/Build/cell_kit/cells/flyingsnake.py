"""A flying snake half way between one tree and the next, with the core inside the bends.

It has no wings, no legs and no plan. It flattens itself and swims.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flyingsnake"
SEED = 1164
NAME = "It Has Not Hit Anything Yet"
DESCRIPTION = "It climbs to the top of a tree and lets go, which for a snake is a surprising thing to do. Then it pulls in its stomach and spreads its ribs until it is as flat as a belt, and it swims, in big slow bends, all the way across the river. It is better at this than the squirrels that do it. Nobody knows what gave it the idea. Come in under its chin, follow the bends round the core, and leave by the tail."
PARTS = {"nucleus": "Carpets", "membrane": "Snakesladders", "cytoplasm": ("Snakegrass", "streams"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living flying snake over a forest river",
    "today": "a creature that flies has something to do it with",
    "needs": "a snake that flattens itself and swims through the air from tree to tree",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, BELLY, BACK = W.TEAMS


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


LINE = curve([at(560, 400, 660), at(300, 530, 620), at(-140, 590, 520), at(-560, 470, 360), at(-790, 230, 80), at(-640, 60, -330), at(-120, 60, -640), at(420, 40, -620),
              at(790, -40, -290), at(860, -130, 150), at(560, -270, 520), at(60, -400, 640), at(-440, -480, 510), at(-800, -480, 160), at(-820, -470, -260), at(-520, -500, -620), at(-60, -560, -800)], 600, 1040, 34)


def snake(w):
    """A long flat body: broad and hollow underneath, with a chequered back."""
    n = len(LINE)
    P = B.path(LINE)
    for i in range(n - 1):
        s = (i + 0.5) / n
        c = (LINE[i] + LINE[i + 1]) / 2
        g = W.unit(LINE[i + 1] - LINE[i])
        up = W.unit(Y * 0.9 + W.unit(c) * 0.30 - g * ((Y * 0.9 + W.unit(c) * 0.30) @ g)); sd = np.cross(g, up)
        wd = float(np.interp(s, [0, 0.05, 0.16, 0.7, 0.9, 1], [58, 82, 170, 165, 70, 22]))
        for j in range(5):
            u = (j - 2) / 2
            q = c + sd * u * wd * 0.80 - up * 46 * u * u * min(1, wd / 120)
            nn = W.unit(up + sd * u * 0.62)
            star = (i + (2 if j % 2 else 0)) % 6 < 2
            w.part = "back"
            w.plate(hold(q, 480, 1130), nn, g, (wd * 0.38, 20, 31), W.BLUE if star and j != 2 or (j == 2 and i % 6 > 3) else BACK)
        if i % 2 == 0 and 0.06 < s < 0.92:                                 # the broad scales under it
            w.part = "belly"
            for m in (-1, 1):
                w.plate(hold(c - up * 48 + sd * m * wd * 0.34, 480, 1130), W.unit(-up - sd * m * 0.2), g, (wd * 0.62, 18, 52), BELLY)
    h = LINE[0]; g = W.unit(LINE[0] - LINE[3]); up = W.unit(Y - g * (Y @ g)); sd = np.cross(g, up)
    w.part = "head"
    ball(w, h + g * 90, (sd, up, g), (92, 58, 124), 84, (40, 22, 40), lambda q, d: BELLY if d[1] < -0.35 else W.BLUE if abs(d[0]) < 0.16 and d[2] < 0.5 else BACK)
    for m in (-1, 1):
        o = W.unit(sd * m + up * 0.45 + g * 0.2)
        w.part = "eye"
        w.plate(h + g * 120 + o * 92, o, g, (58, 26, 58), TREE)
        w.plate(h + g * 122 + o * 114, o, g, (20, 20, 48), W.BLUE)
        w.part = "tongue"
        w.rod([hold(h + g * (250 + 30 * k) - up * 14 + sd * m * max(0, k - 2) * 16, 480, 1136) for k in range(5)], 16, 14, 28, BELLY, normal=up)


def trees(w):
    """The tops of the trees it has left and the ones it is making for."""
    for c, h, R in ((at(-300, -930, -330), 5, 260), (at(520, -900, -250), 4, 230), (at(60, -930, 330), 4, 230), (at(-760, -700, 330), 3, 200), (at(900, -560, 60), 3, 200), (at(-930, 200, -470), 3, 200), (at(560, 700, -620), 4, 230)):
        o = -W.unit(c)
        for q, d in enumerate(W.fibonacci(130)):
            if d @ o < 0.05:
                continue
            p = c * (1060 / np.linalg.norm(c)) + d * at(1, 1, 1) * R * (0.80 + 0.16 * math.sin(q * 2.4))
            if 560 < np.linalg.norm(p) < 1125 and np.min(np.linalg.norm(LINE - p, axis=1)) > 200:
                w.part = "tree"
                w.plate(p, W.unit(d + o * 0.4), W.unit(np.cross(d, Z) + X * 0.01), (66, 20, 66), W.BLUE if q % 6 == 0 else TREE)


def build(w):
    snake(w)
    trees(w)
    B.first(w, "eye", "tongue", "head", "back", "belly", "tree")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(960, 640, 560).tolist(), "target": at(300, 460, 560).tolist(), "fov": 104},
    "over": {"pos": at(-240, 1090, 120).tolist(), "target": at(0, -60, 0).tolist(), "fov": 116},
    "behind": {"pos": at(260, 420, -1040).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Mass"), ("Draco", "Charge"), ("FlyingFrog", "Time"), ("Colugo", "Space"))]
HIVES = []
