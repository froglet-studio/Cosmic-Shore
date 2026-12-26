"""The inside of a flying saucer, over a field, with the only one who answered."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "yourleader"
SEED = 1579
NAME = "Take Us to Your Leader"
DESCRIPTION = "The inside of a flying saucer. They came a very long way. They stopped over a field, at about four in the morning, and they put the light on, and they asked for the leader. Only one person looked up. The core is a cow. She has been in here for a quarter of an hour. They have asked her about war. She thought about it for some time, and she went on chewing, and they all wrote that down. They have asked her what her people want. There are four of them, with three eyes each, and they have never met anybody so calm. The smallest one has just asked if they could stay. She has breathed on him. They are going to go home and tell everybody that it is all right."
ORIGIN = {
    "maker": "warm milk, small lights, and a long way to come",
    "today": "a visitor judges a whole body by the first cell it meets",
    "needs": "a round bright cabin with rows of lights, a hatch in the floor, and a cow",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)

PORT = [at(0.20, math.tau * k / 9 + 0.25) for k in range(9)]


def cow(w):
    """She thought about it for some time."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.46 * e, 0.22, [(30, RUBY, 42), (68, W.BLUE, 30), (94, JADE, 26)])
        for k in range(4):                                      # such eyelashes
            g = math.pi * (0.22 + 0.18 * k)
            a, m = spot(FACE, 0.46 * e + 0.24 * math.cos(g), 0.22 + 0.24 * math.sin(g), 498)
            q, _ = spot(FACE, 0.46 * e, 0.22, 498)
            w.plate(a + W.unit(a - q) * 14, m, W.unit(a - q), (16, 18, 48), RUBY)
    w.part = "muzzle"
    turned(w, FACE * 440 - UP * 170, W.unit(FACE - UP * 0.25), [(0, 210), (90, 218), (150, 170), (176, 60)], lambda t, q: RUBY, course=44, pane=52, thick=22)
    for e in (-1, 1):
        a = FACE * 630 - UP * 170 + side * 86 * e
        for k in range(7):
            g = math.tau * k / 7
            o = side * math.cos(g) + UP * math.sin(g)
            w.plate(a + o * 26, FACE, o, (22, 26, 16), GOLD)
    limb(w, [FACE * 650 - UP * 268 - side * 80, FACE * 668 - UP * 290, FACE * 650 - UP * 276 + side * 90], 13, GOLD, 26)
    limb(w, [FACE * 660 - UP * 280 + side * 110, FACE * 700 - UP * 250 + side * 190, FACE * 700 - UP * 180 + side * 250], 10, JADE, 26)
    w.part = "horn"
    for e in (-1, 1):
        a = W.unit(UP * 0.80 + side * 0.52 * e) * 484
        limb(w, [a, a + side * 110 * e + UP * 30, a + side * 160 * e + UP * 150], 40, W.BLUE, 34, lambda t: 1.15 - 0.75 * t)
        w.part = "ear"
        a = W.unit(UP * 0.42 + side * 0.90 * e) * 486
        limb(w, [a, a + side * 120 * e + UP * 10 + FACE * 20, a + side * 240 * e - UP * 50 + FACE * 40], 74, lambda k, n: GOLD if k else JADE, 36, lambda t: 0.6 + 0.6 * math.sin(math.pi * (0.1 + 0.75 * t)))
        w.part = "horn"
    w.part = "curl"
    for k in range(-2, 3):
        a = W.unit(UP + side * 0.20 * k + FACE * 0.45) * 484
        limb(w, [a, a + UP * 50 + FACE * 60, a + UP * 10 + FACE * 110 + side * 14 * k], 26, JADE, 30, lambda t: 1.2 - 0.5 * t)


def visitor(w, c, look, size, hands, k):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -60), p(0, -30), p(2, 6)], 25, JADE, 13, lambda t: 1.35 - 0.6 * t)
    ball(b, p(4, 44), 38, u, JADE, 15, 10)
    for i in (-1, 0, 1):                                        # three eyes each
        q = p(26, 84 + (14 if i == 0 else 0), 26 * i)
        limb(b, [p(8, 70, 16 * i), q], 5, JADE, 11)
        ball(b, q, 14, u, GOLD, 10, 7)
        b.plate(q + f * 19, f, u, (10, 6, 10), RUBY)
    for j in (-1, 0, 1):
        b.plate(p(44, 32 - 2 * abs(j), 10 * j), f, s, (6, 6, 9), RUBY)
    for e, h in zip((-1, 1), hands):
        limb(b, [p(4, 0, 20 * e), p(18, -8 + 14 * h, 40 * e), p(44, -6 + 40 * h, 40 * e)], 6, JADE, 12)
        ball(b, p(50, -4 + 42 * h, 40 * e), 9, u, GOLD, 8, 6)
        limb(b, [p(4, -72, 16 * e), p(20, -74, 18 * e)], 9, GOLD, 11)


