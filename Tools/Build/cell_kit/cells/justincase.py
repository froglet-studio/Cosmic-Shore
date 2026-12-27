"""A very cold cave in the side of a mountain, with one of everything in it, in jars."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, turned

KEY = "justincase"
SEED = 2309
NAME = "Just in Case"
DESCRIPTION = "It is in case there is a mistake. If there is a war, or a flood, or if somebody leaves a gate open, then they can come up here and start again. They have got wheat. They have got nine hundred kinds of bean. Everything is in a jar with a number on, and it is eighteen below, and the door is as thick as a bus. A lady comes in on Tuesdays in a big coat and looks at the thermometer. The core is a seed. It is number four. It is only a very ordinary sort of seed, and nobody has ever asked for it, and it was told to stay asleep, and it had every intention of doing so. But a week ago last Tuesday she leaned on the shelf, and she was warm. It has put out one very small green leaf. It has not told anybody. It is holding it behind its back whenever the lady comes in."
ORIGIN = {
    "maker": "a cold place, and somebody who thinks ahead",
    "today": "the most careful plan in the world is to do nothing, and one of them will not",
    "needs": "shelf over shelf of jars curving round a cold cave, a different sprig in every one, and one big seed with a leaf",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


SHELVES = (-0.62, -0.30, 0.02, 0.34, 0.66)


def sprig(w, c, n, s, k, kind, team):
    """What it would be, if anybody asked."""
    limb(w, [c - UP * 26 * k, c + UP * 24 * k], 4 * k, team, 22 * k)
    if kind == 0:                                               # wheat
        for i in range(4):
            for e in (-1, 1):
                w.plate(c + UP * (2 + 12 * i) * k + s * 9 * e * k, n, W.unit(UP + s * 0.7 * e), (8 * k, 6, 18 * k), team)
    elif kind == 1:                                             # a daisy
        for i in range(7):
            g = math.tau * i / 7
            o = UP * math.cos(g) + s * math.sin(g)
            w.plate(c + UP * 30 * k + o * 17 * k, n, o, (11 * k, 6, 18 * k), team)
    elif kind == 2:                                             # beans
        for i in range(3):
            e = 1 if i % 2 else -1
            w.plate(c + UP * (18 * i - 8) * k + s * 14 * e * k, n, W.unit(UP - s * 0.9 * e), (9 * k, 6, 30 * k), team)
    elif kind == 3:                                             # a tulip
        for i in (-1, 0, 1):
            w.plate(c + UP * 32 * k + s * 11 * i * k, n, W.unit(UP + s * 0.35 * i), (12 * k, 7, 30 * k), team)
    else:                                                       # a tree, one day
        for i in range(3):
            w.plate(c + UP * (6 + 15 * i) * k, n, s, (13 * k, 6, (44 - 12 * i) * k), team)


def jars(w):
    """Everything is in a jar with a number on."""
    n = 0
    for row, la in enumerate(SHELVES):
        r = 1010 * math.cos(la)
        y = 1010 * math.sin(la)
        many = int(math.tau * r / 172)
        w.part = "shelf"
        for i in range(many * 2):
            g = math.tau * i / (many * 2)
            o = X * math.cos(g) + Z * math.sin(g)
            if o @ Z > 0.76 and abs(la) < 0.5:
                continue
            w.plate(o * r + UP * (y - 78), UP, o, (math.tau * r / many / 2 * 0.96, 16, 120), W.BLUE)
            w.plate(o * (r + 74) + UP * y, o, UP, (math.tau * r / many / 2 * 0.96, 10, 144), W.BLUE)
        for i in range(many):
            g = math.tau * (i + 0.5) / many
            o = X * math.cos(g) + Z * math.sin(g)
            if o @ Z > 0.76 and abs(la) < 0.5:
                continue
            n += 1
            c = o * r + UP * y
            s = np.cross(UP, o)
            team = (JADE, GOLD, RUBY)[(i + row) % 3]
            w.part = "jar"
            turned(w, c - UP * 66, UP, [(0, 46), (8, 52), (88, 52), (104, 38), (110, 38)], lambda t, a: W.BLUE, course=106, pane=27, thick=6, skip=lambda p, o=o, c=c: (p - c) @ o < 8)
            w.part = "lid"
            turned(w, c + UP * 46, UP, [(0, 44), (18, 44), (24, 12)], lambda t, a: team, course=24, pane=26, thick=9)
            w.part = "sprig"
            sprig(w, c - o * 14 - UP * 18, o, s, 1.15, (n * 7) % 5, team)


def seed(w):
    """It is number four."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.06, ((22, W.BLUE, 42), (56, JADE, 32), (78, RUBY, 18)), lid=0.2, colour=GOLD)
        limb(w, [dirn(0.12 * e, 0.42) * 488, dirn(0.28 * e, 0.48) * 496, dirn(0.44 * e, 0.38) * 486], 13, RUBY, 34)
    limb(w, [dirn(-0.10, -0.26) * 494, dirn(0.02, -0.30) * 500, dirn(0.12, -0.25) * 494], 12, RUBY, 26)
    w.part = "seam"
    for i in range(30):
        a = 0.66 + (math.tau - 1.9) * i / 29
        d = f * math.cos(a) + UP * math.sin(a)
        w.plate(d * 474, d, W.unit(np.cross(s, d)), (30, 18, 62), RUBY)
    w.part = "leaf"                                             # it has not told anybody
    P = [UP * 450 - f * 60, UP * 590 - f * 50 + s * 30, UP * 700 - f * 10 + s * 10]
    limb(w, P, 22, JADE, 36, lambda t: 1.2 - 0.4 * t)
    for e, long in ((-1, 210), (1, 150)):
        for i in range(6):
            t = (i + 0.5) / 6
            q = P[-1] + s * e * long * t + UP * (60 * math.sin(math.pi * t * 0.8))
            wide = 120 * math.sin(math.pi * min(0.97, t * 0.9 + 0.1)) + 14
            for k in (-1, 1):
                w.plate(q + f * k * wide * 0.25 + UP * 10, W.unit(UP - f * 0.45 * k - s * 0.3 * e * math.cos(math.pi * t)), f, (long / 6 * 0.94, 13, wide * 0.48), JADE)
    w.part = "number"
    c = dirn(0.0, -0.58)
    u = W.unit(np.cross(s, c)) * -1
    u = u if u @ UP > 0 else -u
    for a, b in (((-22, 34), (-22, 0)), ((-22, 0), (22, 0)), ((22, 34), (22, -36))):
        limb(w, [c * 484 + s * a[0] + u * a[1], c * 484 + s * b[0] + u * b[1]], 9, W.BLUE, 26)


