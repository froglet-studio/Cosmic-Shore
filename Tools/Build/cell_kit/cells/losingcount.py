"""A cave with a lion in it, and some zebras, and he would like to know how many."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, stare, turned

KEY = "losingcount"
SEED = 2203
NAME = "He Keeps Losing Count"
DESCRIPTION = "He is not even hungry. The core is a lion. He only wants to know. There are stripes going up, and there are stripes going along, and he knows that some of it is zebras and that the rest of it is not. He got as far as eleven this morning. Then eleven looked at him, and four of them said something to each other, and what he had thought was a gap walked off. He has tried it with one eye shut. He has tried starting from the other end. His wife says, just pick one. She has said it several times. He says that it is the principle of the thing. He has a headache right across here. They have been told that if they stand perfectly still then he cannot see them, and it is quite true, and it is getting on for lunch time, and one of them has the hiccups."
ORIGIN = {
    "maker": "stripes that go two ways",
    "today": "it is hard to see a thing that has the same edges as everything else",
    "needs": "stripes all over the cave, with zebras that only show where the stripes change direction, and a lion with a paw to his brow",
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


COLS, START = 80, -1.86
ZEBRA = """
...x.x............
...xxxx...........
..xxxxxx..........
.xxxxxxx..........
xxxxxxxx.........x
xxx.xxxxxxxxxxxxxx
xx..xxxxxxxxxxxxxx
....xxxxxxxxxxxxxx
....xxxxxxxxxxxxxx
....xxxxxxxxxxxxxx
....xxxxxxxxxxxxxx
....xxxx.....xxxxx
....xx.x.....xx.xx
....xx.x.....xx.xx
....xx.x.....xx.xx
....xx.x.....xx.xx
""".split()
HERD = [(2, 3), (29, 5), (56, 3), (15, 24), (42, 22), (69, 24)]


def zebra(x, y):
    """Is this bit of it a zebra?"""
    for hx, hy in HERD:
        i, j = (x - hx) % COLS, hy + len(ZEBRA) - 1 - y
        if i < len(ZEBRA[0]) and 0 <= j < len(ZEBRA) and ZEBRA[j][i] == "x":
            return True
    return False


def stripes(w):
    """They only have to stand still."""
    for y in range(42):
        for x in range(COLS):
            z = zebra(x, y)
            near = any(zebra(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
            if not (y % 2 if z else x % 4 < 2 and not near):    # a thin line of nothing goes round each of them
                continue
            d, a, up = roll(x + 0.5, y + 0.5, COLS, START)
            if d @ Z > 0.80:
                continue
            one = 1040 * math.sin(a) * math.tau / COLS
            w.part = "zebra" if z else "stripe"
            w.plate(d * (1015 if z else 1050), d, up, (0.98 * one, 0.35 * one, 0.98 * one), RUBY)
    w.part = "eye"
    for hx, hy in HERD:
        d, a, up = roll(hx + 3.6, hy + len(ZEBRA) - 3.4, COLS, START)
        one = 1040 * math.sin(a) * math.tau / COLS
        w.ring(d * (1000 - one), d, 0.62 * one, 7, 0.7 * one, 0.4 * one, GOLD, fill=0.95)
        d, a, up = roll(hx + 1.0, hy + len(ZEBRA) - 6.0, COLS, START)
        w.plate(d * (1000 - one), d, up, (1.7 * one, 0.4 * one, 1.7 * one), JADE)


def lion(w):
    """It is the principle of the thing."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    stare(w, FACE, UP, 0.27, 0.16, ((22, RUBY, 42), (56, W.BLUE, 32), (78, JADE, 18)))
    limb(w, [dirn(-0.44, 0.14) * 484, dirn(-0.27, 0.20) * 494, dirn(-0.11, 0.12) * 484], 16, RUBY, 34)
    for e in (-1, 1):
        limb(w, [dirn(0.10 * e, 0.36) * 490, dirn(0.27 * e, 0.44) * 498, dirn(0.44 * e, 0.34) * 488], 15, JADE, 36)
        limb(w, [dirn(0.0, -0.20) * 506, dirn(0.05 * e, -0.32) * 510, dirn(0.22 * e, -0.38) * 496], 13, RUBY, 28)
        for k in range(3):
            limb(w, [dirn(0.24 * e, -0.16 - 0.06 * k) * 500, W.unit(dirn(0.52 * e, -0.12 - 0.12 * k)) * 600], 5, W.BLUE, 44)
    d = dirn(0, -0.10)
    turned(w, d * 440, d, [(0, 120), (44, 100), (70, 62), (78, 20)], lambda t, q: GOLD, course=34, pane=38, thick=13)
    ball(w, d * 520 + UP * 24, 34, UP, RUBY, 22, 11)
    w.part = "mane"
    for ring, (r, lean, many, team) in enumerate(((455, 0.10, 26, GOLD), (450, -0.35, 28, JADE))):
        for i in range(many):
            g = math.tau * (i + 0.5 * ring) / many
            o = s * math.cos(g) + UP * math.sin(g)
            d = W.unit(o + f * lean)
            v = W.unit(o - f * 0.25)
            q = np.cross(f, o)
            n = 150 + 26 * math.sin(i * 2.3)
            limb(w, [d * r, d * r + v * n * 0.55 + q * 14, d * r + v * n + q * 46], 34, team, 40, lambda t: 1.2 - 0.95 * t)
    w.part = "paw"                                              # right across here
    P = [-s * 640 - UP * 420 + f * 40, -s * 690 - UP * 140 + f * 220, -s * 470 + UP * 150 + f * 420, -s * 230 + UP * 270 + f * 450]
    limb(w, P, 50, GOLD, 46)
    c = P[-1]
    ball(w, c, 66, UP, GOLD, 30, 15)
    for k in range(3):
        ball(w, c + s * 62 + UP * (38 * (k - 1)) + f * 14, 26, UP, GOLD, 18, 9)


def pad(w):
    """He got as far as eleven this morning."""
    w.part = "pad"
    f, s = FACE, np.cross(UP, FACE)
    c = s * 640 - UP * 250 + f * 230
    n = W.unit(f - s * 0.4 + UP * 0.25)
    b = W.unit(np.cross(UP, n))
    v = np.cross(n, b)
    for i in range(-3, 4):
        for j in range(-3, 4):
            w.plate(c + b * 44 * i + v * 44 * j, n, v, (42, 13, 42), JADE)
    for row, many in enumerate((5, 5, 1)):
        for k in range(min(many, 4)):
            w.plate(c + b * (30 * k - 66) + v * (92 - 88 * row) + n * 15, n, v, (11, 9, 62), W.BLUE)
        if many == 5:
            w.plate(c - b * 21 + v * (92 - 88 * row) + n * 25, n, W.unit(b + v * 0.35), (11, 9, 150), W.BLUE)
    limb(w, [s * 430 - UP * 230, s * 540 - UP * 330 + f * 90, c - v * 120 + n * 10], 48, GOLD, 42)


def build(w):
    lion(w)
    pad(w)
    stripes(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "paw", "mane", "pad", "eye", "zebra", "stripe")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waterhole", "membrane": "Justthefringe", "cytoplasm": ("Coin", "streams"), "sky": "Highplace"}
FLORA = [
    {"species": "Acacia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.65},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Zebra", "element": "Mass", "count": 4},
    {"species": "Lion", "element": "Time", "count": 3},
    {"species": "Giraffe", "element": "Charge", "count": 3},
    {"species": "Vulture", "element": "Space", "count": 3},
    {"species": "Egret", "element": "Mass", "count": 3},
]
HIVES = []
