"""A cave with cats in it, all the way up the walls, and not one bit of room between them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, roll, stare, turned

KEY = "aroundone"
SEED = 2129
NAME = "This One Is Round"
DESCRIPTION = "It is warm, and it is dry, and somebody told somebody. There are ninety of them. They have all fitted in. It is a thing that cats can do. The ears of this one go under the chin of that one, and the feet of that one go either side of the ears of the next, and so on, up the wall, and over, and down again on the other side, and if you were to try to slide a piece of paper in anywhere they would all look at you. The core is a cat as well. It got here last. It has been round the whole cave twice, very politely, looking for a gap. There is not a gap. They have all budged up to look. It has been explained to it that it is nobody's fault. It is only that everyone else is the same shape, and this one is round. So it has had to have the middle."
ORIGIN = {
    "maker": "a warm dry place, and word getting about",
    "today": "if you do not fit in at the edges, there is always the middle",
    "needs": "cats in three colours fitted together like a jigsaw over the whole inside of the cave, and one round one",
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


COLS, ROWS, START = 15, 8, -1.55
P = 7                                                           # a cat is seven squares each way
EARS = {(0, 7), (1, 7), (0, 8), (5, 7), (6, 7), (6, 8)}          # what sticks up at the top is missing at the bottom


def cat_shape():
    """Any square of paper with bits cut from the bottom and put back on the top will still cover a wall."""
    body = {(x, y) for x in range(P) for y in range(P)}
    return (body - {(x, y - P) for x, y in EARS}) | EARS


def cats(w):
    """There are ninety of them."""
    shape = sorted(cat_shape())
    for i in range(COLS):
        for j in range(ROWS):
            m, a, _ = roll(i + 0.5, j + 0.5, COLS, START)
            if m @ Z > 0.80:
                continue
            team = (GOLD, JADE, RUBY)[(i + j) % 3]
            face = (W.BLUE, RUBY, GOLD)[(i + j) % 3]
            far = 1040 + 26 * ((i + j) % 3)
            asleep = (i * 5 + j * 3) % 7 in (0, 3)
            def put(x, y, wide, tall, deep, team, part, lift=0.0, spin=0.0):
                d, a, up = roll(i + x / P, j + y / P, COLS, START)
                one = far * math.sin(a) * math.tau / COLS / P
                s = np.cross(up, d)
                w.part = part
                w.plate(d * (far - lift * one), d, W.unit(up * math.cos(spin) + s * math.sin(spin)), (wide * one, deep * one, tall * one), team)
            for x, y in shape:
                put(x + 0.5, y + 0.5, 0.95, 0.95, 0.42, team, "cat")
            for e in (-1, 1):
                if asleep:
                    put(3.5 + 1.35 * e, 4.6, 1.2, 0.34, 0.3, face, "eye", 0.40)
                else:
                    put(3.5 + 1.35 * e, 4.7, 0.95, 1.15, 0.3, face, "eye", 0.40)
                    put(3.5 + 1.35 * e, 4.7, 0.30, 1.0, 0.3, W.BLUE if face != W.BLUE else RUBY, "eye", 0.70)
                for k in (-1, 1):
                    put(3.5 + 2.6 * e, 3.35 + 0.34 * k, 1.7, 0.13, 0.12, W.BLUE, "whisker", 0.55, 0.0)
            put(3.5, 3.6, 0.72, 0.5, 0.35, face, "eye", 0.45)
            for e in (-1, 1):
                put(3.5 + 0.42 * e, 3.05, 0.85, 0.2, 0.3, face, "eye", 0.40, 0.5 * e)


def round_one(w):
    """It has had to have the middle."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.12, ((24, W.BLUE, 44), (60, JADE, 34), (86, GOLD, 18)))
        for i in range(5):                                      # ears
            for j in range(-3, 4):
                if abs(j) > 3.3 - 0.75 * i:
                    continue
                w.plate(UP * (410 + 46 * i) + s * e * (228 + 14 * i) + s * 40 * j + f * 40, W.unit(f + s * 0.2 * e), UP, (38, 22, 44), GOLD)
        for k in (-1, 0, 1):
            limb(w, [dirn(0.20 * e, -0.17 + 0.05 * k) * 492, dirn(0.62 * e, -0.15 + 0.12 * k) * 560, W.unit(dirn(0.95 * e, -0.14 + 0.18 * k)) * 660], 6, W.BLUE, 48)
        arc(w, FACE, UP, [(0.01 * e, -0.22), (0.10 * e, -0.32), (0.24 * e, -0.26)], 22, 20, GOLD)
    turned(w, dirn(0, -0.13) * 466, dirn(0, -0.13), [(0, 40), (20, 30), (34, 8)], lambda t, q: GOLD, course=18, pane=26, thick=10)
    w.part = "stripe"
    for i in range(3):
        x = 0.20 * (i - 1)
        limb(w, [dirn(x, 0.52) * 480, dirn(x * 1.25, 0.86) * 486], 15, GOLD, 40)
    w.part = "tail"
    limb(w, [-f * 420 - UP * 240, -f * 470 - UP * 330 + s * 200, s * 540 - UP * 330 - f * 60, s * 500 - UP * 340 + f * 260, s * 300 - UP * 390 + f * 380], 44, RUBY, 46, lambda t: 1.1 - 0.35 * t)
    for e in (-1, 1):
        limb(w, [s * 130 * e - UP * 440 + f * 120, s * 140 * e - UP * 470 + f * 300], 44, RUBY, 40)


def build(w):
    round_one(w)
    cats(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "stripe", "tail", "cat", "eye", "whisker")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Scales", "cytoplasm": ("Feather", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Longhorn", "element": "Charge", "count": 4},
    {"species": "Lion", "element": "Space", "count": 3},
    {"species": "Siskin", "element": "Mass", "count": 3},
]
HIVES = []
