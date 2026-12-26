"""Fifty thousand years under one dry rock, and a family that has always gone in the same place."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "allinthelavatory"
SEED = 4357
NAME = "It Is All in the Lavatory"
DESCRIPTION = "Hyraxes are about as big as a rabbit, and look like one that has had some bad news. Their nearest relation is the elephant. They live under a dry overhang, and they are very clean, and they all use the same corner. They have always used the same corner. Their grandmothers did. It dries as hard as glass, and it is brown and gold, and it goes up a very little every year, and at the bottom of it is fifty thousand years ago. Everything that blew in has stuck. There is pollen in there, and there are bits of rain. A lady comes with a drill and takes out a long thin stripe of it, and she can tell you what the weather was like on any day you want. She is extremely happy. The core is the grandmother. She has been told that it is very important to science. She would like somebody to knock first."
ORIGIN = {
    "maker": "a dry rock, a tidy family and a very long time",
    "today": "if everybody always does the same thing in the same place then it will turn into a book",
    "needs": "a wide dry overhang with shining amber shelves pouring down the walls all round in thick folded tongues, each made of hundreds of thin stripes in gold and violet and green, furry round hyraxes sitting in rows along the edges in the sun looking cross, a scientist up a ladder with a drill and a long striped core of it laid out beside her, small flags with numbers on, blown grass, and one enormous grandmother in the middle with small round ears and two front teeth",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def granny(w):
    """She would like somebody to knock first."""
    s = np.cross(UP, FACE)
    r = np.random.default_rng(3)
    w.part = "coat"
    for i in range(1150):
        y0 = 1 - 2 * (i + 0.5) / 1150
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y0 * y0) * math.cos(g), y0, math.sqrt(1 - y0 * y0) * math.sin(g)])
        x, y = d @ s, d @ UP
        if d @ FACE > 0.3:
            if min(math.hypot((x - 0.31 * e), (y - 0.13) * 1.15) for e in (-1, 1)) < 0.165:
                continue
            if math.hypot(x * 1.0, (y + 0.23) * 1.05) < 0.27:
                continue
        away = d - FACE * (d @ FACE)
        along = W.unit(away - d * (away @ d) + 1e-3 * UP)
        pale = d @ FACE > 0.3 and min(abs(math.hypot((x - 0.31 * e), (y - 0.13) * 1.15) - 0.22) for e in (-1, 1)) < 0.055 and y > 0.12
        w.plate(d * (500 + r.uniform(-4, 14)), W.unit(d - along * 0.20), along, (30, 13, 56), GOLD if pale else RUBY if i % 6 else GOLD)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.13, ((62, 20, GOLD), (40, 26, JADE), (13, 20, RUBY)), lift=502)
        arc(w, FACE, UP, [(0.13 * e, 0.27), (0.24 * e, 0.36), (0.38 * e, 0.385), (0.49 * e, 0.33)], 28, 26, GOLD, lift=516)
    w.part = "snout"
    c, n = spot(FACE, 0, -0.21, 500)
    ball(w, c, 118, n, GOLD, 34, 14, skip=lambda o: o @ n < 0.0)
    for q, wide in enumerate((88, 60, 26)):
        w.plate(c + n * (134 - 5 * q) + UP * (44 - 22 * q), W.unit(n + UP * 0.3), s, (20, 22, wide), RUBY)
    for e in (-1, 1):
        w.rod([c + n * 138 - UP * 22, c + n * 132 - UP * 56 + s * 26 * e, c + n * 112 - UP * 70 + s * 62 * e, c + n * 92 - UP * 60 + s * 92 * e], 13, 13, 32, RUBY, normal=n)
        w.part = "tooth"
        w.rod([c + n * 118 - UP * 78 + s * 16 * e, c + n * 122 - UP * 134 + s * 14 * e], 23, 13, 30, W.BLUE, normal=n, taper=lambda t: 1.1 - 0.4 * t)
        w.part = "whisker"
        for q in range(5):
            a = c + n * 92 + s * 84 * e - UP * (16 * q - 26)
            w.rod([a, a + s * 120 * e + n * 40 - UP * (18 * q - 20), a + s * 236 * e + n * 40 - UP * (44 * q - 14)], 7, 7, 52, W.BLUE, normal=n)
        w.part = "snout"
    w.part = "ear"
    for e in (-1, 1):
        o = W.unit(UP * 0.70 + s * 0.70 * e + FACE * 0.1)
        for R, t in ((78, RUBY), (50, GOLD), (24, RUBY)):
            w.ring(o * 545, W.unit(FACE + s * 0.35 * e), R, 26, 22, max(7, int(R / 5)), t)


def hyrax(w, c, up, f, k, t):
    p, f, u, s = loose(c, up, f)
    w.part = "hyrax"
    ball(w, p(-10 * k, 34 * k), 38 * k, u, t, 27 * k, 11, tall=0.95)
    ball(w, p(30 * k, 62 * k), 25 * k, u, t, 22 * k, 9)
    for e in (-1, 1):
        w.plate(p(50 * k, 70 * k, 13 * k * e), W.unit(f + s * 0.5 * e), u, (10 * k, 9, 12 * k), JADE if t != JADE else RUBY)
        w.ring(p(22 * k, 88 * k, 17 * k * e), f, 9 * k, 8, 6, 6, GOLD if t != GOLD else RUBY)
    w.plate(p(58 * k, 57 * k), f, s, (11 * k, 10, 15 * k), GOLD if t != GOLD else RUBY)


SHELF = [(at(la, a), wide, long) for la, a, wide, long in (
    (0.42, 0.28, 0.40, 1.0), (0.42, 2.86, 0.40, 1.0), (0.10, 3.75, 0.44, 1.1), (0.34, 4.70, 0.42, 1.15), (0.06, 5.62, 0.44, 1.0),
    (-0.42, 0.55, 0.30, 0.6), (-0.46, 2.50, 0.32, 0.6), (-0.50, 4.25, 0.36, 0.6), (-0.52, 5.2, 0.34, 0.6))]


def lavatory(w):
    """It goes up a very little every year."""
    r = np.random.default_rng(17)
    order = (GOLD, GOLD, RUBY, GOLD, JADE, GOLD, RUBY, RUBY, GOLD, W.BLUE, GOLD, JADE)
    for j, (d0, wide, long) in enumerate(SHELF):
        a0 = math.atan2(d0[2], d0[0])
        y0 = d0[1] * 1080
        n = 13
        for i in range(n):                                           # the stripes, from the top down
            t = i / (n - 1)
            y = y0 + 120 - 330 * long * t
            out = 34 + 165 * math.sin(math.pi * min(1, 0.22 + 0.78 * t)) ** 0.8
            m = 15
            for q in range(m):
                u = (q - (m - 1) / 2) / (m / 2)
                lobes = 0.72 + 0.28 * abs(math.cos(2.4 * math.pi * u + 0.6 * j))
                edge = math.sqrt(max(0.05, 1 - u * u * (1 - 0.15 * t)))
                a = a0 + wide * u * (1 - 0.30 * t)
                R = math.sqrt(max(0, 1092 ** 2 - y * y)) - out * lobes * edge
                c = on_(a, y, R)
                if (q * 5 + i * 3 + j) % 19 == 0:
                    continue
                o = on_(a, 0, 1)
                w.part = "amber"
                w.plate(c, W.unit(-o + UP * (0.45 - 0.9 * t)), np.cross(UP, o), (23 * long + 1, 34, R * wide * 2 / m * 0.90), order[(i + j) % 12])
        top = y0 + 150
        m = (4, 4, 4, 5, 4, 0, 0, 3, 3)[j]
        for q in range(m):
            u = (q - (m - 1) / 2) * 0.42
            a = a0 + wide * u
            R = math.sqrt(1092 ** 2 - top * top) - 72
            o = on_(a, 0, 1)
            hyrax(w, on_(a, top - 8, R), UP, -o + np.cross(UP, o) * r.normal(0, 0.4), 1.25, (RUBY, JADE, RUBY, GOLD)[(q + j) % 4])


def lady(w):
    """She is extremely happy."""
    a = 0.60
    g = on_(a, -560, 760)
    o = on_(a, 0, 1)
    s = np.cross(UP, o)
    w.part = "ladder"
    A, B = g, on_(a - 0.10, 240, 900)
    for e in (-1, 1):
        w.rod([A + s * 40 * e, B + s * 40 * e], 13, 13, 60, W.BLUE, normal=o)
    for i in range(1, 17):
        c = A + (B - A) * i / 17
        w.plate(c, UP, s, (11, 11, 66), GOLD)
    c = A + (B - A) * 0.80
    person(w, c - o * 34, UP, W.unit(o + UP * 0.1), JADE, k=1.6, arms=((1.5, 0.9), (1.5, 0.6)))
    w.part = "hat"
    w.ring(c - o * 34 + UP * 150, UP, 30, 8, 22, 12, GOLD)
    w.part = "drill"
    w.rod([c + o * 30 + UP * 120, c + o * 128 + UP * 130], 14, 14, 34, RUBY, normal=UP)
    w.part = "long"                                                  # and a long thin stripe of it
    for q in range(2):
        for i in range(26):
            t = (i - 12.5) * 27
            c = on_(a + 0.02, -520 + 84 * q, 700) + s * t + UP * (0.10 * t)
            if np.linalg.norm(c) < 1080:
                w.ring(c, W.unit(s + UP * 0.10), 23, 23, 11, 7, (GOLD, RUBY, GOLD, JADE, GOLD, W.BLUE, RUBY)[(i + 3 * q) % 7])
        for e in (-1, 1):
            w.rod([on_(a + 0.02, -548 + 84 * q, 700) + s * 250 * e, on_(a + 0.02, -640, 700) + s * 250 * e], 13, 13, 40, W.BLUE, normal=o)


def flags(w):
    w.part = "flag"
    for j, (d0, wide, long) in enumerate(SHELF):
        for q in range(3):
            y = d0[1] * 1080 + 60 - 100 * long * q
            a = math.atan2(d0[2], d0[0]) + wide * 0.62 * (-1) ** q * 0.5
            o = on_(a, 0, 1)
            c = on_(a, y, math.sqrt(1092 ** 2 - y * y) - 235)
            w.rod([c + o * 40, c], 6, 6, 40, W.BLUE, normal=UP)
            w.plate(c - UP * 14, -o, UP, (34, 6, 24), JADE if q % 2 else GOLD)


def grass(w):
    w.part = "straw"
    r = np.random.default_rng(5)
    for i in range(130):
        a, R = 2.39996 * i, 880 * math.sqrt((i + 0.5) / 130)
        y = -math.sqrt(1092 ** 2 - R * R)
        c = on_(a, y, R)
        L = r.uniform(70, 150)
        w.rod([c, c + UP * L * 0.6 + X * 14, c + UP * L + X * 0.4 * L], 13, 6, L * 0.48, JADE if i % 4 else GOLD, normal=Z, taper=lambda t: 1.2 - 0.9 * t)


def build(w):
    granny(w)
    lady(w)
    lavatory(w)
    flags(w)
    grass(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coat", "eye", "snout", "tooth", "ear", "amber", "hyrax", "long", "flag", "straw", "hat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Wicker", "cytoplasm": ("Samara", "streams"), "sky": "River"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hopper", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Dungbeetle", "element": "Charge", "count": 4},
    {"species": "Kestrel", "element": "Space", "count": 4},
]
HIVES = []
