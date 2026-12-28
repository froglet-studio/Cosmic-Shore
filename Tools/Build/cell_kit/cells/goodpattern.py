"""A cave full of colours that have been dropped on water and combed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, roll, turned

KEY = "goodpattern"
SEED = 2287
NAME = "Do Not Breathe on It Yet"
DESCRIPTION = "You put the drops on first. They float, and they push each other out of the way, and you get rings. Anybody can do rings. Then you take a comb, and you draw it through, one way and then the other, and every ring that there was goes into a row of points like the feathers on a hen. You have to do it slowly. You only get the one go. You lay the paper down, and lift it off, and there it is, and the next one will be different, and you could not do the same one twice if somebody was paying you. This one was going to be for the inside cover of a book. The person who did it stood back to have a look, and saw that it was the best that they had ever done, and has not been able to pick up the paper. That was some time ago. The core is a drop that has not landed."
ORIGIN = {
    "maker": "colours on water, and a comb",
    "today": "the best one is the one that you are frightened to touch",
    "needs": "bands of colour combed into rows of points all round the cave, waving in and out like feathers",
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


COLS, START = 64, -1.85
TEETH = 8                                                       # the comb goes through at eight places


def comb(x, y):
    """Draw it through one way, and then the other, and then once across. Gives how far a line has been dragged."""
    u = (x * TEETH / COLS) % 1.0
    point = 1 - 2 * abs(u - 0.5)                                # up to a point, and down
    return 4.6 * point ** 1.5 + 0.8 * math.sin(math.tau * x / COLS * 3 + y * 0.22)


def colours(w):
    """Every ring that there was goes into a row of points."""
    teams = (GOLD, W.BLUE, JADE, W.BLUE, RUBY, W.BLUE)
    w.part = "colour"
    for line in range(-5, 34):
        for i in range(COLS * 2):
            x = (i + 0.5) / 2
            side = 1 if int(x * TEETH / COLS) % 2 else -1
            y0, y1 = (line + comb(x + e, line) for e in (-0.25, 0.25))
            y = (y0 + y1) / 2
            if y < 0:
                continue
            d, a, up = roll(x, y, COLS, START)
            if d @ Z > 0.78:
                continue
            s = np.cross(up, d)
            one = 1040 * math.sin(a) * math.tau / COLS
            slope = (y1 - y0) / 0.5
            g = W.unit(s + up * slope)
            long = 0.5 * math.hypot(1, slope)
            w.plate(d * (1040 + 16 * (line % 3)), d, g, (0.80 * one / math.hypot(1, slope) ** 0.85, 0.24 * one, 0.96 * long * one), teams[line % 6])


def drop(w):
    """It has not landed."""
    w.part = "drop"
    turned(w, UP * 320, UP, [(0, 340), (80, 280), (170, 170), (270, 80), (380, 20)], lambda t, a: GOLD, course=46, pane=52, thick=16)
    for r, y, team in ((474, -0.95, RUBY), (474, -0.70, JADE), (474, -0.45, RUBY)):
        many = int(math.tau * r * math.cos(y) / 58)
        for i in range(many):
            d = at(y + 0.07 * math.sin(8 * math.tau * i / many), math.tau * i / many)
            w.plate(d * r, d, np.cross(UP, d), (40, 15, math.tau * r * math.cos(y) / many * 0.95), team)


def build(w):
    drop(w)
    colours(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drop", "colour")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Peaks", "membrane": "Zellige", "cytoplasm": ("Pencil", "streams"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Frond", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.65},
    {"species": "Trumpet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Hummingbird", "element": "Mass", "count": 4},
    {"species": "Minnow", "element": "Time", "count": 4},
    {"species": "Glaucus", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Peafowl", "element": "Mass", "count": 2},
]
HIVES = []
