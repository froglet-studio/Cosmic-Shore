"""A very fine cave belonging to a king, who was asked what he would like, and said it too fast."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "justthesoup"
SEED = 1997
NAME = "Everything Tastes of Spoon"
DESCRIPTION = "He only had to say more or less. He said everything, he said that everything he touched should turn to gold, and he had not stopped to think about door handles. It was a lovely morning. He did the chairs. He did a rose, for a joke. The core is the king. It is past three o'clock now, and he would like a sandwich. There is a gold one. There is a gold boiled egg, and a gold pear, with a bite out of it, and a tooth beside it. He has tried being quick. He has tried having the soup thrown at him. The dog came in at about two, to see what was the matter. It put its paw up. It is a very good likeness. He is sitting on his hands now, on a gold cushion. The small one is coming down the stairs, in her socks. She has seen that he is sad. She is going to give him a hug."
ORIGIN = {
    "maker": "a wish, said much too fast",
    "today": "to have a thing is not the same as to be able to eat it",
    "needs": "a king with his hands tucked away in a hall where everything near him has turned to gold, a gold dog with one paw up, and a small girl on the stairs who has not",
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


def king(w):
    """He would like a sandwich."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.12, ((22, RUBY, 42), (60, W.BLUE, 32), (84, GOLD, 18)), lid=0.22, colour=JADE)
        limb(w, [dirn(0.10 * e, 0.52) * 492, dirn(0.30 * e, 0.46) * 496, dirn(0.50 * e, 0.28) * 488], 15, RUBY, 38)
        limb(w, [dirn(0.05 * e, -0.20) * 500, dirn(0.24 * e, -0.26) * 506, dirn(0.44 * e, -0.16) * 492], 20, RUBY, 34, lambda t: 1.2 - 0.6 * t)
    turned(w, dirn(0, -0.03) * 440, dirn(0, -0.03), [(0, 54), (44, 50), (84, 38), (94, 10)], lambda t, q: JADE, course=28, pane=30, thick=11)
    arc(w, FACE, UP, [(-0.13, -0.40), (0, -0.35), (0.13, -0.40)], 24, 22, RUBY)
    w.part = "beard"
    for i in range(9):
        x = -0.56 + 0.14 * i
        limb(w, [dirn(x, -0.52) * 478, dirn(x * 0.9, -0.74) * 520, dirn(x * 0.7, -0.96) * 540], 30, RUBY, 42, lambda t: 1.2 - 0.7 * t)
    w.part = "crown"
    turned(w, UP * 330, UP, [(0, 352), (70, 366), (120, 384)], lambda t, q: GOLD, course=44, pane=58, thick=22)
    for i in range(12):
        g = math.tau * i / 12 + math.pi / 2
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(3):
            w.plate(o * (388 + 8 * j) + UP * (470 + 44 * j), o, UP, (104 - 34 * j, 20, 42), GOLD)
        ball(w, o * 410 + UP * 612, 19, UP, RUBY, 15, 8)


def loaf(w, p, f, u, s, team):
    for i in (-1, 1):
        for x in range(3):
            for z in range(3 - x):
                w.plate(p(40 * x - 30, 20 * i, 44 * (z - (2 - x) / 2)), u, f, (42, 17, 38), team)


