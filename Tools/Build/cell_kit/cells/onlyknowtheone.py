"""A choir practice in a wet cave, with a great many frogs, and a conductor who has had enough."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "onlyknowtheone"
SEED = 1973
NAME = "They Only Know the One"
DESCRIPTION = "The basses are at the bottom, because they fell off anywhere else. There are the tenors, and there are the altos, and there is a row at the top that is only there for the high bit. They are ever so keen. They come in the rain. The core is the conductor. She has a stick, and a stand, and a big book with two hundred songs in it. She has written out all of the parts. She has explained about looking up. She has asked them, please, only once, only so that they can say they did it, to try the one on page four. She gives them the note. She lifts the stick. There is a very lovely hush, and drops falling, a long way off. Then all of them open their mouths. It is ribbit. It is always ribbit. It is, she has to say, extremely good."
ORIGIN = {
    "maker": "rain, and being keen",
    "today": "a crowd that can only do one thing can do it better than anybody",
    "needs": "rows and rows of frogs with their mouths wide open on stone steps all round, music stands, and a conductor in the middle with a stick",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def conductor(w):
    """She lifts the stick."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):                                           # a frog's eyes are on the top
        c = dirn(0.44 * e, 0.62) * 520
        ball(w, c, 104, UP, JADE, 42, 14)
        n = W.unit(f + s * 0.12 * e)
        for r, team, wide in ((20, RUBY, 38), (56, W.BLUE, 32), (80, GOLD, 18)):
            w.ring(c + n * (124 if r < 40 else 114 if r < 70 else 95), n, r, wide, 18, max(6, int(r / 5)), team, fill=0.93)
        for i in range(4):                                      # she has had enough
            g = 0.5 + 0.55 * i
            w.plate(c + n * 136 + (s * math.cos(g) + UP * math.sin(g)) * 62, n, W.unit(-s * math.sin(g) + UP * math.cos(g)), (48, 22, 34), JADE)
        w.plate(dirn(0.10 * e, 0.12) * 480, dirn(0.10 * e, 0.12), UP, (17, 18, 26), RUBY)
    arc(w, FACE, UP, [(-0.78, -0.02), (-0.50, -0.16), (-0.2, -0.20), (0, -0.21), (0.2, -0.20), (0.50, -0.16), (0.78, -0.02)], 30, 22, RUBY)
    w.part = "tie"
    for e in (-1, 1):
        for j in range(3):
            w.plate(dirn((0.09 + 0.09 * j) * e, -0.62) * 506, dirn(0.12 * e, -0.62), UP, (42, 26, 40 + 30 * j), RUBY)
    w.plate(dirn(0, -0.62) * 510, dirn(0, -0.62), UP, (38, 34, 40), GOLD)
    w.part = "arm"
    for e, P in ((1, [dirn(1.0, -0.36) * 455, dirn(0.92, -0.16) * 620, dirn(0.78, 0.22) * 700]), (-1, [dirn(-1.0, -0.36) * 455, dirn(-0.96, -0.12) * 610, dirn(-0.80, 0.16) * 690])):
        limb(w, P, 36, JADE, 42, lambda t: 1.15 - 0.35 * t)
        for j in (-1, 0, 1):
            tip = P[-1] + UP * (44 - 8 * abs(j)) + s * 34 * j
            limb(w, [P[-1], tip], 11, JADE, 24)
            ball(w, tip, 17, UP, JADE, 13, 8)
    q = dirn(0.78, 0.22) * 706
    limb(w, [q - UP * 50, q + UP * 90 - s * 40, q + UP * 260 - s * 110], 8, GOLD, 40)
    w.part = "book"                                             # page four
    c = f * 600 - UP * 330
    for e in (-1, 1):
        for i in range(3):
            for j in range(3):
                w.plate(c + s * e * (28 + 50 * i) + UP * (46 * j - 40) + f * (8 * i), W.unit(f + UP * 0.55 - s * 0.24 * e), UP, (47, 14, 47), W.BLUE)
        for j in range(3):
            w.plate(c + s * e * 78 + UP * (46 * j - 34) + f * 26, W.unit(f + UP * 0.55), s, (8, 7, 96), RUBY)
    limb(w, [c - UP * 60 - f * 10, c - UP * 250 - f * 60], 11, GOLD, 40)


