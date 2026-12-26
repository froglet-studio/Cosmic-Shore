"""A cave where the flowers are made of stone, and nobody has told them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "nobees"
SEED = 1741
NAME = "No Bees So Far"
DESCRIPTION = "Things flower in here. There is no light, there is no soil, and there is no rain, and they come out of the bare wall all the same, one petal at a time, squeezed from behind like icing. The petals curl over when they get long. Some of them are as long as your arm, and they are made of the same thing as plaster. They have been open for thirty thousand years. They have done everything right. They have got the shape, and they have got the colour, and there have been no bees so far. The core is one that is not open yet. It wants to be sure. This morning something came in by the crack at the top, by mistake, and it buzzed, and every flower in the place would have turned round if it could. He is very confused. He has been to nine of them. He says that they are lovely."
ORIGIN = {
    "maker": "plaster, patience, and one wrong turning",
    "today": "growth that is pushed from behind curls as it comes, whatever it is made of",
    "needs": "great curling petals coming straight out of dark rock in every direction, and one bee",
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


def flower(w, d, r, long, petals, team, heart, k, reach=1086):
    """Squeezed from behind, like icing."""
    d = W.unit(d)
    a, b = W.tangent_pair(d)
    foot = d * reach
    w.part = "petal"
    for i in range(petals):
        g = math.tau * i / petals + 0.7 * k
        o = a * math.cos(g) + b * math.sin(g)
        s = np.cross(d, o)
        much = long * (0.74 + 0.36 * abs(math.sin(i * 2.3 + k)))
        n = max(4, int(round(much / (r * 0.52))))
        step = much / n
        go = W.unit(-d * 0.95 + o * 0.42)
        q = foot + o * r * 0.55
        turn = (1.75 + 0.9 * math.sin(i * 1.7 + k)) / n        # and curling over when it gets long
        twist = 0.10 * math.sin(i * 3.1 + k)
        for j in range(n):
            t = j / max(1, n - 1)
            q = q + go * step * 0.5
            m = W.unit(np.cross(s, go))
            wide = r * (0.62 + 0.30 * math.sin(math.pi * min(1, 0.25 + 0.75 * t)))
            for e in (-1, 1):                                   # grooved down the middle
                w.plate(q + s * wide * 0.26 * e, W.unit(m + s * 0.28 * e), go, (wide * 0.50, 13, step * 0.93), team)
            q = q + go * step * 0.5
            c, z = math.cos(turn * (0.4 + 1.3 * t)), math.sin(turn * (0.4 + 1.3 * t))
            up = W.unit(o - go * float(o @ go)) if abs(float(o @ go)) < 0.98 else W.unit(d - go * float(d @ go))
            if float(up @ d) < 0 and j > n / 2:
                up = W.unit(d - go * float(d @ go))
            go = W.unit(go * c + up * z + s * twist)
    w.part = "heart"
    ball(w, foot - d * r * 0.35, r * 0.42, d, heart, max(16, r * 0.24), 12)


BIG = ((0.60, 0.04, 92, 430, JADE, GOLD), (2.52, 0.02, 96, 450, RUBY, GOLD), (3.45, 0.20, 88, 400, GOLD, JADE), (4.25, -0.18, 92, 430, JADE, RUBY), (5.05, 0.20, 88, 420, GOLD, JADE), (5.80, -0.16, 88, 400, RUBY, GOLD),
       (1.35, 0.80, 80, 360, RUBY, GOLD), (3.90, 0.92, 80, 360, GOLD, RUBY), (1.60, -0.86, 84, 340, GOLD, JADE), (4.60, -0.92, 84, 350, RUBY, JADE), (0.10, 0.74, 70, 320, GOLD, JADE), (2.90, -0.74, 70, 320, JADE, GOLD))


def garden(w):
    """They have done everything right."""
    used = []
    for k, (lo, la, r, long, team, heart) in enumerate(BIG):
        d = at(la, lo)
        flower(w, d, r, long, 8, team, heart, k)
        used.append((d, 0.30))
    n = 0
    for k, d in enumerate(W.fibonacci(90)):
        if d[2] > 0.80 or any(math.acos(float(np.clip(d @ q, -1, 1))) < a + 0.13 for q, a in used):
            continue
        used.append((d, 0.10))
        flower(w, d, 40 + 8 * (k % 3), 150 + 26 * (k % 4), 6, (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, GOLD)[n % 6], (GOLD, RUBY, JADE)[n % 3], k)
        n += 1


def bud(w):
    """It wants to be sure."""
    w.part = "bud"
    for ring, (many, la0, la1, lift, team) in enumerate(((7, -0.30, 1.30, 40, RUBY), (7, -0.75, 0.75, 74, JADE))):
        for k in range(many):
            g = math.tau * (k + 0.5 * ring) / many
            for j in range(11):
                t = (j + 0.5) / 11
                la = la0 + (la1 - la0) * t
                half = (0.31 if ring else 0.42) * math.sin(math.pi * (0.10 + 0.90 * (1 - t) ** 0.8)) ** 0.7
                out = 440 + lift + (90 * max(0, t - 0.72) / 0.28 * (1 if ring else 0.7))
                for e in (-1.5, -0.5, 0.5, 1.5):
                    d = at(la, g + 0.28 * t + half * e * 0.56)
                    wide = half * 0.56 * out * math.cos(la)
                    if wide < 13:
                        continue
                    w.plate(d * (out + 7 * abs(e)), d, W.unit(UP - d * d[1]), (wide * 0.93, 15, (la1 - la0) * out / 11 * 0.92), team)
    w.part = "stalk"
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [-UP * 470 + o * 60, -UP * 570 + o * 120, -UP * 610 + o * 240, -UP * 540 + o * 330], 28, GOLD, 34, lambda t: 1.2 - 0.8 * t)


def bee(w):
    """He is very confused."""
    c = at(0.26, 1.98) * 800
    p, f, u, s = loose(c, UP, W.unit(-X * 0.9 + Z * 0.55))
    w.part = "bee"
    P = [p(-86, -18), p(-50, 0), p(0, 8), p(46, 4)]
    limb(w, P, 50, lambda k, n: GOLD if k % 2 else RUBY, 24, lambda t: 0.45 + 0.62 * math.sin(math.pi * (0.15 + 0.7 * t)))
    ball(w, p(84, 6), 38, UP, GOLD, 22, 12)
    for e in (-1, 1):
        m = W.unit(f * 0.7 + s * 0.65 * e + u * 0.2)
        w.plate(p(84, 6) + m * 52, m, UP, (20, 13, 26), RUBY)
        limb(w, [p(100, 36, 14 * e), p(124, 72, 26 * e), p(150, 78, 34 * e)], 6, RUBY, 20)
        for j, (x, long) in enumerate(((22, 130), (-14, 96))):
            v = W.unit(s * e + u * 0.55 - f * (0.15 + 0.35 * j))
            for i in range(4):
                w.plate(p(x, 50, 18 * e) + v * (22 + long * 0.26 * i), W.unit(u - s * e * 0.55), v, ((34, 48, 50, 34)[i], 10, long * 0.24), JADE)
    w.part = "way"                                              # he has been to nine of them
    pts = [at(0.30 + 0.34 * math.sin(3 * g + 1.1), 1.98 + 0.30 + g) * (800 + 60 * math.sin(4 * g)) for g in np.linspace(0, 3.9, 60)]
    w.rod(pts, 13, 13, 64, GOLD, normal=lambda q: W.unit(q), fill=0.42)


def build(w):
    bud(w)
    bee(w)
    garden(w)
    rock(w, lambda d: abs(float(d @ W.unit(X * 0.3 + Z))) < 0.05 and d[1] > 0.55, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.4 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, -0.46)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bud", "stalk", "bee", "heart", "petal", "way", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1020 + UP * 20, UP * 20, UP, 124),
    "bee": eye(Z * 900 + X * 60 + UP * 140, at(0.24, 1.98) * 800, UP, 92),
    "flower": eye(-X * 60 + Z * 860 + UP * 40, at(0.02, 0.60) * 960, UP, 92),
    "back": eye(X * 700 - Z * 100 + UP * 60, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 460, UP * 800, UP, 112),
}
PARTS = {"nucleus": "Druse", "membrane": "Canopy", "cytoplasm": ("Petal", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "CaveFlower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "Gentian", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "RootCurtain", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.3},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Hummingbird", "element": "Time", "count": 4},
    {"species": "Olm", "element": "Charge", "count": 3},
    {"species": "Grasshopper", "element": "Space", "count": 4},
    {"species": "Scutiger", "element": "Mass", "count": 2},
]
HIVES = []
