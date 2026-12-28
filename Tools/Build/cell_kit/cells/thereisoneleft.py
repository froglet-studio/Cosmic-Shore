"""An ice cave with a stove in it, at ten in the morning, on the twenty-fifth of December."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, turned

KEY = "thereisoneleft"
SEED = 2089
NAME = "There Is One Left"
DESCRIPTION = "He is asleep. The core is Father Christmas, and he got in at six, and he sat down to take off one boot. That was as far as it went. The reindeer have got the good chairs. They are lying on their backs with their feet in the air, and the one with the nose has still got it on. It has all been done. It was every chimney there is, in one night, in the snow, and nobody saw, and nobody was missed. Two of the elves are folding up the sack. They have turned it inside out, to shake it. One of them has stopped. It was right down in the corner. It is quite a small one, with a ribbon. They have both read the label. They have looked at him, and they have looked at the clock. The littler one has started, very quietly, to put on the boots."
ORIGIN = {
    "maker": "the one night of the year, and the morning after it",
    "today": "nobody who matters is ever missed, if somebody small is still awake",
    "needs": "an old man with an enormous beard fast asleep, reindeer on their backs in armchairs, an empty sack, and two elves with one parcel",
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


def old_man(w):
    """He sat down to take off one boot."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):                                           # shut
        arc(w, FACE, UP, [(0.14 * e, 0.10), (0.30 * e, 0.03), (0.46 * e, 0.10)], 22, 22, RUBY)
        limb(w, [dirn(0.12 * e, 0.27) * 490, dirn(0.30 * e, 0.34) * 498, dirn(0.50 * e, 0.24) * 488], 22, W.BLUE, 34)
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            d = dirn(0.48 * e + 0.085 * a, -0.12 + 0.085 * b)
            w.plate(d * 474, d, UP, (37, 16, 37), RUBY)
    ball(w, dirn(0, -0.04) * 482, 50, UP, RUBY, 26, 10)
    w.part = "beard"
    for r in range(6):
        y = -0.28 - 0.17 * r
        n = 13 - r
        for i in range(n):
            x = (i - (n - 1) / 2) * (0.125 + 0.012 * r)
            d = dirn(x, y - 0.35 * x * x * 0.3)
            o = W.unit(-UP + f * (0.55 - 0.10 * r) + s * x * 0.7)
            limb(w, [d * (478 + 6 * r), d * (482 + 6 * r) + o * 46, d * (478 + 6 * r) + o * 88 + s * 9 * math.sin(i * 2 + r)], 23, W.BLUE, 34, lambda t: 1.2 - 0.75 * t)
    for e in (-1, 1):
        limb(w, [dirn(0.04 * e, -0.17) * 508, dirn(0.22 * e, -0.22) * 520, dirn(0.42 * e, -0.17) * 508, dirn(0.54 * e, -0.06) * 496], 25, W.BLUE, 36, lambda t: 1.2 - 0.6 * t)
    w.part = "hat"
    for i in range(40):
        g = math.tau * i / 40
        ball(w, (X * math.cos(g) + Z * math.sin(g)) * 392 + UP * 268, 34, UP, W.BLUE, 34, 9) if i % 2 == 0 else None
    P = [UP * 300, UP * 500 + s * 30, UP * 640 + s * 170, UP * 640 + s * 370, UP * 480 + s * 520]
    limb(w, P, 356, RUBY, 62, lambda t: 1.0 - 0.90 * t ** 0.62)
    ball(w, UP * 430 + s * 536, 62, UP, GOLD, 30, 12)
    w.part = "snore"
    for i, (x, y, k) in enumerate(((250, 330, 22), (350, 420, 30), (480, 530, 40))):
        c = f * 560 - s * x * 0.9 + UP * y
        for a, b, l in ((-s * -1, UP * k * 1.0, 1.8), (-s * -1, UP * -k * 1.0, 1.8), (W.unit(UP - s), UP * 0, 2.5)):
            w.plate(c + b, f, a, (k * 0.42, 12, k * l), GOLD)


def reindeer(w, c, look, team, nose):
    """On their backs, with their feet in the air."""
    p, f, u, s = loose(c, UP, look)
    w.part = "chair"
    box(w, p(0, -70), s, UP, f, (180, 40, 150), RUBY if team != RUBY else JADE)
    for e in (-1, 1):
        box(w, p(0, -34, 100 * e), s, UP, f, (34, 90, 150), RUBY if team != RUBY else JADE)
    box(w, p(-88, 20), s, UP, f, (200, 200, 34), RUBY if team != RUBY else JADE)
    w.part = "deer"
    ball(w, p(6, 6), 62, UP, team, 28, 11, tall=0.86)
    limb(w, [p(-20, 26), p(-56, 74), p(-52, 124)], 24, team, 28)
    h = p(-40, 148)
    ball(w, h, 36, UP, team, 22, 10)
    limb(w, [h + f * 22, h + f * 70 - u * 6], 22, team, 22, lambda t: 1.1 - 0.25 * t)
    ball(w, h + f * 78 - u * 2, 17 if nose else 11, UP, nose or W.BLUE, 12, 8)
    for e in (-1, 1):
        w.plate(h + f * 32 + s * 17 * e + u * 14, W.unit(f + u * 0.3), s, (6, 9, 20), W.BLUE)
        limb(w, [h + s * 18 * e + u * 28, h + s * 46 * e + u * 78, h + s * 40 * e + u * 134], 8, GOLD if team != GOLD else W.BLUE, 26)
        limb(w, [h + s * 40 * e + u * 70, h + s * 84 * e + u * 104], 7, GOLD if team != GOLD else W.BLUE, 24)
        limb(w, [h + s * 28 * e + u * 10, h + s * 64 * e + u * 2], 11, team, 20)
        for x in (24, 60):
            limb(w, [p(x, 40, 30 * e), p(x + 16, 96, 38 * e), p(x + 4, 140, 34 * e)], 10, team, 26)
            ball(w, p(x + 4, 150, 34 * e), 13, UP, W.BLUE, 11, 7)


