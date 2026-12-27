"""The control room of a very old submarine, and what can be seen from it, which is a duck."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "upabit"
SEED = 1013
NAME = "Up a Bit"
DESCRIPTION = "The control room of a submarine, on the one hundred and ninth day. The core is the captain, who has a periscope and a cold. There has been something enormous on top of them since Tuesday. It is yellow. It has not moved, or answered, and it is not in the book. The captain has asked for up a bit, and then down a bit, and then for silence. Behind them all, at the big round window that nobody looks out of, there is somebody else, who only wants to know what everybody is looking at."
ORIGIN = {
    "maker": "a shipyard, in a hurry, in the year they ran out of paint",
    "today": "a cell can see out all the way round; this one can see out through one pipe",
    "needs": "a room that knows it is under water, with every sign of it on the inside",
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
PORT = W.unit(-Z - X * 0.10 + UP * 0.04)


def scope(w):
    """Up. No, up."""
    c = Z * 640
    w.part = "scope"
    turned(w, c + UP * 160, UP, [(0, 46), (690, 46)], lambda t, q: JADE, course=58, pane=36, thick=15)
    for y in (330, 560, 730):
        w.ring(c + UP * y, UP, 62, 34, 18, 12, GOLD, fill=0.94)
    w.part = "lens"
    turned(w, c + UP * 14, UP, [(0, 20), (4, 74), (134, 74), (140, 46)], lambda t, q: RUBY, course=46, pane=40, thick=15)
    for e in (-1, 1):                                           # both eyes, because it is a big duck
        w.rod([c + UP * 86 + X * e * 46 - Z * 60, c + UP * 86 + X * e * 46 - Z * 116], 44, 44, 40, RUBY, normal=UP, fill=0.95)
        w.rod([c + UP * 40 + X * e * 78, c + UP * 30 + X * e * 220], 26, 26, 44, GOLD, normal=Z, fill=0.95)
        for k in range(3):
            w.ring(c + UP * 30 + X * e * (232 + 24 * k), X, 24, 20, 13, 7, GOLD, fill=0.94)


def captain(w):
    """Has a cold, and a duck."""
    w.part = "eye"
    for e in (-1, 1):
        c, n = spot(FACE, e * 0.33, 0.24, 472)
        ball(w, c, 60, UP, JADE, 28, 14)
        w.plate(c + n * 62 + UP * 12 - X * e * 12, n, UP, (36, 14, 36), RUBY)
        for k in range(4):
            q, m = spot(FACE, e * (0.16 + 0.105 * k), 0.50 + 0.03 * math.sin(k), 476)
            w.plate(q, m, W.unit(np.cross(UP, m)), (36, 22, 44), GOLD)
    w.part = "nose"
    c, n = spot(FACE, 0, 0.0, 496)
    ball(w, c, 64, UP, RUBY, 29, 14)
    w.part = "beard"
    for row in range(5):
        for k in range(-7 + row, 8 - row):
            q, m = spot(FACE, k * 0.115, -0.26 - 0.125 * row - 0.012 * abs(k), 486 + 11 * row)
            w.plate(q, W.unit(m + UP * 0.25), W.unit(UP - m * float(UP @ m) + X * 0.07 * k), (47, 24, 60), GOLD if (row or abs(k) > 1) else RUBY)
    w.part = "cap"
    turned(w, UP * 316, UP, [(0, 330), (84, 338), (96, 440), (150, 452), (206, 330), (226, 30)], lambda t, q: RUBY if t < 0.20 else JADE, course=50, pane=56, thick=17)
    for k in range(-6, 7):
        for j in range(2):
            o = W.unit(FACE + X * 0.15 * k)
            w.plate(o * (398 + 52 * j) + UP * (322 - 24 * j), W.unit(UP + o * 0.5), o, (64, 15, 50), RUBY)
    c, n = spot(FACE, 0, 0.90, 1)
    mosaic(w, lambda x, y: (FACE * 352 + UP * (366 + y) + X * -x, FACE, UP), ("..G..", "GGGGG", "G.G.G", ".GGG."), 27, TEAM, thick=20, fill=0.94)
    w.part = "arm"
    for e in (-1, 1):
        a = W.unit(X * e * 0.95 + Z * 0.42 - UP * 0.22) * 500
        b = X * e * 520 + Z * 420 - UP * 230
        h = Z * 640 + UP * 28 + X * e * 262
        limb(w, [a, b, h - UP * 66], 46, JADE, 42)
        ball(w, h - UP * 34 - Z * 6, 50, UP, GOLD, 26, 14)


def duck(w):
    """Seen through the hatch. It is about this big."""
    c = UP * 925 + Z * 310
    p, f, u, s = loose(c, UP, X * 0.95 - Z * 0.2)
    b = Big(w, c, 1.6)
    w.part = "duck"
    ball(b, p(-14, 0), 66, W.unit(f + u * 0.1), GOLD, 25, 13, tall=1.3)
    ball(b, p(74, 66), 44, u, GOLD, 23, 12)
    b.plate(p(-104, 44), W.unit(-f + u * 0.4), u, (50, 13, 46), GOLD)
    for e in (-1, 1):
        b.plate(p(98, 80, e * 36), W.unit(s * e + f * 0.4), u, (15, 12, 15), RUBY)
        for k in range(3):
            b.plate(p(-30 - 18 * k, 10 + 4 * k, e * (72 - 4 * k)), W.unit(s * e + u * 0.3), f, (50 - 11 * k, 12, 38), JADE)
    for h in (-1, 1):
        b.plate(p(128, 60 + 9 * h), W.unit(u * h + f * 0.2), f, (38, 9, 30), RUBY)


def hull_(w):
    """Every rib of it creaks, one after another, at ten to four."""
    w.part = "rib"
    for x in (-880, -640, -400, 400, 640, 880):
        r = math.sqrt(1090.0 ** 2 - x * x)
        n = int(round(math.tau * r / 84))
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = UP * math.cos(f) + Z * math.sin(f)
            w.plate(X * x + o * r, W.unit(X * x + o * r), np.cross(X, o), (46, 36, math.tau * r / n * 0.93), RUBY)
    w.part = "pipe"
    for g, team, r in ((0.62, GOLD, 24), (0.80, JADE, 18), (2.45, JADE, 24), (2.62, GOLD, 18), (3.70, GOLD, 22), (5.60, JADE, 22)):
        o = UP * math.cos(g) + Z * math.sin(g)
        pts = [X * x + o * (math.sqrt(1030.0 ** 2 - x * x)) for x in np.linspace(-820, 820, 27)]
        limb(w, pts, r, team, 62)
        for x in (-520, 0, 520):
            w.ring(X * x + o * math.sqrt(1030.0 ** 2 - x * x), X, r + 16, 26, 14, 9, RUBY, fill=0.94)


def wheels(w):
    """Down a bit."""
    for n, (lo, la) in enumerate(((0.45, -0.10), (0.02, 0.12), (math.pi - 0.45, -0.10), (math.pi - 0.02, 0.12))):
        d = at(la, lo)
        c = d * 900
        u, v = W.tangent_pair(d)
        big = 150 if n % 2 == 0 else 112
        w.part = "wheel"
        w.ring(c, d, big, 30, 22, int(big / 6), GOLD, fill=0.95)
        for k in range(6):
            g = math.tau * k / 6 + 0.2
            o = u * math.cos(g) + v * math.sin(g)
            w.rod([c + o * 34, c + o * (big - 16)], 17, 17, 40, GOLD, normal=d, fill=0.94)
            w.rod([c + o * (big + 16), c + o * (big + 52)], 19, 19, 34, JADE, normal=d, fill=0.94)
        ball(w, c, 27, d, RUBY, 18, 12)
        w.rod([c + d * 30, c + d * 165], 36, 36, 52, RUBY, normal=u, fill=0.94)
    for n in range(10):                                         # all of them say something different
        lo = (0.80, 1.02, 1.24, 0.92, 1.14)[n % 5]
        lo = lo if n < 5 else math.pi - lo
        d = at((0.12, 0.12, 0.12, -0.10, -0.10)[n % 5] + 0.10, lo)
        c = d * 1070
        v = W.unit(UP - d * d[1])
        s = np.cross(v, d)
        w.part = "gauge"
        w.ring(c, d, 78, 28, 20, 15, JADE if n % 2 else GOLD, fill=0.95)
        for k in range(5):
            g = -2.0 + k
            w.plate(c + (v * math.cos(g) + s * math.sin(g)) * 52, d, v * math.cos(g) + s * math.sin(g), (9, 11, 17), JADE)
        g = -1.8 + 3.7 * ((n * 0.618) % 1)
        o = v * math.cos(g) + s * math.sin(g)
        w.rod([c - d * 14 - o * 14, c - d * 14 + o * 44], 12, 11, 30, RUBY, normal=d, fill=0.96)


def window(w):
    """Only wanted to know."""
    d = PORT
    v = W.unit(UP - d * float(d @ UP))
    s = np.cross(v, d)
    c = d * 1046
    w.part = "frame"
    for r, team in ((330, GOLD), (372, JADE)):
        w.ring(c, d, r, 44, 34, int(r / 9), team, fill=0.95)
    for k in range(12):
        g = math.tau * k / 12
        ball(w, c + (v * math.cos(g) + s * math.sin(g)) * 351 - d * 34, 22, d, RUBY, 17, 11)
    w.part = "somebody"                                         # an eye, for the most part
    e = d * 1100
    for r in range(40, 300, 40):
        team = RUBY if r < 100 else (GOLD if r < 190 else JADE)
        w.ring(e - d * 0.0006 * (300 - r) ** 2, d, r, 37, 17, int(r / 6.2), team, fill=0.93, face="out")
        n = max(5, int(round(math.tau * r / 46)))
    w.part = "arm_"
    for k, (g, turn) in enumerate(((0.75, 1), (2.45, -1), (-0.85, -1), (-2.35, 1))):   # and has found the way in
        o = v * math.sin(g) + s * math.cos(g)
        t = np.cross(d, o) * turn
        q = d * 1070 + o * 420
        pts = [q + o * 30, q - d * 90 + o * 40, q - d * 190 + o * 10 + t * 60, q - d * 250 - o * 10 + t * 160, q - d * 220 + t * 250, q - d * 150 - o * 10 + t * 260]
        limb(w, pts, 40, JADE, 34, lambda x: 1.2 - 0.85 * x)
        path = W.resample(pts, 52)
        for j, (a, b) in enumerate(zip(path[1:], path[2:])):
            w.ring((a + b) / 2 - W.unit(np.cross(W.unit(b - a), v) + o * 0.01) * (52 - 3.6 * j), W.unit(np.cross(W.unit(b - a), v)), 13, 13, 9, 6, GOLD, fill=0.92)


def tube(w):
    """Loaded with the cat."""
    d = W.unit(-X - UP * 0.42 + Z * 0.05)
    c = d * 1010
    w.part = "tube"
    for r, team in ((150, GOLD), (190, RUBY)):
        w.ring(c, d, r, 44, 32, int(r / 8), team, fill=0.95)
    for k in range(3):
        w.ring(c + d * (44 + 34 * k), d, 142, 31, 14, 20, JADE, fill=0.94)
    p, f, u, s = loose(c - d * 40 - UP * 86, UP, -d)
    w.part = "cat"
    ball(w, p(10, 40), 58, f, RUBY, 28, 14)
    ball(w, p(66, 84), 46, UP, RUBY, 25, 13)
    for e in (-1, 1):
        w.plate(p(66, 140, e * 27), W.unit(f + s * e * 0.2), u, (32, 14, 40), RUBY)
        w.plate(p(112, 90, e * 18), f, s, (8, 12, 22), GOLD)
        limb(w, [p(50, 24, e * 34), p(100, -4, e * 34), p(122, -52, e * 36)], 17, RUBY, 27)
    limb(w, [p(40, 10, -60), p(96, -30, -92), p(110, -120, -96), p(120, -160, -60)], 13, RUBY, 27)


def deck(w):
    """Do not run."""
    y = -620.0
    w.part = "deck"
    for i in range(-13, 14):
        for j in range(-8, 9):
            x, z = i * 72.0, j * 66.0
            if math.hypot(x, z) > 900 or (i + 2 * j) % 5 == 0:
                continue
            w.plate(X * x + Z * z + UP * y, UP, X, (58, 15, 66), JADE if abs(j) == 8 else W.BLUE)
    w.part = "bunk"
    for e in (-1, 1):
        for k in range(2):
            c = X * 700 * e - Z * 420 + UP * (-440 + 190 * k)
            for a in range(5):
                w.plate(c + X * (a - 2) * 52, UP, X, (120, 20, 49), GOLD if a == (4 if e > 0 else 0) else RUBY if k else JADE)
            for a in (-1, 1):
                w.rod([c + X * a * 136 - UP * 30, c + X * a * 136 + UP * 130], 13, 13, 44, GOLD, normal=Z, fill=0.94)


def jumper(d):
    if d[1] < -0.52:
        return JADE if int((d[1] + 1) * 20) % 3 else RUBY
    if d @ FACE < -0.05:
        return GOLD if d[1] < 0.35 else None
    return None


def build(w):
    scope(w)
    captain(w)
    duck(w)
    window(w)
    tube(w)
    wheels(w)
    hull_(w)
    deck(w)
    wall(w, hole=lambda d: d @ PORT > 0.925 or d @ W.unit(-X - UP * 0.42 + Z * 0.05) > 0.99 or d @ W.unit(UP * 985 + Z * 330) > 0.955)
    w.part = "floor"
    floor(w, UP, FLOOR, jumper)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.42, 0.42)[k % 2], math.tau * (k + 0.5) / 18)
        if d @ PORT < 0.85:
            w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "scope", "lens", "eye", "nose", "beard", "cap", "arm", "duck", "somebody", "arm_", "frame", "cat", "tube", "wheel", "gauge", "pipe", "bunk", "rib", "deck")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 940 + X * 420 + UP * 120, UP * 70, UP, 100),
    "captain": eye(Z * 1000 - X * 150 - UP * 60, UP * 70, UP, 92),
    "duck": eye(Z * 330 + UP * 610 - X * 330, UP * 1000 + Z * 330, UP, 100),
    "window": eye(-Z * 470 + X * 230 + UP * 160, PORT * 1080, UP, 112),
    "wheel": eye(X * 470 + Z * 200 + UP * 60, X * 1000 + Z * 330, UP, 108),
    "cat": eye(-X * 560 - UP * 130 + Z * 260, W.unit(-X - UP * 0.42 + Z * 0.05) * 1000, UP, 92),
    "along": eye(-X * 780 + UP * 330 + Z * 420, X * 600 + UP * 60 + Z * 300, UP, 104),
}
PARTS = {"nucleus": "Divingbell", "membrane": "Divingboat", "cytoplasm": ("Downscope", "streams"), "sky": "Portholes"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Firefly", "Charge"), ("Isopod", "Mass"), ("Harvestman", "Time"))]
HIVES = []
