"""A cave with a spiral on the wall that is not a spiral."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, seen

KEY = "onlycircles"
SEED = 2351
NAME = "They Are Only Circles"
DESCRIPTION = "You can check. Put your finger on it, anywhere you like, and go round. You will be sure that you are on your way in to the middle. Everybody is. You go round, and you go round, and you come to your own finger mark. It has not gone anywhere. There are nine circles on this wall, one inside the other, and none of them has ever touched another one, and there is nothing else. All that he did was to put each of the little bricks in a bit crooked. That is enough. You can know that perfectly well, and say it out loud, and look again, and down it goes, round and round like the last of the bath. People have been told, and have gone in anyway, to see where it comes out. The core is at the bottom of it. It has been waiting for a very long time for somebody to arrive."
ORIGIN = {
    "maker": "bricks put in a bit crooked",
    "today": "you can know that a thing is not so and go on seeing it",
    "needs": "nine rings of slanted bricks round the core that look like one long spiral going down",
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


RINGS = [0.58 * 1.185 ** k for k in range(9)]


def rings(w):
    """None of them has ever touched another one."""
    for n, r in enumerate(RINGS):
        many = 40
        for i in range(many):
            g = math.tau * (i + 0.36 * n) / many
            t = g + math.pi / 2 - 0.30                          # a bit crooked
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g))
            if p @ Z > 0.80 * 1040:
                continue
            o = right * math.cos(t) + up * math.sin(t)
            long = math.tau * r / many * 1.04 * np.linalg.norm(o)
            o = W.unit(o)
            q = np.cross(look, o)
            w.part = "brick"
            for e, team in ((-1, RUBY), (1, W.BLUE if i % 2 else GOLD)):
                w.plate(p + q * e * 0.026 * r * one, look, o, (0.049 * r * one, 0.03 * r * one, long * one), team)


def bottom(w):
    """It has been waiting for somebody to arrive."""
    w.part = "bottom"
    f, s = Z, -X
    for k in range(7):
        r = 0.20 + 0.23 * k
        many = max(8, int(math.tau * 474 * math.sin(r) / 60))
        for i in range(many):
            g = math.tau * i / many
            d = W.unit(f * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r))
            t = W.unit(np.cross(f, d))
            w.plate(d * 474, d, W.unit(t - np.cross(t, d) * 0.38), (20, 14, 62), (RUBY, JADE)[i % 2])


def build(w):
    bottom(w)
    rings(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z < 0.45 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bottom", "brick")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Bison", "cytoplasm": ("Ring", "even"), "sky": "Inthecurl"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Rosette", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Spore", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
