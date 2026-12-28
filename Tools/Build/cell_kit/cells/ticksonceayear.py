"""A clock inside a mountain, which is in no hurry at all."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "ticksonceayear"
SEED = 4397
NAME = "It Ticks Once a Year"
DESCRIPTION = "They wanted to make a clock that would go for ten thousand years. So they needed somewhere quiet, and they hollowed out a mountain. It is as tall as a church. It ticks once a year. There is another hand that goes round once in a hundred years, and a cuckoo that comes out once in a thousand, and nobody who built it is ever going to see the cuckoo, and they built it a very good cuckoo. If you climb all of the stairs you can push the big wheel round, and it will ring the bells for you, and it will never ring them in the same order twice, not for the whole ten thousand years. If nobody comes, it does not mind. It keeps the time to itself, and it waits until somebody asks. The core is the face. It has got the stars on it, because there might not be any numbers by then. It says that it is still quite early."
ORIGIN = {
    "maker": "a mountain, some very good steel and a long view",
    "today": "if you build a thing that you will never see finished then build the cuckoo properly",
    "needs": "a tall shaft in the rock with one great clock standing in it, stacks of slow toothed wheels on shafts above and below, a dial as big as a house with rings of stars and a sun and a moon on it and two hands, ten bells hanging in a ring with their hammers up, a stone stair winding round the wall from the bottom to a round window of daylight at the top, four people leaning on a long bar, a weight on a chain, and a small door with a cuckoo behind it",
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


def dial(w):
    """It says that it is still quite early."""
    s = np.cross(UP, FACE)
    w.part = "dial"
    rows = 27
    for i in range(rows):
        th = math.pi * (i + 0.5) / rows
        n = max(4, int(math.tau * math.sin(th) * 497 / 62))
        if i in (3, 4, 9, 10):
            continue
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = s * math.cos(g) + UP * math.sin(g)
            d = FACE * math.cos(th) + o * math.sin(th)
            t = {5: GOLD, 8: GOLD, 11: RUBY, 2: RUBY}.get(i, W.BLUE if i < 11 else (JADE if i % 3 == 0 else W.BLUE))
            w.plate(d * 497, d, W.unit(np.cross(d, o)), (54, 15, math.tau * math.sin(th) * 497 / n * 0.92), t)
    w.part = "star"
    for ring_, (th, m, k) in enumerate(((0.44, 9, 0.75), (1.11, 20, 1.0))):
        for q in range(m):
            g = math.tau * q / m
            o = s * math.cos(g) + UP * math.sin(g)
            d = FACE * math.cos(th) + o * math.sin(th)
            a, b = np.cross(d, o), None
            a = W.unit(a)
            b = np.cross(d, a)
            for j in range(4):
                h = math.pi * j / 4
                v = a * math.cos(h) + b * math.sin(h)
                w.plate(d * (506 + 9 * j), d, v, (12 * k, 8, (62 if j % 2 == 0 else 38) * k), GOLD if q % 3 else JADE)
    for th, g, R, t in ((0.78, 0.9, 62, GOLD), (0.78, 3.9, 50, JADE)):  # a sun and a moon
        o = s * math.cos(g) + UP * math.sin(g)
        d = FACE * math.cos(th) + o * math.sin(th)
        w.part = "sun"
        for j, f in enumerate((1.0, 0.6, 0.25)):
            w.ring(d * (516 + 6 * j), d, R * f, 24, R * 0.33, max(6, int(R * f / 4.5)), t)
        a, b = W.tangent_pair(d)
        for q in range(12 if t == GOLD else 0):
            h = math.tau * q / 12
            v = a * math.cos(h) + b * math.sin(h)
            w.plate(d * 518 + v * 92, d, v, (15, 10, 34), GOLD)
    w.part = "hand"
    for g, L, wide, t, lift in ((2.15, 0.98, 40, RUBY, 548), (0.75, 0.62, 52, JADE, 572)):
        pts = [spot(FACE, x * math.cos(g), x * math.sin(g), lift)[0] for x in np.linspace(-0.14, L, 11)]
        w.rod(pts, wide, 15, 56, t, normal=lambda c: W.unit(c), taper=lambda q: 1.2 - 0.75 * q)
    for j, R in enumerate((44, 20)):
        w.ring(FACE * (594 + 8 * j), FACE, R, 28, 19, max(6, int(R / 4)), GOLD)


def gear(w, c, n, R, t, t2, teeth=None, spokes=5, phase=0.0, thick=46):
    a, b = W.tangent_pair(n)
    m = teeth or max(12, int(math.tau * R / 58))
    w.part = "gear"
    w.ring(c, n, R, thick, 34, max(10, int(R * math.tau / 62)), t)
    w.ring(c, n, 44, thick + 14, 24, 9, t2)
    for k in range(spokes):
        g = math.tau * k / spokes + phase
        o = a * math.cos(g) + b * math.sin(g)
        w.rod([c + o * 62, c + o * (R - 24)], 34, thick * 0.5, 62, t2, normal=n, taper=lambda q: 1.15 - 0.3 * q)
    w.part = "tooth"
    for k in range(m):
        g = math.tau * k / m + phase
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(c + o * (R + 36), np.cross(n, o), o, (thick * 0.9, 27, 34), t)


def works(w):
    tilt = lambda x, z: W.unit(UP + X * x + Z * z)
    for c, n, R, t, t2, ph in (
            ((0, 640, -40), tilt(0, 0), 330, RUBY, GOLD, 0.0), ((470, 560, -210), tilt(0.02, 0), 170, GOLD, JADE, 0.1), ((-430, 700, 60), tilt(0, 0), 165, JADE, RUBY, 0.2),
            ((0, 790, -20), tilt(0, 0), 215, GOLD, RUBY, 0.3), ((250, 850, 180), tilt(0, 0), 120, JADE, GOLD, 0.0),
            ((0, -640, -40), tilt(0, 0), 350, JADE, GOLD, 0.0), ((-480, -600, 230), tilt(0, 0), 185, RUBY, GOLD, 0.15), ((490, -690, -120), tilt(0, 0), 175, GOLD, RUBY, 0.2),
            ((0, -790, 30), tilt(0, 0), 235, RUBY, JADE, 0.1), ((700, -60, -330), W.unit(np.array([0.9, 0.1, -0.35])), 210, RUBY, GOLD, 0.0), ((-700, 40, -330), W.unit(np.array([-0.9, -0.1, -0.35])), 210, GOLD, JADE, 0.1),
            ((0, 100, -770), Z, 260, JADE, RUBY, 0.0)):
        gear(w, np.array(c, float), n, R, t, t2, phase=ph)
    w.part = "shaft"
    for y0, y1 in ((520, 960), (-520, -960)):
        w.rod([np.array([0, y0, -30.0]), np.array([0, y1, -30.0])], 38, 38, 52, W.BLUE, normal=X)
    w.part = "chain"
    A = np.array([-430.0, 640, 60])
    for q in range(20):
        c = A - UP * 41 * q
        if np.linalg.norm(c) > 560:
            w.ring(c, X if q % 2 else Z, 15, 9, 9, 7, GOLD)
    w.part = "weight"
    for q in range(4):
        w.ring(A - UP * (850 + 42 * q), UP, 64, 38, 20, 14, RUBY if q % 2 else GOLD)


def bells(w):
    """Never in the same order twice."""
    for i in range(10):
        a = math.tau * (i + 0.5) / 10 + 0.1
        y = 365 + 24 * math.sin(3 * a)
        if abs(math.cos(a)) < 0.30 and math.sin(a) > 0:
            y += 90
        c = on_(a, y, 770)
        k = 0.85 + 0.07 * (i % 5)
        w.part = "bell"
        for q, (R, h) in enumerate(((30, 118), (46, 90), (54, 58), (64, 26), (86, -2))):
            w.ring(c + UP * h * k, UP, R * k, 31 * k, 12, max(9, int(R * k / 5.2)), GOLD if q != 3 else RUBY)
        w.part = "clapper"
        w.rod([c + UP * 40, c - UP * 34 * k], 9, 9, 36, W.BLUE, normal=X)
        ball(w, c - UP * 46 * k, 16, UP, RUBY, 16, 8)
        o = np.cross(UP, on_(a, 0, 1))
        w.part = "hammer"
        w.rod([c + o * 190 * k + UP * 100, c + o * 150 * k + UP * 40], 11, 11, 36, W.BLUE, normal=on_(a, 0, 1))
        w.plate(c + o * 138 * k + UP * 26, UP, o, (34, 34, 48), JADE)


def stairs(w):
    w.part = "stair"
    n = 190
    for i in range(n):
        t = i / n
        a = 2.3 + 2.55 * math.tau * t
        y = -900 + 1790 * t
        R = math.sqrt(1092 ** 2 - y * y) - 36
        if math.sin(a) > 0.93 and abs(y) < 300:
            continue
        w.plate(on_(a, y, R), UP, on_(a, 0, 1), (max(22, 2.55 * math.tau * R / n * 0.9), 20, 74), (W.BLUE, W.BLUE, JADE)[i % 3])
    w.part = "window"
    for q in range(3):
        w.ring(UP * (1010 - 34 * q), UP, 150 + 26 * q, 24, 24, 20, GOLD if q % 2 == 0 else RUBY)
    c = np.array([-560.0, -330, 640])                                # leaning on a long bar
    w.part = "stair"
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 12:
                w.plate(c + X * 62 * i + Z * 62 * j - UP * 14, UP, X, (58, 20, 58), W.BLUE)
    w.part = "capstan"
    w.rod([c, c + UP * 130], 44, 44, 42, RUBY, normal=X)
    for k in range(4):
        o = on_(math.pi / 2 * k + 0.4, 0, 1)
        w.rod([c + o * 34 + UP * 92, c + o * 184 + UP * 92], 17, 17, 50, GOLD, normal=UP)
        person(w, c + o * 140 - np.cross(UP, o) * 52, UP, np.cross(UP, o), (JADE, RUBY, GOLD, JADE)[k], k=1.45, arms=((1.2, 0.1), (1.2, 0.1)))


def cuckoo(w):
    """They built it a very good cuckoo."""
    c = np.array([520.0, 80.0, 660.0])
    f = W.unit(np.array([-0.25, 0, 0.95]))
    s = np.cross(UP, f)
    w.part = "hutch"
    for x in range(-1, 2):
        for y in range(-1, 2):
            w.plate(c + s * 62 * x + UP * 62 * y - f * 58, f, UP, (58, 12, 58), W.BLUE)
    for e in (-1, 1):
        w.rod([c + s * 98 * e - UP * 98, c + s * 98 * e + UP * 98], 24, 40, 48, RUBY, normal=f)
        w.plate(c + s * 158 * e, W.unit(f + s * 0.4 * e), UP, (76, 12, 150), JADE)
        w.rod([c + UP * 190, c + s * 140 * e + UP * 96], 30, 54, 50, GOLD, normal=f)
    w.rod([c - s * 98 - UP * 104, c + s * 98 - UP * 104], 24, 40, 48, RUBY, normal=f)
    w.part = "cuckoo"
    b = c + f * 30 - UP * 20
    limb(w, [b - f * 60, b, b + f * 40], 34, JADE, 26, taper=lambda t: 0.7 + 0.5 * t)
    ball(w, b + f * 62 + UP * 40, 26, UP, JADE, 21, 9)
    for e in (-1, 1):
        w.rod([b + f * 84 + UP * (42 + 5 * e), b + f * 124 + UP * (42 + 16 * e)], 15, 9, 24, GOLD, normal=UP, taper=lambda t: 1.2 - 0.8 * t)
        w.ring(b + f * 78 + UP * 50 + s * 20 * e, W.unit(s * e + f * 0.4), 8, 9, 6, 6, RUBY)


def build(w):
    dial(w)
    works(w)
    cuckoo(w)
    bells(w)
    stairs(w)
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
    Q.first(w, "dial", "star", "sun", "hand", "gear", "tooth", "chain", "weight", "bell", "clapper", "hammer", "window", "capstan", "hutch", "cuckoo")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Contraption", "cytoplasm": ("Horology", "whorl"), "sky": "Edge"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Silkmoth", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Chelifer", "element": "Space", "count": 4},
]
HIVES = []
