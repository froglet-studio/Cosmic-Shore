"""A cave with three very old sisters in it, and one eye between them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "myturn"
SEED = 1609
NAME = "It Is My Turn with the Eye"
DESCRIPTION = "A cave at the end of the world. There are three sisters here. They are very old, and they have one eye between the three of them, and they take turns. The core is the eldest. She has had it since breakfast. She says that she is only going to finish this row. The middle one says that she said that yesterday. The youngest one is seven hundred, and she is holding out her hand, and she has been very good about it. They have a tooth as well, but nobody minds about the tooth. A young man has got in at the door. He has a shield, and he is on tiptoe. He is planning to snatch it when they pass it over. He has been waiting for four hours. He could not have known about the knitting."
ORIGIN = {
    "maker": "cold stone, wool, and one good eye",
    "today": "many small animals keep one eye between a great many cells, and it is a wonder that they never quarrel",
    "needs": "a cold cave with one enormous eye in the middle, two sisters with none, and somebody at the door on tiptoe",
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


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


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


def eldest(w):
    """Only going to finish this row."""
    side = np.cross(UP, FACE)
    w.part = "eye"                                              # the eye
    stare(w, FACE, UP, 0.0, 0.18, [(30, RUBY, 44), (78, JADE, 40), (122, JADE, 40), (166, W.BLUE, 40), (208, W.BLUE, 38), (246, RUBY, 34)])
    for k in range(9):
        g = math.pi * (0.10 + 0.10 * k)
        q, m = spot(FACE, 0.60 * math.cos(g), 0.18 + 0.60 * math.sin(g), 500)
        o = W.unit(side * math.cos(g) + UP * math.sin(g))
        w.plate(q + m * 12, m, o, (22, 24, 74), RUBY)
    w.part = "nose"
    limb(w, [FACE * 480 - UP * 180, FACE * 560 - UP * 230, FACE * 590 - UP * 300], 44, GOLD, 32, lambda t: 1.1 - 0.5 * t)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.26, -0.68), (0, -0.63), (0.26, -0.68)], 26, 34, RUBY, lift=506)
    w.part = "hair"
    for k in range(22):
        g = math.pi * (-0.16 + 1.32 * k / 21)
        a = W.unit(side * math.cos(g) + UP * math.sin(g) - FACE * 0.18) * 486
        limb(w, [a, a * 1.16 - UP * 10, a * 1.24 - UP * 90, a * 1.22 - UP * 210], 32, W.BLUE, 36, lambda t: 1.1 - 0.6 * t)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.80 - UP * 0.58) * 488
        hand = side * e * 190 - UP * 470 + FACE * 480
        limb(w, [s, side * e * 620 - UP * 560 + FACE * 200, hand], 48, JADE, 40, lambda t: 1.1 - 0.35 * t)
        ball(w, hand, 42, UP, GOLD, 24, 12)
        limb(w, [hand + side * e * 90 - UP * 40, hand - side * e * 130 + UP * 80 + FACE * 30], 9, RUBY, 32)
    w.part = "knitting"                                         # it goes round the cave
    t0 = FACE * 470 - UP * 560
    for j in range(5):
        for i in range(-3, 4):
            w.plate(t0 + side * 44 * i - UP * 42 * j - FACE * 26 * j, W.unit(FACE - UP * 0.4), UP, (42, 20, 40), GOLD if (j // 2) % 2 else JADE)


def sister(w, c, look, coat, hair, size, reach):
    """She has none."""
    p, f, u, s = loose(c, UP, look)
    r = 58 * size
    P = lambda a, b, o=0.0: c + (p(a, b, o) - c) * size
    ball(w, c, r, UP, GOLD, 30, 15)
    for e in (-1, 1):                                           # nothing there at all
        for i in (-1, 0, 1):
            m = W.unit(f + s * (0.36 * e + 0.12 * i) + u * (0.16 - 0.04 * abs(i)))
            w.plate(c + m * (r + 18), m, s, (r * 0.09, 14, r * 0.12), RUBY)
    limb(w, [P(54, -4), P(82, -16), P(88, -32)], 12 * size, GOLD, 22, lambda t: 1.1 - 0.5 * t)
    for i in (-1, 0, 1):
        m = W.unit(f + s * 0.13 * i - u * 0.52)
        w.plate(c + m * (r + 18), m, s, (r * 0.09, 14, r * 0.13), RUBY)
    for k in range(9):
        g = math.pi * (-0.10 + 1.20 * k / 8)
        a = c + W.unit(s * math.cos(g) + u * math.sin(g) - f * 0.25) * r
        limb(w, [a, a + (a - c) * 0.35, a + (a - c) * 0.45 - u * 50, a + (a - c) * 0.4 - u * 110], 12 * size, hair, 28, lambda t: 1.1 - 0.5 * t)
    limb(w, [P(-4, -62), P(-4, -100), P(0, -160)], 46 * size, coat, 34, lambda t: 0.75 + 0.6 * t)
    for e in (-1, 1):
        h = P(96, -34 + 30 * reach, 44 * e) if (e > 0 or reach > 0.8) else P(40, -110, 50 * e)
        limb(w, [P(0, -84, 38 * e), P(40, -96, 62 * e), h], 13 * size, coat, 28)
        for j in range(-1, 2):
            limb(w, [h, h + f * 34 * size + s * 12 * size * j], 5 * size, GOLD, 17)


def cave(w):
    d = at(0, 2.34)
    w.part = "sister"
    c = d * 830 + UP * 10
    sister(w, c, W.unit(-d + Z * 0.85), RUBY, W.BLUE, 1.75, 1.0)
    ledge(w, c, d, 300, None, 2, (-1, 2))
    d = at(0, 0.78)
    w.part = "sister"
    c = d * 850 + UP * 20
    sister(w, c, W.unit(-d + Z * 0.85), JADE, W.BLUE, 1.75, 0.4)
    ledge(w, c, d, 300, None, 2, (-1, 2))
    w.part = "hero"                                             # on tiptoe
    d = at(0, -0.10)
    c = d * 890 - UP * 40
    look = W.unit(-d * 0.6 + np.cross(UP, d) * -0.8)
    somebody(w, c, look, GOLD, 1.8, (0.2, 0.8), RUBY)
    p, f, u, s = loose(c, UP, look)
    q = c + f * 40 - s * 130 + UP * 10
    n = W.unit(-s + f * 0.5)
    x, y = W.tangent_pair(n)
    for r in (18, 52, 86):
        m = max(5, int(math.tau * r / 38))
        for k in range(m):
            g = math.tau * k / m
            o = x * math.cos(g) + y * math.sin(g)
            w.plate(q + o * r - n * r * r * 0.004, W.unit(n + o * 0.2), o, (math.tau * r / m * 0.94, 13, 32), RUBY if r == 52 else GOLD)
    ledge(w, c, d, 172, None, 1, (-1, 1))
    w.part = "scarf"                                            # four hours of it, and four hundred years
    for k in range(120):
        t = k / 119
        lo = 2.75 + 3.0 * t
        d = at(0, lo)
        y = -330 + 40 * math.sin(7 * t)
        for j in range(3):
            w.plate(d * (930 + 10 * math.sin(k * 0.8)) + UP * (y + 40 * (j - 1)), d, UP, (930 * 3.0 / 119 * 0.95, 14, 38), (JADE, GOLD, RUBY, W.BLUE)[(k // 5) % 4])
    w.part = "wool"
    for k, lo in enumerate((3.35, 3.95, -1.75)):
        d = at(0, lo)
        c = d * 880 + UP * (-120 + 30 * k)
        team = (RUBY, JADE, GOLD)[k]
        ball(w, c, 74, UP, team, 30, 16)
        for j in range(12):
            g = math.tau * j / 12
            o = W.unit(X * math.cos(g) + UP * math.sin(g) + Z * 0.3)
            w.plate(c + o * 92, o, np.cross(o, Z), (13, 14, 44), W.BLUE)
        ledge(w, c, d, 104, None, 1, (-1, 1))


def build(w):
    eldest(w)
    cave(w)
    rock(w, lambda d: d @ at(0.05, 0.12) > math.cos(0.22) or d @ at(0.75, 2.9) > math.cos(0.20), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "hair", "arm", "knitting", "sister", "hero", "scarf", "wool", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 0, UP, 122),
    "eldest": eye(FACE * 1020 + UP * 40, UP * 0, UP, 104),
    "youngest": eye(X * 180 + Z * 970 + UP * 40, at(-0.02, 2.32) * 840, UP, 92),
    "hero": eye(X * 620 - Z * 660 + UP * 60, at(-0.03, -0.05) * 890, UP, 96),
    "scarf": eye(-X * 840 - Z * 230 + UP * 20, X * 500 - Z * 840 - UP * 240, UP, 112),
    "back": eye(-X * 560 - Z * 420 + UP * 60, X * 500 - Z * 860 - UP * 100, UP, 112),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Fangs", "cytoplasm": ("Ash", "streams"), "sky": "Wishingwells"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Manis", "element": "Mass", "count": 2},
    {"species": "WhipSpider", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Cobra", "element": "Mass", "count": 2},
]
HIVES = []
