"""A meerkat burrow, in the middle of the morning watch."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "stillnothing"
SEED = 1367
NAME = "Still Nothing"
DESCRIPTION = "The middle of a meerkat burrow, half way through the morning watch. There is a hole for everybody, and a head in every hole, and they are all looking out for the eagle. The core is the sergeant. Anything, he says. Nothing, says the first hole. Nothing, says the second. It goes all the way round like that, and by the time that it gets back to him it is time to start again. They have done this every day since there were meerkats. The eagle is in the ninth hole. It has been there since Tuesday. It was only going to stay a minute, but it likes the company, and it has never been asked to join in with anything before. Nothing, says the eagle."
ORIGIN = {
    "maker": "sand, claws, and a fear of the sky",
    "today": "a cell is watched by guards who look at everybody, and do not always look at one another",
    "needs": "a round room full of holes, and something looking out of every one of them",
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

HOLES = [at(la, lo) for la, count, turn in ((0.10, 10, 0.5), (0.72, 6, 0.0), (-0.52, 7, 0.5)) for lo in (math.pi / 2 + math.tau * (k + turn) / count for k in range(count))]
EAGLE = 8


def sergeant(w):
    """Anything?"""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.16, [(22, RUBY, 36), (58, W.BLUE, 34), (94, RUBY, 34), (124, RUBY, 24)])
    w.part = "snout"
    limb(w, [FACE * 440 - UP * 100, FACE * 560 - UP * 130, FACE * 640 - UP * 150], 122, W.BLUE, 40, lambda t: 1.1 - 0.42 * t)
    ball(w, FACE * 668 - UP * 128, 50, UP, RUBY, 26, 14)
    arc(w, FACE, UP, [(x, -0.52 - 0.5 * x * x) for x in np.linspace(-0.26, 0.26, 6)], 24, 28, RUBY, lift=500)
    w.part = "ear"
    for e in (-1, 1):
        q = W.unit(side * e * 0.95 + UP * 0.34) * 506
        for r, team, wide in ((18, RUBY, 40), (54, GOLD, 34)):
            many = max(5, int(math.tau * r / 32))
            for k in range(many):
                g = math.tau * k / many
                o = side * math.cos(g) + UP * math.sin(g)
                w.plate(q + o * r + FACE * 20, FACE, o, (math.tau * r / many * 0.9, 24, wide), team)
    w.part = "cap"                                              # he is the sergeant
    turned(w, UP * 330, UP, [(0, 352), (40, 356), (52, 380), (90, 400), (128, 330), (140, 60)], lambda t, f: RUBY if t < 0.15 else JADE, course=48, pane=56, thick=18)
    for k in range(-5, 6):
        for j in range(2):
            t = W.unit(FACE + side * 0.15 * k)
            w.plate(t * (390 + 50 * j) + UP * (322 - 24 * j), W.unit(UP + t * 0.45), t, (56, 16, 50), RUBY)
    q = UP * 420 + FACE * 406
    ball(w, q, 40, UP, GOLD, 24, 14)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.80 - UP * 0.58 + Z * 0.15) * 490
        h = X * e * 190 - UP * 470 + Z * 640
        limb(w, [s, X * e * 520 - UP * 500 + Z * 360, h], 44, GOLD, 40, lambda t: 1.15 - 0.35 * t)
        for j in range(3):
            limb(w, [h, h - X * e * (54 + 6 * j) + UP * (24 - 26 * j) + Z * 20], 12, RUBY, 25)


def head(w, c, look, k):
    """Nothing."""
    turn = np.cross(UP, look)
    f = W.unit(look + turn * 0.5 * math.sin(k * 2.7) + UP * 0.25 * math.cos(k * 1.9))
    p, f, u, s = loose(c, UP, f)
    b = Big(w, c, 1.45)
    if k == EAGLE:                                              # nothing, says the eagle
        w.part = "eagle"
        limb(b, [c - look * 120 - UP * 20, p(-20, -20), p(0, 0)], 40, JADE, 17)
        ball(b, p(6, 22), 46, u, JADE, 18, 12)
        limb(b, [p(44, 24), p(72, 18), p(86, -4), p(82, -20)], 21, GOLD, 13, lambda t: 1.2 - 0.95 * t)
        for e in (-1, 1):
            b.plate(p(46, 40, 18 * e), W.unit(f + s * 0.4 * e), u, (14, 9, 14), W.BLUE)
            b.plate(p(51, 41, 19 * e), W.unit(f + s * 0.4 * e), u, (6, 7, 7), RUBY)
            b.rod([p(42, 54, 6 * e), p(40, 58, 34 * e)], 8, 9, 15, RUBY, normal=f, fill=0.94)
        for j in range(5):
            limb(b, [p(-10, 58, 9 * (j - 2)), p(-30, 80, 15 * (j - 2))], 8, JADE, 13, lambda t: 1.2 - 0.6 * t)
        return
    w.part = "meerkat"
    limb(b, [c - look * 120 - UP * 26, p(-24, -26), p(0, -4)], 30, lambda j, n: RUBY if j % 2 else GOLD, 17)
    ball(b, p(4, 20), 37, u, GOLD, 17, 12)
    limb(b, [p(34, 12), p(58, 8)], 17, W.BLUE, 12, lambda t: 1.1 - 0.35 * t)
    ball(b, p(68, 11), 9, u, RUBY, 7, 7)
    for e in (-1, 1):
        for r, team in ((5, W.BLUE), (15, RUBY)):
            many = 5 if r < 10 else 8
            q = p(36, 32, 17 * e)
            m = W.unit(f + s * 0.45 * e + u * 0.2)
            x = W.unit(np.cross(u, m))
            y = np.cross(m, x)
            for j in range(many):
                g = math.tau * j / many
                o = x * math.cos(g) + y * math.sin(g)
                b.plate(q + o * r + m * (3 if r < 10 else 0), m, o, (math.tau * r / many * 0.88, 7, 9 if r < 10 else 10), team)
        ball(b, p(-4, 30, 40 * e), 11, u, RUBY, 9, 7)


def burrow(w):
    for k, d in enumerate(HOLES):
        w.part = "rim"
        u, v = W.tangent_pair(d)
        for a in range(3):
            R = 142 + 10 * a
            n = 18
            for j in range(n):
                g = math.tau * (j + 0.5 * (a % 2)) / n
                o = u * math.cos(g) + v * math.sin(g)
                w.plate(d * (1030 + 46 * a) + o * R, o, d, (math.tau * R / n * 0.93, 24, 43), JADE if a == 0 and k != EAGLE else W.BLUE if a else GOLD)
        head(w, d * 950, -d, k)
    wall(w, hole=lambda d: any(d @ h > math.cos(0.158) for h in HOLES), rows=46, wide=94)


def build(w):
    sergeant(w)
    burrow(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 else RUBY if d[0] > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, -0.22)[k % 2], math.tau * (k + 0.05) / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "snout", "ear", "cap", "arm", "eagle", "meerkat", "rim", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 860 + X * 40 + UP * 60, UP * 0, UP, 126),
    "sergeant": eye(FACE * 980, UP * 40, UP, 92),
    "heads": eye(X * 200 + Z * 760, X * 900 - Z * 60, UP, 104),
    "eagle": eye(HOLES[8] * 560 + UP * 100 + W.unit(np.cross(UP, HOLES[8])) * -260, HOLES[8] * 960, UP, 92),
    "round": eye(-X * 560 - Z * 460 + UP * 60, X * 200 - Z * 960, UP, 114),
    "back": eye(-Z * 800 + X * 60 + UP * 160, UP * 20, UP, 120),
}
PARTS = {"nucleus": "Nest", "membrane": "Neurons", "cytoplasm": ("Feather", "clumps"), "sky": "Skylights"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "BarnOwl", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Cicada", "element": "Mass", "count": 3},
]
HIVES = []
