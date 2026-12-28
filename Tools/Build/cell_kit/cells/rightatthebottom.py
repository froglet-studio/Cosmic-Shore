"""The inside of a sleeping bag, in a tent, with only the one person in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, turned

KEY = "rightatthebottom"
SEED = 2693
NAME = "There Is Something Down at the Bottom"
DESCRIPTION = "She put her feet in, and she took them out again. She has got the torch. She has asked who is there. There are two ways to get a thing out of the bottom of a sleeping bag, and one of them is to put your hand in, and nobody has ever done that. The core is a toad. He came in at about six, when they were having sausages, by the zip. He does not know what it is, but he has never been anywhere so nice. It is padded. Somebody has sewn it into little squares, by hand, so that the soft does not all go down to the one end. He has done a circle in it, and sat down. And then there were feet. They were quite small ones, in stripes. One of them touched him, and it was not clear which of the two of them screamed. He has stayed perfectly still. There is a light now, a long way up. He is thinking that it may go away if he shuts one eye."
ORIGIN = {
    "maker": "a mother, a needle, and a cold night in a field",
    "today": "whatever is down there is hoping that you will not find it either",
    "needs": "a long soft tunnel of puffed squares, a zip running up one side to a small round opening with a torch and a face in it, and a toad with one eye shut",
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

UPWARD = W.unit(np.array([0.0, 1.0, -0.20]))


def quilt(w):
    """Somebody has sewn it into little squares."""
    n, rows = 26, 17
    a, b = W.tangent_pair(UPWARD)
    for j in range(rows):
        la = -1.42 + 2.55 * (j + 0.5) / rows
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            m = UPWARD * math.sin(la) + (a * math.cos(g) + b * math.sin(g)) * math.cos(la)
            if m @ Z > 0.76 or abs((g - ZIP + math.pi) % math.tau - math.pi) < 0.11:
                continue
            east = W.unit(np.cross(UPWARD, m))
            north = np.cross(m, east)
            wide, tall = math.tau * math.cos(la) * 1090 / n, 2.55 * 1090 / rows
            if wide < 70:
                if i % 2:
                    continue
                wide *= 2
            team = (W.BLUE, W.BLUE, JADE, W.BLUE, W.BLUE, RUBY)[(i + 2 * j) % 6]
            w.part = "quilt" if team != W.BLUE else "plain"
            for x in (-1, 0, 1):                                # each one puffed out into the room
                for y in (-1, 0, 1):
                    puff = 46 - 30 * (abs(x) + abs(y)) / 2 - 6 * (abs(x) * abs(y))
                    nrm = W.unit(m - (east * x + north * y) * 0.42 * -1)
                    w.plate(m * (1105 - puff) + east * x * wide * 0.315 + north * y * tall * 0.315, nrm, north, (wide * 0.295, 12, tall * 0.295), team)


ZIP = 3.75


def zip_(w):
    """He came in by the zip."""
    a, b = W.tangent_pair(UPWARD)
    w.part = "zip"
    for k in range(70):
        la = -1.10 + 2.10 * k / 69
        m = UPWARD * math.sin(la) + (a * math.cos(ZIP) + b * math.sin(ZIP)) * math.cos(la)
        east = W.unit(np.cross(UPWARD, m))
        north = np.cross(m, east)
        e = 1 if k % 2 else -1
        w.plate(m * 1062 + east * 13 * e, m, east, (24, 20, 46), GOLD)
        for s in (-1, 1):
            w.plate(m * 1080 + east * 62 * s, m, north, (44, 10, 32), JADE)
    m = UPWARD * math.sin(0.10) + (a * math.cos(ZIP) + b * math.sin(ZIP)) * math.cos(0.10)
    east = W.unit(np.cross(UPWARD, m))
    north = np.cross(m, east)
    for i in range(4):
        w.plate(m * 1016 + north * 30 * i, m, east, (28, 24, 70 - 12 * i), RUBY)
    w.ring(m * 1000 - north * 44, m, 26, 14, 12, 11, RUBY, fill=0.95)


def opening(w):
    """There is a light now, a long way up."""
    c = UPWARD * 985
    a, b = W.tangent_pair(UPWARD)
    w.part = "rim"
    for k, (r, h) in enumerate(((330, 20), (362, 40), (330, 62))):
        w.ring(c + UPWARD * h * 0.6, UPWARD, r, 40, 34, 40, GOLD if k == 0 else JADE, fill=0.95)
    w.part = "girl"                                             # she has asked who is there
    h = c + UPWARD * 40 + Z * 90
    ball(w, h, 118, UPWARD, GOLD, 34, 12)
    look = -UPWARD
    s = W.unit(np.cross(look, Z))
    v = np.cross(s, look)
    for e in (-1, 1):
        w.ring(h + look * 114 + s * 44 * e + v * 22, look, 22, 14, 14, 10, RUBY, fill=0.95)
        w.plate(h + look * 116 + s * 44 * e + v * 22, look, s, (20, 12, 20), W.BLUE)
        limb(w, [h + s * 112 * e, h + s * 160 * e + look * 40, h + s * 170 * e + look * 120], 26, RUBY, 28, lambda t: 1.1 - 0.4 * t)
    w.ring(h + look * 116 - v * 40, look, 16, 12, 12, 8, RUBY, fill=0.95)
    for k in range(-3, 4):
        w.plate(h + look * 96 + s * 27 * k + v * (82 - 4 * k * k), W.unit(look + v), s, (30, 14, 26), RUBY)
    w.part = "torch"
    t = c - Z * 190 + UPWARD * 30
    d = W.unit(-UPWARD + Z * 0.22)
    turned(w, t, d, [(-70, 26), (60, 26), (90, 52), (130, 58)], lambda q, f: RUBY if q < 0.6 else JADE, 28, 24, 10)
    for k in range(10):
        g = math.tau * k / 10
        o = a * math.cos(g) + b * math.sin(g)
        for i in range(3):
            q = t + d * (170 + 78 * i) + o * (62 + 26 * i)
            if np.linalg.norm(q) > 505:
                w.plate(q, np.cross(d, o), W.unit(d + o * 0.33), (11, 8, 62), GOLD)


def toad(w):
    """He has stayed perfectly still."""
    f = Z
    w.part = "face"
    for e in (-1, 1):                                           # his eyes are on the top
        c = W.unit(Z * 0.62 + UP * 0.72 - X * 0.44 * e) * 468
        ball(w, c, 92, UP, JADE, 32, 12)
        o = W.unit(Z + UP * 0.25 - X * 0.10 * e)
        if e > 0:                                               # it may go away if he shuts one eye
            r = np.cross(UP, o)
            for i in range(-3, 4):
                w.plate(c + o * 96 + r * 24 * i - UP * (12 - 3 * i * i), o, r, (15, 13, 24), RUBY)
        else:
            u, v = W.tangent_pair(o)
            w.ring(c + o * 90, o, 52, 18, 16, 18, GOLD, fill=0.95)
            for i in range(-2, 3):
                w.plate(c + o * 98 + np.cross(UP, o) * 16 * i, o, UP, (15, 12, 34 - 5 * abs(i)), RUBY)
    arc(w, Z, UP, [(-0.74, -0.14), (-0.50, -0.30), (-0.20, -0.36), (0.0, -0.37), (0.20, -0.36), (0.50, -0.30), (0.74, -0.14)], 26, 18, RUBY)
    for e in (-1, 1):
        p, d = spot(Z, 0.09 * e, 0.10, 476)
        w.plate(p, d, UP, (18, 16, 26), RUBY)
    w.part = "wart"
    for i, d in enumerate(W.fibonacci(64)):
        if d @ Z < 0.66 and d[1] > -0.55:
            ball(w, d * 458, 17 + 6 * (i % 3), d, RUBY if i % 3 == 0 else GOLD, 15, 8)
    w.part = "foot"
    for e in (-1, 1):
        c = -X * 330 * e - UP * 400 + Z * 330
        limb(w, [W.unit(-X * 0.62 * e - UP * 0.55 + Z * 0.5) * 440, c - X * 70 * e - UP * 10, c - UP * 90], 52, JADE, 34, lambda t: 1.1 - 0.45 * t)
        for k in (-1, 0, 1):
            limb(w, [c - UP * 92, c - UP * 108 - X * 62 * k + Z * 74], 13, JADE, 24)
            ball(w, c - UP * 108 - X * 68 * k + Z * 88, 21, UP, GOLD, 15, 8)


def sock(w):
    """They were quite small ones, in stripes."""
    w.part = "sock"
    c = X * 640 - UP * 250 + Z * 190
    limb(w, [c + UP * 260, c + UP * 90, c + UP * 0 + Z * 20, c + Z * 120 - UP * 26], 50, lambda k, n: RUBY if k % 2 else GOLD, 32, lambda t: 1.0 if t < 0.8 else 0.8)


def build(w):
    toad(w)
    sock(w)
    opening(w)
    zip_(w)
    quilt(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.3 or d[1] > 0.2 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "foot", "wart", "sock", "girl", "torch", "zip", "rim", "quilt")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Auger", "membrane": "Headoffice", "cytoplasm": ("Sheepcount", "clumps"), "sky": "Trench"}
FLORA = [
    {"species": "Morel", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Earthstar", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Earwig", "element": "Mass", "count": 4},
    {"species": "TreeFrog", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Harvestman", "element": "Mass", "count": 3},
]
HIVES = []
