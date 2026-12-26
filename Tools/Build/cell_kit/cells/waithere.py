"""A labyrinth with a minotaur in it, who has been trying to find the way out for longer than anybody."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "waithere"
SEED = 1213
NAME = "Second Left, Then Left Again"
DESCRIPTION = "The middle of the labyrinth. The core is the minotaur. He has been in here for longer than anybody, and he has not been trying to catch people. He has been trying to ask them. They come round the corner and see him, and they are off, and he goes after them, calling, because they look as if they know where they are going. He has a map. It says you are here. It has always said that. This one has left a piece of red wool, all the way along the floor and round every corner, and he has picked it up, because it was a trip hazard, and wound it into a neat ball. He is on his way to give it back."
ORIGIN = {
    "maker": "an architect who had been told that money was no object",
    "today": "a cell keeps something in the middle and does not say why; nor did they",
    "needs": "walls that turn, a red line that knows the way, and one big worried face",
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

FACE = W.unit(Z + UP * 0.08)


def bull(w):
    """Excuse me."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.42 + UP * 0.32)
        c = n * 484
        for j, (r, team) in enumerate(((26, RUBY), (66, W.BLUE), (100, RUBY))):
            many = (5, 13, 19)[j]
            for k in range(many):
                g = math.tau * k / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (24 - 7 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 32), team)
        w.rod([spot(FACE, e * x, y, 514)[0] for x, y in ((0.16, 0.56), (0.34, 0.50), (0.54, 0.36))], 36, 26, 44, RUBY, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "muzzle"
    a, b = spot(FACE, 0, -0.16, 450)[0], FACE * 610 - UP * 130
    limb(w, [a, b], 116, W.BLUE, 42, lambda t: 1.12 - 0.12 * t)
    m = W.unit(b - a)
    ball(w, b, 114, m, W.BLUE, 42, 22, skip=lambda q: q @ m < 0.05)
    w.part = "nostril"
    for e in (-1, 1):
        ball(w, b + m * 104 + side * 54 * e + UP * 22, 36, m, RUBY, 23, 16)
    w.ring(b + m * 122 - UP * 50, W.unit(UP * 0.45 + m), 52, 22, 20, 15, JADE, fill=0.94)
    w.part = "horn"
    for e in (-1, 1):
        s = W.unit(side * e * 0.72 + UP * 0.70 + FACE * 0.18) * 490
        limb(w, [s, s + side * e * 200 + UP * 30 + FACE * 60, s + side * e * 330 + UP * 170 + FACE * 120, s + side * e * 330 + UP * 330 + FACE * 140], 60, JADE, 38, lambda t: 1.1 - 0.95 * t)
        s = W.unit(side * e * 0.95 + UP * 0.30) * 486
        o = W.unit(side * e - UP * 0.25)
        t = W.unit(np.cross(FACE, o))
        for j in range(4):
            h = 78 * math.sin(math.pi * (j + 1) / 5.4)
            for x in (-1, 1):
                w.plate(s + o * (24 + 46 * j) + t * h * 0.5 * x, W.unit(FACE - t * x * 0.3), o, (h * 0.92, 20, 43), RUBY)
    w.part = "curl"
    for k in range(-3, 4):
        for j in range(2):
            q, m = spot(FACE, 0.13 * k, 0.66 - 0.10 * j - 0.02 * abs(k), 500)
            ball(w, q, 28, m, RUBY, 20, 12)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.94 - UP * 0.34 + FACE * 0.05) * 500
        q = side * e * 670 - UP * 330 + FACE * 260
        h = side * e * 260 - UP * 440 + FACE * 620
        limb(w, [s, q, h], 58, GOLD, 42, lambda t: 1.15 - 0.4 * t)
        ball(w, h - side * e * 14, 50, UP, GOLD, 26, 13)
    c = FACE * 660 - UP * 420                                   # nearly all of it
    w.part = "wool"
    for t in range(5):
        ax = W.unit(np.array([math.sin(2.4 * t), math.cos(1.7 * t), math.sin(1.1 * t + 1)]))
        w.ring(c, ax, 116 - 9 * t, 22, 21, int((116 - 9 * t) / 3.4), RUBY, fill=0.93)


WAY = [(0.95, 1.62), (0.95, 2.35), (0.72, 2.35), (0.72, 3.3), (0.42, 3.3), (0.42, 4.5), (0.12, 4.5), (0.12, 5.6), (-0.18, 5.6), (-0.18, 6.9), (0.12, 6.9), (0.12, 7.3)]


