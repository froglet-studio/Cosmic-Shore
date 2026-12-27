"""Under a pavement, on the way to school."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, picture, seen, stare, turned

KEY = "onlythesquares"
SEED = 2887
NAME = "They Only Get You on the Lines"
DESCRIPTION = "They live in the lines. Everybody under the age of eight knows about it. You may tread on the squares, you may tread on any square you like, but if you put your foot on a line then that is that, they come up, and they get you. The core is a bear. He is the one for this street. He has been down here since the pavement was laid, and he has a napkin on. There are fifty of them, all along, looking up out of the cracks. And nobody has ever once trodden on a line. The big ones do, they do it all the time, but the big ones do not count, they do not taste of anything. Here she comes. You can hear her. One, two, and a jump, and a turn round, and three. She has drawn it out in chalk. She is so careful. He has got quite fond of the way that she does four. If she ever did put her foot on one, he has thought about it a good deal, and he is not sure that he would know what to say. He would probably move over."
ORIGIN = {
    "maker": "a wet pavement, and somebody who is nearly eight",
    "today": "a thing that waits for you every day for years is very nearly a friend",
    "needs": "big pale paving slabs all round with dark cracks between them, and in every crack a pair of eyes, a hopping game in chalk going up the wall, a small girl on one leg, and a bear in a napkin",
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


def line(w, pts, wide, team, zoom=0.72, radius=1040.0, step=0.055, gap=0.9, thick=16):
    """A bent line in the picture round the way in: one long plate after another, each lying the way the line goes."""
    pts = [np.array([x, y, 0.0]) for x, y in pts]
    pts = W.resample(pts, step)
    for a, b in zip(pts, pts[1:]):
        m, d = (a + b) / 2, b - a
        if math.hypot(m[0], m[1]) * zoom < 0.52:
            continue
        p, one, right, up, look = seen(m[0], m[1], radius, zoom=zoom)
        if p[2] > 0.80 * radius:
            continue
        o = right * d[0] + up * d[1]
        w.plate(p, look, W.unit(o), (wide * one, thick, np.linalg.norm(o) * one * gap), team)

SLABS = [d for d in W.fibonacci(118)]


def slabs(w):
    """You may tread on any square you like."""
    w.part = "slab"
    rows = 13
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 330)))
        for b in range(n):
            lo = math.tau * (b + 0.5 * (a % 2)) / n
            high, wide = math.pi * WALL / rows - 66, math.tau * math.cos(la) * WALL / n - 66
            m = 4
            for i in range(m):
                for j in range(m):
                    y, x = la + ((i + 0.5) / m - 0.5) * high / WALL, lo + ((j + 0.5) / m - 0.5) * wide / (WALL * math.cos(la))
                    d = at(y, x)
                    if d @ Z > 0.78:
                        continue
                    w.plate(d * WALL, d, W.unit(np.cross(UP, d)), (high / m * 0.97, 34, wide / m * 0.97 * math.cos(y) / math.cos(la)), W.BLUE)


def eyes(w):
    """Looking up out of the cracks."""
    rows = 13
    k = 0
    for a in range(1, rows):
        la = -math.pi / 2 + math.pi * a / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 330)))
        for b in range(n):
            k += 1
            d = at(la, math.tau * (b + 0.29 + 0.1 * math.sin(k * 3)) / n)
            if d @ Z > 0.77 or k % 4 == 3:
                continue
            s = W.unit(np.cross(UP, d))
            v = np.cross(d, s)
            team = (GOLD, RUBY, JADE)[k % 3]
            w.part = "eyes"
            for e in (-1, 1):
                c = d * 1096 + s * 34 * e
                w.ring(c, d, 21, 14, 12, 11, team, fill=0.95)
                w.plate(c + s * 5 * math.sin(k), d, v, (15, 11, 19), W.BLUE)
            w.part = "paw"                                      # and holding on to the edge
            for e in (-1, 1):
                if (k + e) % 3 == 0:
                    for j in range(3):
                        w.plate(d * 1080 + s * (92 + 21 * j) * e + v * 26, d, v, (19, 22, 44), team)


def chalk(w):
    """She has drawn it out in chalk."""
    w.part = "chalk"
    put = lambda x, y: (1.18 + 0.36 * x + 0.10 * y * y, -0.92 + 0.36 * y)
    for x, y in ((0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4)):
        q = [put(x + a, y + b) for a, b in ((-0.46, -0.46), (0.46, -0.46), (0.46, 0.46), (-0.46, 0.46), (-0.46, -0.46))]
        line(w, q, 0.030, RUBY, 0.72, radius=1055, step=0.11)
        for i in range(2 + int(y + x) % 2):                     # and a number in each
            cx, cy = put(x - 0.12 + 0.2 * i, y)
            line(w, [(cx, cy - 0.09), (cx, cy + 0.09)], 0.034, GOLD, 0.72, radius=1055, step=0.10)


def girl(w):
    """She is so careful."""
    c = seen(-1.12, 0.20, 830, zoom=0.72)[0]
    p, f, u, s = loose(c, UP, W.unit(np.array([-0.35, 0, 1.0])))
    w.part = "girl"
    limb(w, [p(0, -90, -20), p(4, -170, -22), p(0, -250, -22)], 18, GOLD, 27)
    w.plate(p(16, -266, -22), u, f, (42, 24, 80), RUBY)
    limb(w, [p(0, -90, 26), p(60, -130, 34), p(-20, -190, 40)], 18, GOLD, 27)       # on one leg
    w.plate(p(-34, -196, 40), W.unit(f * -1 + u * 0.2), u, (42, 24, 80), RUBY)
    turned(w, p(0, -100), u, [(0, 104), (40, 80), (110, 46), (160, 36)], lambda t, a: RUBY if t > 0.6 else (JADE if int(a / math.tau * 14) % 2 else RUBY), 33, 32, 10)
    h = p(0, 118)
    ball(w, h, 62, u, GOLD, 27, 10)
    for e in (-1, 1):
        w.plate(h + f * 60 + s * 22 * e + u * 4, f, u, (13, 9, 18), RUBY)
        limb(w, [h + s * 52 * e + u * 26, h + s * 104 * e + u * 44, h + s * 136 * e + u * 0], 19, RUBY, 25, lambda t: 1.2 - 0.5 * t)
        limb(w, [p(0, 36, 34 * e), p(0, 60, 96 * e), p(0, 40 + 60 * (e > 0), 156 * e)], 14, GOLD, 25)
    for i in range(9):
        g = math.pi * (i + 0.5) / 9
        w.plate(h + (s * math.cos(g) + u * math.sin(g)) * 66, W.unit(s * math.cos(g) + u * math.sin(g)), f, (24, 14, 96), RUBY)
    w.plate(h + f * 62 - u * 26, f, s, (9, 9, 26), RUBY)


def bear(w):
    """He is the one for this street."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.30 * e, 0.20, ((22, RUBY, 34), (50, W.BLUE, 28), (68, RUBY, 14)))
        arc(w, Z, UP, [(0.14 * e, 0.44), (0.30 * e, 0.50), (0.46 * e, 0.42)], 24, 18, JADE)
        c = W.unit(UP * 0.80 - X * 0.68 * e + Z * 0.12) * 520
        ball(w, c, 100, W.unit(c), GOLD, 38, 13)
        ball(w, c + Z * 50, 62, Z, JADE, 28, 12, skip=lambda o: o[2] < 0.3)
    c = spot(Z, 0, -0.16, 462)[0]
    ball(w, c, 138, Z, W.BLUE, 40, 13, skip=lambda o: o[2] < 0.1)
    ball(w, c + Z * 132 + UP * 34, 42, UP, RUBY, 22, 10, tall=0.7)
    limb(w, [c + Z * 146 - UP * 4, c + Z * 140 - UP * 50], 8, RUBY, 20)
    for e in (-1, 1):
        limb(w, [c + Z * 140 - UP * 50, c + Z * 126 - UP * 76 + X * 34 * e, c + Z * 104 - UP * 66 + X * 72 * e], 8, RUBY, 20)
    w.part = "napkin"
    for r in range(5):
        n = 7 - r
        for i in range(n):
            x = (i - (n - 1) / 2) * 62
            p = np.array([x, -330.0 - 44 * r, 0])
            z = math.sqrt(max(100.0, 505.0 ** 2 - x * x - min(p[1] ** 2, 440 ** 2)))
            w.plate(np.array([x, p[1], z + 34]), W.unit(Z * 0.9 - UP * 0.35), X, (45, 13, 58), JADE if (i + r) % 2 else W.BLUE)
    for e in (-1, 1):
        w.plate(np.array([230.0 * e, -300, 400]), Z, W.unit(X * e + UP * 0.8), (38, 13, 80), JADE)


def build(w):
    bear(w)
    girl(w)
    chalk(w)
    eyes(w)
    slabs(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "napkin", "girl", "chalk", "eyes", "paw", "slab")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Puzzle", "cytoplasm": ("Foragers", "layers"), "sky": "Harbour"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "MossBeard", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Badger", "element": "Space", "count": 4},
    {"species": "Starling", "element": "Mass", "count": 3},
]
HIVES = []
