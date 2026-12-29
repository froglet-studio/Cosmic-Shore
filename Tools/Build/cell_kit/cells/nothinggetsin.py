"""The inside of a mail shirt that belonged to somebody enormous, hung up in a cave to dry."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, roll, turned

KEY = "nothinggetsin"
SEED = 2273
NAME = "It Stopped Everything but the Rain"
DESCRIPTION = "It has stopped a spear. It has stopped four axes, and a gate, and something that a dragon did. There are thousands of rings in it, and each of them goes through four others, and one man made it, in a shed, and closed up every one with a small hammer, and it took him from his wedding until his eldest was tall enough to help. Nothing gets in. That was the idea. It weighs as much as a cow. The giant who wore it was very proud of it, and wore it in all weathers, and he was never hurt once, and he was never dry once either. Nobody had thought of rain. It goes straight in at all of the holes. The core is a drip. It was the first. It came in at the neck, on a Thursday, and it was extremely cold, and he said a word that his mother did not know he knew."
ORIGIN = {
    "maker": "a man with a hammer, and a wet country",
    "today": "a thing that is made of holes will keep out what is bigger than the holes",
    "needs": "linked rings by the hundred, leaning one way and then the other, all round the inside of the cave, with rust on some of them and rain coming through",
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


COLS, ROWS, START = 21, 23, -1.72


def mail(w):
    """Each of them goes through four others."""
    for j in range(ROWS):
        lean = 1 if j % 2 else -1
        for i in range(COLS):
            x, y = i + 0.5 * (j % 2), 0.46 * j
            d, a, up = roll(x, y, COLS, START)
            if d @ Z > 0.76:
                continue
            s = np.cross(up, d)
            one = 1040 * math.sin(a) * math.tau / COLS
            n = W.unit(d + s * 0.62 * lean)
            b = np.cross(up, n)
            rust = math.sin(x * 0.9 + 1.0) + math.sin(y * 1.3 + x * 0.45) > 1.15
            w.part = "ring"
            many = 12
            for k in range(many):
                g = math.tau * (k + 0.5) / many
                o = up * math.cos(g) + b * math.sin(g)
                w.plate(d * 1040 + o * 0.56 * one, n, np.cross(n, o), (0.13 * one, 0.13 * one, 0.27 * one), GOLD if rust else JADE if j % 2 else W.BLUE)


def rain(w):
    """Nobody had thought of rain."""
    w.part = "rain"
    rng = np.random.default_rng(SEED)
    for n in range(46):
        d = at(rng.uniform(-0.5, 1.3), rng.uniform(0, math.tau))
        if d @ Z > 0.72:
            continue
        c = d * rng.uniform(640, 900)
        k = rng.uniform(0.8, 1.6)
        turned(w, c, UP, [(-14 * k, 5), (0, 13 * k), (14 * k, 11 * k), (44 * k, 3)], lambda t, a: RUBY, course=15 * k, pane=15 * k, thick=5)


def drip(w):
    """It came in at the neck, on a Thursday."""
    w.part = "drip"
    turned(w, UP * 330, UP, [(0, 330), (70, 270), (160, 170), (270, 80), (400, 22)], lambda t, a: RUBY, course=46, pane=52, thick=16)
    for k in range(3):
        for i in range(10):
            d = at(0.30 - 0.10 * i + 0.1 * k, 1.05 + 0.13 * k)
            w.plate(d * 474, d, W.unit(np.cross(X, d)), (26, 14, 42), W.BLUE)


def build(w):
    drip(w)
    rain(w)
    mail(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drip", "ring", "rain")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Scales", "cytoplasm": ("Washday", "clumps"), "sky": "Allofithis"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Stag", "element": "Mass", "count": 4},
    {"species": "Squirrel", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Kestrel", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
