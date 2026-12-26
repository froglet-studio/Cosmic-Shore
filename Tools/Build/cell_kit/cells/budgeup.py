"""A sea cave with a great many walruses in it, and room for one more."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, hull, limb, loose, stare

KEY = "budgeup"
SEED = 1777
NAME = "Budge Up"
DESCRIPTION = "There is a whole coast out there. There are miles of it, and nobody is on it. They have all come in here. They are lying on the floor, and on the ledges, and on each other, and every so often somebody at the bottom says that he cannot feel his flipper. The core is the oldest. He has the best whiskers, and the best spot, and he has had it since he was thin. He has not moved since Monday. There is one more in the doorway, and he is wet, and he is looking at everybody very hopefully. Nobody has met his eye. In a minute somebody will say it. Then they will all have to roll over at the same time, on three, and it will go right round the cave, and come back."
ORIGIN = {
    "maker": "cold feet, and a very large family",
    "today": "warmth is shared by lying close, and the ones in the middle take turns",
    "needs": "great fat bodies heaped on ledges all round, each with two long tusks, and a huge whiskered face in the middle",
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


def walrus(w, c, up, look, team, size, k, head=0.0):
    """Mostly this is one shape. `head` is how far it has bothered to lift it."""
    p, f, u, s = loose(c, up, look)
    b = Big(w, c, size * 1.22)
    hull(b, p(0, 0), f, u, [(-150, 12, 16, -22), (-120, 30, 42, -14), (-50, 58, 72, 6), (30, 66, 78, 14), (84, 54, 62, 26 + 16 * head), (112, 38, 44, 36 + 26 * head)], team, pane=33, thick=12)
    h = p(136, 44 + 46 * head)
    ball(b, h, 42, u, team, 22, 12)
    other = GOLD if team != GOLD else JADE
    for e in (-1, 1):
        ball(b, h + f * 32 - u * 8 + s * 17 * e, 20, u, W.BLUE, 15, 10)                 # what the whiskers are kept in
        limb(b, [h + f * 38 - u * 24 + s * 17 * e, h + f * 48 - u * 62 + s * 20 * e, h + f * 40 - u * 104 + s * 23 * e], 8.5, other, 20, lambda t: 1.25 - 0.6 * t)
        b.plate(h + f * 32 + u * 20 + s * 17 * e, W.unit(f + u * 0.4), u, (10, 9, 6 if k % 3 else 12), other)
        for i in range(3):
            b.plate(h + f * 40 + s * (36 + 4 * i) * e + u * (2 - 11 * i), u, W.unit(s * e + f * 0.3 - u * 0.25 * i), (4, 4, 24), W.BLUE)
        b.plate(p(58, -30, 80 * e), W.unit(u + s * 0.35 * e), W.unit(s * e + f * 0.3), (46, 11, 58), team)
        b.plate(p(76, -42, 124 * e), W.unit(u + s * 0.2 * e), W.unit(s * e + f * 0.8), (40, 10, 42), team)
        b.plate(p(-170, -24, 20 * e), u, W.unit(-f + s * 0.6 * e), (34, 10, 52), team)


HEAP = [  # where, how high up the wall, which way it is lying, size, team, head
    (0.60, -0.42, 0.4, 1.12, GOLD, 0.5), (0.18, -0.46, 1.3, 1.0, RUBY, 0.0), (0.42, -0.08, -0.3, 0.92, JADE, 0.7),
    (2.52, -0.42, -0.4, 1.12, JADE, 0.4), (2.96, -0.46, -1.2, 1.0, GOLD, 0.0), (2.72, -0.08, 0.4, 0.92, RUBY, 0.8),
    (3.50, -0.36, 0.5, 1.1, RUBY, 0.2), (3.92, -0.42, -0.5, 1.1, JADE, 0.6), (4.36, -0.36, 0.6, 1.15, GOLD, 0.0), (4.80, -0.42, -0.4, 1.1, RUBY, 0.5), (5.24, -0.36, 0.5, 1.1, JADE, 0.1), (5.70, -0.42, -0.6, 1.05, GOLD, 0.6),
    (3.70, 0.04, -0.2, 0.92, GOLD, 0.5), (4.56, 0.02, 0.2, 0.92, JADE, 0.6), (5.02, 0.04, -0.3, 0.92, GOLD, 0.3), (5.90, 0.0, 0.3, 0.9, RUBY, 0.7),
    (0.62, 0.42, 0.2, 0.95, RUBY, 0.3), (2.50, 0.42, -0.2, 0.95, GOLD, 0.2), (3.30, 0.46, 0.2, 0.95, JADE, 0.2), (4.05, 0.46, -0.2, 0.95, RUBY, 0.4), (4.75, 0.46, 0.2, 0.95, JADE, 0.3), (5.50, 0.46, 0.2, 0.95, GOLD, 0.6), (0.02, 0.40, 0.3, 0.95, GOLD, 0.4), (3.08, 0.06, 0.3, 0.92, JADE, 0.4),
    (0.10, -0.86, 0.3, 1.1, JADE, 0.4), (0.95, -0.92, -0.3, 1.1, RUBY, 0.2), (2.20, -0.92, 0.3, 1.1, GOLD, 0.5), (3.05, -0.86, -0.3, 1.1, RUBY, 0.3), (3.95, -0.88, 0.3, 1.1, GOLD, 0.2), (4.72, -0.88, 0.2, 1.1, JADE, 0.6), (5.50, -0.88, -0.2, 1.1, RUBY, 0.4)]


def ledges(w):
    """All of them taken."""
    w.part = "ledge"
    for lo, la, turn, size, team, head in HEAP:
        d = at(la, lo)
        c = d * 960 - UP * 88 * size
        o = W.unit(d - UP * d[1])
        s = np.cross(UP, o)
        for i in range(-2, 3):
            for j in range(-1, 2):
                if (i, j) in ((-2, -1), (2, -1)):
                    continue
                w.plate(c + s * 84 * size * i + o * (76 * size * j + 20) - UP * 8 * abs(i), W.unit(UP + o * 0.05 * i), s, (70 * size, 26, 78 * size), W.BLUE)


def old_one(w):
    """He has had it since he was thin."""
    f, u = FACE, UP
    s = np.cross(u, f)
    dirn = lambda x, y: W.unit((f * math.cos(y) + u * math.sin(y)) * math.cos(x) + s * math.sin(x))      # noqa: E731
    w.part = "face"
    for e in (-1, 1):
        stare(w, f, UP, 0.42 * e, 0.38, ((22, JADE, 40), (58, W.BLUE, 30), (88, JADE, 26)))
    w.part = "muzzle"
    for e in (-1, 1):
        m = dirn(0.24 * e, -0.10)
        ball(w, m * 498, 112, UP, RUBY, 36, 16, skip=lambda o, m=m: float(o @ m) < -0.25)
        w.part = "tusk"
        a = dirn(0.20 * e, -0.36) * 570
        limb(w, [a, a - UP * 130 + f * 60 + s * 12 * e, a - UP * 280 + f * 70 + s * 26 * e, a - UP * 400 + f * 30 + s * 30 * e], 34, GOLD, 40, lambda t: 1.25 - 0.75 * t)
        w.part = "whisker"
        for i in range(5):
            for j in range(2):
                q = W.unit(m + s * e * (0.10 + 0.10 * j) + UP * (0.12 - 0.07 * i))
                b = m * 498 + W.unit(q * 610 - m * 498) * 118
                go = W.unit(s * e * 1.0 + f * 0.22 + UP * (0.34 - 0.20 * i))
                w.plate(b + go * 74, W.unit(np.cross(go, f)), go, (10, 10, 142), GOLD if (i + j) % 2 else W.BLUE)
        w.part = "muzzle"
    ball(w, dirn(0, 0.06) * 592, 42, UP, JADE, 24, 13)
    w.part = "brow"
    for e in (-1, 1):
        for i in range(5):
            d = dirn((0.22 + 0.09 * i) * e, 0.60 - 0.02 * (i - 2) ** 2)
            w.plate(d * 492, d, W.unit(s * e), (32, 26, 44), GOLD)
    w.part = "fold"                                             # he has a good deal of neck
    for j in range(3):
        for i in range(30):
            g = math.tau * i / 30
            d = W.unit(at(0, g) * 1.0 - UP * (0.95 + 0.42 * j) )
            if d @ f > 0.50 and abs(d @ s) < 0.45:
                continue
            w.plate(d * (500 - 6 * j), d, W.unit(np.cross(UP, d)), (44, 34, math.tau * 470 * math.sqrt(1 - d[1] ** 2) / 30 * 0.92), RUBY)


def build(w):
    old_one(w)
    w.part = "walrus"
    for k, (lo, la, turn, size, team, head) in enumerate(HEAP):
        d = at(la, lo)
        o = W.unit(d - UP * d[1])
        s = np.cross(UP, o)
        look = -o * (0.55 + 0.25 * math.cos(turn)) + s * math.sin(turn + 0.7 * (-1) ** k) + (Z * 0.3 if d[2] > 0 else 0)
        walrus(w, d * 960, UP, look, team, size, k, head)
    ledges(w)
    w.part = "late"                                             # looking at everybody very hopefully
    walrus(w, at(-0.62, 1.57) * 1010 + UP * 0, UP, -Z, JADE, 0.92, 1, 1.5)
    rock(w, lambda d: float(d @ W.unit(Z + UP * 0.10)) > 0.90, rows=26, wide=170)
    w.part = "tooth"                                            # what hangs down
    for k, d in enumerate(W.fibonacci(260)):
        if d[1] < 0.72 or k % 3 == 1:
            continue
        long = 90 + 130 * abs(math.sin(k * 2.9))
        limb(w, [d * 1120, d * 1120 - UP * long], 34, W.BLUE if k % 2 else JADE, 40, lambda t: 1.15 - 0.95 * t)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] > -0.25 else JADE if d[1] > -0.7 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.24, -0.72)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tusk", "muzzle", "whisker", "walrus", "late", "brow", "fold", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * -10, UP, 118),
    "heap": eye(at(0.02, 1.1) * 640, at(-0.22, 0.42) * 960, UP, 98),
    "back": eye(X * 560 - Z * 240 + UP * 140, -Z * 900 - UP * 60, UP, 112),
    "late": eye(at(-0.10, 1.2) * 700, at(-0.55, 1.57) * 1000, UP, 90),
}
PARTS = {"nucleus": "Basalt", "membrane": "Shoal", "cytoplasm": ("Snowflake", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Walrus", "element": "Mass", "count": 3},
    {"species": "Puffin", "element": "Time", "count": 4},
    {"species": "Seal", "element": "Charge", "count": 4},
    {"species": "Narwhal", "element": "Space", "count": 4},
    {"species": "Gull", "element": "Mass", "count": 3},
]
HIVES = []
