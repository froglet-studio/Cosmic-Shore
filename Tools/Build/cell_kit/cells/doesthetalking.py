"""The inside of a suitcase, after the show, with the one who sits on the knee."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "doesthetalking"
SEED = 1667
NAME = "He Never Lets Me Finish"
DESCRIPTION = "The inside of a suitcase, on a train, after the show. The core is the one who sits on the knee. People think that the other one does the talking. The other one has not had an idea of his own since Margate. It is a good little act. He says something rude about a lady in the front row, and the other one goes red, and drinks a glass of water, and everybody claps the water. It was not a good house tonight. There were eleven. One of them laughed, at the back, all the way through, and it was a boy, and he waited afterwards to shake hands. It was not the other one's hand that he wanted. In here there are three spare bow ties, a duck who did it before him, and a pillow. The other one always puts in a pillow. He has never said anything about it."
ORIGIN = {
    "maker": "a knee, a hand, and somebody to talk to",
    "today": "two cells that share one voice will each tell you that it is theirs",
    "needs": "a red lined case with straps, two big locks, bow ties, and a painted face with a mouth on a hinge",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)


def dummy(w):
    """He has never said anything about it."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.16, [(24, JADE, 38), (62, W.BLUE, 34), (98, RUBY, 28)])
    arc(w, FACE, UP, [(-0.52, 0.50), (-0.32, 0.60), (-0.12, 0.52)], 40, 36, RUBY, lift=508)      # one up, and one down
    arc(w, FACE, UP, [(0.52, 0.62), (0.32, 0.74), (0.12, 0.66)], 40, 36, RUBY, lift=508)
    w.part = "cheek"
    for e in (-1, 1):
        a, m = spot(FACE, 0.56 * e, -0.16, 494)
        w.plate(a, m, UP, (62, 20, 62), RUBY)
        for k in range(8):
            g = math.tau * k / 8
            o = np.cross(UP, m) * math.cos(g) + UP * math.sin(g)
            w.plate(a + o * 58, m, o, (42, 20, 30), RUBY)
    w.part = "nose"
    ball(w, FACE * 520 - UP * 30, 40, UP, GOLD, 26, 14)
    w.part = "jaw"                                              # on a hinge
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.25 * e, -0.16), (0.25 * e, -0.40), (0.25 * e, -0.66)], 18, 34, JADE, lift=504)
    arc(w, FACE, UP, [(-0.21, -0.24), (0, -0.24), (0.21, -0.24)], 26, 34, JADE, lift=506)
    for i in range(-2, 3):
        a, m = spot(FACE, 0.082 * i, -0.335, 502)
        w.plate(a, m, UP, (35, 22, 40), W.BLUE)
    arc(w, FACE, UP, [(-0.19, -0.48), (0, -0.50), (0.19, -0.48)], 32, 40, RUBY, lift=512)
    w.part = "hair"                                             # painted on, with a parting
    for i in range(-7, 8):
        for j in range(5):
            x, y = 0.115 * i, 0.98 + 0.15 * j - 0.010 * i * i
            if i == 3 or (j == 0 and abs(i) < 5 and i % 2):
                continue
            a, m = spot(FACE, x / max(0.35, math.cos(y)), y, 494)
            w.plate(a, m, UP, (52, 22, 62), JADE)
    w.part = "tie"
    bow(w, FACE * 500 - UP * 420, W.unit(FACE - UP * 0.1), UP, 2.3, RUBY, GOLD)


def bow(w, c, n, up, size, team, dots):
    """A bow tie."""
    s = np.cross(up, n)
    for e in (-1, 1):
        for i in range(3):
            for j in (-1, 0, 1):
                w.plate(c + s * e * (30 + 26 * i) * size + up * j * (10 + 7 * i) * size, W.unit(n + s * 0.12 * e), up, (24 * size, 9 * size, (9 + 6.5 * i) * size), dots if (i + j) % 3 == 1 else team)
    ball(w, c + n * 6, 15 * size, up, dots, 9 * size, 10)


