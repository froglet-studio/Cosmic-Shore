"""A cave with a fire in it, on the afternoon that somebody made something round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned

KEY = "whatisitfor"
SEED = 2111
NAME = "Yes, but What Is It For"
DESCRIPTION = "The core is the wheel. It is the first one. She finished it this morning, and she has rolled it in to show them, and there has been a meeting. They have looked at it from both sides. One of them has put his head in the hole. One of them says that he does not want to be difficult, but it is not a spear. It has already run away once. They found it at the bottom of the hill, in a pond, and it has been tied up since. They would like it better with corners. She has made them one with corners, and they all think that it is a great improvement, because it stays where you put it. The wheel does not mind. It has got a feeling, all the way round. It thinks that this may be going to be quite big. It has not worked out yet what comes next. It might be another one."
ORIGIN = {
    "maker": "a cave, a fire, and somebody clever",
    "today": "nobody ever knew what they wanted until somebody rolled it in",
    "needs": "a round thing with a rope on it in the middle of the floor, a square one that everybody likes better, and people in furs having a think",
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


def wheel(w):
    """It has got a feeling, all the way round."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.10, ((22, RUBY, 42), (60, W.BLUE, 32), (84, JADE, 18)))
        limb(w, [dirn(0.13 * e, 0.44) * 490, dirn(0.30 * e, 0.50) * 496, dirn(0.47 * e, 0.40) * 488], 14, JADE, 38)
    arc(w, FACE, UP, [(-0.30, -0.20), (-0.14, -0.33), (0.14, -0.33), (0.30, -0.20)], 26, 24, RUBY)
    w.part = "rim"
    for r, z, n, team in ((1.0, 0.0, 44, RUBY), (0.96, 0.28, 42, W.BLUE), (0.96, -0.28, 42, W.BLUE)):      # it is round this way
        for i in range(n):
            g = math.tau * i / n
            d = W.unit((X * math.cos(g) + UP * math.sin(g)) * r + Z * z)
            w.plate(d * (484 + 5 * math.sin(i * 2.3)), d, np.cross(d, Z), (72 if z == 0 else 40, 34, math.tau * 484 * r / n * 0.92), team if i % 7 else GOLD)
    w.part = "chips"
    for i, d in enumerate(W.fibonacci(110)):                    # it was done with another stone
        if d @ FACE < 0.45 and abs(d @ Z) > 0.34:
            w.plate(d * 474, d, W.tangent_pair(d)[0], (26 + 14 * abs(math.sin(i)), 14, 44), W.BLUE if i % 3 else RUBY)
    w.part = "rope"
    P = [dirn(1.25, -0.10) * 490, dirn(1.25, -0.40) * 560, s * 560 - UP * 420 + f * 180, s * 690 - UP * 560 + f * 230]
    limb(w, P, 14, JADE, 40)
    limb(w, [s * 700 - UP * 640 + f * 236, s * 690 - UP * 500 + f * 230], 24, RUBY, 36)
    for i in range(16):
        g = math.tau * i / 16
        w.plate(s * 694 - UP * 545 + f * 232 + (X * math.cos(g) + Z * math.sin(g)) * 32, X * math.cos(g) + Z * math.sin(g), X * -math.sin(g) + Z * math.cos(g), (26, 13, 12), JADE)


def cave_person(w, c, look, team, hair, k, think=0):
    q, f, u, s, h = person(w, c, look, team, GOLD if team != GOLD else JADE, k)
    for i in range(16):                                         # nobody has invented the comb
        g = i * 2.39996
        a = 1.35 * math.sqrt((i + 0.5) / 16)
        d = W.unit(u * math.cos(a) + (s * math.cos(g) + f * (math.sin(g) - 0.45)) * math.sin(a))
        if d @ f > 0.55:
            continue
        limb(w, [h + d * 30 * k, h + d * 56 * k, h + d * 66 * k - u * 26 * k * a], 10 * k, hair, 24)
    for i in range(7):                                          # furs, with spots
        g = math.tau * i / 7
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(q(0, -52 + 26 * (i % 2)) + o * 41 * k, o, u, (15 * k, 9, 15 * k), hair)
    for e in (-1, 1):
        limb(w, [q(0, -96, 20 * e), q(4, -136, 22 * e), q(28, -140, 22 * e)], 11 * k, GOLD if team != GOLD else JADE, 24)
    side = 1 if think else -1
    limb(w, [q(4, 14, 30 * side), q(38, -8, 40 * side), q(42, 30, 12 * side)], 10 * k, GOLD if team != GOLD else JADE, 24)
    return q, f, u, s, h


