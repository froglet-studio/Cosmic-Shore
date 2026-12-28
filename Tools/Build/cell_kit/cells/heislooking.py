"""The inside of a kangaroo's pouch, and somebody who should have moved out by now."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "heislooking"
SEED = 1163
NAME = "He Says He Is Looking"
DESCRIPTION = "The inside of a pouch, at some speed. The core is the youngest, who is nearly as big as she is. He has been going to move out since the spring. He has got it nice in here. There are shelves. There is a poster. There is a smell, which he cannot smell. His brother has a place of his own with a tree. She has said nothing, because she is not that sort, but she has started going the long way round, over the rocks, and stopping quite suddenly at the bottom. He says that there is nothing out there at the moment. He says he is looking. He has one foot out of the top, for the air."
ORIGIN = {
    "maker": "a mother with more patience than elastic",
    "today": "a cell is where a thing grows until it has to leave; he has read that and turned over",
    "needs": "soft walls, a bright slot at the top, and far too many legs",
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

FACE = W.unit(Z + UP * 0.12)
LIP = W.unit(UP * 0.80 + Z * 0.60)


def joey(w):
    """In a minute."""
    side = np.cross(UP, FACE)
    w.part = "muzzle"
    a, b = spot(FACE, 0, -0.14, 470)[0], spot(FACE, 0, -0.20, 600)[0]
    limb(w, [a, b], 118, W.BLUE, 40, lambda t: 1.18 - 0.40 * t)
    ball(w, b + UP * 54 + FACE * 30, 40, FACE, RUBY, 24, 13)
    for k in range(-2, 3):
        w.plate(b + side * 30 * k - UP * (30 + 4 * k * k * -1) + FACE * 60, W.unit(FACE - UP * 0.2), side, (15, 16, 27), RUBY)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.44 + UP * 0.24)
        ball(w, n * 480, 56, n, JADE, 26, 14, skip=lambda q: q[1] > 0.45)
        w.plate(n * 542 - UP * 6, n, UP, (26, 14, 34), RUBY)
        w.rod([n * 520 + UP * 34 + np.cross(UP, n) * x for x in (-64, -22, 22, 64)], 34, 26, 40, GOLD, normal=n, fill=0.95)   # not that he is tired
    w.part = "ear"
    for e in (-1, 1):
        d = W.unit(side * e * 0.50 + UP * 0.86)
        o = W.unit(UP + side * e * (0.62 if e > 0 else 1.5))
        t = W.unit(np.cross(FACE, o))
        for j in range(6):
            h = 92 * math.sin(math.pi * (0.22 + 0.72 * j / 5.5))
            for x in (-1, 0, 1):
                w.plate(d * 462 + o * (40 + 52 * j) + t * h * 0.66 * x + FACE * 14 * abs(x), W.unit(FACE - t * x * 0.35), o, (h * 0.62, 21, 49), RUBY if x == 0 and 0 < j < 5 else GOLD)
    w.part = "arm"
    for e in (-1, 1):
        a = W.unit(X * e * 0.95 + Z * 0.40 - UP * 0.24) * 500
        b = X * e * 600 + Z * 400 - UP * 210
        h = X * e * 250 + Z * 640 - UP * (290 if e > 0 else 330)
        limb(w, [a, b, h], 36, GOLD, 36, lambda t: 1.15 - 0.35 * t)
        ball(w, h, 37, UP, GOLD, 22, 12)
        for k in range(3):
            w.rod([h + Z * 30 + X * 20 * (k - 1), h + Z * 62 + X * 25 * (k - 1) - UP * 14], 12, 11, 26, RUBY, normal=UP, fill=0.92)
    w.part = "game"                                             # he has nearly finished this level
    c = Z * 690 - UP * 300
    up = W.unit(UP * 0.5 - Z * 0.86) * -1
    n = W.unit(-Z * 0.45 + UP * 0.89)
    v = W.unit(np.cross(n, X))
    for i in range(-3, 4):
        for j in range(-1, 2):
            w.plate(c + X * 42 * i + v * 42 * j, n, v, (39, 26, 39), JADE if abs(i) < 2 else W.BLUE)
    for x in (-1, 1):
        w.plate(c + X * 126 * x + n * 22, n, v, (24, 14, 24), RUBY)


def legs(w):
    """There is one more somewhere."""
    w.part = "leg"
    ways = (([X * 440 - UP * 330 + Z * 60, X * 760 - UP * 420 + Z * 160, X * 800 - UP * 40 + Z * 300, X * 700 + UP * 380 + Z * 420], X * 470 + UP * 640 + Z * 560),
            ([-X * 440 - UP * 330 + Z * 60, -X * 700 - UP * 560 + Z * 130, -X * 760 - UP * 330 + Z * 420], -X * 500 - UP * 440 + Z * 740))
    for pts, toe in ways:
        limb(w, pts, 86, GOLD, 48, lambda t: 1.2 - 0.62 * t)
        a = pts[-1]
        limb(w, [a, (a + toe) / 2, toe], 48, GOLD, 40, lambda t: 1.0 + 0.15 * math.sin(math.pi * t))
        go = W.unit(toe - a)
        t = W.unit(np.cross(go, W.unit(toe)))
        for k in (-1, 0, 1):
            limb(w, [toe + t * 30 * k, toe + go * 54 + t * 40 * k], 21, RUBY if k else GOLD, 24)
    w.part = "tail"
    pts = [at(-0.50, lo) * r for lo, r in ((4.2, 520), (4.7, 700), (5.2, 830), (5.75, 880), (6.2, 900))]
    limb(w, pts, 92, GOLD, 50, lambda t: 1.15 - 0.85 * t)


def room_(w):
    """It has everything."""
    w.part = "poster"
    A = ("RRRRRRRRR", "RGGGGGGGR", "RGGJJJGGR", "RGJJJJJGR", "RGGJJJGGR", "RGGGJGGGR", "RGGJJJGGR", "RGJGJGJGR", "RGGJGJGGR", "RGGGGGGGR", "RRRRRRRRR")
    mosaic(w, on_wall(at(0.18, 3.55), 1075, W.unit(UP + X * 0.05 + Z * 0.10)), A, 40, TEAM, thick=16, fill=0.94)
    w.part = "shelf"
    for row in range(2):
        for k in range(8):
            d = at(0.24 - 0.30 * row, -0.62 + 0.085 * k)
            w.plate(d * 985, UP, d, (80, 18, 150), RUBY)
            if (k * 3 + row) % 4 == 0:
                turned(w, d * 985 + UP * 14, UP, [(0, 34), (40, 44), (70, 20), (104, 18)], lambda t, q, k=k: JADE if k % 2 else GOLD, course=24, pane=22, thick=11)
            elif (k * 3 + row) % 4 == 1:
                ball(w, d * 985 + UP * 56, 44, UP, RUBY if row else JADE, 25, 12)
            else:
                for j in range(3):
                    w.plate(d * 985 + np.cross(UP, d) * 24 * (j - 1) + UP * (56 + 6 * j), np.cross(UP, d), UP, (92, 19, 88 + 12 * j), (GOLD, JADE, RUBY)[(j + k) % 3])
    w.part = "sock"
    for k, (la, lo) in enumerate(((-0.80, 1.2), (-0.66, 2.05), (-0.86, 2.9), (-0.72, 0.5), (-0.62, 3.9))):
        d = at(la, lo)
        c = d * 1010
        a, b = W.tangent_pair(d)
        g = k * 1.3
        a, b = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        limb(w, [c - a * 90, c + a * 10, c + a * 50 + b * 40, c + a * 60 + b * 100], 32, lambda j, m, k=k: (JADE, RUBY)[k % 2] if j % 3 else GOLD, 26)
    w.part = "bowl"                                             # that was Tuesday's
    c = -X * 180 - UP * 780 + Z * 480
    turned(w, c, UP, [(0, 40), (24, 86), (70, 112)], lambda t, q: JADE, course=27, pane=32, thick=13)
    w.rod([c + UP * 40, c + UP * 150 + X * 120 - Z * 60], 15, 12, 44, GOLD, normal=Z, fill=0.94)


def pouch(w):
    """It gives. It has had to."""
    w.part = "fold"
    n = 66
    for k in range(n):
        lo = math.tau * (k + 0.5) / n
        deep = 30 * math.sin(k * math.tau / 5.5)
        for j in range(10):
            la = -1.22 + 0.235 * j
            d = at(la, lo)
            if d @ LIP > 0.905:
                continue
            r = 1100 + deep * math.cos(la)
            width = math.tau * r * math.cos(la) / n
            if width < 34 and k % 2:
                continue
            w.plate(d * r, W.unit(d + np.cross(UP, d) * 0.42 * math.cos(k * math.tau / 5.5) * math.cos(la)), W.unit(UP - d * d[1]), (width * (1.9 if width < 34 else 0.97), 17, 246), W.BLUE if (k // 11 + j) % 6 else JADE)
    w.part = "lip"
    a, b = W.tangent_pair(LIP)
    for ring in range(2):
        for k in range(52):
            g = math.tau * (k + 0.5 * ring) / 52
            th = 0.44 + 0.055 * ring
            d = W.unit(LIP * math.cos(th) + (a * math.cos(g) + b * math.sin(g)) * math.sin(th))
            w.plate(d * (1078 + 16 * ring), W.unit(d - LIP * 0.6), W.unit(np.cross(LIP, d)), (56, 40, 56), GOLD if ring else JADE)


def coat(d):
    if d @ FACE > 0.55 and d[1] < 0.30:
        return None
    return RUBY if d[1] > 0.80 or d @ FACE < -0.30 else GOLD


def build(w):
    joey(w)
    legs(w)
    room_(w)
    pouch(w)
    w.part = "floor"
    floor(w, UP, FLOOR, coat)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and abs(d[1]) < 0.7:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.50, -0.02)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ LIP < 0.78 and d @ Z < 0.85:
            w.sow(d * 1060, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "muzzle", "ear", "game", "arm", "leg", "tail", "poster", "bowl", "sock", "shelf", "lip", "fold")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 + X * 200 + UP * 160, UP * 40, UP, 112),
    "joey": eye(FACE * 1030 + UP * 60, UP * 40, UP, 92),
    "legs": eye(X * 160 + Z * 860 + UP * 60, X * 720 + Z * 260 + UP * 40, UP, 104),
    "shelf": eye(X * 420 - Z * 420 + UP * 330, at(0.10, -0.32) * 985, UP, 100),
    "poster": eye(-X * 560 + Z * 230 + UP * 160, at(0.18, 3.55) * 1075, UP, 104),
    "out": eye(-Z * 520 + UP * 330, LIP * 1080, UP, 100),
}
PARTS = {"nucleus": "Trampoline", "membrane": "Mindthepiano", "cytoplasm": ("Feather", "clumps"), "sky": "Joeys"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Tumbleweed", "element": "Time", "count": 4},
    {"species": "Jerboa", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
