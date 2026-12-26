"""A cave full of perfect cubes that grew by themselves, with one round thing in the middle."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor

KEY = "nobodycut"
SEED = 1861
NAME = "Nobody Cut These"
DESCRIPTION = "Every single person who comes in here asks who made them. They get out a ruler. They have seen the edges, and the corners, and there is a very flat one that you could do your hair in. Nobody made them. They came up out of the mud like that. There was some iron, and there was some sulphur, and there was a great deal of time with nothing else to do, and this is simply how it wants to go. Some of them have grown through each other and have never once argued about it. For about a week in 1849 everybody thought that it was gold. The core is round. It has never been able to explain it. It has been in here for forty million years, and it has tried standing on one side, and it has tried holding very still. They have all been extremely nice about it."
ORIGIN = {
    "maker": "iron, sulphur, mud, and no hurry at all",
    "today": "one small rule, kept to for long enough, comes out perfectly square",
    "needs": "cubes of every size in crowds on every wall, grown through one another at odd angles, sharp and flat and still",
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


def cube(w, c, a, b, n, side, team):
    """You could do your hair in it."""
    many = max(1, int(round(side / 62)))
    pane = side / many
    for axis, p, q in ((a, b, n), (b, n, a), (n, a, b)):
        for e in (-1, 1):
            o = axis * e
            if float(o @ W.unit(c)) > 0.80:                     # the side that is in the wall
                continue
            for i in range(many):
                for j in range(many):
                    w.plate(c + o * (side / 2 - 7) + p * ((i + 0.5) * pane - side / 2) + q * ((j + 0.5) * pane - side / 2), o, p, (pane * 0.94 - 6, 14, pane * 0.94 - 6), team)


def frame(k):
    """No two crowds stand the same way."""
    a = W.unit(np.array([math.sin(k * 2.7 + 1), math.cos(k * 1.9), math.sin(k * 3.7 + 2)]))
    b = W.unit(np.cross(a, W.unit(np.array([math.cos(k * 4.1), math.sin(k * 2.3 + 1), math.cos(k * 1.3)]))))
    return a, b, np.cross(a, b)


CROWDS = [(0.40, 0.10, 300, GOLD), (2.74, 0.12, 290, JADE), (0.66, -0.56, 250, RUBY), (2.46, -0.56, 260, GOLD), (0.62, 0.70, 230, JADE), (2.55, 0.70, 240, RUBY),
          (3.40, -0.20, 270, RUBY), (3.98, 0.30, 280, GOLD), (4.60, -0.16, 310, JADE), (5.22, 0.34, 280, RUBY), (5.86, -0.18, 270, GOLD), (4.62, 0.86, 250, GOLD), (3.80, -0.76, 250, JADE), (5.35, -0.76, 250, GOLD), (1.57, -1.02, 230, JADE), (1.57, 1.12, 230, RUBY)]


def crowd(w, lo, la, side, team, k):
    """Grown through each other, and never once argued about it."""
    a, b, n = frame(k)
    d = at(la, lo)
    u, v = W.tangent_pair(d)
    w.part = "great"
    c = d * (1130 - side * 0.72)
    cube(w, c, a, b, n, side, team)
    w.part = "through"
    a2, b2, n2 = frame(k + 40)
    g = k * 2.4
    out = u * math.cos(g) + v * math.sin(g)
    cube(w, c + out * side * 0.74 + d * 30, a2, b2, n2, side * 0.66, team)
    cube(w, c - out * side * 0.70 + d * 46 + np.cross(d, out) * side * 0.30, *frame(k + 80), side * 0.52, team)
    cube(w, c + np.cross(d, out) * side * 0.84 + d * 40, *frame(k + 120), side * 0.42, team)
    w.part = "small"
    for i in range(9):
        h = math.tau * i / 9 + k
        r = side * (1.05 + 0.26 * math.sin(i * 2.7 + k))
        q = W.unit(c + (u * math.cos(h) + v * math.sin(h)) * r) * (1078 - 14 * (i % 3))
        cube(w, q, *frame(k * 11 + i), side * (0.15 + 0.10 * abs(math.sin(i * 1.7 + k))), team)
    if k % 2:                                                   # one that has got a bit further
        cube(w, c - d * side * 0.66 + out * side * 0.30, *frame(k + 160), side * 0.34, W.BLUE)


def round_one(w):
    """They have all been extremely nice about it."""
    w.part = "friend"
    for k, d in enumerate(W.fibonacci(46)):
        if d @ FACE > 0.86:
            continue
        side = 40 + 66 * abs(math.sin(k * 2.9)) ** 2
        cube(w, d * (470 + side * 0.40), *frame(k * 7 + 3), side, (RUBY, JADE, GOLD)[int(2.99 * abs(math.sin(k * 1.7)))])


def build(w):
    for k, (lo, la, side, team) in enumerate(CROWDS):
        crowd(w, lo, la, side, team, k)
    round_one(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "great", "through", "friend", "small", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(at(0.10, 1.15) * 700, at(0.05, 0.45) * 960, UP, 98),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Honeycomb", "cytoplasm": ("Splinter", "clumps"), "sky": "Lattice"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Scutiger", "element": "Time", "count": 2},
    {"species": "Trapdoor", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Isopod", "element": "Mass", "count": 2},
]
HIVES = []
