"""A room in a castle, which has been overgrown for ninety-nine years and eleven months."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, turned

KEY = "onemoremonth"
SEED = 2731
NAME = "She Did Ask Not to Be Woken"
DESCRIPTION = "Everybody dropped off at once. It was in the middle of a Tuesday. The cook had her hand up to hit the boy, and they are both still there, and the soup is still there, and the fly on the wall has got its eyes shut. The core is the princess. It is the best sleep that anybody has ever had. The roses came in by the window in the first summer, to see. They have been very thoughtful about it. They went round the bed and up the posts, and over the door, and out at the roof, and they have grown thorns as long as your arm, and it is only so that nobody should come in and wake her. There have been eleven princes. They all had a sword and a speech. Now there is one more month, and there is somebody else at the hedge. He has not got a sword. He has got a cup of tea. The roses have had a word together, and they are thinking that it might be all right."
ORIGIN = {
    "maker": "a cross fairy, and a hundred good summers",
    "today": "sometimes a thing with thorns is only trying to let you sleep",
    "needs": "thick thorny stems winding all over the walls and round one another with roses open on them, a sleeping face with long lashes in the middle, and somebody in a gap with a cup of tea",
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


def stems(w):
    """They have been very thoughtful about it."""
    for k in range(13):
        g0 = math.tau * k / 13 + 0.4 * math.sin(k * 5)
        lean = (1 if k % 2 else -1) * (0.55 + 0.25 * math.sin(k * 3.3))
        r = 1040 - 62 * (k % 4)
        pts = []
        for i in range(24):
            t = i / 23
            la = -1.12 + 2.30 * t
            pts.append(at(la + 0.10 * math.sin(7 * t + k), g0 + lean * 2.0 * t + 0.32 * math.sin(6.5 * t + 2 * k)) * (r + 34 * math.sin(8 * t + k)))
        keep, run = [], []
        for p in pts:
            if W.unit(p) @ Z > 0.80:
                if len(run) > 2:
                    keep.append(run)
                run = []
            else:
                run.append(p)
        if len(run) > 2:
            keep.append(run)
        for run in keep:
            w.part = "stem"
            limb(w, run, 34 + 5 * (k % 3), JADE, 64, lambda t: 1.0)
            for i, p in enumerate(run):
                a = run[min(i + 1, len(run) - 1)] - run[max(i - 1, 0)]
                a = W.unit(a)
                inn = W.unit(-p - a * (-p @ a))
                side = np.cross(a, inn)
                w.part = "thorn"
                for e in ((-1, 1) if i % 2 else ()):
                    o = W.unit(inn * 0.75 + side * e * 0.8 + a * 0.3)
                    limb(w, [p + o * 40, p + o * 78, p + o * 112 + a * 12], 13, GOLD, 24, lambda t: 1.15 - 0.95 * t)
                if i % 6 == (2 * k) % 6:
                    rose(w, p + inn * 92, inn, 1.0 + 0.35 * ((i + k) % 3) / 2)


def rose(w, c, n, k):
    """They came in by the window, to see."""
    a, b = W.tangent_pair(n)
    w.part = "rose"
    ball(w, c + n * 16 * k, 21 * k, n, RUBY, 15 * k, 8)
    for ring_, (r, many, lift, tilt) in enumerate(((34, 5, 14, 1.1), (58, 6, 2, 0.7), (84, 7, -14, 0.35))):
        for i in range(many):
            g = math.tau * (i + 0.5 * ring_) / many
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(c + o * r * k + n * lift * k, W.unit(n - o * tilt), W.unit(np.cross(n, o)), (34 * k, 9, math.tau * r * k / many * 0.86), RUBY)
    w.part = "leaf"
    for i in range(3):
        g = math.tau * i / 3 + 0.4
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(c + o * 122 * k - n * 34 * k, W.unit(n + o * 0.3), o, (32 * k, 8, 58 * k), JADE)


def princess(w):
    """It is the best sleep that anybody has ever had."""
    w.part = "face"
    for e in (-1, 1):
        arc(w, Z, UP, [(0.14 * e, 0.10), (0.24 * e, 0.02), (0.36 * e, 0.00), (0.48 * e, 0.04), (0.56 * e, 0.12)], 20, 20, RUBY)
        for k in range(5):
            x = (0.18 + 0.085 * k) * e
            p, d = spot(Z, x, -0.045 - 0.02 * (1 - abs(k - 2) / 2), 492)
            w.plate(p, d, W.unit(-UP - X * e * 0.30 * (k - 1)), (9, 12, 46), RUBY)
        arc(w, Z, UP, [(0.16 * e, 0.34), (0.34 * e, 0.40), (0.52 * e, 0.33)], 18, 18, RUBY)
        for i in range(-1, 2):
            for j in range(-1, 2):
                if abs(i) + abs(j) < 2:
                    p, d = spot(Z, 0.55 * e + 0.075 * i, -0.24 + 0.075 * j, 476)
                    w.plate(p, d, UP, (32, 14, 32), RUBY)
    arc(w, Z, UP, [(-0.13, -0.36), (0.0, -0.40), (0.13, -0.36)], 26, 18, RUBY)
    w.part = "hair"
    for e in (-1, 1):
        for k in range(5):
            a = 0.70 + 0.11 * k
            pts = [W.unit(UP * math.cos(q) * 0.95 - X * e * math.sin(q) * (0.74 + 0.05 * k) + Z * (0.56 - 0.15 * k)) * (478 + 20 * math.sin(6 * q)) for q in np.linspace(0.05, 2.35, 13)]
            limb(w, pts, 25, JADE if k % 2 else RUBY, 38)
    w.part = "crown"
    for i in range(22):
        g = math.tau * i / 22
        o = X * math.cos(g) + Z * math.sin(g)
        c = UP * 462 + o * 168
        w.plate(c, o, UP, (45, 14, 34), GOLD)
        if i % 2 == 0:
            for j in range(2):
                w.plate(c + UP * (30 + 22 * j), o, UP, (30 - 14 * j, 13, 22), GOLD)
            ball(w, c + UP * 78, 12, UP, JADE if i % 4 else RUBY, 11, 7)


def tea(w):
    """He has not got a sword."""
    d = at(-0.12, -math.pi / 2 + 1.02)
    c = d * 900
    look = W.unit(-d * 0.6 + Z * 0.7)
    s = W.unit(np.cross(UP, look))
    w.part = "him"
    turned(w, c - UP * 170, UP, [(0, 70), (120, 48), (150, 24)], lambda t, a: JADE if int(t * 5) % 2 else GOLD, 30, 30, 9)
    h = c + UP * 38
    ball(w, h, 58, UP, GOLD, 27, 10)
    for e in (-1, 1):
        w.plate(h + look * 58 + s * 20 * e + UP * 8, look, UP, (15, 9, 20), RUBY)
    w.plate(h + look * 58 - UP * 20, look, s, (9, 9, 30), RUBY)
    for k in range(-2, 3):
        w.plate(h + UP * (56 - 5 * k * k) + s * 23 * k, W.unit(UP + s * k * 0.3), look, (24, 13, 62), RUBY)
    w.part = "cup"
    q = c + look * 132 - UP * 50
    limb(w, [c - UP * 40 + s * 44, c + look * 70 - UP * 76 + s * 30, q - UP * 10], 15, GOLD, 25)
    turned(w, q, UP, [(0, 20), (12, 34), (52, 44)], lambda t, a: W.BLUE if t < 0.7 else RUBY, 18, 20, 8)
    turned(w, q - UP * 6, UP, [(0, 18), (4, 66)], lambda t, a: W.BLUE, 22, 22, 8)
    limb(w, [q + UP * 66, q + UP * 92 + s * 12, q + UP * 118 - s * 10, q + UP * 146 + s * 8], 6, W.BLUE, 18)


def build(w):
    princess(w)
    tea(w)
    stems(w)
    wall(w, hole=lambda d: d @ Z > 0.76, rows=30, wide=165)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crown", "hair", "him", "cup", "rose", "stem", "thorn", "leaf")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Ivy", "cytoplasm": ("Valentine", "clumps"), "sky": "Overgrown"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "MossBeard", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Silkmoth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "BarnOwl", "element": "Space", "count": 4},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
