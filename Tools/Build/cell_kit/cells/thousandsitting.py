"""A round cave full of little stone people sitting down, a thousand of them, each one in a hole of its own."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, angle, hull, line

KEY = "thousandsitting"
SEED = 3301
NAME = "One of Them Is Nearly Laughing"
DESCRIPTION = "A man was walking to the west, and the sun went down behind the hill, and for a minute the whole of it lit up gold. He thought that there were a thousand people sitting in it. So he stopped, and he got a hammer. He cut a hole, and he cut one person in it, sitting. Then he cut another one. He did not get to a thousand. He got old, and a boy did it, and then his boy did. It took a thousand years, and that is one each, and nobody was in a hurry. They are all sitting the same way. They have got their hands in their laps. They have all got the same face on. Somebody has been to look, though, with a torch, along every row, and she says that it is not quite right. There is one. It is on the left, quite low down. He is looking at the one next to him, and he has got his lips shut very tight."
ORIGIN = {
    "maker": "a hill, one good sunset, and a thousand years of somebody's boys",
    "today": "do the same thing a thousand times and it is still never quite the same",
    "needs": "rows and rows of small sitting figures in arched holes all over the inside of a dome, coloured in patterns that slant, five big ones sitting among them, and one that is a different colour with its head turned",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

SHAPE = [(0.88, -0.05), (-0.88, -0.05), (0.0, 0.70)]
BIG = [W.unit(np.array(p, float)) for p in ((-0.86, 0.10, 0.18), (0.86, 0.10, 0.18), (-0.62, 0.16, -0.76), (0.62, 0.16, -0.76), (0.0, 0.62, -0.78))]
ODD = W.unit(np.array([0.50, -0.42, 0.62]))


def sitter(w, d, r, k, coat, halo, turn=0.0):
    """They have got their hands in their laps."""
    n = -d
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    p = lambda a, b, c: d * r + (s * a + u * b + n * c) * k       # noqa: E731
    w.plate(p(0, -16, 9), W.unit(n + u * 0.5), s, (17 * k, 13 * k, 50 * k), coat)
    w.plate(p(0, 3, 6), n, u, (25 * k, 14 * k, 25 * k), coat)
    look = W.unit(n + s * turn)
    w.plate(p(6 * turn, 24, 7), look, u, (14 * k, 13 * k, 15 * k), GOLD if coat != GOLD else JADE)
    w.plate(p(0, 23, -7), n, W.unit(u + s), (31 * k, 6 * k, 31 * k), halo)


def hill(w):
    rows = 23
    for a in range(rows):
        la = -1.20 + 2.62 * (a + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1070 / 122))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.80 or min(angle(d, q) for q in BIG) < 0.255:
                continue
            w.part = "sitting"
            tone = (b + (a // 2) + (a % 2)) % 4
            if angle(d, ODD) < 0.05:
                w.part = "nearly laughing"
                sitter(w, d, 1048, 1.45, GOLD, RUBY, 0.9)
            else:
                sitter(w, d, 1060, 1.2, (RUBY, JADE, W.BLUE, JADE if a % 2 else RUBY)[tone], (GOLD, W.BLUE, W.BLUE, GOLD)[tone])
            w.part = "hole"
            s = W.unit(np.cross(UP, d)) if abs(d[1]) < 0.999 else X
            u = np.cross(d, s)
            u = u if u @ UP > 0 else -u
            for e in (-1, 1):
                w.plate(d * 1078 + s * 53 * e, s, u, (30, 9, 92), W.BLUE)
            w.plate(d * 1078 - u * 50, u, s, (30, 9, 96), W.BLUE)
    w.part = "rock"
    for d in W.fibonacci(1900):
        if d @ Z < 0.80:
            w.plate(d * 1140, d, line(d, 0.3), (78, 12, 86), W.BLUE)


def large(w):
    for i, d in enumerate(BIG):
        w.part = "large one"
        n = -d
        s = W.unit(np.cross(UP, n))
        u = np.cross(n, s)
        o = d * 1010 - u * 80
        coat, trim = (GOLD, RUBY) if i % 2 == 0 else (RUBY, GOLD)
        hull(w, o - u * 70, s, u, [(-140, 26, 44, 0), (-90, 38, 66, 0), (0, 40, 70, 0), (90, 38, 66, 0), (140, 26, 44, 0)], coat, 34, 12)
        limb(w, [o - u * 40, o + u * 60, o + u * 130], 74, coat, 32, lambda t: 1.06 - 0.42 * t)
        for e in (-1, 1):
            limb(w, [o + u * 108 + s * 72 * e, o + u * 30 + s * 112 * e + n * 10, o - u * 30 + s * 44 * e + n * 78], 21, trim, 26)
        ball(w, o + u * 192 + n * 8, 50, u, JADE, 27, 10, tall=1.15)
        for j in range(4):                                      # its hair, in little curls
            for k in range(9 - 2 * j):
                f = math.tau * k / (9 - 2 * j)
                q = o + u * (232 + 13 * j) + (s * math.cos(f) + n * math.sin(f)) * (42 - 12 * j) + n * 8
                w.plate(q, W.unit(q - o - u * 190), u, (19, 12, 19), RUBY)
        for r, team in ((92, W.BLUE), (116, GOLD), (142, RUBY)):
            w.ring(o + u * 190 - n * 26, n, r, 20, 9, int(r / 5.2), team, fill=0.92, face="axis")
        w.part = "seat"
        for j in range(3):
            for k in range(-5, 6):
                w.plate(o - u * (124 + 24 * j) + s * 31 * k * (1 + 0.1 * j) + n * (30 + 9 * j), W.unit(n + u * 0.3), s, (21, 15, 29), (GOLD, W.BLUE, JADE)[j] if (k + j) % 2 else W.BLUE)


def build(w):
    large(w)
    hill(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > 0.55 and int(10 * angle(d, UP)) % 2 == 0 else RUBY if abs(d[1] - 0.02) < 0.05 else JADE if d[1] < -0.5 and int(8 * angle(d, UP)) % 2 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-1.28, 0.0)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * (1100 if k % 2 == 0 else 930), -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nearly laughing", "large one", "seat", "sitting")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pumice", "membrane": "Scales", "cytoplasm": ("Fairground", "layers"), "sky": "Nave"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
