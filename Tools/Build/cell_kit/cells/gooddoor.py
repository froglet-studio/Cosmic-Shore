"""A trapdoor spider at home, with somebody at the door who is selling doors."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "gooddoor"
SEED = 1471
NAME = "She Has a Perfectly Good Door"
DESCRIPTION = "The home of a trapdoor spider, on a Tuesday. She made it all herself. It is papered in silk from top to bottom, and there is a mat, and there is a lid with a hinge that is the envy of the road. The core is the spider. She does not get many callers. When she does they do not stay long, or else they stay for good. This one is a fly with a suitcase. He has asked if she has ever thought about a new door. She has eight eyes, and she has shut two of them, and she is counting to ten. He has some samples with him. This one has a little window. She can see that he has come a long way, and that nobody has ever told him. She thinks that she will hear about the window first."
ORIGIN = {
    "maker": "silk, patience, and a good hinge",
    "today": "a cell keeps a gate that only opens from the inside, and everything that comes to it has something to sell",
    "needs": "a deep silk-lined shaft with a round lid at the top, eight long legs, and a very small suitcase",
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

CALL = at(-0.02, 0.60)


def spider(w):
    """Eight eyes, and she has shut two."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.24 * e, 0.10, [(24, RUBY, 38), (62, GOLD, 34), (96, W.BLUE, 28)])
        stare(w, FACE, UP, 0.62 * e, 0.24, [(16, RUBY, 28), (42, GOLD, 26), (64, W.BLUE, 20)])
        stare(w, FACE, UP, 0.20 * e, 0.50, [(14, RUBY, 24), (38, GOLD, 24), (58, W.BLUE, 18)])
        arc(w, FACE, UP, [(e * 0.44, 0.56), (e * 0.54, 0.50), (e * 0.64, 0.54)], 20, 28, GOLD, lift=502)
    w.part = "fang"
    for e in (-1, 1):
        a = FACE * 470 - UP * 160 + side * 76 * e
        ball(w, a + FACE * 84 - UP * 38, 47, UP, RUBY, 30, 16)
        limb(w, [a, a + FACE * 90 - UP * 30, a + FACE * 110 - UP * 130], 58, RUBY, 36, lambda t: 1.1 - 0.25 * t)
        limb(w, [a + FACE * 110 - UP * 150, a + FACE * 100 - UP * 230 - side * 20 * e, a + FACE * 70 - UP * 290 - side * 44 * e], 27, GOLD, 30, lambda t: 1.15 - 1.0 * t)
    w.part = "leg"
    for e in (-1, 1):
        for k in range(4):
            g = 0.95 - 0.62 * k
            o = W.unit(side * e * math.cos(g) + FACE * math.sin(g))
            a = o * 470 - UP * 110
            knee = o * 740 + UP * (190 - 30 * k)
            foot = o * 1010 - UP * (150 + 50 * k)
            limb(w, [a, (a + knee) / 2 + UP * 70, knee, (knee + foot) / 2 + UP * 20, foot], 38, lambda i, n: JADE if i % 4 else GOLD, 40, lambda t: 1.15 - 0.55 * t)
    w.part = "hair"
    for k in range(20):
        g = math.tau * k / 20
        a = W.unit(UP * 0.85 + (X * math.cos(g) + Z * math.sin(g)) * 0.62) * 478
        limb(w, [a, a * 1.12, a * 1.18 + UP * 10], 13, JADE, 28, lambda t: 1.2 - 0.8 * t)