def meeting(w):
    """They have looked at it from both sides."""
    def spot(la, lo, r):
        c = at(la, lo) * r
        return c, W.unit(-c * np.array([1, 0, 1]) + Z * 420)
    w.part = "people"
    q, f, u, s, h = cave_person(w, *spot(-0.06, 0.44, 830), RUBY, JADE, 1.5, 1)
    limb(w, [q(4, 14, -30), q(20, -30, -44), q(28, -60, -40)], 14, GOLD, 26)
    limb(w, [q(30, -140, -40), q(30, 20, -44), q(30, 60, -46), q(30, 110, -48)], 22, W.BLUE, 40, lambda t: 0.5 + 0.9 * t)       # it is not a spear
    q, f, u, s, h = cave_person(w, *spot(-0.06, 2.70, 830), JADE, RUBY, 1.5, 0)
    limb(w, [q(4, 14, 30), q(30, -14, 44), q(54, -30, 20)], 14, GOLD, 26)
    q, f, u, s, h = cave_person(w, *spot(-0.60, 0.78, 850), GOLD, RUBY, 1.2, 1)
    q, f, u, s, h = cave_person(w, *spot(-0.60, 2.36, 850), RUBY, W.BLUE, 1.2, 0)      # she made it
    for e in (-1, 1):
        limb(w, [q(4, 14, 30 * e), q(20, 60, 62 * e), q(24, 112, 74 * e)], 12, GOLD, 26)
    w.part = "square"                                           # it stays where you put it
    c = at(-0.80, 1.62) * 860
    n = W.unit(Z + UP * 0.30 + X * 0.25)
    a = W.unit(np.cross(UP, n))
    b = np.cross(n, a)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if i == 0 and j == 0:
                continue
            for e in (-1, 1):
                w.plate(c + a * 50 * i + b * 50 * j + n * 34 * e, n, b, (48, 14, 48), GOLD if (i + j) % 2 else RUBY)
    for i in range(-2, 3):
        for e in (-1, 1):
            w.plate(c + a * 50 * i + b * 126 * e, b, a, (62, 13, 48), GOLD)
            w.plate(c + b * 50 * i + a * 126 * e, a, b, (62, 13, 48), GOLD)
    w.part = "fire"
    c = at(0.10, 4.71) * 850 - UP * 260
    for i in range(12):
        g = math.tau * i / 12
        ball(w, c + (X * math.cos(g) + Z * math.sin(g)) * 120, 24, UP, W.BLUE, 21, 7)
    for i in range(11):
        g = i * 2.39996
        r = 84 * math.sqrt(i / 11)
        b0 = c + (X * math.cos(g) + Z * math.sin(g)) * r
        t = 260 - 1.7 * r
        limb(w, [b0, b0 + UP * t * 0.4 + X * 24 * math.sin(i), b0 + UP * t * 0.75 - X * 20 * math.sin(i), b0 + UP * t], 30, RUBY if r > 44 else GOLD, 36, lambda q: 1.15 - 0.95 * q)


def drawings(w):
    """There are plans."""
    w.part = "drawing"
    def line(la, lo, pts, team, k=1.0):
        d = at(la, lo)
        s = W.unit(np.cross(UP, d))
        u = np.cross(d, s)
        P = W.resample([W.unit(d * 1000 + s * x * k + u * y * k) * 1096 for x, y in pts], 40)
        for a, b in zip(P, P[1:]):
            c = (a + b) / 2
            w.plate(c, W.unit(c), W.unit(b - a), (17, 13, np.linalg.norm(b - a) * 1.04), team)
    ring = lambda x, y, r: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, math.tau, 15)]      # noqa: E731
    for la, lo, team in ((0.62, 0.62, RUBY), (0.62, 2.52, GOLD), (0.50, 3.8, JADE), (0.50, 5.3, GOLD), (0.30, 4.5, RUBY)):
        for x in (-120, 120):                                   # another one
            line(la, lo, ring(x, 0, 62), team)
            line(la, lo, [(x, -30), (x, 30)], team)
            line(la, lo, [(x - 30, 0), (x + 30, 0)], team)
        line(la, lo, [(-190, 84), (190, 84)], team)
        line(la, lo, [(40, 90), (40, 150)], team)
        line(la, lo, ring(40, 180, 26), team)
        line(la, lo, [(-10, 150), (40, 124), (100, 160)], team)


def build(w):
    wheel(w)
    meeting(w)
    drawings(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.95, -1.32)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "rim", "rope", "people", "square", "fire", "drawing", "chips", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "square": eye(Z * 960 - UP * 330, at(-0.80, 1.62) * 850, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "plans": eye(X * 200 + Z * 820 - UP * 60, at(0.52, 0.72) * 1000, UP, 88),
}
PARTS = {"nucleus": "Basalt", "membrane": "Goldmine", "cytoplasm": ("Campsite", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "MuskOx", "element": "Mass", "count": 4},
    {"species": "Tumbleweed", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
