"""A whole city cut out of soft rock, underground, with one person at home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, turned

KEY = "elevenfloors"
SEED = 1723
NAME = "Eleven Floors Down"
DESCRIPTION = "There was going to be a war, so they went downstairs. They took the sheep. They cut a kitchen, and a chapel, and a school, and a place to keep the wine, and stairs that only one can come down at a time, and round stone doors that you roll shut from the inside. Then there was another war. In the end there was room for twenty thousand of them, eleven floors down, with a well in the middle and a shaft to breathe by. One day it was quiet up there, and it went on being quiet, and they went home. Somebody found it by knocking down the wall of a cellar, looking for a hen. The core is the well. There is one light on. She says that she knows it is all over. She only likes the kitchen."
ORIGIN = {
    "maker": "soft rock, bad news, and good neighbours",
    "today": "a crowd of cells can hollow out a place to be safe in, and share the one supply",
    "needs": "rooms cut one over another in dark rock with stairs between them, round doors, and one lit window",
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

ROOMS = [(0.52, 0.10, RUBY, "kitchen"), (2.62, 0.06, JADE, "school"), (3.55, 0.28, GOLD, "sheep"), (4.35, -0.14, JADE, "wine"), (5.10, 0.26, RUBY, "beds"), (5.85, -0.16, GOLD, "chapel"),
         (1.10, 0.74, GOLD, "beds"), (2.70, 0.80, RUBY, "wine"), (4.55, 0.82, JADE, "sheep"), (0.55, -0.62, JADE, "wine"), (2.50, -0.64, GOLD, "beds"), (3.75, -0.72, RUBY, "sheep"), (5.20, -0.70, JADE, "beds")]


def room_(w, lo, la, team, use, k):
    """Cut with a small pick, and lived in."""
    d = at(la, lo)
    c = d * 880
    o = W.unit(W.unit(d - UP * float(d @ UP)) - Z * (0.75 if d[2] > 0 else -0.1))      # turned a little, to face whoever comes in
    w = Big(w, c, 1.22)
    s = np.cross(UP, o)
    p = lambda x, y, z=0.0: c + s * x + UP * y - o * z          # noqa: E731
    w.part = "cut"                                              # a barrel roof, and a floor
    for j in range(4):
        z = -78 + 56 * j
        for i in range(11):
            g = math.pi * (i + 0.5) / 11
            n = s * math.cos(g) + UP * math.sin(g)
            if j == 3 or (i + j) % 5 != 2:
                w.plate(p(0, 10, z) + n * 168, n, o, (46, 18 if j < 3 else 34, 52), team)
        for i in range(-3, 4):
            w.plate(p(48 * i, -96, z), UP, o, (45, 20, 52), team if (i + j) % 2 else W.BLUE)
        for e in (-1, 1):
            for y in (-70, -24):
                w.plate(p(168 * e, y, z), s * e, UP, (52, 18 if j < 3 else 34, 43), team)
    w.part = "door"                                             # that you roll shut from the inside
    q = p(238, -44, 70)
    for r, many in ((24, 5), (62, 11)):
        for i in range(many):
            g = math.tau * i / many
            v = s * math.cos(g) + UP * math.sin(g)
            w.plate(q + v * r, o, v, (math.tau * r / many * 0.9, 34, 34), (GOLD if team != GOLD else JADE) if r == 62 else W.BLUE)
    w.part = "home"
    if use == "kitchen":
        turned(w, p(-86, -84, 20), UP, [(0, 62), (50, 58), (92, 34)], lambda t, f: GOLD, course=28, pane=32, thick=12)
        limb(w, [p(-86, 8, 20), p(-86, 60, 20)], 16, GOLD, 24)
        box(w, p(70, -56, 20), s, UP, o, (110, 16, 70), JADE)
        for x in (40, 72, 100):
            ball(w, p(x, -34, 20), 13, UP, GOLD if x != 72 else JADE, 13, 9)
        somebody(w, p(0, -4, 40), -o, JADE, 0.92, (0.0, 0.5), GOLD)
        ball(w, p(10, 118, 30), 24, UP, GOLD, 18, 11)           # there is one light on
    elif use == "school":
        for x in (-90, -30, 30, 90):
            box(w, p(x, -66, 30), s, UP, o, (42, 34, 36), GOLD if x % 60 == 30 else RUBY)
        box(w, p(0, 40, -66), s, UP, o, (170, 96, 14), W.BLUE)
        w.plate(p(-34, 46, -50), o, UP, (18, 12, 60), GOLD)
        w.plate(p(34, 46, -50), o, W.unit(UP + s), (18, 12, 60), GOLD)
    elif use == "sheep":
        for i, x in enumerate((-96, -10, 84)):
            ball(w, p(x, -40, 14 + 22 * (i % 2)), 34, UP, W.BLUE, 20, 11)
            ball(w, p(x + 34, -26, 20 + 22 * (i % 2)), 15, UP, RUBY if team != RUBY else JADE, 13, 9)
    elif use == "wine":
        for i, x in enumerate((-104, -36, 36, 104)):
            turned(w, p(x, -86, 14 + 16 * (i % 2)), UP, [(0, 15), (40, 32), (84, 26), (104, 14), (122, 18)], lambda t, f, i=i: (GOLD, RUBY, JADE)[(i + k) % 3], course=24, pane=24, thick=10)
    elif use == "chapel":
        for y, wide in ((-66, 150), (-38, 100)):
            box(w, p(0, y, -20), s, UP, o, (wide, 26, 60), W.BLUE)
        for x in (-46, 0, 46):
            limb(w, [p(x, -20, -20), p(x, 18 + (x == 0) * 24, -20)], 7, JADE, 20)
            ball(w, p(x, 34 + (x == 0) * 24, -20), 10, UP, RUBY, 11, 8)
    else:
        for y in (-62, 22):
            for x in (-74, 74):
                box(w, p(x, y, -10), s, UP, o, (104, 18, 74), JADE if team != JADE else RUBY)
                ball(w, p(x - 34, y + 22, -10), 15, UP, W.BLUE, 14, 9)
    return c, o, s


def stairs(w, places):
    """Only one can come down at a time."""
    w.part = "stair"
    for a, b in ((0, 6), (1, 7), (2, 7), (4, 8), (0, 9), (1, 10), (3, 11), (5, 12), (3, 8)):
        (c0, o0, s0), (c1, o1, s1) = places[a], places[b]
        p0 = c0 + (UP * 290 if c1[1] > c0[1] else -UP * 205)
        p1 = c1 + (UP * 290 if c0[1] > c1[1] else -UP * 205)
        P = W.resample([W.unit(p0 + (p1 - p0) * t) * (930 + 40 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], 44)
        for i, (x, y) in enumerate(zip(P, P[1:])):
            q = (x + y) / 2
            o = W.unit(q - UP * q[1])
            w.plate(q, UP, o, (56, 16, 92), GOLD if i % 4 == 0 else W.BLUE)


def well(w):
    """With a bucket."""
    w.part = "well"
    turned(w, UP * 440, UP, [(0, 210), (110, 210)], lambda t, f: W.BLUE if int(f * 5) % 2 else JADE, course=52, pane=66, thick=36)
    for e in (-1, 1):
        limb(w, [UP * 470 + X * 262 * e, UP * 790 + X * 262 * e], 20, RUBY, 36)
    limb(w, [UP * 770 - X * 236, UP * 770 + X * 236], 30, GOLD, 36)
    limb(w, [UP * 740, UP * 640], 8, W.BLUE, 32)
    turned(w, UP * 560, UP, [(0, 40), (70, 56)], lambda t, f: RUBY, course=34, pane=30, thick=12)
    w.part = "shaft"                                            # and one to breathe by
    for y in range(6):
        for k in range(14):
            g = math.tau * (k + 0.5 * (y % 2)) / 14
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(UP * (850 + 52 * y) + o * 170, o, UP, (70, 18, 46), GOLD if y == 0 else W.BLUE)


def build(w):
    well(w)
    places = [room_(w, lo, la, team, use, k) for k, (lo, la, team, use) in enumerate(ROOMS)]
    stairs(w, places)
    rock(w, lambda d: d[1] > 0.975, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d[1] > 0.1 else GOLD if d[1] > -0.4 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.45, -0.36)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "home", "door", "cut", "well", "shaft", "stair", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 20, UP * 30, UP, 124),
    "kitchen": eye(at(0.10, 0.62) * 560 + Z * 330, at(0.10, 0.52) * 930, UP, 92),
    "school": eye(at(0.06, 2.50) * 560 + Z * 330, at(0.06, 2.62) * 930, UP, 92),
    "back": eye(X * 640 - Z * 160 + UP * 60, X * 60 - Z * 900 + UP * 60, UP, 114),
    "up": eye(Z * 760 - UP * 420, UP * 700 - X * 60, UP, 112),
}
PARTS = {"nucleus": "Basalt", "membrane": "CityLights", "cytoplasm": ("Grain", "clumps"), "sky": "Lattice"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "MoleCricket", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Scutiger", "element": "Space", "count": 2},
    {"species": "StarMole", "element": "Mass", "count": 3},
]
HIVES = []
