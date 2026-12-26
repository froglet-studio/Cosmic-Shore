"""A small cave where everything has just jumped, and is still up there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, turned

KEY = "holdingit"
SEED = 2027
NAME = "Have You Tried Holding It"
DESCRIPTION = "The hill has hiccups. The core is the hill, or it is the part of the hill that you can talk to. It was a sandwich, about as big as a village, and it went down the wrong way. Every nine seconds there is one, and the table goes up, and the cups go up, and the cat goes up, and then there is a very short time in which nobody says anything. That is now. They have all come to help. One of them says to drink out of the wrong side of the glass. One of them says that you must stand on your head, and is showing how. There is one behind the rock with a sheet on, getting ready to say boo. They have been at it since Wednesday. The core feels a good deal better. It thinks that was the last one. It would just like to say thank y"
ORIGIN = {
    "maker": "a hill that ate too quickly",
    "today": "everybody knows a cure, and nobody knows why it stopped",
    "needs": "a table, a teapot, five cups and a cat all hanging in the air at the top of a jump, and helpers with a cure each",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


def hill(w):
    """It would just like to say thank y"""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.16, ((22, RUBY, 42), (60, W.BLUE, 32), (88, JADE, 20)))
        limb(w, [dirn(0.14 * e, 0.54) * 490, dirn(0.32 * e, 0.60) * 498, dirn(0.50 * e, 0.48) * 488], 15, RUBY, 38)
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            d = dirn(0.52 * e + 0.09 * a, -0.20 + 0.09 * b)
            w.plate(d * 474, d, UP, (39, 16, 39), RUBY)
    m = dirn(0, -0.28)
    w.ring(m * 476, m, 60, 26, 28, 18, RUBY, fill=0.94)
    turned(w, dirn(0, -0.02) * 440, dirn(0, -0.02), [(0, 46), (40, 42), (74, 30), (82, 8)], lambda t, q: JADE, course=28, pane=30, thick=11)
    w.part = "grass"                                            # and that has jumped as well
    for i in range(46):
        g = i * 2.39996
        a = 0.62 * math.sqrt((i + 0.5) / 46)
        d = W.unit(UP * math.cos(a) + (X * math.cos(g) + Z * math.sin(g)) * math.sin(a))
        limb(w, [d * 496, d * 560 + X * 8 * math.sin(i), d * 606 + X * 26 * math.sin(i)], 12, JADE if i % 3 else GOLD, 32, lambda t: 1.2 - 0.8 * t)


def jumped(w):
    """The table goes up, and the cups go up, and the cat goes up."""
    w.part = "table"
    n = W.unit(UP + X * 0.30 + Z * 0.12)
    c = np.array([590.0, -70.0, 470.0])
    turned(w, c, n, [(0, 40), (10, 178)], lambda t, q: GOLD, course=42, pane=48, thick=14)
    a, b = W.tangent_pair(n)
    for i in range(4):
        g = math.tau * (i + 0.5) / 4
        o = a * math.cos(g) + b * math.sin(g)
        limb(w, [c + o * 118 - n * 8, c + o * 136 - n * 180], 12, GOLD, 36)
    w.part = "tea"
    def cup(q, n, team, k=1.0):
        turned(w, q, n, [(0, 20 * k), (22 * k, 36 * k), (56 * k, 44 * k)], lambda t, a: team, course=20 * k, pane=24 * k, thick=8)
        a = W.tangent_pair(n)[0]
        w.ring(q + n * 30 * k + a * 54 * k, np.cross(n, a), 17 * k, 9, 9, 10, team, fill=0.94)
        turned(w, q - n * 34 * k, W.unit(n + a * 0.3), [(0, 16 * k), (9 * k, 58 * k)], lambda t, a: W.BLUE, course=20 * k, pane=26 * k, thick=7)
    for i, (x, y, z) in enumerate(((700, 200, 380), (440, 210, 640), (640, 320, 560), (520, 90, 730), (800, 40, 520))):
        cup(np.array([x, y, z], float), W.unit(UP + X * 0.7 * math.sin(i * 2.2) + Z * 0.6 * math.cos(i * 1.7)), (RUBY, JADE)[i % 2])
    p, f, u, s = loose(np.array([480.0, 400.0, 480.0]), W.unit(UP - X * 0.35), -X + Z * 0.4)      # the pot
    turned(w, p(0, -60), u, [(0, 44), (36, 84), (82, 82), (118, 42), (126, 10)], lambda t, q: JADE, course=28, pane=32, thick=10)
    ball(w, p(0, 82), 14, u, GOLD, 12, 7)
    limb(w, [p(76, -16), p(118, 10), p(136, 62)], 17, JADE, 24, lambda t: 1.2 - 0.5 * t)
    w.ring(p(-100, 4), s, 36, 14, 12, 13, GOLD, fill=0.94)
    for i in range(5):
        ball(w, p(150 + 26 * i, 84 + 34 * math.sin(i * 0.8) + 8 * i), 13 - i, u, GOLD, 9, 6)
    w.part = "cat"
    c = np.array([-560.0, 330.0, 520.0])
    p, f, u, s = loose(c, W.unit(UP + X * 0.1), W.unit(X * 0.5 + Z))
    f, s = W.unit(X + Z * 0.25), W.unit(Z - X * 0.25)
    q = lambda x, y, z=0.0: c + f * x + UP * y + s * z          # noqa: E731
    limb(w, [q(-96, -20), q(-50, 62), q(20, 74), q(76, 16)], 42, RUBY, 30, lambda t: 1.0 - 0.1 * t)       # its back is up
    h = q(116, 44)
    ball(w, h, 46, UP, RUBY, 24, 10)
    look = W.unit(f * 0.4 + s)
    x = W.unit(np.cross(UP, look))
    for e in (-1, 1):
        w.ring(h + look * 47 + x * 20 * e + UP * 8, look, 11, 12, 10, 8, GOLD, fill=0.93)
        limb(w, [h + x * 27 * e + UP * 34, h + x * 34 * e + UP * 80], 14, RUBY, 20, lambda t: 1.2 - 0.9 * t)
        for a, r in ((-92, -1), (70, 1)):
            limb(w, [q(a, 0, 22 * e), q(a + 30 * r, -60, 40 * e), q(a + 62 * r, -110, 56 * e)], 13, RUBY, 26)
        for j in (-1, 1):
            limb(w, [h + look * 44 + x * 16 * e - UP * 14, h + look * 50 + x * 72 * e - UP * (14 + 14 * j)], 3, W.BLUE, 28)
    limb(w, [q(-118, 0), q(-160, 90), q(-150, 200)], 21, RUBY, 24)
    for i in range(16):
        g = math.tau * i / 16
        for y in (30, 100, 170):
            a = q(-124 - 30 * min(1, y / 90), y) 
            w.plate(a + (f * math.cos(g) + s * math.sin(g)) * 28, W.unit(np.cross(UP, f * math.cos(g) + s * math.sin(g))), f * math.cos(g) + s * math.sin(g), (6, 6, 24), RUBY) if i % 2 else None


def cures(w):
    """They have all come to help."""
    def spot(la, lo, r):
        c = at(la, lo) * r
        return c, W.unit(-c + UP * c[1] + Z * 420)
    w.part = "helper"
    q, f, u, s, h = person(w, *spot(-0.52, 2.30, 860), JADE, GOLD, 1.2)      # the wrong side of the glass
    limb(w, [q(2, 14, 30), q(34, 24, 40), q(58, 44, 22)], 11, JADE, 24)
    turned(w, q(66, 40, 6), W.unit(UP - f * 0.5), [(0, 26), (62, 34)], lambda t, a: W.BLUE, course=24, pane=24, thick=7)
    c, look = spot(-0.52, 0.86, 860)                            # and is showing how
    p, f, u, s = loose(c, UP, look)
    turned(w, p(0, 130), -UP, [(0, 40), (70, 42), (120, 38), (146, 14)], lambda t, a: RUBY, course=32, pane=34, thick=10)
    ball(w, p(4, -54), 38, UP, GOLD, 24, 10)
    for e in (-1, 1):
        w.plate(p(4, -60) + f * 38 + s * 14 * e, f, UP, (14, 9, 17), RUBY)
        limb(w, [p(0, 124, 18 * e), p(10 * e, 190, 24 * e), p(14 * e, 250, 34 * e)], 13, W.BLUE, 28)
        limb(w, [p(0, 10, 40 * e), p(10, -44, 80 * e), p(14, -104, 74 * e)], 11, GOLD, 26)
    w.plate(p(4, -40) + f * 38, f, s, (8, 9, 24), RUBY)
    c, look = spot(-0.06, 2.96, 800)                            # getting ready to say boo
    p, f, u, s = loose(c, UP, look)
    turned(w, p(0, -150), UP, [(0, 128), (60, 96), (150, 82), (230, 68), (276, 34), (288, 8)], lambda t, a: JADE, course=42, pane=40, thick=11)
    for e in (-1, 1):
        w.ring(p(74, 62, 30 * e), f, 17, 14, 12, 11, RUBY, fill=0.93)
        limb(w, [p(10, 20, 74 * e), p(40, 70, 118 * e), p(60, 124, 120 * e)], 21, JADE, 28)
        w.plate(p(20, -164, 30 * e), UP, f, (32, 14, 62), GOLD)


def build(w):
    hill(w)
    jumped(w)
    cures(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d[1] > 0.55 else RUBY if d[1] < -0.45 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -1.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "grass", "cat", "table", "tea", "helper", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "tea": eye(X * 200 + Z * 1000 + UP * 100, np.array([600.0, 130.0, 500.0]), UP, 88),
    "cat": eye(-X * 200 + Z * 1010 + UP * 240, np.array([-560.0, 330.0, 520.0]), UP, 84),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Bats", "cytoplasm": ("Ring", "even"), "sky": "Spiral"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Manis", "element": "Charge", "count": 2},
    {"species": "Midge", "element": "Space", "count": 2},
    {"species": "Leopard", "element": "Mass", "count": 3},
]
HIVES = []
