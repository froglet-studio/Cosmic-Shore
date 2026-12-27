"""A cave in the hills where the flying carpets come at night, to fly about for fun."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb

KEY = "notthatsort"
SEED = 2063
NAME = "It Is Not That Sort of Cushion"
DESCRIPTION = "They work all day. It is princes, mostly, and somebody late for a wedding. In the evening they shake the sand out, and they come here, and they go round and round with nobody on them, and it is lovely to see. They do rolls. The old red one still has the best turn of any of them. The core is a cushion. It was on a carpet, to be sat on, and the carpet forgot. So it has come up here as well, and here it is, in the middle, in the air, and it cannot fly. It is only a cushion. It does not know how it is doing this, and it has worked out that the thing is not to think about it. They keep calling out to it as they go by. They say, look at you. They say that it is a natural. It has not looked down once. It is holding on to its own tassels."
ORIGIN = {
    "maker": "a shop, a hill, and an evening off",
    "today": "you can do a thing for quite a long time, if nobody tells you",
    "needs": "a great many patterned carpets rippling round and round in rings, with fringes streaming, and one round cushion with its eyes shut tight",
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


def cushion(w):
    """It is holding on to its own tassels."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):                                           # shut, very tight
        limb(w, [dirn(0.12 * e, 0.10) * 488, dirn(0.30 * e, 0.20) * 494, dirn(0.48 * e, 0.24) * 488], 16, GOLD, 36)
        limb(w, [dirn(0.12 * e, 0.10) * 488, dirn(0.30 * e, 0.04) * 494, dirn(0.48 * e, -0.02) * 488], 16, GOLD, 36)
        limb(w, [dirn(0.14 * e, 0.34) * 488, dirn(0.32 * e, 0.44) * 492, dirn(0.48 * e, 0.40) * 486], 12, GOLD, 36)
    P = [(-0.24, -0.24), (-0.16, -0.31), (-0.08, -0.24), (0, -0.31), (0.08, -0.24), (0.16, -0.31), (0.24, -0.24)]
    for a, b in zip(P, P[1:]):
        limb(w, [dirn(*a) * 488, dirn(*b) * 488], 13, GOLD, 40)
    w.part = "piping"
    for i in range(54):                                         # the seam
        g = math.tau * i / 54
        d = W.unit(X * math.cos(g) + UP * math.sin(g) - Z * 0.10)
        w.plate(d * 486, d, np.cross(d, Z), (38, 40, 56), GOLD if i % 2 else W.BLUE)
    for i in range(12):                                         # and gathers
        g = math.tau * i / 12
        limb(w, [W.unit(UP * math.cos(a) + (X * math.cos(g) + Z * math.sin(g)) * math.sin(a)) * 474 for a in (0.10, 0.24, 0.38)], 10, GOLD, 34)
    ball(w, UP * 480, 46, UP, GOLD, 26, 9)
    w.part = "tassel"
    for e in (-1, 1):
        for y in (-1, 1):
            c = s * e * 420 + UP * y * 330
            o = W.unit(c)
            ball(w, c + o * 14, 30, UP, GOLD, 21, 9)
            for i in range(6):
                q = W.unit(o * 1.0 + s * 0.22 * math.cos(i) * e + UP * (0.22 * math.sin(i) - 0.35) + f * 0.12 * (i % 3 - 1))
                limb(w, [c + o * 42, c + o * 42 + q * 60, c + o * 40 + q * 118 - UP * 20], 9, RUBY, 28)


def carpet(w, c, go, up, team, mark, k, i, many=11, wide=7):
    """One carpet, with a wave going down it. `go` is the way it is flying."""
    go = W.unit(go)
    side = W.unit(np.cross(up, go))
    up = np.cross(go, side)
    m = 45.0 * k
    for a in range(many):
        x = (a - (many - 1) / 2) * m
        y = 30 * k * math.sin(a * 0.85 + i * 1.9)
        slope = 30 * k * 0.85 / m * math.cos(a * 0.85 + i * 1.9)
        t = W.unit(go + up * slope)
        n = W.unit(up - go * slope)
        for b in range(wide):
            z = (b - (wide - 1) / 2) * m
            edge = a in (0, many - 1) or b in (0, wide - 1)
            mid = abs(a - (many - 1) / 2) / 2.6 + abs(b - (wide - 1) / 2) / 1.7
            tm = mark if edge else W.BLUE if 1.05 < mid < 1.75 else mark if mid <= 0.5 else team
            w.part = "carpet"
            w.plate(c + go * x + up * y + side * z, n, t, (m * 0.95, 12, m * math.sqrt(1 + slope * slope) * 0.95), tm)
        if a in (0, many - 1):
            w.part = "fringe"
            e = -1 if a == 0 else 1
            for b in range(2 * wide):
                z = (b - wide + 0.5) * m / 2
                w.plate(c + go * (x + e * (m * 0.5 + 25 * k)) + up * (y + 9 * k * math.sin(b * 1.4)) + side * z, n, W.unit(go * e + up * 0.3 * math.sin(b * 1.4)), (6 * k, 7, 46 * k), W.BLUE if team != W.BLUE else GOLD)


def flying(w):
    """They go round and round with nobody on them."""
    T = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))
    n = 0
    for z, r, many, k, lean, turn in ((430, 800, 5, 1.12, 0.35, 0.35), (-60, 850, 6, 1.12, -0.25, 0.0), (-560, 690, 5, 1.05, 0.55, 0.6)):
        for i in range(many):
            g = math.tau * i / many + turn
            o = X * math.cos(g) + UP * math.sin(g)
            c = o * r + Z * (z + 60 * math.sin(i * 2.1))
            go = W.unit(-X * math.sin(g) + UP * math.cos(g) + Z * 0.22 * math.sin(i * 1.7))
            up = W.unit(-o + go * 0.0 + Z * lean)
            if i == 2 and z < 0:
                up = W.unit(-o * 0.3 + Z * 1.0)                 # they do rolls
            carpet(w, c, go, up, *T[n % 3], k, n)
            n += 1
    w.part = "trail"                                            # sand, still coming out
    for i in range(70):
        g = i * 2.39996
        r = 700 + 240 * abs(math.sin(i * 1.3))
        c = (X * math.cos(g) + UP * math.sin(g)) * r + Z * (-650 + 17 * i)
        if 560 < np.linalg.norm(c) < 1060 and c[2] < 560:
            w.plate(c, W.unit(c), -X * math.sin(g) + UP * math.cos(g), (6, 6, 40), GOLD)


def build(w):
    cushion(w)
    flying(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z < -0.10 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -1.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tassel", "piping", "carpet", "fringe", "trail", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "ride": eye(X * 520 + Z * 700, X * 760 - Z * 200 + UP * 300, UP, 96),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 100, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Zellige", "cytoplasm": ("Fairground", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Camel", "element": "Time", "count": 4},
    {"species": "Porcupine", "element": "Charge", "count": 2},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Kingfisher", "element": "Mass", "count": 3},
]
HIVES = []
