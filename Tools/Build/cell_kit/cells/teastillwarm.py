"""The inside of an afternoon, a good way along from where it ought to be."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, seen, stare, turned

KEY = "teastillwarm"
SEED = 2861
NAME = "The Tea Was Still Warm"
DESCRIPTION = "He was only going to go to Thursday. It was for the racing. He sat down, and he put his tea on the ledge, and he pulled the lever, and there was a noise like a big door. The core is the man with the goggles. He has been to see the pyramids, when they were still damp. He has been to see how it all ends, and it is quite nice, there is a sort of a park. He has had his hat eaten. And he is a careful person, and wherever he goes he does not touch anything, except that once, in the wood, he did move a frog. He has just gone past himself. He does that. That is him, there, with more hair. That is him with a beard. That one waved. That one shook his head very hard, and pointed at something, and it had gone by before he could see what. There are a great many clocks, and they are all of them right. He got home at ten past four. It was ten past four when he left. The tea was still warm. There were two cups."
ORIGIN = {
    "maker": "a clever man, a brass lever, and the three-thirty at Kempton",
    "today": "you will be a good deal kinder to him when you find out who he is",
    "needs": "a long winding funnel of clock faces, no two at the same time, with the same small man going by again and again in his chair, at every age, and a cup of tea on a ledge",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def clocks(w):
    """They are all of them right."""
    k = 0
    for ring_, (la, many, r) in enumerate(((1.16, 7, 92), (0.86, 12, 100), (0.53, 16, 104), (0.20, 18, 100), (-0.13, 18, 104), (-0.46, 17, 100), (-0.79, 13, 104), (-1.11, 8, 96))):
        for i in range(many):
            d = at(la, math.tau * (i + 0.37 * ring_) / many)
            if d @ Z > 0.74:
                continue
            k += 1
            c = d * 1075
            a = W.unit(np.cross(UP, d))
            b = np.cross(d, a)
            a, b = -a, b
            R = r * (0.80 + 0.30 * ((k * 0.618) % 1))
            team = (JADE, RUBY, GOLD)[(ring_ + i // 3) % 3]
            w.part = "rim"
            w.ring(c, d, R, 22, 22, 20, team, fill=0.95)
            w.part = "dial"
            for q in range(12):
                g = math.tau * q / 12
                o = a * math.sin(g) + b * math.cos(g)
                w.plate(c + o * R * 0.74, d, o, (8 if q % 3 else 13, 10, R * (0.13 if q % 3 else 0.22)), W.BLUE)
            t = (k * 137 + 40) % 720
            w.part = "hand"
            for g, long, wide in ((math.tau * t / 720, 0.42, 14), (math.tau * (t % 60) / 60, 0.62, 9)):
                o = a * math.sin(g) + b * math.cos(g)
                w.plate(c - d * (10 if wide == 14 else 22) + o * R * long * 0.5, d, o, (wide, 9, R * long), GOLD if team != GOLD else RUBY)


def himself(w, c, k, age, f):
    """That is him, there, with more hair."""
    p, f, u, s = loose(c, UP, f)
    w.part = "chair"
    box(w, p(-16 * k, -44 * k), f, u, s, (112 * k, 20 * k, 96 * k), JADE)
    box(w, p(-74 * k, 24 * k), f, u, s, (18 * k, 126 * k, 96 * k), JADE)
    w.ring(p(-104 * k, 20 * k), f, 92 * k, 20 * k, 12, 16, GOLD, fill=0.95)       # the big brass wheel at the back
    for q in range(4):
        g = math.pi * q / 4
        w.plate(p(-104 * k, 20 * k), f, u * math.cos(g) + s * math.sin(g), (10 * k, 10 + q * 0.1, 160 * k), GOLD) if q == 0 else None
    limb(w, [p(50 * k, -44 * k, 44 * k), p(74 * k, 26 * k, 44 * k)], 6 * k, GOLD, 22 * k)
    ball(w, p(76 * k, 38 * k, 44 * k), 13 * k, u, RUBY, 12 * k, 7)
    w.part = "himself"
    turned(w, p(-16 * k, -28 * k), u, [(0, 40 * k), (76 * k, 34 * k)], lambda t, a: RUBY, 25 * k, 24 * k, 9)
    limb(w, [p(10 * k, -26 * k, 0), p(66 * k, -30 * k), p(74 * k, -96 * k)], 22 * k, W.BLUE, 27 * k)
    h = p(-8 * k, 86 * k)
    ball(w, h, 40 * k, u, GOLD, 21 * k, 9)
    for e in (-1, 1):
        w.ring(h + f * 38 * k + s * 17 * k * e + u * 6 * k, W.unit(f + s * 0.3 * e), 13 * k, 9 * k, 10, 8, RUBY, fill=0.95)
    if age == "young":
        for q in range(6):
            o = W.unit(u + s * 0.35 * (q - 2.5) - f * 0.2)
            w.plate(h + o * 54 * k, f, o, (15 * k, 13, 34 * k), RUBY)
    elif age == "beard":
        for q in range(5):
            w.plate(h - u * 44 * k + f * 24 * k + s * 14 * k * (q - 2), f, W.unit(-u + s * 0.15 * (q - 2)), (13 * k, 12, (64 - 9 * abs(q - 2)) * k), W.BLUE)
    elif age == "waves":
        limb(w, [p(0, 34 * k, 34 * k), p(10 * k, 70 * k, 92 * k), p(10 * k, 134 * k, 92 * k)], 11 * k, RUBY, 22 * k)
        ball(w, p(10 * k, 150 * k, 92 * k), 17 * k, u, GOLD, 13 * k, 7)
    else:
        turned(w, h + u * 30 * k, u, [(0, 58 * k), (6 * k, 34 * k), (54 * k, 34 * k)], lambda t, a: JADE, 21 * k, 22 * k, 8)


def going_by(w):
    """He has just gone past himself. He does that."""
    ages = ("young", "waves", "beard", "hat")
    for i, (x, y, k, r) in enumerate(((-1.22, 0.40, 1.15, 800), (1.20, 0.44, 1.05, 800), (1.30, -0.44, 1.15, 800), (-1.24, -0.50, 1.0, 800), (-0.30, 1.02, 0.85, 840), (0.42, -1.00, 0.85, 830))):
        c = seen(x, y, r, zoom=0.72)[0]
        himself(w, c, k, ages[i % 4], W.unit(np.array([math.copysign(0.6, x) * (1 if i % 2 else -1), 0, 0.8])))
        w.part = "streak"                                       # and it had gone by
        back = -W.unit(np.array([math.copysign(0.6, x) * (1 if i % 2 else -1), 0, 0.8]))
        for q in range(9):
            y0 = -70 + 19 * q
            a = c + back * (150 + 24 * (q % 3)) * k + UP * y0 * k
            for j in range(3):
                e = a + back * 62 * j
                if 560 < np.linalg.norm(e) < 1020:
                    w.plate(e, Z, back, (8 - 2 * j, 8, 44), W.BLUE if q % 3 else JADE)


def tea(w):
    """There were two cups."""
    w.part = "tea"
    c = np.array([330.0, -470.0, 470.0])
    for i in range(-2, 3):
        w.plate(c - UP * 24 + X * 56 * i, UP, Z, (54, 18, 130), W.BLUE)
    for x, team in ((-62, RUBY), (62, JADE)):
        q = c + X * x
        turned(w, q, UP, [(-10, 18), (0, 56), (4, 58)], lambda t, a, team=team: team, 19, 22, 8)
        turned(w, q + UP * 10, UP, [(0, 22), (20, 36), (62, 42)], lambda t, a, team=team: W.BLUE if t < 0.6 else team, 20, 21, 8)
        limb(w, [q + UP * 84, q + UP * 112 + X * 10, q + UP * 140 - X * 8], 6, W.BLUE, 19)


def goggles(w):
    """He is a careful person."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.33 * e, 0.10, ((22, RUBY, 36), (58, W.BLUE, 30)))
        c, d = spot(Z, 0.33 * e, 0.10, 508)
        w.ring(c, W.unit(d + Z * 0.6), 100, 40, 34, 24, JADE, fill=0.95)
    arc(w, Z, UP, [(-0.09, 0.14), (0.09, 0.14)], 34, 24, JADE, lift=508)
    for e in (-1, 1):
        arc(w, Z, UP, [(0.58 * e, 0.12), (0.90 * e, 0.14), (1.30 * e, 0.14)], 44, 20, RUBY, lift=478)
    p, d = spot(Z, 0, -0.34, 486)
    w.ring(p, d, 30, 20, 18, 11, RUBY, fill=0.95)
    w.part = "hair"                                             # blown straight back
    for k in range(17):
        g = (k - 8) * 0.15
        d = W.unit(UP * math.cos(g) - X * math.sin(g) + Z * 0.28)
        limb(w, [d * 450, d * 512 - Z * 70, d * 545 - Z * 190 + X * 20 * math.sin(k * 3)], 25, RUBY, 33, lambda t: 1.2 - 0.85 * t)


def build(w):
    goggles(w)
    tea(w)
    going_by(w)
    clocks(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "tea", "himself", "chair", "streak", "hand", "rim", "dial")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Withastraw", "cytoplasm": ("Helix", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Cycad", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Horsetail", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Trilobite", "element": "Mass", "count": 2},
    {"species": "Eurypterid", "element": "Time", "count": 2},
    {"species": "Ammon", "element": "Charge", "count": 4},
    {"species": "Pterosaur", "element": "Space", "count": 3},
    {"species": "Anomalocaris", "element": "Mass", "count": 2},
    {"species": "Mayfly", "element": "Time", "count": 3},
]
HIVES = []
