"""Fourteen piranhas in a ring round the core, all of them hungry, on purpose.

They were saved up for a visitor.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "piranha"
SEED = 1344
NAME = "They Had Kept Them Hungry Specially"
DESCRIPTION = "An important visitor was coming up the river, and somebody wanted it to go well. So they put a net across, on both sides, and filled the middle up with piranhas for weeks, and didn't give them a thing. Then on the day they took him down to the bank and pushed a cow in. It went about how you would think. He wrote it all down in a book and it was a very good book, and since then everybody has known about piranhas. Mostly they eat fruit. Mostly they eat bits of each other's fins, and seeds that fall in, and they go about in a crowd because they are frightened of nearly everything."
SUBJECT = "Red-bellied piranhas, starved behind a net to show Theodore Roosevelt a feeding frenzy on the Amazon in 1913."
PARTS = {"nucleus": "Submarine", "membrane": "Fishbones", "cytoplasm": ("Feeding", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "living piranhas, and fruit that falls in the river",
    "today": "a crowd of creatures that are braver the hungrier they are",
    "needs": "a water shut off by a net, with a crowd waiting in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TOOTH, FISH, BELLY = W.TEAMS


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


def fish(w, c, f, u, k, gape):
    """A deep round fish with its chin stuck out. f is where it is looking, u is up."""
    s = np.cross(u, f)
    def p(x, y, z): return c + (f * x + u * y + s * z) * k
    out = [(-190, 34, 20), (-160, 62, 34), (-124, 98, 48), (-88, 124, 58), (-52, 138, 64), (-16, 140, 66), (20, 130, 64), (54, 110, 58)]
    for x, h, z in out:                                                    # hoops, dark over and red under
        n = max(8, int(math.tau * h * 0.85 * k / 38))
        for q in range(n):
            t = q / n * math.tau; w.part = "body"
            w.plate(p(x, h * math.sin(t), z * math.cos(t)), W.unit(u * math.sin(t) * z + s * math.cos(t) * h), f, (math.tau * h * 0.80 * k / n * 0.9, 14, 32 * k), W.BLUE if x in (-124, 20) else BELLY if math.sin(t) < 0.02 else FISH)
    for h, sgn in ((0, 1), (1, -1)):                                       # jaws, the bottom one further out than the top
        a = 0.62 * gape * (1 if sgn > 0 else -1); g = f * math.cos(a) + u * math.sin(a); v = np.cross(s, g) * -1; w.part = "jaw"
        for i in range(3):
            for j in (-1, 0, 1):
                w.plate(p(62, 14 * sgn, 0) + (g * (28 + 27 * i) + s * 28 * j * (1 - 0.18 * i) + u * sgn * 34) * k, W.unit(u * sgn + s * j * 0.5), g, (26 * k, 24, 25 * k), BELLY if sgn < 0 else FISH)
        for j in range(-2, 3):
            w.part = "tooth"
            w.plate(p(62, 14 * sgn, 0) + (g * (98 - 8 * abs(j)) + s * 15 * j + u * sgn * 4) * k, f, W.unit(-u * sgn + f * 0.2), (13 * k, 17, 40 * k), TOOTH)
    for m in (-1, 1):
        w.part = "eye"; w.plate(p(46, 58, 60 * m), W.unit(s * m + f * 0.2), f, (34 * k, 24, 34 * k), TOOTH); w.plate(p(48, 58, 78 * m), W.unit(s * m + f * 0.2), f, (17 * k, 18, 17 * k), W.BLUE)
        w.part = "fin"; w.rod([p(6 - 20 * i, -46 - 13 * i, (70 + 17 * i) * m) for i in range(4)], 32 * k, 13, 22 * k, lambda i, *_: W.BLUE if i == 3 else BELLY)
    for j in range(-3, 4):                                                 # tail, back fin and belly fin
        w.part = "tail"; w.rod([p(-212 - 24 * i, (12 * j) * (0.8 + 0.30 * i), 0) for i in range(4)], 15 * k, 15, 23 * k, lambda i, *_: W.BLUE if i == 3 else FISH)
    for j in range(5):
        w.part = "fin"; w.rod([p(-10 - 29 * j - 13 * i, 154 - 5 * j + 24 * i, 0) for i in range(3)], 15, 24 * k, 23 * k, lambda i, *_: W.BLUE if i == 2 else FISH); w.rod([p(-70 - 24 * j - 11 * i, -126 + 13 * j - 22 * i, 0) for i in range(2)], 15, 22 * k, 21 * k, BELLY)


def crowd(w):
    for q in range(14):
        a = q / 14 * math.tau + 0.11; o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0); far = q % 2
        f = W.unit(-o + Z * (0.16 if far else -0.20) + g * 0.18 * math.sin(2.3 * q)); u = W.unit(at(0, 1, 0.02) - f * (at(0, 1, 0.02) @ f)) if abs(o @ Y) < 0.80 else W.unit(g * (1 if o @ Y > 0 else -1) - f * (g @ f) * (1 if o @ Y > 0 else -1))
        fish(w, o * (722 if far else 706) + Z * (-260 if far else 170), f, u, 1.22 if far else 1.32, 0.6 + 0.4 * ((q * 5) % 3) / 2)


def net(w):
    """The net, both sides, and a fruit or two, which is all they really wanted."""
    for m in (-1, 1):
        for i in range(-5, 6):
            Q = [at(m * (1010 - 0.00038 * (y * y + (170 * i) ** 2)), y, 153 * i) for y in range(-620, 621, 31)]; Q = [v for v in Q if 760 < np.linalg.norm(v) < 1130]
            if len(Q) > 3:
                w.part = "net"; w.rod(Q, 13, 13, 29, lambda i_, *_: W.BLUE if i_ % 3 else TOOTH)
        for j in range(-4, 5):
            Q = [at(m * (1034 - 0.00038 * ((150 * j) ** 2 + z * z)), 150 * j, z) for z in range(-700, 701, 31)]; Q = [v for v in Q if 760 < np.linalg.norm(v) < 1130]
            if len(Q) > 3:
                w.part = "net"; w.rod(Q, 15, 15, 29, lambda i_, *_: W.BLUE if i_ % 5 == 2 else TOOTH)
    for q in range(6):
        a = 1.0 + q * W.GOLDEN; c = at(560 * math.cos(a), 330 * math.sin(a), 640 - 30 * q); w.part = "fruit"
        ball(w, c, (X, Y, Z), (34, 34, 34), 16, (26, 22, 26), lambda i, d: W.BLUE if i % 5 == 0 else TOOTH)
    for i in range(-12, 13):                                               # river bed
        for j in range(-10, 11):
            p = at(82 * i, -985 + 18 * math.sin(0.8 * i + 0.5 * j), 82 * j); w.part = "mud"
            if np.linalg.norm(p) < 1125:
                w.plate(p, Y, X, (68, 16, 70), W.BLUE if (i * 2 + j) % 5 == 0 else FISH)


def build(w):
    crowd(w)
    net(w)
    B.first(w, "tooth", "eye", "jaw", "tail", "fin", "body", "fruit", "net", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 500, 1000).tolist(), "target": at(-560, 560, 190).tolist(), "fov": 76},
    "line": {"pos": at(0, -700, 760).tolist(), "target": at(120, -520, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crayfish", "Mass"), ("Minnow", "Time"), ("Dragonfly", "Charge"), ("Egret", "Space"))]
HIVES = []