def lady(w):
    """She leaned on the shelf, and she was warm."""
    w.part = "lady"
    c = at(-0.36, 0.56) * 800
    q, f, u, s, h = person(w, c, W.unit(-c * np.array([1, 0, 1]) + Z * 420), RUBY, GOLD, 1.45)
    w.ring(h - u * 4, u, 50, 14, 24, 24, W.BLUE, fill=0.94)      # a big coat
    w.ring(q(0, -96), UP, 72, 18, 26, 22, W.BLUE, fill=0.94)
    ball(w, h + u * 62, 20, UP, JADE, 16, 8)
    turned(w, h + u * 16, UP, [(0, 50), (24, 46), (42, 20)], lambda t, a: JADE, course=20, pane=24, thick=8)
    limb(w, [q(4, 14, 34), q(44, 12, 54), q(70, 34, 40)], 17, RUBY, 28)
    limb(w, [q(72, -10, 38), q(72, 92, 38)], 7, W.BLUE, 24)
    ball(w, q(72, -14, 38), 15, UP, GOLD, 12, 7)


def build(w):
    seed(w)
    lady(w)
    jars(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.1 else JADE if d @ X > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.18, -0.14)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "leaf", "seam", "number", "lady", "sprig", "lid", "jar", "shelf")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Bottles", "cytoplasm": ("Blurryphotograph", "layers"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lupin", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
