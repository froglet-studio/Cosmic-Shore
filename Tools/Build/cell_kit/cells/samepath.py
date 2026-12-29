"""A round cave papered all over with one square tile, put on any way up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor

KEY = "samepath"
SEED = 2113
NAME = "It Might Be the Same One"
DESCRIPTION = "There is only one tile. It has two bends on it, and that is all. Whoever did the walls had a great pile of them, and did not look, and just stuck each one on whichever way it came to hand. And every bend meets another bend. They always do. So there are paths, and they go in and out and round the backs of each other, and some of them are tiny and go nowhere but home, and some go on, and on, and right round the cave, and you could follow one of those all afternoon. The core is a marble. It got on at the top. It thought that it would just see where this one went. It has passed that corner before, or one very like it. It is not lost. It is only that every time it gets to a bend, it does seem a shame not to go round it."
ORIGIN = {
    "maker": "one tile, and nobody looking",
    "today": "you do not need a plan for everything to join up",
    "needs": "looping paths in three colours that wander over the whole inside of the cave and never once stop short, narrowing away to the back",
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


COLS, ROWS = 26, 13
SIDE = math.tau / COLS


def turn(i, j):
    """Whichever way it came to hand."""
    return int(math.sin(i * 127.1 + j * 311.7) * 43758.5453 % 1 * 2)


def place(x, y):
    """The wall is one square sheet, rolled up and drawn in towards the back, so that a square stays a square."""
    a = 2 * math.atan(math.exp(-1.72 + SIDE * y))               # from the middle of the back wall
    g = SIDE * x
    return W.unit(-Z * math.cos(a) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a)), a


def paths():
    """Every path, end to end: which bends belong to one another."""
    boss = {}
    def find(k):
        while boss.setdefault(k, k) != k:
            boss[k] = boss[boss[k]]
            k = boss[k]
        return k
    bends = []
    for i in range(COLS):
        for j in range(ROWS):
            N, S, E, Q_ = ("h", i, j + 1), ("h", i, j), ("v", (i + 1) % COLS, j), ("v", i, j)      # the middles of the four sides
            for a, b, corner in (((N, E, (1, 1)), (S, Q_, (0, 0))) if turn(i, j) else ((N, Q_, (0, 1)), (S, E, (1, 0)))):
                boss[find(a)] = find(b)
                bends.append((i, j, corner, a))
    return bends, find


def wall(w):
    """They always do."""
    bends, find = paths()
    size = {}
    for i, j, corner, a in bends:
        size[find(a)] = size.get(find(a), 0) + 1
    order = {k: n for n, k in enumerate(sorted(size, key=lambda k: -size[k]))}
    for i, j, corner, a in bends:
        n = order[find(a)]
        team = (GOLD, RUBY, JADE)[n % 3]
        cx, cy = corner
        g0 = {(0, 0): 0.0, (1, 0): math.pi / 2, (1, 1): math.pi, (0, 1): -math.pi / 2}[corner]
        P = []
        for t in np.linspace(0, math.pi / 2, 7):
            d, ang = place(i + cx + 0.5 * math.cos(g0 + t), j + cy + 0.5 * math.sin(g0 + t))
            P.append(d)
        wide = 1080 * SIDE * math.sin(ang)
        for p, q in zip(P, P[1:]):
            d = W.unit(p + q)
            if d @ Z > 0.82:
                continue
            g = W.unit(q - p)
            s = np.cross(d, g)
            long = np.linalg.norm(q - p)
            w.part = "path"
            w.plate(d * 1075, d, g, (wide * 0.27, 34, long * 1075 * 1.02), team)
    w.part = "tile"
    for i in range(COLS):
        for j in range(ROWS):
            d, a = place(i + 0.5, j + 0.5)
            if d @ Z > 0.84:
                continue
            m = 1130 * SIDE * math.sin(a) * 0.95
            t = W.unit(np.cross(d, Z))
            w.plate(d * 1130, d, t, (m, 14, m), W.BLUE)


def marble(w):
    """It would just see where this one went."""
    w.part = "swirl"
    for k in range(3):
        for i in range(30):
            t = i / 29
            y = -1.25 + 2.5 * t
            g = math.tau * (k / 3 + 0.62 * t) + 0.5
            wide = 0.85 * math.cos(y) + 0.05
            for j in (-1.5, -0.5, 0.5, 1.5):
                d = at(y, g + j * wide / 3 / max(0.3, math.cos(y)) * 0.62)
                w.plate(d * 474, d, W.unit(UP + np.cross(UP, d) * 0.9), (52 * math.cos(y) + 12, 16, 46), (GOLD, RUBY, W.BLUE)[k])


def build(w):
    marble(w)
    wall(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swirl", "path", "tile")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Zellige", "cytoplasm": ("Lastpiece", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Hare", "element": "Mass", "count": 3},
]
HIVES = []
