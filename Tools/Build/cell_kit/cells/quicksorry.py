"""A cave with a wooden floor that goes all the way round, and somebody learning to dance on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, roll, stare, turned

KEY = "quicksorry"
SEED = 2207
NAME = "Slow, Slow, Quick Quick, Sorry"
DESCRIPTION = "Anybody can learn. It says so on the card. The core has never danced, and there is a wedding on Saturday. The feet have been painted on the floor for him, with numbers, and all that he has to do is to put his own feet on them. The gold ones are his. The blue ones are the lady's. He has very good feet. He has a great deal of them. He goes one, and he goes two, and then three and four come rather close together, and there is a small noise, and he says sorry. She says, again. She has taught four hundred people and she has a stick, and since Tuesday she has worn a bucket on each foot. The floor is wood, and it was laid by a man who had only the one length of plank, and he put them down crooked on purpose, and it came out perfectly."
ORIGIN = {
    "maker": "planks that are all one length, laid crooked",
    "today": "everybody was bad at it once",
    "needs": "planks in zigzags all round the inside of the cave, painted footprints with numbers going round it, a shy dancer, and a teacher with buckets on her feet",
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


COLS, LONG, START = 64, 4, -1.90
DIGITS = {1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc"}            # which of the seven bars are lit


def planks(w):
    """He had only the one length, and he put them down crooked on purpose."""
    cells = {}
    for y in range(-4, 40):
        for k in range(COLS // (2 * LONG)):
            cells[((y + 2 * LONG * k) % COLS, y)] = "along"
    for x in range(COLS):
        for k in range(-2, 7):
            cells[(x, x % (2 * LONG) - 2 * LONG + 1 + 2 * LONG * k)] = "up"
    for (x, y), way in cells.items():
        cx, cy = (x + LONG / 2, y + 0.5) if way == "along" else (x + 0.5, y + LONG / 2)
        d, a, up = roll(cx, cy, COLS, START)
        if d @ Z > 0.78 or a < 0.28:
            continue
        s = np.cross(up, d)
        one = 1080 * math.sin(a) * math.tau / COLS
        w.part = "plank"
        w.plate(d * 1080, d, s if way == "along" else up, (0.90 * one, 0.30 * one, (LONG - 0.10) * one), W.BLUE if way == "along" else RUBY)


def feet(w):
    """The gold ones are his."""
    w.part = "feet"
    for n in range(30):
        x, y = 4.27 * n, 7.0 + 0.78 * n
        left = n % 2
        for who, (dx, team) in enumerate(((0.0, GOLD), (2.1, JADE))):
            if who and n % 2:
                continue
            px = x + dx + (0.6 if left else -0.6)
            py = y + (2.0 if left else -2.0) * (1 if not who else 0.4)
            turn = 0.35 * (1 if left else -1) + 1.2
            d, a, up = roll(px, py, COLS, START)
            if d @ Z > 0.70:
                continue
            s = np.cross(up, d)
            one = 1030 * math.sin(a) * math.tau / COLS
            v = up * math.cos(turn) + s * math.sin(turn)
            q = np.cross(v, d)
            c = d * 1030
            k = one * (1.0 if not who else 0.7)
            for j, wide in enumerate((1.3, 1.7, 1.8, 1.5)):     # the sole
                w.plate(c + v * k * (0.72 * j - 0.1), d, v, (wide * k, 0.3 * k, 0.68 * k), team)
            w.plate(c - v * k * 1.35, d, v, (1.2 * k, 0.3 * k, 1.1 * k), team)       # and the heel
            if not who:                                         # with numbers
                t = c + v * k * 1.0 - d * 0.3 * k
                bars = {"a": (0, .8, 1), "g": (0, 0, 1), "d": (0, -.8, 1), "b": (.42, .4, 0), "c": (.42, -.4, 0), "f": (-.42, .4, 0), "e": (-.42, -.4, 0)}
                for bar in DIGITS[n % 4 + 1]:
                    bx, by, flat = bars[bar]
                    w.plate(t + q * bx * k + v * by * k, d, q if flat else v, (0.20 * k, 0.2 * k, 0.66 * k), RUBY)


def dancer(w):
    """There is a wedding on Saturday."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.28 * e, 0.14, ((22, JADE, 42), (58, W.BLUE, 32), (80, RUBY, 18)))
        limb(w, [dirn(0.12 * e, 0.52) * 490, dirn(0.28 * e, 0.50) * 498, dirn(0.46 * e, 0.38) * 488], 14, JADE, 36)
        limb(w, [dirn(0.16 * e, 1.02) * 470, W.unit(dirn(0.22 * e, 1.10)) * 590, W.unit(dirn(0.36 * e, 1.10)) * 660], 13, JADE, 34)
        ball(w, W.unit(dirn(0.36 * e, 1.10)) * 676, 32, UP, RUBY, 20, 10)
    arc(w, FACE, UP, [(-0.22, -0.26), (-0.10, -0.33), (0.04, -0.28), (0.16, -0.34), (0.26, -0.27)], 14, 20, RUBY)
    w.part = "tie"
    c = f * 462 - UP * 340
    for e in (-1, 1):
        for i in range(3):
            for j in range(-2, 3):
                if abs(j) <= 0.8 + 0.7 * i:
                    w.plate(c + s * e * (40 + 40 * i) + UP * 34 * j, W.unit(f + s * 0.2 * e), UP, (38, 18, 32), JADE)
    w.part = "leg"                                              # he has a great deal of them
    for e in (-1, 1):
        for k in range(5):
            g = 0.62 * (k - 2) + 0.1
            o = W.unit(s * e * math.cos(g) + f * math.sin(g))
            up = 90 if (k + (e > 0)) % 2 else 0
            P = [o * 440 - UP * 210, o * 620 - UP * (170 - up), o * 690 - UP * (330 - up), o * 660 - UP * (480 - up)]
            limb(w, P, 19, GOLD, 36, lambda t: 1.15 - 0.4 * t)
            c = P[-1]
            for j in range(3):                                  # in his good shoes
                w.plate(c + o * (34 * j) - UP * 14, UP, o, (46 - 7 * j, 34 - 8 * j, 32), RUBY)


