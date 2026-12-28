"""The inside of a jumper, from the point of view of somebody who is stuck in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, stare, turned

KEY = "armsup"
SEED = 2161
NAME = "Arms Up"
DESCRIPTION = "It is dark, and it is hot, and it smells of Grandma's. The core is five. He had one arm in, and then he had two, and somebody said arms up, and he put them up, and since then there has been no news. He can see a light. That might be the neck. It might be a sleeve. He went for it once already and it was a sleeve. There are reindeer in here, all the way round, and they are the wrong way about, because this is the back of them. It took her from August. She has done him one every year, and they are always for a boy who is two sizes bigger, or two sizes smaller, and they have both got to be ever so careful about what they say. There are two hands coming up from below. One of them has got hold of his ear. A voice says, nearly there. It said that before."
ORIGIN = {
    "maker": "wool, and love, and no measuring",
    "today": "somebody can be very fond of you and still not know how big you are",
    "needs": "rows and rows of knitted stitches running back to a small bright hole, with reindeer and snowflakes in them, and a small boy with his hair on end",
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


COLS, START = 60, -2.02
DEER = """
.x.x..x.x...
.xxx..xxx...
...x..x.....
....xx......
...xxxx.....
.....xx.....
.....xxxxxx.
.....xxxxxxx
.....xxxxxx.
.....x....x.
.....x....x.
.....x....x.
"""
FLAKE = """
...x..
x..x..
.x.x.x
..xxx.
xxxxxx
..xxx.
.x.x.x
x..x..
...x..
"""
HEART = """
.xx.xx..
xxxxxxx.
xxxxxxx.
.xxxxx..
..xxx...
...x....
"""
TOOTH = """
x..
xx.
"""
BANDS = [(3, TOOTH, RUBY), (6, HEART, JADE), (13, TOOTH, RUBY), (16, DEER, GOLD), (29, TOOTH, RUBY), (32, FLAKE, JADE)]


def stitches(w):
    """It took her from August."""
    for y in range(-4, 38):
        for x in range(COLS):
            d, a, up = roll(x + 0.5, y + 0.5, COLS, START)
            if d @ Z > 0.72 or a > 2.5:
                continue
            team = W.BLUE
            if y < 0:                                           # the neck is ribbed
                team = GOLD if x % 2 else RUBY
            for foot, art, colour in BANDS:
                rows = art.split()
                k = foot + len(rows) - 1 - y
                if 0 <= k < len(rows) and rows[k][x % len(rows[0])] == "x":
                    team = colour
            one = 1040 * math.sin(a) * math.tau / COLS
            s = np.cross(up, d)
            w.part = "neck" if y < 0 else "stitch" if team == W.BLUE else "picture"
            for e in (-1, 1):                                   # one stitch is two leaning halves
                w.plate(d * 1040 + s * 0.235 * one * e, W.unit(d - s * 0.35 * e), W.unit(up + s * 0.42 * e), (0.40 * one, 0.34 * one, 1.02 * one), team)


def boy(w):
    """He can see a light."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.10, ((22, JADE, 42), (62, W.BLUE, 32), (88, RUBY, 18)))
        limb(w, [dirn(0.12 * e, 0.42) * 490, dirn(0.28 * e, 0.54) * 498, dirn(0.44 * e, 0.42) * 488], 13, RUBY, 36)
        ball(w, s * 456 * e + UP * 20, 78, UP, GOLD, 34, 17)
    turned(w, dirn(0, -0.08) * 440, dirn(0, -0.08), [(0, 38), (36, 34), (54, 10)], lambda t, q: GOLD, course=22, pane=26, thick=10)
    m = dirn(0, -0.34)
    w.ring(m * 474, m, 40, 22, 26, 13, RUBY, fill=0.94)
    w.part = "hair"                                             # it is the wool that does it
    for i in range(46):
        g = i * 2.39996
        r = math.sqrt((i + 0.5) / 46) * 0.92
        d = W.unit(UP * (1 - 0.35 * r) + X * math.cos(g) * r + Z * math.sin(g) * r)
        v = W.unit(d + UP * 0.35)
        limb(w, [d * 462, d * 540, d * 540 + v * (90 + 50 * ((i * 7) % 5) / 5)], 15, RUBY, 50, lambda t: 1.2 - 0.95 * t)
    w.part = "arm"                                              # arms up
    for e in (-1, 1):
        P = [s * 350 * e - UP * 330 + f * 60, s * 590 * e - UP * 180 + f * 130, s * 660 * e + UP * 160 + f * 120, s * 600 * e + UP * 420 + f * 60]
        limb(w, P, 62, JADE, 50)
        c = P[-1] + UP * 60
        ball(w, c, 62, UP, GOLD, 30, 15)
        for k in range(4):
            a = (k - 1.5) * 0.42
            v = UP * math.cos(a) + s * math.sin(a)
            limb(w, [c + v * 60, c + v * 142], 15, GOLD, 34)
        limb(w, [c - s * 50 * e, c - s * 122 * e + UP * 34], 16, GOLD, 32)


def hands(w):
    """One of them has got hold of his ear."""
    w.part = "hand"
    f, s = FACE, np.cross(UP, FACE)
    for e, tip in ((1, s * 520 - UP * 20 + f * 130), (-1, -s * 330 - UP * 430 + f * 420)):
        a = s * 330 * e - UP * 960 + f * 420
        b = tip - UP * 150 + f * 20
        limb(w, [a, W.unit(a + b) * 760, b], 46, RUBY, 48, lambda t: 1.2 - 0.3 * t)
        ball(w, b, 56, UP, RUBY, 28, 14)
        for k in range(4):
            v = W.unit(UP + s * (0.42 * (k - 1.5)) - f * 0.2)
            limb(w, [b + v * 50, b + v * 116, b + v * 150 - f * 40], 14, RUBY, 32)
        w.ring(b - UP * 74, UP, 60, 18, 18, 16, W.BLUE, fill=0.94)


def label(w):
    """It is a size bigger, or a size smaller."""
    w.part = "label"
    c = UP * 900 - Z * 330
    n = W.unit(-c + Z * 500)
    b = W.unit(np.cross(UP, n))
    v = np.cross(n, b)
    for i in range(-3, 4):
        for j in range(-1, 2):
            w.plate(c + b * 46 * i + v * 46 * j, n, v, (44, 12, 44), JADE)
    for i in range(-2, 3):
        w.plate(c + b * 46 * i + n * 12 + v * 28, n, v, (34, 9, 12), W.BLUE)
        w.plate(c + b * 40 * i + n * 12 - v * 20, n, v, (22, 9, 12), W.BLUE)


def build(w):
    boy(w)
    hands(w)
    label(w)
    stitches(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "arm", "hand", "hair", "label", "picture", "neck", "stitch")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Hands", "cytoplasm": ("Playroom", "clumps"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "StagBeetle", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Ram", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
