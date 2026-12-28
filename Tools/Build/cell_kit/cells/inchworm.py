"""An inchworm in the middle of a step, with its back up over the core, measuring it.

It has no feet in the middle, so there is nothing else it could do with that part.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "inchworm"
SEED = 1271
NAME = "It Has Got You Down for a New Coat"
DESCRIPTION = "It has legs at the front, and legs at the back, and nothing at all in between. So the front holds on, and the back comes up to meet it, and everything in the middle has to go somewhere. If you find one walking on your sleeve it is taking your measurements and somebody is going to give you a new coat. Don't brush it off before it gets to the shoulder."
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Antcity", "cytoplasm": ("Leaf", "even"), "sky": "Onetoplease"}
ORIGIN = {
    "maker": "a living inchworm on a twig in May",
    "today": "a creature that eats leaves",
    "needs": "a creature that has to be a different shape for every step",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, TWIG, WORM = W.TEAMS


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


def worm(w, C, r, seed=0, k=1.0):
    n = len(C); b = B.Body(B.path(C), [(0, r * 0.95), (0.06, r * 1.05), (0.9, r), (1, r * 0.8)], [(0, r * 0.95), (0.06, r * 1.05), (0.9, r), (1, r * 0.8)], back=Y)
    ring = max(4, n // 13)
    skin(w, b, n, 30 * k + 6, 13, lambda s, f, i, q: ("worm", W.BLUE if i % ring == ring - 1 or (abs(f) < 0.3 and i % 2) else WORM))
    return b


def measure(w):
    C = curve([at(-690, -560, 120), at(-640, -330, 130), at(-690, 40, 110), at(-600, 480, 80), at(-280, 770, 50), at(130, 820, 40), at(520, 610, 70), at(720, 190, 110), at(680, -230, 140), at(600, -470, 170), at(560, -560, 230)], 620, 1040, 30); r = 112
    worm(w, C, r)
    for i, m in ((0, -1), (0, 1), (3, -1), (3, 1)):                        # the back feet: four, like pincers
        p = C[i] + Z * m * 86; w.part = "foot"
        w.rod([hold(p + W.unit(Z * m * 0.5 - Y) * 28 * j - Z * m * 6 * j * j, 480, 1120) for j in range(6)], 60, 44, 27, lambda j, *_: W.BLUE if j > 3 else WORM, normal=X)
    c = hold(at(600, -500, 420), 640, 1000); f = W.unit(at(-0.35, -0.42, 0.84)); u = W.unit(Y + X * 0.3 - f * ((Y + X * 0.3) @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (150, 154, 140), 230, (36, 28, 36), lambda q, d: W.BLUE if abs(d[0]) < 0.07 or d[2] > 0.86 else WORM, keep=lambda d: d[2] > -0.75)
    for m in (-1, 1):
        for j in range(5):                                                 # six little eyes to a side, and only good for telling the time of day
            t = -0.9 + 0.45 * j; o = s * m * 0.78 * math.cos(t * 0.5) + u * math.sin(t) * 0.55 + f * 0.62; o = W.unit(o); w.part = "eye"
            w.plate(c + (s * (o @ s) * 164 + u * (o @ u) * 168 + f * (o @ f) * 154), o, u, (25, 24, 25), LEAF)
        w.part = "jaw"
        w.rod([hold(c + f * (134 + 18 * j) + s * m * (44 - 9 * j) - u * 52, 480, 1140) for j in range(4)], 30, 26, 20, lambda j, *_: W.BLUE if j == 3 else TWIG)
        for i in (2, 5, 8):                                                # the front ones: three pairs, holding the end of the tape
            p = C[-1 - i] + W.unit(-C[-1 - i]) * 70 + Z * m * 70; w.part = "hand"
            w.rod([hold(p + W.unit(-Y * 0.7 + Z * m * 0.4 - X * 0.5) * 25 * j, 474, 1120) for j in range(5)], 26, 25, 24, lambda j, *_: W.BLUE if j > 2 else WORM)


def twig(w):
    C = curve([at(-1040, -400, 60), at(-660, -760, 100), at(-120, -800, 120), at(420, -790, 140), at(760, -660, 120), at(1050, -330, 60)], 740, 1110, 30); n = len(C)
    skin(w, B.Body(B.path(C), [(0, 84), (0.5, 72), (1, 50)], [(0, 84), (0.5, 72), (1, 50)], back=Y), n, 32, 18, lambda s, f, i, q: ("twig", W.BLUE if i % 6 == 0 or (i % 3 == 0 and abs(f) < 0.7) else TWIG))      # somebody has marked it off
    def leaf(p, g, up, L, wd):
        s = W.unit(np.cross(g, up)); up = np.cross(s, g)
        for i in range(L):
            t = (i + 0.5) / L; h = wd * math.sin(math.pi * t ** 0.8) ** 0.8; k = max(1, int(h / 27)); o = p + g * 31 * i - up * 1.3 * i * i
            for m in (-1, 1):
                for j in range(k):
                    x = 15 + 29 * (j + 0.0); w.part = "leaf"
                    if (i * 7 + j * 3 + L) % 23 == 0 and j > 1:
                        continue
                    w.plate(hold(o + s * m * x + up * x * 0.28 - g * 0.3 * x, 474, 1140), W.unit(up - s * m * 0.28), W.unit(g + s * m * 0.35), (25, 24, 27), W.BLUE if (i + j) % 6 == 5 else LEAF)
            w.part = "rib"
            w.plate(hold(o - up * 4, 474, 1140), up, g, (13, 24, 29), TWIG)
    for q in range(17):
        i = int(3 + q * (n - 6) / 16); a = 2.4 * q; g = W.unit(at(0.35 * math.sin(a), -0.10 + 0.40 * math.sin(1.7 * q), math.cos(a)))
        if abs(C[i] @ X) < 760 and g @ Z > 0 and g @ Y > -0.1:
            g = W.unit(g - Y * 0.7)
        leaf(C[i] + g * 80, g, W.unit(Y + 0.2 * X * math.sin(q)), 11 + q % 6, 118 + 14 * (q % 4))
    for sx, tilt in ((-1, 0.5), (1, 0.35)):                                # new leaves up at both ends
        for j in range(3):
            leaf(at(sx * 1010, -300 + 110 * j, 40 - 60 * j), W.unit(at(-0.15 * sx, 1, 0.3 * (j - 1))), W.unit(at(-sx * 0.6, 0, 0.8)), 15 + 2 * j, 110)
    p = C[int(n * 0.90)]; D_ = [p + W.unit(at(-0.05, 1, 0.35)) * (60 + 27 * i) for i in range(19)]                                  # and one who has stopped and is a twig until you go away
    worm(w, np.array([hold(q, 640, 1120) for q in D_]), 40, k=0.6)


def ground(w):
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.80 + 0.03 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (56, 24, 56), W.BLUE if q % 8 == 0 else TWIG)


def build(w):
    measure(w)
    twig(w)
    ground(w)
    B.first(w, "eye", "jaw", "head", "hand", "foot", "worm", "twig", "rib", "leaf", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, -420, 1130).tolist(), "target": at(520, -560, 340).tolist(), "fov": 96},
    "over": {"pos": at(-420, 820, 840).tolist(), "target": at(0, 600, 0).tolist(), "fov": 108},
    "behind": {"pos": at(-560, 300, -940).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "LeafSpray", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weevil", "Mass"), ("Ladybird", "Charge"), ("Siskin", "Time"), ("Moth", "Space"))]
HIVES = []
