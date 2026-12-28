"""A cave made of coloured dots, with a number in it, if you are the sort of person who can see it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, seen

KEY = "twentynine"
SEED = 2377
NAME = "It Says Seventy to Me"
DESCRIPTION = "It is quite all right. There is not a wrong answer. You sit there, and you cover up nothing, and you just tell the lady what you see. The boy said twenty-nine. The man after him said seventy. His wife said that it was obviously twenty-nine. He said that it was obviously seventy, and why had nobody told him, and had the grass been like that all along? He has been picking her red jumpers for thirty years. He thought that they were brown. She has never said anything. She thought that he liked them. Now a dog has come in, and it says that there are only dots, and that some of them smell of biscuits. A bee has asked what everybody is making such a fuss about, when there is a perfectly clear arrow. The core is one of the dots. It is right in the middle, and it does not know which number it is supposed to be part of."
ORIGIN = {
    "maker": "a lot of dots, and a chair",
    "today": "nobody can look at a thing for you",
    "needs": "dots of all sizes packed over the back of the cave, blue ones and bright ones, with the number twenty-nine in the bright ones",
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

ZOOM = 0.74                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def stroke(x, y, pts):
    p = np.array([x, y])
    best = 9.0
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a), np.array(b)
        t = min(1.0, max(0.0, (p - a) @ (b - a) / ((b - a) @ (b - a))))
        best = min(best, np.linalg.norm(p - a - (b - a) * t))
    return best


def number(x, y):
    """The boy said twenty-nine."""
    two = [(-1.66, 0.40), (-1.50, 0.70), (-1.22, 0.78), (-0.94, 0.58), (-0.96, 0.24), (-1.66, -0.74), (-0.92, -0.74)]
    nine = [(1.66, 0.34), (1.46, 0.08), (1.16, 0.08), (0.95, 0.36), (1.04, 0.66), (1.32, 0.78), (1.60, 0.62), (1.67, 0.30), (1.58, -0.30), (1.32, -0.72), (1.02, -0.76)]
    return min(stroke(x, y, two), stroke(x, y, nine)) < 0.15


def dots(w):
    """Some of them smell of biscuits."""
    rng = np.random.default_rng(SEED)
    got = []
    for r, tries in ((0.086, 900), (0.066, 5000), (0.050, 14000), (0.036, 16000)):
        for _ in range(tries):
            g, far = rng.uniform(0, math.tau), 3.0 * math.sqrt(rng.uniform(0.05, 1))
            x, y = far * math.cos(g), far * math.sin(g)
            if far < 0.70 + r or far > 3.0 - r:
                continue
            near = np.array(got) if got else np.zeros((0, 3))
            if len(near) and (np.hypot(near[:, 0] - x, near[:, 1] - y) < near[:, 2] + r + 0.012).any():
                continue
            got.append((x, y, r))
    for n, (x, y, r) in enumerate(got):
        p, one, right, up, look = here(x, y, 1010 + 50 * ((n * 7) % 5) / 4)
        if p @ Z > 0.78 * 1040:
            continue
        bright = number(x, y)
        team = GOLD if bright else (JADE if n % 4 == 0 else W.BLUE)
        w.part = "bright" if bright else "dot"
        g = 2.4 * n
        a = W.unit(right * math.cos(g) + up * math.sin(g))
        b = np.cross(look, a)
        k = r * one
        w.plate(p, look, a, (0.86 * k, 0.4 * k, 1.90 * k), team)
        for e in (-1, 1):                                       # round enough
            w.plate(p + b * e * 0.67 * k, look, a, (0.44 * k, 0.4 * k, 1.26 * k), team)


def one_of_them(w):
    """It does not know which number it is supposed to be part of."""
    w.part = "spots"
    for i in range(90):
        y = 1 - 2 * (i + 0.5) / 90
        g = i * 2.399963
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        r = (30, 20, 25)[i % 3]
        w.ring(d * 474, d, r, 8 if r > 22 else 6, r * 0.95, 13, (JADE, W.BLUE, RUBY)[(i * 7) % 3], fill=0.96)


def build(w):
    one_of_them(w)
    dots(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spots", "bright", "dot")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Wrongwayround", "cytoplasm": ("Lastofafly", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Chameleon", "element": "Mass", "count": 4},
    {"species": "LeafInsect", "element": "Time", "count": 4},
    {"species": "Cuttlefish", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
