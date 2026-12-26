"""A cave where a painter spent the winter, and he painted what was on the other side of the roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, roll

KEY = "onlyskies"
SEED = 2281
NAME = "He Could Only Do Skies"
DESCRIPTION = "He was meant to do the church. The people in the village had paid him for a church, and had been quite clear about it. He came in here to get out of the wind, and there was no light, so he painted it as he remembered it, and what he remembered was the night. He did it in short thick strokes. He had not much of the yellow. When you paint a wind you find that it has to go round things. It goes round every star, and round the moon, and then it does not know when to stop, and he did not either. He did the walls and he did the ceiling. He did bits of the floor. In the spring they came to see. They stood there for some time with their hats on. They said that it did not look like that. One of them, who was eight, said that it did. The core is the moon, and he had just enough yellow."
ORIGIN = {
    "maker": "a dark place, and a man who had been looking up",
    "today": "if you paint what the wind does you have painted the wind",
    "needs": "thousands of short brush strokes that stream across the cave and wind up into whirlpools round eleven stars",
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


COLS, START = 66, -1.75
STARS = [(5, 17, 6.0), (17, 9, 4.6), (27, 19, 6.6), (39, 11, 5.0), (49, 20, 6.2), (60, 9, 4.8), (12, 27, 4.4), (36, 28, 4.8), (56, 29, 4.2), (22, 29, 3.4), (45, 5, 3.6)]


def wind(x, y):
    """It goes round every star."""
    v = np.array([1.0, 0.55 * math.sin(math.tau * x / COLS * 3 + y * 0.30)])
    near, turn = 9.0, None
    for n, (sx, sy, r) in enumerate(STARS):
        dx, dy = (x - sx + COLS / 2) % COLS - COLS / 2, y - sy
        t = math.hypot(dx, dy) + 1e-6
        e = 1 if n % 2 else -1
        pull = 5.0 * math.exp(-(t / r) ** 2)
        v = v + pull * np.array([-dy * e - 0.25 * dx, dx * e - 0.25 * dy]) / t
        if t / r < near:
            near, turn = t / r, n
    return v / np.linalg.norm(v), near


def strokes(w):
    """And then it does not know when to stop."""
    rng = np.random.default_rng(SEED)
    got = {}
    for j in range(34):
        for i in range(COLS):
            x, y = i + 0.5 * (j % 2), j + 0.0
            v, near = wind(x, y)
            d, a, up = roll(x, y, COLS, START)
            if d @ Z > 0.78:
                continue
            s = np.cross(up, d)
            one = 1050 * math.sin(a) * math.tau / COLS
            g = W.unit(s * v[0] + up * v[1])
            if near < 0.16:
                continue
            team = GOLD if near < 0.52 else JADE if near < 0.86 else W.BLUE
            if near > 1.15 and math.sin(0.55 * y + 1.3 * math.sin(math.tau * x / COLS * 2)) > 0.55:
                team = RUBY
            w.part = "stroke"
            w.plate(d * (1050 + (0, 24, 12)[(i + 2 * j) % 3]), d, g, (0.44 * one, 0.22 * one, 1.12 * one), team)
    w.part = "star"
    for sx, sy, r in STARS:
        d, a, up = roll(sx, sy, COLS, START)
        if d @ Z > 0.78:
            continue
        ball(w, d * 1020, 0.17 * r * 1050 * math.sin(a) * math.tau / COLS, d, GOLD, 26, 12)


def moon(w):
    """He had just enough yellow."""
    w.part = "moon"
    f = W.unit(Z + UP * 0.1)
    s = np.cross(UP, f)
    for k in range(4):                                          # a crescent, in strokes
        for i in range(24 - 2 * k):
            g = 0.75 + (math.tau - 1.5) * (i + 0.5) / (24 - 2 * k)
            r = 0.98 - 0.13 * k
            d = W.unit(f * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r))
            w.plate(d * 474, d, W.unit(np.cross(f, d)), (44, 16, 82), RUBY if k % 2 else JADE)
    for r, team, many in ((560, GOLD, 60), (640, JADE, 66), (720, GOLD, 72)):    # and the light round it
        for i in range(many):
            if i % 6 == 5:
                continue
            g = math.tau * i / many
            o = s * math.cos(g) + UP * math.sin(g)
            w.plate(o * (r + 8 * math.sin(5 * g)), f, W.unit(np.cross(f, o) + o * 0.16), (34, 18, math.tau * r / many * 0.95), team)


def build(w):
    moon(w)
    strokes(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "moon", "star", "stroke")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Cilia", "cytoplasm": ("Petal", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Sunflower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Longhorn", "element": "Time", "count": 4},
    {"species": "Starling", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
