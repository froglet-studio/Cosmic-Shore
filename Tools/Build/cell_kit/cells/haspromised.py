"""The mouth of a crocodile, wide open, with a small bird in it who does the floors."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "haspromised"
SEED = 1423
NAME = "He Has Promised"
DESCRIPTION = "The inside of a crocodile's mouth, with the crocodile being very good. The core is the bird who cleans. She comes on Thursdays. She has a lamp, and a mop, and two of her nephews, who are learning. The arrangement is that she does the whole place, right to the back, and he does not shut it. He has promised. It has worked for eleven years. She says that it is all a matter of trust, and of keeping an eye on the light. Somebody has left a boot in here, and she has not liked to ask. The youngest nephew is under the tongue. He has just found out where crocodiles are ticklish."
ORIGIN = {
    "maker": "a river, a great many teeth, and a deal",
    "today": "small cells live in the mouth of a large one, and clean it, and it lets them",
    "needs": "two rows of great teeth with the daylight between them, a long tongue, and a throat at the back",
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

THROAT = W.unit(-Z + UP * 0.05)


def bird(w):
    """She does the teeth."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.34 * e, 0.14, [(22, RUBY, 36), (60, W.BLUE, 34), (98, GOLD, 32)])
    w.part = "beak"
    limb(w, [FACE * 450 - UP * 60, FACE * 560 - UP * 80, FACE * 680 - UP * 110], 66, GOLD, 34, lambda t: 1.05 - 0.88 * t)
    w.part = "lamp"                                             # she has a lamp
    for k in range(34):
        g = math.tau * k / 34
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(o * 400 + UP * 262, W.unit(o + UP * 0.5), UP, (70, 22, 40), RUBY)
    turned(w, FACE * 440 + UP * 300, W.unit(FACE + UP * 0.25), [(0, 40), (50, 74), (74, 84), (80, 60)], lambda t, q: GOLD, course=26, pane=34, thick=13)
    w.part = "crest"
    for k in range(5):
        x = 0.17 * (k - 2)
        a = W.unit(UP * math.cos(x) + side * math.sin(x) - FACE * 0.25) * 474
        limb(w, [a, a * 1.18 - FACE * 40, a * 1.30 - FACE * 130], 26, JADE, 34, lambda t: 1.1 - 0.7 * t)
    w.part = "bib"
    for a in range(4):
        for k in range(-4 + a // 2, 5 - a // 2):
            q, m = spot(FACE, 0.135 * k, -0.50 - 0.15 * a, 484)
            w.plate(q, m, UP, (56, 20, 62), W.BLUE)
    w.part = "wing"
    for e in (-1, 1):
        s = W.unit(side * e * 0.92 - UP * 0.30 + FACE * 0.2) * 484
        h = side * e * 560 - UP * 120 + FACE * 600 if e > 0 else side * e * 640 + UP * 40 + FACE * 480
        limb(w, [s, side * e * 680 - UP * 240 + FACE * 290, h], 52, JADE, 40, lambda t: 1.15 - 0.3 * t)
        for j in range(4):
            limb(w, [h, h + side * e * (70 - 34 * j) + UP * (70 + 8 * j)], 17, JADE, 28, lambda t: 1.15 - 0.4 * t)
        if e > 0:
            w.part = "mop"
            q = h - side * e * 20
            limb(w, [q + UP * 300 - FACE * 40, q - UP * 330 + FACE * 90], 17, GOLD, 34)
            c = q - UP * 340 + FACE * 92
            for j in range(12):
                g = math.tau * j / 12
                v = side * math.cos(g) + FACE * math.sin(g)
                limb(w, [c + v * 18, c + v * 74 - UP * 40, c + v * 112 - UP * 130], 17, W.BLUE, 28, lambda t: 1.15 - 0.35 * t)
        w.part = "wing"


def nephew(w, c, look, size, hold):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "nephew"
    ball(b, p(0, 0), 44, u, JADE, 17, 12)
    ball(b, p(12, 58), 27, u, JADE, 14, 10)
    limb(b, [p(34, 56), p(62, 50)], 11, GOLD, 12, lambda t: 1.15 - 0.8 * t)
    for e in (-1, 1):
        ball(b, p(31, 68, 13 * e), 8, u, W.BLUE, 7, 6)
        b.plate(p(40, 68, 13 * e), f, u, (5, 5, 6), RUBY)
        limb(b, [p(4, 12, 38 * e), p(26, 2, 58 * e), p(50, 18, 48 * e)], 11, JADE, 14, lambda t: 1.2 - 0.5 * t)
        limb(b, [p(4, -40, 16 * e), p(8, -72, 16 * e), p(26, -76, 18 * e)], 5, GOLD, 13)
    if hold:
        limb(b, [p(50, 26, -52), p(66, 60, -10), p(50, 26, 52)], 5, RUBY, 13)
        limb(b, [p(-6, 80), p(4, 90), p(30, 84)], 8, RUBY, 12)


def mouth(w):
    n = 22
    for k in range(n):
        g = math.pi / 2 + (k + 0.5 - n / 2) * (math.tau * 0.80 / n)
        big = 1.0 + 0.28 * math.sin(k * 2.2)
        for e in (-1, 1):
            root = at(0.52 * e, g + (0.5 * math.tau * 0.80 / n if e < 0 else 0)) * 1096
            inn = -root * np.array([1, 0, 1]) / 1096
            w.part = "tooth"
            pts = [root - UP * 20 * -e, root - UP * e * 130 * big + inn * 20, root - UP * e * 270 * big + inn * 60]
            limb(w, pts, 82, W.BLUE, 36, lambda t: 1.0 - 0.88 * t)
            w.part = "gum"
            for j in range(9):
                a = math.tau * j / 9
                o = X * math.cos(a) + Z * math.sin(a)
                w.plate(root + o * 96 - UP * e * 58, W.unit(o - UP * 0.5 * e), UP, (60, 26, 62), RUBY)
    w.part = "tongue"
    for i in range(-4, 5):
        for j in range(19):
            z = -760 + 78 * j
            wide = 62 * math.sqrt(max(0.05, 1 - max(0, (j - 11) / 7.4) ** 2))
            y = -640 + 0.00022 * z * z - 5.0 * i * i + (34 if i == 0 else 0) * -1 + 30 * math.sin(j * 0.5)
            q = X * wide * i + Z * z + UP * y
            if np.linalg.norm(q) < 1110:
                w.plate(q, W.unit(UP + X * 0.16 * i - Z * 0.00044 * z), Z, (wide * 0.94, 26, 74), RUBY)
    w.part = "throat"
    u, v = W.tangent_pair(THROAT)
    for a in range(3):
        R = 330 - 20 * a
        many = 34
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(THROAT * (990 + 56 * a) + o * R, o, THROAT, (math.tau * R / many * 0.94, 28, 52), RUBY if a % 2 == 0 else JADE)
    limb(w, [THROAT * 1000 + UP * 300, THROAT * 990 + UP * 180, THROAT * 990 + UP * 70], 44, RUBY, 34, lambda t: 0.55 + 0.75 * t)
    w.part = "boot"                                             # she has not liked to ask
    c = at(-0.34, 3.72) * 860
    turned(w, c, UP, [(0, 46), (110, 42), (190, 52)], lambda t, g: GOLD, course=34, pane=36, thick=13)
    limb(w, [c + UP * 26, c + UP * 14 + X * 60, c + UP * 8 + X * 126], 42, GOLD, 32, lambda t: 1.0 - 0.12 * t)


def build(w):
    bird(w)
    nephew(w, X * 330 - UP * 470 + Z * 660, W.unit(X * 0.4 + Z), 1.5, True)
    nephew(w, -X * 390 - UP * 470 + Z * 600, W.unit(-X * 0.8 + Z * 0.8), 1.5, False)
    mouth(w)
    wall(w, team=lambda d: W.BLUE, hole=lambda d: d @ THROAT > math.cos(0.33) or (abs(d[1]) < 0.36 and d @ THROAT < 0.80), rows=40)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.2 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "beak", "lamp", "mop", "crest", "wing", "bib", "nephew", "tooth", "gum", "tongue", "boot", "throat", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + X * 20 + UP * 20, -UP * 10, UP, 122),
    "bird": eye(FACE * 1010 + UP * 30, UP * 10, UP, 94),
    "teeth": eye(X * 60 + Z * 960 - UP * 40, X * 900 + Z * 260, UP, 100),
    "nephew": eye(-X * 60 + Z * 1040 - UP * 230, -X * 330 - UP * 450 + Z * 600, UP, 90),
    "throat": eye(X * 640 + Z * 200 + UP * 60, -Z * 960 - UP * 60, UP, 106),
    "back": eye(-Z * 860 + X * 60 + UP * 60, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Welldeep", "cytoplasm": ("Gull", "streams"), "sky": "River"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Olm", "Space"), ("Firefly", "Charge"), ("Harvestman", "Time"))]
HIVES = []