def duck(w):
    """Who did it before him."""
    d = at(0, 0.66)
    c = d * 850 - UP * 60
    look = W.unit(-d + Z * 1.0)
    p, f, u, s = loose(c, UP, look)
    w.part = "duck"
    ball(w, c, 106, UP, GOLD, 36, 14)
    ball(w, p(-40, -190), 128, UP, GOLD, 40, 14, tall=0.8)
    w.part = "bill"
    for j in range(4):
        for i in (-1, 0, 1):
            w.plate(p(112 + 30 * j, -8 - 3 * j, 40 * i), W.unit(u + s * 0.3 * i), f, (38, 13, 28), RUBY)
            w.plate(p(112 + 30 * j, -48 - 8 * j, 40 * i), W.unit(-u + s * 0.3 * i), f, (38, 13, 28), RUBY)
    for e in (-1, 1):
        m = W.unit(f * 0.75 + s * 0.6 * e + u * 0.38)
        w.plate(c + m * 124, m, UP, (20, 14, 28), RUBY)
        for k in range(9):
            g = math.tau * k / 9
            x = W.unit(np.cross(UP, m))
            o = x * math.cos(g) + np.cross(m, x) * math.sin(g)
            w.plate(c + m * 122 + o * 34, m, o, (21, 13, 17), W.BLUE)
    w.part = "duck"
    limb(w, [p(-10, 100), p(-20, 150), p(-60, 176)], 14, GOLD, 26)
    limb(w, [p(-150, -170), p(-230, -110)], 40, GOLD, 30, lambda t: 1.2 - 0.7 * t)
    w.part = "tie"
    bow(w, p(118, -128), f, u, 1.0, JADE, RUBY)
    ledge(w, c, d, 306, None, 2, (-1, 1))


def packed(w):
    """Three spare bow ties, and a pillow."""
    w.part = "pillow"
    d = at(-0.06, 2.42)
    c = d * 880
    n = W.unit(-d * 0.7 + UP * 0.25 + Z * 0.9)
    v = W.unit(UP - n * float(UP @ n))
    s = np.cross(v, n)
    for i in range(-4, 5):
        for j in range(-3, 4):
            fat = 74 * (1 - (i / 5) ** 2) * (1 - (j / 4) ** 2)
            for e in (-1, 1):
                w.plate(c + s * 50 * i + v * 50 * j + n * e * (14 + fat), W.unit(n * e + s * 0.11 * i + v * 0.13 * j), v, (46, 14, 46), RUBY if (i + j) % 4 == 0 else W.BLUE)
    for x in (-1, 1):
        for y in (-1, 1):
            ball(w, c + s * 236 * x + v * 186 * y, 22, UP, GOLD, 15, 10)
    w.part = "tie"
    for lo, la, team, dots in ((3.30, 0.14, JADE, GOLD), (4.30, -0.14, GOLD, RUBY), (5.35, 0.12, RUBY, JADE)):
        d = at(la, lo)
        bow(w, d * 960, -d, UP, 2.5, team, dots)
    w.part = "glass"                                            # everybody claps the water
    d = at(0, 4.85)
    c = d * 890 - UP * 170
    turned(w, c, UP, [(0, 60), (8, 78), (200, 96)], lambda t, a: JADE if t < 0.7 else W.BLUE, course=36, pane=40, thick=11, skip=lambda q: False)
    ledge(w, c, d, 20, None, 1, (-1, 1))


def case(w):
    """On a train."""
    wall(w, hole=lambda d: d[1] > 0.93, rows=36, wide=136)
    w.part = "strap"
    for x0 in (-0.42, 0.42):
        for k in range(46):
            g = math.tau * (k + 0.5) / 46
            d = W.unit(X * x0 + (UP * math.cos(g) + Z * math.sin(g)) * 0.92)
            if d[1] > 0.90 or d[2] > 0.80:
                continue
            q = W.unit(np.cross(X, d))
            w.plate(d * 1092, d, q, (84, 20, 126), RUBY)
            w.plate(d * 1070, d, q, (18, 13, 40), GOLD)
    w.part = "lock"
    for x0 in (-0.42, 0.42):
        d = W.unit(X * x0 - Z * 0.90 + UP * 0.36)
        box(w, d * 1046, -d, UP, np.cross(UP, d), (30, 170, 210), GOLD)
        w.plate(d * 1016 + UP * 18, -d, UP, (42, 16, 42), RUBY)
        w.plate(d * 1016 - UP * 26, -d, UP, (22, 16, 46), RUBY)


def build(w):
    dummy(w)
    duck(w)
    packed(w)
    case(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.35 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "jaw", "cheek", "hair", "tie", "bill", "duck", "pillow", "glass", "lock", "strap", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 20, UP * 20, UP, 122),
    "dummy": eye(FACE * 1010 + UP * 10, UP * 0, UP, 104),
    "duck": eye(-X * 200 + Z * 940 + UP * 0, at(-0.10, 0.70) * 860, UP, 94),
    "pillow": eye(X * 200 + Z * 940 + UP * 40, at(-0.06, 2.40) * 880, UP, 94),
    "locks": eye(X * 640 + Z * 40 + UP * 60, X * 260 - Z * 900 + UP * 100, UP, 112),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Suits", "cytoplasm": ("Envelope", "clumps"), "sky": "Curtainup"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Manis", "element": "Mass", "count": 2},
    {"species": "Armadillo", "element": "Time", "count": 3},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