def morning(w):
    """It has all been done."""
    def spot(la, lo, r):
        c = at(la, lo) * r
        return c, W.unit(-c * np.array([1, 0, 1]) + Z * 640)
    for la, lo, r, team, nose in ((-0.08, 0.46, 840, JADE, RUBY), (-0.08, 2.68, 840, GOLD, None), (-0.06, 3.7, 850, JADE, None), (-0.06, 4.71, 850, GOLD, None), (-0.06, 5.72, 850, JADE, None)):
        c, look = spot(la, lo, r)
        reindeer(w, c, look, team, nose)
    w.part = "boot"                                             # one of them
    c = at(-0.56, 1.08) * 850
    p, f, u, s = loose(c, UP, W.unit(X + Z * 0.5))
    limb(w, [p(-20, 110), p(-20, 30), p(-14, -10)], 46, JADE, 34)
    limb(w, [p(-20, -14), p(40, -24), p(84, -30)], 40, JADE, 32, lambda t: 1.0 - 0.15 * t)
    w.ring(p(-20, 116), UP, 54, 26, 30, 12, W.BLUE, fill=0.94)
    w.plate(p(24, -68), UP, f, (92, 18, 210), RUBY)
    w.part = "elf"
    for x, team, k in ((-120, JADE, 1.05), (150, RUBY, 0.86)):
        c = at(-0.80, 1.72) * 850 + X * x
        q, f, u, s, h = person(w, c, W.unit(Z * 0.8 - X * np.sign(x) * 0.7), team, GOLD, k)
        P = [h + u * 16 * k, h + u * 62 * k, h + u * 96 * k - f * 26 * k, h + u * 88 * k - f * 62 * k]
        limb(w, P, 34 * k, team, 22, lambda t: 1.0 - 0.85 * t)
        ball(w, P[-1], 10 * k, UP, W.BLUE, 11, 7)
        for e in (-1, 1):
            limb(w, [h + s * 28 * k * e, h + s * 66 * k * e + u * 14 * k], 9 * k, GOLD, 18, lambda t: 1.2 - 0.9 * t)
            limb(w, [q(4, 12, 28 * e), q(34, 4, 34 * e), q(64, 14, 20 * e)], 8 * k, team, 22)
    w.part = "parcel"                                           # it was right down in the corner
    c = at(-0.80, 1.72) * 850 + Z * 86 + X * 6 + UP * 6
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            tm = RUBY if i == 0 or j == 0 else GOLD
            w.plate(c + X * 31 * i + UP * 31 * j + Z * 44, Z, UP, (29, 11, 29), tm)
            w.plate(c + X * 31 * i + Z * 31 * j * 0.9 + UP * 48, UP, Z, (29, 11, 27), tm)
            for e in (-1, 1):
                w.plate(c + X * 48 * e + UP * 31 * i + Z * 28 * j, X, UP, (27, 11, 29), tm)
    for e in (-1, 1):
        w.ring(c + UP * 72 + X * 26 * e, W.unit(Z + X * 0.3 * e), 20, 15, 12, 9, RUBY, fill=0.94)
    w.part = "sack"
    c = at(-1.02, 1.50) * 940
    for i in range(-4, 5):
        for j in range(-2, 3):
            if abs(i) == 4 and abs(j) == 2:
                continue
            q = c + X * 58 * i + Z * 56 * j + UP * (16 * math.sin(i * 1.4 + j) + 8 * math.cos(j * 2.0))
            if np.linalg.norm(q) < 1130:
                w.plate(q, W.unit(UP + X * 0.3 * math.cos(i * 1.4 + j)), X, (54, 14, 57), W.BLUE if (i + j) % 4 else JADE)
    w.part = "stove"
    c = at(0.42, 2.44) * 900
    turned(w, c - UP * 90, UP, [(0, 78), (30, 92), (150, 88), (176, 50)], lambda t, q: W.BLUE, course=36, pane=40, thick=14)
    n = W.unit(-c * np.array([1, 0, 1]) + Z * 300)
    for i in range(-1, 2):
        for j in range(2):
            w.plate(c + n * 98 + W.unit(np.cross(UP, n)) * 34 * i - UP * (34 - 36 * j), n, UP, (30, 12, 32), GOLD if (i + j) % 2 else RUBY)
    limb(w, [c + UP * 80, c + UP * 190], 26, W.BLUE, 36)


def build(w):
    old_man(w)
    morning(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.25 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.95, -1.32)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "beard", "hat", "snore", "deer", "chair", "elf", "parcel", "boot", "stove", "sack", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "elves": eye(Z * 960 - UP * 330, at(-0.78, 1.68) * 850, UP, 84),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "deer": eye(X * 260 + Z * 880, X * 750 + Z * 340 - UP * 40, UP, 84),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Icefishing", "cytoplasm": ("Yuletide", "streams"), "sky": "Backwards"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Stag", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
