"""A cave with a wall that sticks out in some places, and does not."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, seen

KEY = "perfectlyflat"
SEED = 2381
NAME = "It Is Perfectly Flat, Go and Feel It"
DESCRIPTION = "The man had a warning put up. It said mind the wall, because people walked round the bits that stuck out, and one lady put her handbag on one. The handbag fell on her foot. There is nothing there. It is squares. It is only that some of the squares are bigger in the middle and get squashed up at the sides, and your eye has seen a ball before, and it does not wait to be told. It says ball. It says that there are four of them. You go up with your hand out, and you are quite sure, and your hand goes on past where the ball is and bumps into the wall, and you feel that somebody has been rude to you. The spider who lives here walks straight over all of it in a line, and has never understood what people are stepping round. The core really does stick out. Nobody believes it."
ORIGIN = {
    "maker": "some squares that have been squeezed",
    "today": "your eye decides, and then it tells you afterwards",
    "needs": "a chequered wall with four great balls swelling out of it that are only squares of different sizes, and a core that is really there",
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

ZOOM = 0.68                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)


BALLS = ((-1.42, 0.50, 0.80), (1.42, 0.66, 0.66), (1.02, -1.04, 0.56), (-0.98, -1.12, 0.48))


def lay(w, spot, size, team, part):
    """One square that has been squeezed: spot(a, b) is where a place on it comes in the picture, a and b from -0.5 to 0.5."""
    c, l, r_, d, u = (np.array(spot(*q)) for q in ((0, 0), (-0.5, 0), (0.5, 0), (0, -0.5), (0, 0.5)))
    if not 0.53 < np.hypot(*c) * ZOOM < 2.4:
        return
    p, one, right, up, look = here(c[0], c[1])
    if p @ Z > 0.78 * 1040:
        return
    long, over = (right * v[0] + up * v[1] for v in (u - d, r_ - l))
    if np.linalg.norm(long) < np.linalg.norm(over):
        long, over = over, long
    g = W.unit(long)
    w.part = part
    w.plate(p, look, g, (max(0.010, np.linalg.norm(np.cross(g, over)) * size) * one, 0.03 * one, np.linalg.norm(long) * size * one), team)


def squares(w):
    """It is squares, and some of them are squashed up at the sides."""
    S = 0.125
    for j in range(-27, 27):
        for i in range(-29, 29):
            x, y = (i + 0.5) * S, (j + 0.5) * S
            if (i + j) % 2 == 0 and all(math.hypot(x - a, y - b) > r + 0.05 for a, b, r in BALLS):
                lay(w, lambda a, b: (x + a * S, y + b * S), 0.94, W.BLUE, "square")
    for n, (cx, cy, r) in enumerate(BALLS):
        k = 6 if r > 0.6 else 5
        step = math.pi / 2 / k
        turn = 0.5 * (-1) ** n
        for i in range(-k, k):
            for j in range(-k, k):

                def spot(a, b):
                    lo, la = (i + 0.5 + a) * step, (j + 0.5 + b) * step
                    x, y = r * math.cos(la) * math.sin(lo), r * math.sin(la)
                    return cx + x * math.cos(turn) - y * math.sin(turn), cy + x * math.sin(turn) + y * math.cos(turn)
                lay(w, spot, 0.95, (GOLD, RUBY)[(i + j) % 2], "ball")


def spider(w):
    """She walks straight over all of it."""
    w.part = "spider"
    p, one, right, up, look = here(-1.32, 0.46, 960)
    right, up = W.unit(right), W.unit(up)
    ball(w, p, 34, up, JADE, 20, 10)
    ball(w, p + right * 48, 22, up, JADE, 15, 8)
    for e in (-1, 1):
        for k in range(4):
            a = 0.5 + 0.55 * k
            o = right * math.cos(a) + up * e * math.sin(a)
            limb(w, [p + right * 24 + o * 24, p + right * 24 + o * 78 + look * 34, p + right * 24 + o * 122], 5, JADE, 26)
    for k in range(13):                                         # in a line
        a, one, right, up, look = here(-2.2 + 0.07 * k, 0.16 + 0.024 * k, 1000)
        w.plate(a, look, W.unit(right), (0.012 * one, 0.02 * one, 0.034 * one), JADE)


def really(w):
    """The core really does stick out."""
    w.part = "check"
    for a in range(-6, 7):
        la = 0.215 * a
        many = 2 * max(3, int(round(math.pi * 474 * math.cos(la) / 102)))
        for i in range(many):
            if (i + a) % 2:
                continue
            d = at(la, math.tau * i / many)
            w.plate(d * 474, d, UP - d * (UP @ d) + X * 1e-9, (math.tau * 474 * math.cos(la) / many * 0.92, 15, 92), JADE)


def build(w):
    really(w)
    spider(w)
    squares(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "check", "spider", "ball", "square")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Honeycomb", "cytoplasm": ("Barb", "even"), "sky": "Lattice"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "PixieCup", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.4},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Lithops", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