def maze(w):
    """Money was no object."""
    rng = np.random.default_rng(7)
    LA = [-1.02 + 0.30 * k for k in range(8)]
    w.part = "hedge"
    H = 150
    for i, la in enumerate(LA):
        r = 1000 * math.cos(la)
        many = max(6, int(round(math.tau * r / 104)))
        gap = {int(many * g) for g in rng.random(3 + i % 2)}
        for k in range(many):
            if k in gap or (k + 1) % many in gap:
                continue
            lo = math.tau * (k + 0.5) / many
            d = at(la, lo)
            if d @ Z > 0.965 - 0.0 * i:
                continue
            east = W.unit(np.cross(UP, d))
            up = np.cross(d, east)
            for h in (0, 1):
                w.plate(d * (1030 - 74 * h), up, east, (70, 22, math.tau * r / many * 0.95), JADE if h else W.BLUE)
    for i in range(len(LA) - 1):
        la = (LA[i] + LA[i + 1]) / 2
        r = 1000 * math.cos(la)
        many = max(5, int(r / 150))
        for k in range(many):
            lo = math.tau * (k + 0.3 + 0.5 * rng.random()) / many
            d = at(la, lo)
            if d @ Z > 0.94:
                continue
            east = W.unit(np.cross(UP, d))
            up = np.cross(d, east)
            for h in (0, 1):
                for j in (-1, 0, 1):
                    q = W.unit(d + up * 0.085 * j)
                    w.plate(q * (1030 - 74 * h), east, up, (70, 22, 80), RUBY if h and k % 3 == 0 else W.BLUE)


def thread(w):
    """And round every corner."""
    w.part = "thread"
    for (a0, o0), (a1, o1) in zip(WAY, WAY[1:]):
        n = max(2, int(max(abs(a1 - a0), abs(o1 - o0) * math.cos(a0)) * 1000 / 52))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            p0, p1 = at(a0 + 0.13 + (a1 - a0) * t0, o0 + (o1 - o0) * t0) * 925, at(a0 + 0.13 + (a1 - a0) * t1, o0 + (o1 - o0) * t1) * 925
            w.plate((p0 + p1) / 2, W.unit(p0 + p1), p1 - p0, (36, 16, float(np.linalg.norm(p1 - p0)) * 0.93), RUBY)


def runner(w, c, look, team, arms):
    """They look as if they know where they are going."""
    p, f, u, s = loose(c, UP + W.unit(look) * 0.25, look)
    b = Big(w, c, 1.7)
    w.part = "runner"
    limb(b, [p(0, 0), p(10, 34), p(16, 62)], 22, team, 15, lambda t: 1.2 - 0.3 * t)
    for k in range(10):
        g = math.tau * k / 10
        o = f * math.cos(g) + s * math.sin(g)
        b.plate(p(0, -12) + o * 27 * 1.7, W.unit(o + u * 0.5), np.cross(u, o), (24, 8, 15), team)
    ball(b, p(22, 88), 20, u, GOLD, 12, 9)
    b.rod([p(8 - 0, 104, -14), p(0, 110), p(8, 104, 14)], 16, 12, 15, JADE if team != JADE else RUBY, normal=u, fill=0.94)
    for e in (-1, 1):
        limb(b, [p(0, -20, 12 * e), p(34 * e, -46, 12 * e), p(14 * e - 30, -78, 12 * e)], 9, GOLD, 16)
        limb(b, [p(14, 54, 22 * e), p(14 + 24 * e, 70 if arms else 34, 36 * e), p(40 + 22 * e, 104 if arms else 44, 30 * e)], 8, GOLD, 16)


def build(w):
    bull(w)
    runner(w, X * 660 + Z * 420 - UP * 260, W.unit(X * 0.5 - Z), JADE, True)
    runner(w, -X * 690 + Z * 330 + UP * 60, W.unit(-X * 0.4 - Z), RUBY, True)
    runner(w, -X * 280 - Z * 760 + UP * 60, W.unit(X), GOLD, False)
    w.part = "map"
    A = ("GGGGGGGGGGG", "GBBBBBBBBBG", "GBJJJJJJJBG", "GBJBBBBBJBG", "GBJBJJJBJBG", "GBJBJRJBJBG", "GBJBJBJBJBG", "GBJBBBJBBBG", "GBJJJJJJJBG", "GBBBBBBBBBG", "GGGGGGGGGGG")
    mosaic(w, on_wall(at(0.05, 0.50), 900, W.unit(UP + X * 0.10)), A, 34, TEAM, thick=16, fill=0.94)
    thread(w)
    maze(w)
    wall(w, team=lambda d: W.BLUE, hole=lambda d: d @ at(1.12, 1.62) > 0.985)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.25 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.27, -0.57)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nostril", "muzzle", "horn", "curl", "arm", "wool", "runner", "map", "thread", "hedge")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 + X * 170 + UP * 130, UP * 0, UP, 112),
    "bull": eye(FACE * 900 - X * 60, UP * -20, UP, 100),
    "runner": eye(-X * 40 + Z * 820 - UP * 60, X * 700 + Z * 330 - UP * 240, UP, 100),
    "maze": eye(-X * 560 - Z * 330 + UP * 130, -X * 200 - Z * 1000 + UP * 200, UP, 108),
    "map": eye(X * 260 + Z * 760 + UP * 60, at(0.05, 0.50) * 900, UP, 96),
    "back": eye(-Z * 780 + X * 330 + UP * 90, UP * 20, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Labyrinths", "cytoplasm": ("Dust", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Monitor", "element": "Charge", "count": 4},
    {"species": "Trapdoor", "element": "Space", "count": 4},
    {"species": "Cobra", "element": "Mass", "count": 2},
]
HIVES = []
