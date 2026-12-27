"""A sea cave, made of waves, with a fisherman in it who is telling them about the one that got away."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, roll, stare, turned

KEY = "muchbigger"
SEED = 2221
NAME = "It Was Much Bigger Than That"
DESCRIPTION = "It was this big. The core is the fisherman. He has both arms out, as far as they go. On Monday it was as long as his hand, and on Tuesday he needed the other hand, and there was a storm in it by Thursday. They have all come to listen. Two of them have gone to sleep. He had it, he says. He had it on the line, and it looked at him, right in the eye, and he looked at it. It must have been as long as this boat. It must have been as long as two boats. He would not say so if it was not true. It is behind him. It came up a little while ago, very quietly, between two waves, when it heard its name. It has listened to the whole thing. It thinks that he tells it beautifully, but it was much bigger than that."
ORIGIN = {
    "maker": "waves behind waves behind waves",
    "today": "a story goes on growing after the thing itself has stopped",
    "needs": "waves like the scales of a fish in rows all round the cave, a fisherman with his arms out, and an enormous fish looking over his shoulder",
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


COLS, START = 11, -1.95                                         # eleven waves to a turn


def waves(w):
    """Each one stands in front of the one behind it."""
    for j in range(23):
        for i in range(COLS):
            cx, cy = i + 0.5 * (j % 2), 0.25 * j
            for q, (r, team) in enumerate(((0.47, W.BLUE), (0.36, JADE), (0.25, W.BLUE), (0.14, JADE))):
                many = max(5, round(math.pi * r / 0.115))
                for k in range(many):
                    g = math.pi * (k + 0.5) / many
                    x, y = r * math.cos(g), r * math.sin(g)
                    if any(math.hypot(x - a, y + b) < 0.51 for a, b in ((-0.5, 0.25), (0.5, 0.25), (0, 0.5))):
                        continue
                    d, a, up = roll(cx + x, cy + y, COLS, START)
                    if d @ Z > 0.78:
                        continue
                    s = np.cross(up, d)
                    one = 1020 * math.sin(a) * math.tau / COLS
                    w.part = "wave"
                    w.plate(d * (1020 + 14 * q), d, up * math.sin(g) + s * math.cos(g), (math.pi * r / many * 0.93 * one, 0.06 * one, 0.092 * one), team)


def fish(w):
    """It looked at him, right in the eye."""
    w.part = "fish"
    c = at(0.24, 2.20) * 850
    f = W.unit(-c * np.array([1, 0.4, 1]) + Z * 560)
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    turned(w, c - f * 118, f, [(0, 149), (56, 146), (112, 124), (155, 81), (171, 37)], lambda t, q: RUBY, course=29, pane=31, thick=11)
    for e in (-1, 1):
        d = W.unit(f * 0.66 + s * 0.62 * e + u * 0.42)
        p = c - f * 19 + d * 105
        for r, team, many in ((41, W.BLUE, 16), (24, GOLD, 11)):
            w.ring(p + d * (19 if r < 31 else 6), d, r, many, 17, 9, team, fill=0.95)
        ball(w, p + d * 25, 11, UP, W.BLUE, 9, 8)
        limb(w, [c + s * 136 * e, c + s * 192 * e - u * 37 - f * 25, c + s * 205 * e - u * 105 - f * 37], 21, GOLD, 25, lambda t: 1.2 - 0.6 * t)
    limb(w, [c + f * 25 - s * 81 - u * 37, c + f * 57 - s * 31 - u * 55, c + f * 57 + s * 31 - u * 55, c + f * 25 + s * 81 - u * 37], 9, GOLD, 19)
    for i in range(7):                                          # and a fin
        x = -74 * (i / 6) - 25
        limb(w, [c + f * x + u * 143, c + f * (x - 25) + u * (205 - 6 * (i - 3) ** 2)], 8, GOLD, 21, lambda t: 1.2 - 0.6 * t)


def fisherman(w):
    """He would not say so if it was not true."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.28 * e, 0.12, ((20, RUBY, 42), (56, W.BLUE, 32), (78, JADE, 18)))
        limb(w, [dirn(0.12 * e, 0.42) * 490, dirn(0.28 * e, 0.54) * 502, dirn(0.48 * e, 0.44) * 488], 18, W.BLUE, 36)
    m = dirn(0, -0.30)
    w.ring(m * 480, m, 46, 20, 26, 13, RUBY, fill=0.94)
    turned(w, dirn(0, -0.04) * 440, dirn(0, -0.04), [(0, 50), (42, 46), (76, 32), (86, 9)], lambda t, q: GOLD, course=26, pane=30, thick=11)
    w.part = "beard"
    for i in range(-8, 9):
        for r in range(2):
            x = 0.075 * i
            d = dirn(x, -0.48 - 0.10 * r + 0.30 * abs(x))
            limb(w, [d * 468, d * 500 - UP * 70, d * 480 - UP * (150 - 9 * abs(i))], 21, JADE, 38, lambda t: 1.2 - 0.8 * t)
    w.part = "hat"
    turned(w, UP * 330, UP, [(0, 420), (18, 350), (30, 300), (120, 270), (180, 200), (204, 60)], lambda t, q: RUBY, course=50, pane=56, thick=17)
    for i in range(12):                                         # flies
        g = math.tau * i / 12
        o = f * math.cos(g) + s * math.sin(g)
        c = o * 318 + UP * 392
        limb(w, [c, c + o * 30 + UP * 24, c + o * 16 + UP * 48], 8, GOLD if i % 2 else JADE, 18)
    w.part = "arm"                                              # it was this big
    for e in (-1, 1):
        P = [s * 420 * e - UP * 150, s * 560 * e - UP * 130 + f * 90, s * 730 * e - UP * 40 + f * 170]
        limb(w, P, 50, RUBY, 46)
        c = P[-1] + s * 40 * e + UP * 14
        ball(w, c, 54, UP, GOLD, 28, 14)
        for k in range(4):
            limb(w, [c + UP * 34 + f * 22 * (k - 1.5), c + UP * 124 + f * 30 * (k - 1.5) - s * 10 * e], 13, GOLD, 30)
        limb(w, [c - s * 40 * e, c - s * 80 * e + UP * 44], 14, GOLD, 26)


def crowd(w):
    """Two of them have gone to sleep."""
    w.part = "crowd"
    for i, (la, lo, team) in enumerate(((-0.62, 0.70, GOLD), (-0.66, 1.22, RUBY), (-0.66, 1.92, GOLD), (-0.62, 2.44, RUBY), (-0.4, 4.2, RUBY), (-0.4, 5.2, GOLD))):
        c = at(la, lo) * 850
        q, f, u, s, h = person(w, c, W.unit(-c * np.array([1, 0, 1]) - Z * (0 if lo > 3 else 1)), team, JADE, 1.05)
        turned(w, h + u * 22, UP, [(0, 48), (7, 28), (34, 26), (40, 6)], lambda t, a: W.BLUE, course=18, pane=22, thick=7)


def build(w):
    fisherman(w)
    fish(w)
    crowd(w)
    waves(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "beard", "hat", "arm", "fish", "crowd", "wave")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koi", "membrane": "Rocklight", "cytoplasm": ("Goodcatch", "layers"), "sky": "Stormfront"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Marlin", "element": "Mass", "count": 3},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Kingfisher", "element": "Space", "count": 4},
    {"species": "Pike", "element": "Mass", "count": 3},
]
HIVES = []
