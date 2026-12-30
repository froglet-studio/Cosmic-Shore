"""A room upstairs in a house where there is going to be a wedding."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, seen, stare, turned

KEY = "twomorehours"
SEED = 2819
NAME = "Not for Another Two Hours"
DESCRIPTION = "It has to dry. It is on both sides, and it goes up past the elbows, and it took from breakfast until three. There is a peacock on it, and a vine with four hundred leaves, and a sun in the middle of each hand. There is a name hidden in it somewhere, and he has got to find it, or she is allowed to laugh at him. The core is the bride. She must not touch a thing. She must not touch a cup, or a door, or her own nose. It has been one hour. Her aunts have gone down to see about the rice, and they left her, quite by herself, with her hands up in the air like somebody being robbed. They left a tray of sweets as well. It is right there. They are the ones with the silver on. And her brother has come in. He is six. He has both of his hands. He has looked at the tray, and he has looked at her, and he is just beginning to understand what sort of a day this is going to be."
ORIGIN = {
    "maker": "a very fine cone of paste, and four aunts",
    "today": "there is a time when all that you can do with the best thing you have is hold it still",
    "needs": "two enormous open hands, one to each side, covered to the fingertips in suns, petals, vines and dots, with the bride between them in her jewels, and a plate of sweets",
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


def hand(w, e):
    """And a sun in the middle of each hand."""
    c, one, right, up, look = seen(0.98 * e, 0.02, 900)
    a, b = W.unit(right) * e, W.unit(up)                        # a goes out, to the little finger's side
    b = W.unit(b - a * (a @ b))
    put = lambda x, y, z=0.0: c + a * x + b * y + look * z
    skin = lambda pts, r, step=33: limb(w, [put(*p) for p in pts], r, W.BLUE, step)
    w.part = "palm"
    for i in range(-5, 6):
        for j in range(-5, 5):
            x, y = 36 * i, 36 * j
            if abs(i) + max(0, -j - 2) < 7 and not (abs(i) == 5 and j == 4):
                w.plate(put(x, y - 40, -14 - 0.0011 * (x * x + y * y)), look, b, (35, 18, 35), W.BLUE)
    fingers = (((-128, 140), (-168, 262), (-186, 384), 34), ((-46, 160), (-56, 310), (-60, 440), 36), ((44, 156), (56, 296), (66, 416), 34), ((128, 132), (160, 238), (184, 336), 29))
    for f in fingers:
        skin([(*p, -8) for p in f[:3]], f[3])
    skin([(-170, -120, -10), (-262, -30, 0), (-300, 70, 10)], 36)
    skin([(0, -230, -30), (20, -360, -50), (60, -480, -80)], 92, 38)
    w.part = "sun"
    m = put(0, -20, 8)
    for r, n, team, size in ((26, 8, RUBY, 20), (58, 12, GOLD, 24), (92, 18, RUBY, 26)):
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(m + o * r, look, o, (size * 0.72, 10, size * 1.2), team)
    w.ring(m, look, 118, 9, 10, 30, RUBY, fill=0.95)
    for i in range(24):                                         # petals, each one a small arch
        g = math.tau * i / 24
        o, s = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        for k in (-1, 1):
            w.plate(m + o * 138 + s * 9 * k, look, W.unit(o - s * 0.5 * k), (7, 10, 34), RUBY)
        w.plate(m + o * 166, look, o, (11, 10, 11), GOLD)
    w.part = "vine"
    for f in fingers:
        p = W.resample([np.array([*q, 40.0]) for q in f[:3]], 21)
        for k, q in enumerate(p):
            q = put(*q)
            if k % 3 == 0:
                w.plate(q, look, a, (9, 10, f[3] * 1.7), RUBY)
            else:
                for s in (-1, 1):
                    w.plate(q + a * 13 * s, look, W.unit(a * s + b * 0.8), (11, 10, 23), RUBY if k % 3 == 1 else GOLD)
        tip = put(*f[2], 38)                                    # to the fingertips
        for i in range(3):
            w.plate(tip + b * (12 * i - 4), look, a, (12, 12, f[3] * 1.5 - 9 * i), RUBY)
    for k in range(9):
        y = -262 - 25 * k
        q = put(6 + 0.0009 * (k * 25) ** 2, y, 62 - 4 * k)
        for i in range(-3, 4):
            o = a * 25 * i
            if k % 3 == 0:
                w.plate(q + o - look * 0.010 * (25 * i) ** 2, look, a, (11, 10, 23), RUBY)
            elif k % 3 == 1:
                w.plate(q + o - look * 0.010 * (25 * i) ** 2, look, W.unit(b + a * (0.8 if i % 2 else -0.8)), (8, 10, 30), GOLD if i % 2 else RUBY)
            elif i % 2:
                w.plate(q + o - look * 0.010 * (25 * i) ** 2, look, W.unit(a + b), (15, 10, 15), JADE)


def bride(w):
    """She must not touch a thing."""
    w.part = "face"
    for e in (-1, 1):
        c = stare(w, Z, UP, 0.31 * e, 0.06, ((21, RUBY, 34), (54, W.BLUE, 30)))
        arc(w, Z, UP, [(0.12 * e, 0.09), (0.20 * e, 0.17), (0.32 * e, 0.20), (0.44 * e, 0.15), (0.56 * e, 0.13)], 20, 20, RUBY)
        arc(w, Z, UP, [(0.13 * e, 0.36), (0.30 * e, 0.42), (0.50 * e, 0.34)], 18, 18, RUBY)
    p, d = spot(Z, 0, 0.36, 486)
    w.ring(p, d, 15, 14, 14, 10, RUBY, fill=0.95)
    p, d = spot(Z, -0.10, -0.12, 492)                           # the ring in her nose, and its chain
    w.ring(p, d, 32, 11, 10, 14, JADE, fill=0.95)
    limb(w, [spot(Z, -0.16, -0.12, 492)[0], spot(Z, -0.44, -0.20, 494)[0], spot(Z, -0.80, 0.02, 488)[0]], 5, JADE, 20)
    arc(w, Z, UP, [(-0.14, -0.36), (0.0, -0.40), (0.14, -0.36)], 28, 18, RUBY)
    w.part = "jewel"
    for k in range(11):
        t = k / 10
        p, d = spot(Z, 0, 0.92 - 0.42 * t, 484)
        w.plate(p, d, UP, (18, 13, 24), JADE)
    p, d = spot(Z, 0, 0.47, 490)
    w.ring(p, d, 24, 14, 13, 12, JADE, fill=0.95)
    for e in (-1, 1):
        for r, n in ((36, 10), (62, 16)):
            p, d = spot(Z, 0.94 * e, -0.16, 500)
            w.ring(p, W.unit(d + Z), r, 18, 12, n, JADE if r > 40 else RUBY, fill=0.93)
        for i in range(-2, 3):
            q = spot(Z, 0.94 * e, -0.36, 508)[0] + X * 18 * i - UP * (18 - 4 * abs(i))
            w.plate(q, Z, UP, (9, 9, 27), JADE)
    w.part = "veil"
    for e in (-1, 1):
        for r in range(4):
            n = 17
            for i in range(n):
                a = -0.75 + 2.32 * (i + 0.5) / n
                d = W.unit(-X * e * math.cos(a) + UP * math.sin(a) + Z * (0.26 - 0.25 * r))
                w.plate(d * (478 + 12 * r), d, W.unit(np.cross(Z, d)), (80, 13, 66), JADE if r == 0 else RUBY if i % 4 else GOLD)


def brother(w):
    """He is just beginning to understand."""
    c = np.array([210.0, -500.0, 470.0])
    w.part = "sweet"
    turned(w, c, UP, [(-14, 60), (-8, 110), (4, 122)], lambda h, a: JADE, 26, 28, 9)
    for i in range(7):
        g = math.tau * i / 6
        q = c + UP * 22 + (X * math.cos(g) + Z * math.sin(g)) * (66 if i < 6 else 0) + UP * (0 if i < 6 else 34)
        w.plate(q, UP, W.unit(X + Z * 0.4 * i), (40, 30, 40), (GOLD, RUBY)[i % 2])
        w.plate(q + UP * 20, UP, X, (17, 7, 17), W.BLUE)
    w.part = "brother"
    h = np.array([-180.0, -510.0, 480.0])
    ball(w, h, 64, UP, GOLD, 28, 10)
    for i in range(9):
        g = math.pi * (i + 0.5) / 9
        w.plate(h + X * 58 * math.cos(g) + UP * (18 + 54 * math.sin(g)), W.unit(X * math.cos(g) + UP * math.sin(g)), Z, (26, 22, 88), RUBY)
    for e in (-1, 1):
        w.ring(h + Z * 62 + X * 23 * e + UP * 8, Z, 14, 10, 10, 9, RUBY, fill=0.95)
        w.plate(h + Z * 60 + X * (16 * e + 8) - UP * 27, Z, W.unit(X + UP * 0.4 * e), (8, 9, 19), RUBY)
    limb(w, [h + X * 50 - UP * 50, h + X * 140 - UP * 10 + Z * 20, h + X * 230 + UP * 40], 17, JADE, 27)
    ball(w, h + X * 250 + UP * 44, 22, UP, GOLD, 15, 8)


def build(w):
    bride(w)
    brother(w)
    for e in (-1, 1):
        hand(w, e)
    wall(w, team=lambda d: W.BLUE if (int(math.floor(d[1] * 9)) + int(math.floor(math.atan2(d[0], d[2]) * 6))) % 4 else RUBY, hole=lambda d: d @ Z > 0.76, rows=24, wide=175)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.1 else RUBY if d[1] > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "jewel", "veil", "sweet", "brother", "sun", "vine", "palm")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Vault", "membrane": "Castlekeep", "cytoplasm": ("Key", "clumps"), "sky": "Bedroom"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Peafowl", "element": "Mass", "count": 2},
    {"species": "Elephant", "element": "Time", "count": 4},
    {"species": "Hummingbird", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
