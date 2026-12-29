"""The inside of a colander, in a sink, a minute after everybody else has gone in to dinner."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, stare

KEY = "onegotleft"
SEED = 2539
NAME = "One Got Left"
DESCRIPTION = "There were four hundred of them. They had all been in the pan together, and they had all gone round and round and got to know one another, and then the lid came off. It was very loud and very hot, and there was a great rush, and the water went out through the floor. Then there was a shake, and a sort of bang. And now it is quiet. The core is a pea. It is the one that got left. It stuck to the side for a moment, that is all, and it was thinking about something else. It can hear them in there. It can hear forks. It does not know if that is good or bad. The stars have come out. There are more than it had ever thought, and they are in rows, and they are perfectly round. It is trying to be brave about it. There is a bit of spaghetti over there that has been in here since Tuesday, and it says that you get used to it."
ORIGIN = {
    "maker": "four hundred peas and a saucepan",
    "today": "to somebody small, a thing with holes in it is a sky with stars",
    "needs": "a great steel bowl with holes in flowers and rings that shine like stars, one pea in the middle, and some spaghetti that never left",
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


HOLES = []
for ring, many, off in ((0.0, 1, 0.0), (0.17, 6, 0.0), (0.34, 12, 0.26), (0.62, 14, 0.0), (0.80, 18, 0.17), (1.10, 24, 0.0), (1.28, 24, 0.13), (1.60, 30, 0.0), (1.78, 32, 0.1), (2.06, 30, 0.0), (2.22, 28, 0.1)):
    for i in range(many):
        HOLES.append((ring, math.tau * i / many + off))
DOWN = W.unit(-Z - UP * 0.30)                                   # which way is down, for a pea
SIDE = W.unit(np.cross(UP, DOWN))
OVER = np.cross(DOWN, SIDE)


def out(r, g):
    return DOWN * math.cos(r) + (SIDE * math.cos(g) + OVER * math.sin(g)) * math.sin(r)


WAYS = np.array([out(r, g) for r, g in HOLES])


def bowl(w):
    """It went out through the floor."""
    R, size = 1050, 0.064
    n = int(2.44 / size)
    for a in range(n):
        r = (a + 0.5) * size
        many = max(4, int(math.tau * math.sin(r) / size))
        for i in range(many):
            d = out(r, math.tau * (i + 0.5 * (a % 2)) / many)
            if np.max(WAYS @ d) > math.cos(0.066):
                continue
            w.part = "steel"
            w.plate(d * R, d, W.unit(np.cross(DOWN, d)), (size * R * 0.95, 14, math.tau * math.sin(r) / many * R * 0.95), W.BLUE if a % 7 else JADE)


def stars(w):
    """They are in rows, and they are perfectly round."""
    for k, d in enumerate(WAYS):
        u, v = W.tangent_pair(d)
        w.part = "rim"
        w.ring(d * 1038, d, 60, 12, 12, 16, RUBY, fill=0.96)
        w.part = "star"
        for g in (-1, 0, 1):
            w.plate(d * 1078 + v * g * 30, d, u, (28, 8, 88 if g == 0 else 58), GOLD)
        if k % 4 == 1:                                          # and there is still a drip on this one
            w.part = "drip"
            ball(w, d * 990, 19, d, JADE, 16, 8, tall=1.3)


def spaghetti(w):
    """It says that you get used to it."""
    w.part = "pasta"
    for k, (r0, g0, r1, g1, hang) in enumerate(((1.42, 2.7, 0.92, 3.9, 0.20), (1.20, 0.35, 1.55, -0.9, 0.26), (0.95, 1.0, 1.44, 2.2, 0.18), (1.9, -1.4, 2.1, -2.7, 0.2))):
        pts = []
        for i in range(31):
            t = i / 30
            r = r0 + (r1 - r0) * t + 0.10 * math.sin(9 * t + k)
            g = g0 + (g1 - g0) * t + 0.10 * math.sin(14 * t)
            pts.append(out(r, g) * (1000 - 330 * hang * 4 * t * (1 - t)))
        p = W.resample(pts, 44)
        for a, b in zip(p, p[1:]):
            w.ring((a + b) / 2, W.unit(b - a), 15, float(np.linalg.norm(b - a)) * 0.94, 10, 5, GOLD, fill=0.94)


def pea(w):
    """It is trying to be brave about it."""
    f, s = Z, -X
    w.part = "pea"
    for e in (-1, 1):
        stare(w, f, UP, 0.34 * e, 0.10, ((22, RUBY, 42), (62, W.BLUE, 34), (88, GOLD, 18)))
        arc(w, f, UP, [(0.18 * e, 0.46), (0.36 * e, 0.40), (0.54 * e, 0.27)], 22, 18, RUBY)
    arc(w, f, UP, [(-0.18, -0.36), (-0.06, -0.31), (0.06, -0.36), (0.18, -0.31)], 24, 18, RUBY)
    for k in range(5):                                          # where it was joined on
        a = 0.62 * (k - 2)
        arc(w, f, UP, [(0.10 * math.sin(a), 0.86), (0.34 * math.sin(a), 0.86 + 0.26 * math.cos(a))], 26, 20, GOLD)


def handles(w):
    """One on each side, for the shaking."""
    w.part = "handle"
    for e in (-1, 1):
        c = X * e * 930 + Z * 330 + UP * 120
        limb(w, [c - UP * 130 - X * e * 30, c - UP * 130 - X * e * 150, c + UP * 0 - X * e * 190, c + UP * 130 - X * e * 150, c + UP * 130 - X * e * 30], 22, RUBY, 34)


def build(w):
    pea(w)
    handles(w)
    spaghetti(w)
    stars(w)
    bowl(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pea", "handle", "pasta", "star", "rim", "drip", "steel")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Insidethefridge", "cytoplasm": ("Spice", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Sundew", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Crayfish", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
