"""A cave where the river has drilled round holes in the rock, each with the stone that drilled it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, roll, turned

KEY = "smallstone"
SEED = 2239
NAME = "The Stone Did All the Work"
DESCRIPTION = "The river did not do this. The river only turned the handle. There was a dip in the rock, and a stone was going by, and it fell in, and the water could not get it out again. All that the water could do was to send it round. It went round for ten thousand winters. It ground the dip into a bowl, and the bowl into a well with sides like glass, and nobody asked it, and it never got anywhere. You can see how long each one has been at it. In the small holes there is still a big stone. In the big holes there is a small one. Look in the very biggest hole and there is something in the bottom about the size of a pea. It is perfectly round. It is what is left when you do one thing for a very long time, and it is doing it still. The core has only just fallen in."
ORIGIN = {
    "maker": "a dip in the rock, and a stone going by",
    "today": "whatever wears a thing away is worn away by it",
    "needs": "round smooth wells of every size sunk in the wall of the cave, each with a round stone in it, and the biggest wells have the smallest stones",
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


COLS, START = 12, -1.75


def wells():
    """Big ones first, and then whatever fits in between."""
    rng = np.random.default_rng(SEED)
    got = []
    for r, tries in ((0.92, 60), (0.66, 160), (0.46, 400), (0.32, 900), (0.21, 1600)):
        for _ in range(tries):
            x, y = rng.uniform(0, COLS), rng.uniform(0.2, 6.0)
            if all(math.hypot((x - a + COLS / 2) % COLS - COLS / 2, y - b) > r + c + 0.05 for a, b, c in got):
                got.append((x, y, r))
    return got


def drill(w):
    """The river only turned the handle."""
    for n, (x, y, r) in enumerate(wells()):
        d, a, up = roll(x, y, COLS, START)
        if d @ Z > 0.74:
            continue
        s = np.cross(up, d)
        one = 1000 * math.sin(a) * math.tau / COLS * r
        w.part = "well"
        for k, (wide, back, team) in enumerate(((0.92, 0, W.BLUE), (0.78, 44, JADE), (0.62, 88, W.BLUE), (0.46, 128, JADE))):
            if r < 0.3 and k > 1:
                continue
            many = max(7, int(round(math.tau * wide * one / (62 if r > 0.4 else 40))))
            for i in range(many):
                g = math.tau * (i + 0.5 * (k % 2)) / many
                o = up * math.cos(g) + s * math.sin(g)
                w.plate(d * (1000 + back * min(1.0, r + 0.3)) + o * wide * one, W.unit(d + o * 0.7), o, (math.tau * wide * one / many * 0.94, 13, 0.15 * one), team)
        w.part = "stone"                                        # a small hole has a big stone still
        size = one * (0.62 - 0.52 * r)
        g = n * 2.4
        p = d * (1000 + 60 * r) + (up * math.cos(g) + s * math.sin(g)) * (0.40 * one - 0.4 * size)
        ball(w, p, max(12, size), W.unit(up + s), (W.BLUE, RUBY, GOLD)[n % 3], max(10, size * 0.55), max(6, size * 0.24))


def fallen(w):
    """It has only just fallen in."""
    w.part = "band"                                             # it is a banded sort of stone
    for k, (la, team) in enumerate(((0.62, JADE), (0.16, RUBY), (-0.34, JADE), (-0.80, RUBY))):
        n = Z * 0.35 + UP
        n = W.unit(n)
        b = W.unit(np.cross(n, X))
        r = 474
        many = int(math.tau * r * math.cos(la) / 60)
        for i in range(many):
            g = math.tau * i / many
            d = (X * math.cos(g) + b * math.sin(g)) * math.cos(la) + n * math.sin(la + 0.05 * math.sin(3 * g + k))
            w.plate(d * r, d, n, (math.tau * r * math.cos(la) / many * 0.95, 14, 40 + 14 * (k % 2)), team)


def build(w):
    fallen(w)
    drill(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "band", "stone", "well")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Auger", "membrane": "Stalactites", "cytoplasm": ("Drop", "streams"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Salamander", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Kingfisher", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
    {"species": "TreeFrog", "element": "Mass", "count": 3},
]
HIVES = []
