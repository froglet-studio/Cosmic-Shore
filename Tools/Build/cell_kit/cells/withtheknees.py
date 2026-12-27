"""A tunnel under a city, with all of its old bones put away very neatly."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, turned

KEY = "withtheknees"
SEED = 2297
NAME = "They Put Him in with the Knees"
DESCRIPTION = "They needed the room upstairs. There were six million of them, and it was done at night, with carts, and it was done with respect. But the man who did the stacking was a tidy man. He put the skulls with the skulls. He put the long bones with the long bones, ends out. He made patterns. There are stripes, and there is a very nice heart. The core was somebody. He had a hat, and he kept it. He has got a good place, with a view, and he does not complain. It is only that he would like to know where the rest of him is. He thinks that the left knee may be four rows down, because it aches when it is going to rain. The lady next to him says, is that yours, I thought that it was mine. They have worked out between them that they have five elbows. On Sundays they all sing. It is mostly the high part."
ORIGIN = {
    "maker": "a city that ran out of room, and a tidy man",
    "today": "in the end everybody is put away with people they did not know",
    "needs": "rows of skulls and rows of bone ends all round the tunnel, laid in stripes, and one skull in a hat",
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


COLS, START = 24, -1.85
SKULL = """
.www.
wwwww
w..w.
wwwww
.w.w.
""".split()


def bones(w):
    """There are stripes, and there is a very nice heart."""
    for j in range(13):
        for i in range(COLS):
            x, y = i + 0.5 + 0.5 * (j % 2), j + 0.5
            d, a, up = roll(x, y, COLS, START)
            if d @ Z > 0.78:
                continue
            s = np.cross(up, d)
            one = 1030 * math.sin(a) * math.tau / COLS
            stripe = j % 4 == 0 or (i + j // 2) % 6 == 0
            if stripe:                                          # a skull
                team = (GOLD, RUBY)[j // 4 % 2] if j % 4 == 0 else JADE
                w.part = "skull"
                ball(w, d * 1030 + up * 0.10 * one, 0.36 * one, up, team, 0.24 * one, 0.09 * one, skip=lambda p, d=d: (p - d * 1030) @ d > 0.12 * one)
                w.plate(d * (1030 - 0.20 * one) - up * 0.30 * one, d, up, (0.42 * one, 0.14 * one, 0.20 * one), team)
                w.part = "socket"
                for e in (-1, 1):
                    w.plate(d * (1030 - 0.40 * one) + s * 0.14 * e * one + up * 0.06 * one, d, up, (0.17 * one, 0.06 * one, 0.20 * one), W.BLUE)
                w.plate(d * (1030 - 0.42 * one) - up * 0.10 * one, d, W.unit(up + s), (0.07 * one, 0.06 * one, 0.07 * one), W.BLUE)
            else:                                               # the ends of the long ones
                w.part = "bone"
                for p in (-0.25, 0.25):
                    for q in (-0.25, 0.25):
                        for e in (-1, 1):
                            w.plate(d * 1050 + s * (p + 0.075 * e) * one + up * q * one, d, W.unit(up + s * 0.35 * e), (0.13 * one, 0.20 * one, 0.20 * one), W.BLUE)


def heart(w):
    """It is a very nice heart."""
    w.part = "heart"
    d, a, up = roll(8.0, 8.2, COLS, START)
    s = np.cross(up, d)
    for i in range(34):
        t = math.tau * i / 34
        x, y = 16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        w.plate(d * 900 + s * x * 7.5 + up * y * 7.5, d, up, (26, 18, 26), RUBY)


def gentleman(w):
    """He had a hat, and he kept it."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):                                           # nobody at home, but the lights are on
        d = dirn(0.29 * e, 0.10)
        for r, team, many in ((104, RUBY, 20), (72, RUBY, 14), (28, JADE, 8)):
            w.ring(d * (476 if r > 30 else 492), d, r, many, 30, 14, team, fill=0.94)
        limb(w, [dirn(0.10 * e, 0.42) * 486, dirn(0.30 * e, 0.42 + 0.05 * e) * 496, dirn(0.48 * e, 0.34) * 486], 15, W.BLUE, 34)
        w.plate(dirn(0.05 * e, -0.14) * 478, dirn(0.05 * e, -0.14), W.unit(UP + s * 0.35 * e), (28, 16, 66), RUBY)
    for i in range(-4, 5):
        d = dirn(0.105 * i, -0.38 + 0.010 * i * i)
        for k in (-1, 1):
            q = W.unit(d + UP * 0.065 * k)
            w.plate(q * 478, q, UP, (42, 18, 52), W.BLUE)
    w.part = "hat"
    n = W.unit(UP + s * 0.16)
    turned(w, UP * 360, n, [(0, 400), (14, 330), (20, 255), (190, 250), (280, 262), (292, 120)], lambda t, q: RUBY if 0.36 < t < 0.48 else JADE, course=52, pane=60, thick=17)
    w.part = "hand"                                             # that may be somebody else's
    c = -s * 640 - UP * 250 + f * 190
    limb(w, [-s * 440 - UP * 280, -s * 560 - UP * 330 + f * 90, c], 22, W.BLUE, 38)
    ball(w, c, 34, UP, W.BLUE, 22, 10)
    for k in range(4):
        g = 0.34 * (k - 1.5)
        v = UP * math.cos(g) - s * math.sin(g)
        for q in range(3):
            limb(w, [c + v * (40 + 34 * q), c + v * (68 + 34 * q)], 9, W.BLUE, 28)


def build(w):
    gentleman(w)
    heart(w)
    bones(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hat", "hand", "heart", "socket", "skull", "bone")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Danse", "cytoplasm": ("Dig", "clumps"), "sky": "Headstones"}
FLORA = [
    {"species": "DevilsFingers", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.1},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MapLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Scutiger", "element": "Mass", "count": 2},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Trapdoor", "element": "Space", "count": 4},
    {"species": "BoneSnake", "element": "Mass", "count": 3},
]
HIVES = []