def frog(w, c, look, k, r, team, up=UP):
    """It is always ribbit."""
    p, f, u, s = loose(c, up, look)
    other = GOLD if team == RUBY else RUBY
    w.part = "frog"
    ball(w, p(0, 0), r, u, team, r * 0.50, max(8, r * 0.16), tall=0.86, skip=lambda o: o @ f > 0.80 and o @ u > -0.35)
    m = W.unit(f + u * 0.16)                                    # wide open
    x = s
    y = np.cross(m, x)
    many = 11
    for i in range(many):
        g = math.tau * i / many
        o = x * math.cos(g) * 1.22 + y * math.sin(g) * (0.72 + 0.24 * abs(math.sin(k * 1.9)))
        w.plate(p(0, 0) + m * r * 0.92 + o * r * 0.56, m, W.unit(-x * math.sin(g) * 1.22 + y * math.cos(g)), (r * 0.17, r * 0.17, r * 0.34), other)
    w.plate(p(0, 0) + m * r * 0.60 - y * r * 0.12, m, x, (r * 0.42, 8, r * 0.62), GOLD if other == RUBY else JADE)
    for e in (-1, 1):
        q = p(r * 0.36, r * 0.80, r * 0.48 * e)
        ball(w, q, r * 0.27, u, team, r * 0.23, 8)
        w.plate(q + W.unit(f + s * 0.3 * e) * r * 0.29, W.unit(f + s * 0.3 * e), u, (r * 0.19, 7, r * 0.12), other)
        limb(w, [p(r * 0.3, -r * 0.5, r * 0.6 * e), p(r * 0.75, -r * 0.62, r * 0.74 * e), p(r * 0.98, -r * 0.92, r * 0.72 * e)], r * 0.13, team, 24)
        limb(w, [p(-r * 0.4, -r * 0.4, r * 0.8 * e), p(-r * 0.1, -r * 0.1, r * 1.22 * e), p(r * 0.26, -r * 0.9, r * 1.16 * e)], r * 0.18, team, 26)
    if k % 3 == 1:                                              # a proper one, with a balloon for a chin
        ball(w, p(r * 0.72, -r * 0.62), r * 0.40, u, GOLD if team != GOLD else JADE, r * 0.30, 8)


def rows_(w):
    """The basses are at the bottom."""
    k = 0
    for la, n, r, rad in ((-0.60, 9, 84, 960), (-0.26, 13, 70, 980), (0.05, 15, 58, 985), (0.33, 15, 48, 985), (0.60, 13, 40, 985)):
        for i in range(n):
            lo = math.pi / 2 + math.tau * (i + 0.5) / n
            off = abs(math.sin((lo - math.pi / 2) / 2))
            if off < (0.26 if abs(la) < 0.3 else 0.12):
                continue
            c = at(la, lo) * rad
            frog(w, c, W.unit(-c + UP * c[1] * 0.6 + Z * 260), k, r, ((JADE, GOLD, RUBY), (RUBY, GOLD, JADE), (GOLD, RUBY, RUBY), (RUBY, JADE, GOLD), (GOLD, RUBY, JADE))[[-0.60, -0.26, 0.05, 0.33, 0.60].index(la)][i % 3])
            k += 1
        w.part = "step"
        y = math.sin(la) * rad - r * 1.02
        q = math.cos(la) * rad
        m = int(math.tau * q / 96)
        for i in range(m):
            lo = math.pi / 2 + math.tau * (i + 0.5) / m
            if abs(math.sin((lo - math.pi / 2) / 2)) < (0.20 if abs(la) < 0.3 else 0.08):
                continue
            o = at(0, lo)
            for j in (0, 1):
                w.plate(o * (q - 40 + 80 * j) + UP * y, UP, np.cross(UP, o), (76, 24, math.tau * q / m * 0.94), W.BLUE)


def build(w):
    conductor(w)
    rows_(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "drip"
    for i in range(26):
        d = at(0.95 + 0.4 * math.sin(i), i * 2.39996)
        for j in range(2):
            w.plate(d * 1040 - UP * (90 * j + 60 * abs(math.sin(i * 2.7))), X, UP, (13, 13, 34), W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d[1] > -0.22 else GOLD if d[1] > -0.6 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tie", "arm", "book", "frog", "step", "drip", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "basses": eye(at(0.0, 1.15) * 900, at(-0.24, 0.50) * 960, UP, 92),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 760 + X * 300, UP, 108),
}
PARTS = {"nucleus": "Meander", "membrane": "Ripples", "cytoplasm": ("Birdsong", "layers"), "sky": "Sunburst"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "TreeFrog", "element": "Mass", "count": 4},
    {"species": "Tadpole", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
    {"species": "Midge", "element": "Mass", "count": 2},
]
HIVES = []
