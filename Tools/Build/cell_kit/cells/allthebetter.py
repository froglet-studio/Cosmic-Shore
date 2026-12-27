"""The inside of a four-poster bed with the curtains drawn, and somebody in it who is not grandmother."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "allthebetter"
SEED = 1123
NAME = "All the Better"
DESCRIPTION = "The inside of a four-poster, with the curtains drawn. The core is the grandmother, if you ask it. It has the nightcap on and it has the spectacles, and it has been practising the voice. It had not reckoned on the questions. It has done the ears, and it has done the eyes. There is a girl at the end of the bed with a basket, and she has a very straight look, and she has her other hand behind her back. She has got as far as the teeth. In the wardrobe the grandmother has found the poker. It is beginning to think that it might just say that it is not feeling very well."
ORIGIN = {
    "maker": "a carpenter, a weaver, and a very bad idea",
    "today": "a cell knows what is living in it; this one is being asked",
    "needs": "soft walls in long folds, a patchwork hill, and a large anxious face",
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

FACE = W.unit(Z + UP * 0.14)


def wolf(w):
    """All the better to... er."""
    side = np.cross(UP, FACE)
    w.part = "muzzle"
    a, b = spot(FACE, 0, -0.10, 470)[0], spot(FACE, 0, -0.16, 640)[0]
    limb(w, [a, (a + b) / 2, b], 104, RUBY, 42, lambda t: 1.18 - 0.42 * t)
    ball(w, b + UP * 46 + FACE * 34, 42, FACE, JADE, 25, 14)
    w.part = "tooth"
    go = W.unit(b - a)
    for e in (-1, 1):
        for k in range(6):
            q = a + (b - a) * (0.30 + 0.15 * k) + side * e * (112 - 7 * k) - UP * (52 - 3 * k)
            w.plate(q, W.unit(side * e), -UP, (22, 15, 46 if k % 2 else 32), GOLD)
    w.part = "jaw"
    limb(w, [a - UP * 150, b - UP * 138 - FACE * 26], 66, RUBY, 38, lambda t: 1.15 - 0.4 * t)
    w.part = "eye"
    for e in (-1, 1):
        c = W.unit(FACE + side * e * 0.34 + UP * 0.32) * 492
        n = W.unit(FACE + side * e * 0.1)
        ball(w, c, 50, n, W.BLUE, 26, 14)
        w.plate(c + n * 57 + side * -e * 12, n, UP, (24, 14, 30), JADE)
        w.ring(c + n * 66, n, 84, 27, 18, 15, GOLD, fill=0.95)  # her spectacles. They make everything enormous
        w.rod([c + n * 60 + side * e * 92, c + side * e * 150 - FACE * 120], 14, 14, 40, GOLD, normal=UP, fill=0.94)
        w.rod([c + n * 40 + UP * 122 - side * e * 40, c + n * 34 + UP * 104 + side * e * 50], 26, 22, 40, RUBY, normal=n, fill=0.94)
    w.rod([W.unit(FACE + side * x + UP * 0.34) * 556 for x in (-0.14, 0.0, 0.14)], 14, 14, 40, GOLD, normal=UP, fill=0.94)
    w.part = "ear"
    for e in (-1, 1):                                           # it has done the ears
        d = W.unit(side * e * 0.62 + UP * 0.78 + FACE * 0.05)
        o = W.unit(d + side * e * 0.25)
        for j in range(5):
            h = 128 * (1 - j / 5.6)
            for x in (-1, 0, 1):
                w.plate(d * 470 + o * (40 + 54 * j) + W.unit(np.cross(FACE, o)) * h * 0.62 * x, FACE + 0.0 * o, o, (h * 0.58, 22, 51), GOLD if x == 0 and j < 4 else RUBY)
    w.part = "cap"
    for a in range(3):
        r = (318, 352, 318)[a]
        n = int(round(math.tau * r / 62))
        for k in range(n):
            g = math.tau * (k + 0.5 * (a % 2)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (r + 16 * math.cos(9 * g) * (a == 0)) + UP * (356 + 44 * a) - Z * 40, W.unit(o + UP * (0.1 + 0.2 * a)), UP, (math.tau * r / n * 0.92, 18, 42), JADE if a == 0 else W.BLUE)
    pts = [UP * 470 - Z * 60, UP * 600 - Z * 130, UP * 650 - Z * 290, UP * 560 - Z * 470, UP * 430 - Z * 560]
    limb(w, pts, 200, lambda k, n: JADE if k % 3 == 2 else W.BLUE, 46, lambda t: 1.25 - 1.12 * t)
    ball(w, pts[-1] - UP * 46, 52, UP, JADE, 28, 14)


def paws(w):
    """It was not going to be the hands that gave it away."""
    side = np.cross(UP, FACE)
    w.part = "paw"
    for e in (-1, 1):
        c = X * e * 330 + Z * 590 - UP * 215
        ball(w, c, 82, UP, RUBY, 35, 16, tall=0.72)
        for k in range(4):
            o = c + Z * 74 + X * (k - 1.5) * 42 - UP * 6
            ball(w, o, 28, Z, RUBY, 20, 11)
            w.rod([o + Z * 28, o + Z * 64 - UP * 24], 14, 12, 24, GOLD, normal=X, fill=0.92)


def bed(w):
    """Grandmother made this. It took two winters."""
    w.part = "quilt"
    n = 21
    for i in range(n):
        for j in range(17):
            x = (i - 10) * 80.0
            z = -380 + 80.0 * j
            r = math.hypot(x, z)
            if r > 830 or z < -330:
                continue
            y = -330 + 40 * math.sin(i * 0.8 + 1) * math.cos(j * 0.6) - 0.00036 * r * r + 100 * math.exp(-((abs(x) - 150) ** 2) / 9000.0 - ((z - 380) ** 2) / 90000.0)
            q = X * x + Z * z + UP * y
            if np.linalg.norm(q) < 470:
                continue
            nn = W.unit(UP - X * 0.030 * math.cos(i * 0.8 + 1) * 10 * 0.8 + X * x * 0.0006 + Z * z * 0.0006)
            team = (RUBY, GOLD, JADE, W.BLUE, GOLD, W.BLUE, JADE, RUBY)[(i // 2 * 3 + j // 2 * 5) % 8]
            w.plate(q, nn, Z, (75, 16, 75), team)
    w.part = "pillow"
    for x in (-1, 1):
        c = X * x * 330 - Z * 620 - UP * 100
        for i in range(-3, 4):
            for j in range(-2, 3):
                for e in (-1, 1):
                    h = 74 * (1 - (i / 3.7) ** 2) * (1 - (j / 2.8) ** 2) + 8
                    w.plate(c + X * 78 * i + W.unit(UP + Z * -0.5) * 76 * j + W.unit(Z + UP * 0.5) * h * e, W.unit(Z + UP * 0.5) * e + X * 0.25 * i, X, (72, 16, 74), GOLD if abs(i) == 3 or abs(j) == 2 else W.BLUE)


def curtains(w):
    """Drawn. Which is another thing, she said."""
    w.part = "curtain"
    n = 84
    for k in range(n):
        lo = math.tau * (k + 0.5) / n
        gap = abs((lo - math.pi / 2 + math.pi) % math.tau - math.pi)
        if gap < 0.20 or (1.05 < lo - 2.0 < 1.05):
            continue
        wave = 34 * math.sin(k * math.tau / 6)
        for j in range(9):
            la = -0.52 + 0.155 * j
            tie = 1.0
            d = at(la, lo)
            r = 1092 + wave
            w.plate(d * r, W.unit(d + np.cross(UP, d) * 0.75 * math.cos(k * math.tau / 6)), W.unit(UP - d * d[1]), (math.tau * r * math.cos(la) / n * 0.98, 17, 160), RUBY if j == 0 else (GOLD if j == 8 and k % 2 else W.BLUE))
    w.part = "post"
    for lo in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        o = X * math.cos(lo) + Z * math.sin(lo)
        for j in range(15):
            y = -560 + 78 * j
            r = 44 + 17 * math.sin(j * 1.5)
            q = o * 890 + UP * y
            if np.linalg.norm(q) < 1075:
                w.ring(q, UP, r, 68, 20, 9, GOLD if j % 4 else JADE, fill=0.94)
    w.part = "canopy"
    for a in range(7):
        la = 1.02 + 0.085 * a
        many = max(4, int(round(math.tau * 1080 * math.cos(la) / 90)))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / many)
            w.plate(d * 1080, d, UP, (math.tau * 1080 * math.cos(la) / many * 0.93, 17, 86), JADE if a % 2 else RUBY)


def girl(w):
    """And what big TEETH you have."""
    c = Z * 905 - UP * 330 + X * 250
    p, f, u, s = loose(c, UP, -Z - X * 0.25)
    b = Big(w, c, 1.75)
    w.part = "girl"
    turned(b, p(0, 0), u, [(-86, 52), (-40, 40), (10, 28), (46, 30), (58, 12)], lambda t, q: RUBY, course=18, pane=18, thick=8)
    ball(b, p(8, 82), 23, u, GOLD, 14, 10)
    for k in range(9):                                          # the hood
        g = math.pi * (k - 1.2) / 6.6
        for j in range(2):
            b.plate(p(4 - 18 * j, 84, 0) + (s * math.cos(g) + u * math.sin(g)) * (35 - 3 * j), W.unit(s * math.cos(g) + u * math.sin(g)), f, (15, 8, 18), RUBY)
    for e in (-1, 1):
        b.plate(p(31, 87, e * 9), f, u, (6, 8, 8), JADE)
        b.plate(p(6, -92, e * 13), u, f, (16, 12, 28), JADE)
    limb(b, [p(4, 48, 28), p(36, 34, 38), p(54, 20, 36)], 8, RUBY, 14)
    limb(b, [p(4, 48, -28), p(-22, 24, -40), p(-34, 8, -18)], 8, RUBY, 14)
    w.part = "basket"
    q = p(58, -14, 36)
    b.ring(q, u, 24, 20, 8, 10, GOLD, fill=0.94)
    b.rod([q + s * 24 * math.cos(g) + u * (8 + 36 * math.sin(g)) for g in np.linspace(0, math.pi, 7)], 6, 6, 15, GOLD, normal=f, fill=0.92)
    for k in range(3):
        ball(b, q + u * 16 + s * 9 * (k - 1), 10, u, JADE if k == 1 else W.BLUE, 9, 7)
    w.part = "pan"                                              # she is not a fool
    q = p(-46, -6, -6)
    b.rod([p(-36, 12, -14), p(-44, 44, -4)], 7, 7, 17, JADE, normal=f, fill=0.93)
    for r in (10, 27):
        b.ring(p(-48, 72, 0), f, r, 17, 8, max(5, int(r / 2.6)), JADE, fill=0.93)


def fur(d):
    if d @ FACE > 0.80:
        return RUBY if d[1] < 0.55 else None
    return RUBY


def build(w):
    wolf(w)
    paws(w)
    girl(w)
    bed(w)
    curtains(w)
    w.part = "floor"
    floor(w, UP, FLOOR, fur)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.2 and d[1] > -0.35:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.85, 0.40)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ Z < 0.8:
            w.sow(d * 1040, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "muzzle", "tooth", "jaw", "ear", "cap", "paw", "girl", "basket", "pan", "quilt", "pillow", "post", "curtain", "canopy")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 - X * 330 + UP * 260, UP * 20, UP, 110),
    "wolf": eye(FACE * 1030 + UP * 70, UP * 40, UP, 88),
    "girl": eye(Z * 800 - X * 330 - UP * 30, Z * 900 + X * 250 - UP * 330, UP, 92),
    "side": eye(X * 820 + Z * 330 + UP * 130, Z * 300 + UP * 20, UP, 100),
    "cap": eye(-Z * 800 + X * 330 + UP * 500, UP * 360 - Z * 200, UP, 100),
    "behind": eye(Z * 620 + UP * 760, Z * 60 - UP * 40, UP, 100),
}
PARTS = {"nucleus": "Bakes", "membrane": "Plumage", "cytoplasm": ("Reading", "clumps"), "sky": "Pleats"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Firefly", "Charge"), ("Swift", "Space"), ("Harvestman", "Time"))]
HIVES = []
