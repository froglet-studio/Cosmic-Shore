"""A cave grown over with something that made a maze without meaning to."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, roll

KEY = "somethinglikethat"
SEED = 2251
NAME = "More or Less What Next Door Did"
DESCRIPTION = "Nobody drew it. It looks like a map of somewhere, and people have brought torches down, and looked for the way in. There is no way in. It is a sort of crust. Every bit of it had the same two rules. If the bits right next to you are up, then stay up. If the bits a little further off are up, then stay down. That is all it was told. So one bit went up, and the ones by it went up as well, and a thumb's width further on they went down, to make room, and that let the next lot up, and by the end of the summer it had gone all the way round the cave. It has never been the same twice. It has done the core as well. Fish have it on their sides, and zebras, and sand, and the inside of your head. It is what you get if everyone does more or less what next door did."
ORIGIN = {
    "maker": "a crust, and two rules",
    "today": "you can get a pattern without anybody having one in mind",
    "needs": "ridges that wind and fork and join all over the cave like a maze, with thorns along the tops, and the same on the core",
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


COLS, ROWS, START = 104, 52, -1.75
THICK = 6.2                                                     # how far it is from one ridge to the next


def rule():
    """Waves of one length from everywhere at once: up here, down a little further off."""
    rng = np.random.default_rng(SEED)
    k = rng.normal(size=(40, 3))
    k /= np.linalg.norm(k, axis=1)[:, None]
    return k * math.tau / THICK, rng.uniform(0, math.tau, 40)


def crust(w):
    k, ph = rule()
    r = COLS / math.tau
    for j in range(ROWS):
        for i in range(COLS):
            g = math.tau * i / COLS
            p = np.array([r * math.cos(g), r * math.sin(g), j])
            f = np.cos(k @ p + ph).sum()
            if f < -0.1:
                continue
            d, a, up = roll(i + 0.5, j + 0.5, COLS, START)
            if d @ Z > 0.78:
                continue
            grad = -(np.sin(k @ p + ph)[:, None] * k).sum(0)
            gx, gy = -grad[0] * math.sin(g) + grad[1] * math.cos(g), grad[2]
            s = np.cross(up, d)
            along = W.unit(up * gx - s * gy + s * 1e-6)
            one = 1040 * math.sin(a) * math.tau / COLS
            top = f > 7.0
            w.part = "top" if top else "ridge"
            h = 0.25 + min(0.9, f / 9)                          # it is highest along the middle
            w.plate(d * (1080 - h * one), d, along, (0.93 * one, 0.4 * one, 1.02 * one), RUBY if f > 9.0 else JADE if f > 4.4 else W.BLUE)


def core_(w):
    """It has done the core as well."""
    k, ph = rule()
    w.part = "core"
    n = 1500
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        g = i * 2.399963
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        f = np.cos(k @ (d * 9.0) + ph).sum()
        if f > -0.1:
            w.plate(d * 474, d, W.unit(np.cross(d, UP) + UP * 1e-3), (36, 30, 36), JADE if f < 6 else RUBY)


def build(w):
    core_(w)
    crust(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "core", "top", "ridge")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Scales", "cytoplasm": ("Burr", "even"), "sky": "Barometer"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Scallop", "element": "Mass", "count": 4},
    {"species": "Diadem", "element": "Time", "count": 4},
    {"species": "Angelfish", "element": "Charge", "count": 4},
    {"species": "Seahorse", "element": "Space", "count": 2},
    {"species": "Clawfish", "element": "Mass", "count": 3},
]
HIVES = []
