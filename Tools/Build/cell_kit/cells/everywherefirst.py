"""A cave with one long burrow in its wall, which goes past every single place and never crosses itself."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll

KEY = "everywherefirst"
SEED = 2237
NAME = "It Has Been Everywhere"
DESCRIPTION = "Something ate its way round this wall. It was not in a hurry. It began at the bottom, and it went along a bit, and up a bit, and back, and it never once went through a place where it had been before, because there is nothing left to eat there. It never left a place out either. You would think that you have to choose. If you follow it with your finger then your finger will go everywhere there is, and you will not lift it, and you will not cross your own way, and you will be some time. It changes colour as it goes. That is only the different kinds of rock. The core is where it stopped. It is all curled up. It has done the whole cave, and it is very round now, and it has gone to sleep with its mouth against the last bit, so as to know where to start."
ORIGIN = {
    "maker": "something small with a good appetite",
    "today": "one line can go everywhere if it never wants to be anywhere twice",
    "needs": "one folded burrow that covers the whole inside of the cave without a gap or a crossing, changing colour as it goes",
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


FOLD = 16                                                       # sixteen places each way to a sheet, four sheets to a turn
COLS, START = 4 * FOLD, -1.95


def place(n):
    """Where the n-th mouthful is. Every place once, and each next to the last."""
    x = y = 0
    s = 1
    while s < FOLD:
        a = 1 & (n // 2)
        b = 1 & (n ^ a)
        if b == 0:
            if a == 1:
                x, y = s - 1 - x, s - 1 - y
            x, y = y, x
        x, y = x + s * a, y + s * b
        n //= 4
        s *= 2
    return x, y


def burrow(w):
    """If you follow it with your finger you will be some time."""
    way = []
    for ring in range(3):
        for sheet in range(4):
            way += [(x + FOLD * sheet, y + FOLD * ring) for x, y in (place(n) for n in range(FOLD * FOLD))]
    kinds = (GOLD, JADE, RUBY)
    w.part = "burrow"
    for n, ((x, y), (p, q)) in enumerate(zip(way, way[1:])):
        dx = (p - x + COLS / 2) % COLS - COLS / 2
        if abs(dx) + abs(q - y) > 1.01:
            continue                                            # it goes round the corner to the next sheet up
        d, a, up = roll(x + 0.5 + dx / 2, y + 0.5 + (q - y) / 2, COLS, START)
        if d @ Z > 0.80:
            continue
        s = np.cross(up, d)
        g = W.unit(s * dx + up * (q - y))
        one = 1040 * math.sin(a) * math.tau / COLS
        deep = 1040 + 34 * math.sin(n * math.tau / 96)
        w.plate(d * deep, d, g, (0.50 * one, 0.42 * one, 0.44 * one), kinds[(n // 86) % 3])
        d, a, up = roll(x + 0.5, y + 0.5, COLS, START)          # and a square at every corner, so that it turns without a gap
        w.plate(d * deep, d, up, (0.50 * one, 0.42 * one, 0.50 * one), kinds[(n // 86) % 3])


def eater(w):
    """It is very round now."""
    w.part = "eater"
    for i in range(150):
        t = i / 149
        y = -1.30 + 2.6 * t
        d = at(y, 7.0 * math.tau * t)
        g = W.unit(at(y + 0.012, 7.0 * math.tau * (t + 0.004)) - d)
        w.plate(d * 474, d, g, (84, 34, 84 * max(0.25, math.cos(y))), GOLD if i % 6 else RUBY)
    h = at(1.36, 0.3) * 500
    ball(w, h + UP * 20, 56, UP, JADE, 28, 14)
    for e in (-1, 1):
        limb(w, [h + UP * 66 + X * 24 * e, h + UP * 120 + X * 44 * e], 7, RUBY, 22)


def build(w):
    eater(w)
    burrow(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eater", "burrow")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Lightning", "cytoplasm": ("Foragers", "even"), "sky": "Hadathought"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "StarMole", "element": "Time", "count": 3},
    {"species": "Ant", "element": "Charge", "count": 4},
    {"species": "MoleCricket", "element": "Space", "count": 4},
    {"species": "VelvetWorm", "element": "Mass", "count": 3},
]
HIVES = []