def gold(w):
    """He did the chairs. He did a rose, for a joke."""
    def spot(la, lo, r, k=1.0):
        c = at(la, lo) * r
        p, f, u, s = loose(c, UP, W.unit(W.unit(-c + UP * c[1]) + Z * 0.7))
        return (lambda x, y, z=0.0: p(x * k, y * k, z * k)), f, u, s, k
    w.part = "dog"                                              # a very good likeness
    c = at(-0.10, 0.50) * 860
    p, f, u, s = loose(c, UP, W.unit(Z * 0.35 - X))
    limb(w, [p(-86, -74), p(-64, 0), p(-14, 60), p(18, 104)], 58, GOLD, 32, lambda t: 1.15 - 0.42 * t)
    h = p(46, 150)
    ball(w, h, 56, UP, GOLD, 26, 11)
    limb(w, [h + f * 34 - u * 12, h + f * 104 - u * 20], 30, GOLD, 26, lambda t: 1.1 - 0.25 * t)
    ball(w, h + f * 112 - u * 12, 14, UP, RUBY, 12, 8)
    for e in (-1, 1):
        limb(w, [h + s * 44 * e + u * 36, h + s * 78 * e + u * 14, h + s * 76 * e - u * 50], 20, GOLD, 28)
        w.ring(h + W.unit(f + s * 0.45 * e + u * 0.2) * 58, W.unit(f + s * 0.45 * e + u * 0.2), 9, 13, 9, 7, RUBY, fill=0.93)
        limb(w, [p(-66, -96, 46 * e), p(-6, -116, 52 * e)], 24, GOLD, 26)
    limb(w, [p(24, 70, -28), p(32, -10, -32), p(30, -112, -32)], 18, GOLD, 28)
    limb(w, [p(26, 72, 28), p(92, 60, 34), p(128, 104, 34)], 18, GOLD, 28)
    limb(w, [p(-104, -84), p(-160, -50), p(-172, 14)], 14, GOLD, 28)
    for x in range(-2, 3):
        for z in (-1, 0, 1):
            w.plate(p(56 * x - 10, -138, 56 * z), u, f, (53, 16, 53), JADE)
    w.part = "lunch"                                            # and a tooth beside it
    p, f, u, s, k = spot(-0.20, 2.60, 860)
    turned(w, p(0, -40), UP, [(0, 60), (14, 200)], lambda t, q: RUBY, course=44, pane=50, thick=14)
    limb(w, [p(0, -54), p(0, -260)], 26, RUBY, 44)
    q0 = p(30, 6, -92)
    loaf(w, *loose(q0, UP, f), GOLD)
    turned(w, p(30, -22, 0), UP, [(0, 36), (30, 20), (44, 32)], lambda t, q: RUBY, course=20, pane=24, thick=8)
    ball(w, p(30, 46, 0), 30, UP, GOLD, 18, 9, tall=1.3)
    turned(w, p(30, -22, 94), UP, [(0, 18), (26, 46), (60, 42), (104, 18), (118, 8)], lambda t, q: GOLD, course=22, pane=24, thick=9, skip=lambda c: float((c - p(30, 30, 94)) @ f) > 26)
    limb(w, [p(30, 96, 94), p(24, 124, 100)], 5, GOLD, 24)
    w.plate(p(96, -8, 60), u, f, (15, 14, 20), W.BLUE)
    w.part = "rose"
    p, f, u, s, k = spot(-0.62, 1.10, 860)
    limb(w, [p(0, -130), p(0, -30), p(10, 40)], 9, GOLD, 36)
    for r, y, n in ((18, 62, 5), (40, 52, 7), (66, 36, 9)):
        for i in range(n):
            g = math.tau * i / n
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(p(10, y) + o * r, W.unit(o + u * 0.35), u, (math.tau * r / n * 1.05, 10, 46), GOLD)
    for e in (-1, 1):
        w.plate(p(0, -56, 34 * e), W.unit(u + s * 0.4 * e), W.unit(s * e + u * 0.3), (32, 8, 54), GOLD)
    turned(w, p(0, -190), UP, [(0, 26), (40, 40), (70, 22)], lambda t, q: RUBY, course=26, pane=28, thick=9)
    w.part = "chair"
    for lo, la in ((3.55, -0.12), (4.35, -0.16), (5.10, -0.16), (5.88, -0.12)):
        p, f, u, s, k = spot(la, lo, 880)
        box(w, p(0, -30), s, UP, f, (150, 34, 130), GOLD)
        for e in (-1, 1):
            limb(w, [p(-58, -14, 62 * e), p(-70, 110, 66 * e), p(-74, 190, 62 * e)], 13, GOLD, 38)
            ball(w, p(-74, 206, 62 * e), 20, UP, RUBY, 15, 8)
            for x in (-50, 50):
                limb(w, [p(x, -48, 60 * e), p(x, -140, 64 * e)], 12, GOLD, 34)
        for i in range(4):
            for j in (-1, 0, 1):
                w.plate(p(-66 - 2 * i, 30 + 42 * i, 38 * j), f, u, (36, 13, 39), RUBY if i % 2 else GOLD)
    w.part = "handle"                                           # had not stopped to think about these
    for k0, lo in enumerate((3.14, 4.0, 4.71, 5.5, 0.02)):
        d = at(0.36, lo)
        c = d * 1070
        s = W.unit(np.cross(UP, d))
        n = np.cross(s, UP) * (1 if float(np.cross(s, UP) @ d) < 0 else -1)
        for i in range(-1, 2):
            for j in range(-2, 3):
                w.plate(c + s * 62 * i + UP * 62 * j, n, UP, (58, 22, 58), JADE if k0 % 2 else RUBY)
        ball(w, c + n * 40 + s * 58, 26, UP, GOLD, 17, 9)


def small_one(w):
    """She is going to give him a hug."""
    w.part = "girl"
    c = at(0.34, 2.52) * 900
    p, f, u, s = loose(c, UP, W.unit(-c + UP * c[1] + Z * 500))
    k = 1.25
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -70), UP, [(0, 52 * k), (50 * k, 32 * k), (92 * k, 22 * k)], lambda t, a: JADE, course=26, pane=28, thick=9)
    h = q(4, 56)
    ball(w, h, 34 * k, UP, RUBY, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 34 * k + s * 13 * k * e + u * 4, f, UP, (11, 9, 15), W.BLUE)
        limb(w, [q(0, 14, 24 * e), q(34, 20, 46 * e), q(72, 34, 40 * e)], 9 * k, RUBY, 24)      # arms out
        limb(w, [h + s * 34 * k * e + u * 14, h + s * 58 * k * e - u * 4, h + s * 62 * k * e - u * 44], 11 * k, JADE, 22)
        limb(w, [q(0, -72, 14 * e), q(8, -108, 14 * e), q(26, -112, 14 * e)], 10 * k, W.BLUE, 22)
    w.plate(h + f * 35 * k - u * 15, f, s, (8, 9, 24), W.BLUE)
    w.part = "stairs"                                           # not gold, so far
    for i in range(9):
        a = c - UP * (150 - 44 * (i - 2)) - f * 58 * (i - 2) * 0.6 + s * 30 * (i - 2)
        for z in (-1, 0, 1):
            x = a + s * 60 * z
            if np.linalg.norm(x) < 1150:
                w.plate(x, u, s, (60, 26, 57), W.BLUE)


def build(w):
    king(w)
    small_one(w)
    gold(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.88, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crown", "beard", "girl", "dog", "lunch", "rose", "chair", "handle", "stairs", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "dog": eye(at(0.05, 1.20) * 920, at(-0.10, 0.55) * 860, UP, 86),
    "lunch": eye(at(0.05, 1.95) * 940, at(-0.12, 2.40) * 870, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Armillary", "membrane": "Swords", "cytoplasm": ("Coronation", "clumps"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Scarab", "element": "Mass", "count": 2},
    {"species": "Lion", "element": "Time", "count": 3},
    {"species": "Peafowl", "element": "Charge", "count": 2},
    {"species": "Koi", "element": "Space", "count": 2},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