def fly(w):
    """This one has a little window."""
    o = at(0, 0.60)
    c = CALL * 850 - UP * 10
    look = W.unit(-o + Z * 0.75)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 1.8)
    w.part = "caller"
    limb(b, [p(-16, -52), p(0, -20), p(4, 14)], 27, W.BLUE, 14, lambda t: 1.0 + 0.1 * t)
    for j in range(3):
        b.plate(p(31, 4 - 17 * j), f, u, (11, 8, 16), RUBY)
    ball(b, p(8, 48), 27, u, JADE, 13, 10)
    for e in (-1, 1):
        ball(b, p(20, 54, 21 * e), 18, u, RUBY, 9, 8)
        limb(b, [p(14, 74, 8 * e), p(24, 96, 16 * e)], 4, JADE, 11)
        for i in range(4):
            for j in range(2):
                b.plate(p(-30 - 24 * i, 22 - 10 * i - 20 * j, e * (12 + 12 * i)), W.unit(s * e + f * 0.45), W.unit(-f + u * -0.3 + s * e * 0.4), (19, 5, 25), W.BLUE)
        limb(b, [p(0, -52, 12 * e), p(2, -88, 15 * e)], 6, JADE, 13)
        limb(b, [p(6, 6, 26 * e), p(24, -10, 40 * e), p(44, 0, 52 * e)], 6, JADE, 12)
    limb(b, [p(14, 78), p(14, 90)], 26, GOLD, 9)
    b.plate(p(14, 82), u, f, (62, 6, 62), GOLD)
    w.part = "sample"
    q = p(54, 4, 78)
    for i in range(-2, 3):
        for j in range(-4, 5):
            if i == 0 and j == 2:
                continue
            b.plate(q + s * 14 * i + u * 15 * j, f, u, (13.4, 8, 14.4), GOLD if abs(i) == 2 or abs(j) == 4 else RUBY)
    ball(b, q + f * 7 - s * 18, 5, u, W.BLUE, 6, 5)
    box(w, c + (p(30, -66, -60) - c) * 1.8, f, u, s, (100, 80, 40), JADE)
    ledge(w, c, o, 176, None, 2, (-1, 2))
    w.part = "mat"
    for i in range(-3, 4):
        for j in range(-1, 2):
            w.plate(c + f * (120 + 44 * j) - UP * 152 + s * 44 * i, UP, f, (42, 14, 42), RUBY if (i + j) % 2 else GOLD)


def shaft(w):
    w.part = "lid"
    c = UP * 960 - Z * 330
    n = W.unit(UP * 0.72 + Z * 0.70)
    a = X
    b = np.cross(n, a)
    for r in (40, 118, 196, 274, 350):
        many = max(6, int(math.tau * r / 76))
        for k in range(many):
            g = math.tau * k / many
            o = a * math.cos(g) + b * math.sin(g)
            q = c + o * r
            if np.linalg.norm(q) < 1120:
                w.plate(q, n, o, (math.tau * r / many * 0.95, 34, 74), JADE if r > 300 else GOLD if r in (40, 196) else RUBY)
    w.part = "thread"                                           # papered in silk
    for k in range(30):
        g = math.tau * k / 30
        for j in range(22):
            t = -1.05 + 2.0 * j / 21
            d = at(t, g + 0.55 * math.sin(2.2 * t + 0.4 * k))
            d2 = at(t + 0.05, g + 0.55 * math.sin(2.2 * (t + 0.05) + 0.4 * k))
            w.plate(d * 1078, d, W.unit(d2 - d), (12, 12, 92), W.BLUE if k % 3 else JADE)
    w.part = "shelf"                                            # they stay for good
    for k, lo in enumerate((-0.35, -1.30, 4.10, 3.10, 2.35)):
        d = at(0.02 + 0.12 * (-1) ** k, lo)
        c = d * 960
        limb(w, [c + UP * 130, c, c - UP * 130], 62, lambda i, n: W.BLUE if i % 3 else RUBY, 34, lambda t: 0.35 + 0.9 * math.sin(math.pi * (0.08 + 0.84 * t)))
        if k % 2 == 0:
            ball(w, c + UP * 166, 32, UP, GOLD, 18, 10)
        limb(w, [c + UP * 150 + d * 30, c + UP * 240 + d * 60], 7, W.BLUE, 30)


def build(w):
    spider(w)
    fly(w)
    shaft(w)
    wall(w, hole=lambda d: d[1] > 0.90, rows=42, wide=116)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.05 else RUBY if d[1] > -0.15 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.58, -0.62)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "fang", "caller", "sample", "leg", "hair", "mat", "ledge", "lid", "shelf", "thread", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 30 + UP * 100, -UP * 10, UP, 122),
    "spider": eye(FACE * 1020 + UP * 40, -UP * 10, UP, 96),
    "caller": eye(-X * 120 + Z * 980 + UP * 60, CALL * 850, UP, 84),
    "legs": eye(X * 330 + Z * 200 + UP * 760, -X * 200 - Z * 760 - UP * 200, UP, 112),
    "shelves": eye(-X * 520 - Z * 200 + UP * 330, X * 200 - Z * 960 - UP * 60, UP, 112),
    "lid": eye(X * 200 + Z * 700 - UP * 260, UP * 900 - Z * 260, UP, 104),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Labyrinths", "cytoplasm": ("Fixings", "clumps"), "sky": "Edge"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Trapdoor", "element": "Mass", "count": 4},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "PeacockSpider", "element": "Charge", "count": 4},
    {"species": "VelvetWorm", "element": "Space", "count": 4},
    {"species": "WhipSpider", "element": "Mass", "count": 3},
]
HIVES = []