def saucer(w):
    w.part = "visitor"
    for k, (lo, r, size, hands) in enumerate(((2.30, 820, 2.3, (0.9, 0.3)), (0.78, 860, 2.2, (0.2, 0.9)), (0.30, 880, 2.0, (0.5, 0.5)))):
        d = at(0, lo)
        c = d * r - UP * (60 + 10 * k)
        look = W.unit(-d + Z * 0.7)
        w.part = "visitor"
        visitor(w, c, look, size, hands, k)
        p, f, u, s = loose(c, UP, look)
        w.part = "note"                                         # they all wrote that down
        q = c + f * 122 + s * (-92 if k == 0 else 92) + UP * (10 if k else 0)
        n = W.unit(-f + UP * 0.8)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1, 2):
                w.plate(q + s * 26 * i + np.cross(n, s) * 26 * j, n, s, (24, 11, 24), GOLD if j % 2 else W.BLUE)
        ledge(w, c, d, 86 * size, None, 2, (-1, 2))
    w.part = "visitor"                                          # the smallest one
    c = np.cross(UP, FACE) * -330 + FACE * 700 - UP * 400
    visitor(w, c, W.unit(-FACE + np.cross(UP, FACE) * 0.7), 1.2, (1.0, 1.0), 4)
    limb(w, [c - UP * 100, W.unit(c - UP * 100) * 1080], 14, GOLD, 36)
    w.part = "desk"                                             # small lights
    for k in range(64):
        lo = math.pi / 2 + 0.90 + (math.tau - 1.80) * k / 63
        d = at(0, lo)
        t = np.cross(UP, d)
        w.plate(d * 1010 - UP * 160, W.unit(UP * 0.8 - d), t, (150, 26, 70), W.BLUE)
        for j in range(2):
            q = d * (985 + 40 * j) + UP * (-150 + 46 * j)
            w.plate(q, W.unit(UP * 0.8 - d), t, (24, 16, 34), (RUBY, GOLD, JADE)[(k * 5 + j * 2 + k // 7) % 3])
    w.part = "port"
    for d in PORT:
        t, v = W.tangent_pair(d)
        for k in range(18):
            g = math.tau * k / 18
            o = t * math.cos(g) + v * math.sin(g)
            w.plate(d * 1050 + o * 128, W.unit(d - o * 0.4), o, (math.tau * 128 / 18 * 0.93, 30, 36), GOLD)
    w.part = "ring"
    for la, team in ((0.72, RUBY), (0.98, JADE), (-0.55, GOLD)):
        n = int(60 * math.cos(la))
        for k in range(n):
            d = at(la, math.tau * k / n)
            w.plate(d * 1050, d, UP, (46, 24, 46), team if k % 2 else W.BLUE)
    w.part = "hatch"                                            # they put the light on
    for r, team in ((250, GOLD), (310, RUBY)):
        n = int(math.tau * r / 60)
        for k in range(n):
            g = math.tau * k / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r - UP * 960, W.unit(UP - o * 0.5), o, (math.tau * r / n * 0.93, 30, 48), team)
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(5):
            q = o * (190 + 4 * j) - UP * (560 + 82 * j)
            w.plate(q, o, UP, (18, 12, 66), GOLD)


def build(w):
    cow(w)
    saucer(w)
    wall(w, hole=lambda d: d[1] < -0.965 or any(d @ p > math.cos(0.105) for p in PORT), rows=36, wide=136)

    def hide(d):
        a = math.sin(3.1 * d[0] + 1.2) + math.sin(3.7 * d[1] - 0.8) + math.sin(2.9 * d[2] + 2.4)
        if d @ FACE < -0.72:
            return RUBY
        return JADE if a > 0.72 and d @ FACE < 0.70 or d @ W.unit(FACE + np.cross(UP, FACE) * 0.62 + UP * 0.30) > 0.91 else GOLD

    w.part = "floor"
    floor(w, UP, FLOOR, hide)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.46, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "muzzle", "horn", "ear", "curl", "visitor", "note", "desk", "port", "hatch", "ring", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + UP * 70, UP * 0, UP, 122),
    "cow": eye(FACE * 1020 + UP * 40, UP * 10, UP, 104),
    "visitor": eye(X * 180 + Z * 970 + UP * 40, at(-0.06, 2.28) * 840, UP, 92),
    "notes": eye(-X * 180 + Z * 970 + UP * 40, at(-0.06, 0.66) * 860, UP, 92),
    "desk": eye(X * 760 - Z * 140 + UP * 40, X * 100 - Z * 900 - UP * 100, UP, 112),
    "hatch": eye(-X * 500 - Z * 560 + UP * 60, -UP * 900, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Honeycomb", "cytoplasm": ("Splinter", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Comet", "element": "Time", "count": 4},
    {"species": "Grasshopper", "element": "Charge", "count": 4},
    {"species": "Starling", "element": "Space", "count": 4},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