def teacher(w):
    """She says, again."""
    c = at(-0.20, 0.52) * 830
    look = W.unit(-c * np.array([1, 0, 1]) + Z * 480)
    w.part = "teacher"
    q, f, u, s, h = person(w, c, look, JADE, GOLD, 1.4)
    ball(w, h + u * 52, 26, UP, RUBY, 18, 9)
    for e in (-1, 1):
        turned(w, q(6, -170, 34 * e), UP, [(0, 30), (66, 42)], lambda t, a: RUBY, course=22, pane=24, thick=8)
        limb(w, [q(0, -92, 24 * e), q(4, -140, 34 * e)], 11, JADE, 24)
    limb(w, [q(4, 14, 34), q(30, 20, 66), q(48, 62, 78)], 13, JADE, 26)
    limb(w, [q(48, 20, 78), q(48, 170, 90)], 6, W.BLUE, 34)
    limb(w, [q(4, 14, -34), q(-4, -30, -62), q(26, -44, -40)], 13, JADE, 26)


def build(w):
    dancer(w)
    teacher(w)
    feet(w)
    planks(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tie", "leg", "teacher", "feet", "plank")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Honeycomb", "cytoplasm": ("Petal", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Peafowl", "element": "Mass", "count": 2},
    {"species": "Toucan", "element": "Time", "count": 4},
    {"species": "Crane", "element": "Charge", "count": 4},
    {"species": "PeacockSpider", "element": "Space", "count": 4},
    {"species": "Sloth", "element": "Mass", "count": 3},
]
HIVES = []
