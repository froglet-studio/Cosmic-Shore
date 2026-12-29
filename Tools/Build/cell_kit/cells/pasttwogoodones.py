"""A flint mine in white chalk, dug by people whose only tool was a deer's horn."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "pasttwogoodones"
SEED = 3469
NAME = "They Went Past Two Good Ones"
DESCRIPTION = "They were standing on it. It was all white under the grass, and in the white there was a line of black, good hard black stone. You could make an axe out of it that would last your whole life. So they dug a hole, with the horn off a deer, and they came to the black line. And one of them said, there will be a better one under that. How she knew nobody can say. They went right through it and left it there. It was three weeks, with ladders. They came to another black line, and it was lovely. And she said, no. The core is the one at the bottom. It is as shiny as a wet seal, and it went off like a bell when they knocked. They cut little rooms out from it, all round, on their knees. They left all of the horns there when they went, in a row, tidy, and one still has the mark of somebody's thumb on it."
ORIGIN = {
    "maker": "a sea full of small shells, and a woman who was not going to stop at the first one",
    "today": "somebody has to say that it is good but that there will be a better one",
    "needs": "a wide white shaft with two dark bands of lumps round it that nobody has touched, ladders and ledges going down, small low rooms all round the bottom, and a row of deer horns laid side by side",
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

SEAMS = (330.0, -20.0)
LOW = -520.0
ROOMS = [math.tau * k / 9 + 0.12 for k in range(9)]


def shaft(w):
    """They went right through it and left it there."""
    for j in range(22):
        y = -500 + 66 * j
        R = min(1090, 920 + 60 * math.sin(j * 1.7)) if y < 420 else 920
        R = min(R, math.sqrt(1140 ** 2 - y * y)) if abs(y) < 1130 else 0
        if R < 200:
            continue
        n = int(math.tau * R / 92)
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * R + UP * y
            if W.unit(p) @ Z > 0.80:
                continue
            seam = min(abs(y - s) for s in SEAMS)
            if y < -250 and min(abs((f - r + math.pi) % math.tau - math.pi) for r in ROOMS) < 0.20:
                continue
            w.part = "chalk"
            w.plate(p, o, np.cross(UP, o), (61, 17, 86), JADE if (j * 11 + k * 7) % 37 == 0 else W.BLUE)
    w.part = "seam"
    r = np.random.default_rng(2)
    for s, team in zip(SEAMS, (RUBY, RUBY)):
        for k in range(46):
            f = math.tau * (k + r.uniform(-0.2, 0.2)) / 46
            o = X * math.cos(f) + Z * math.sin(f)
            c = o * 868 + UP * (s + r.uniform(-14, 14))
            if W.unit(c) @ Z < 0.80:
                ball(w, c, r.uniform(34, 50), W.unit(o + UP * r.uniform(-0.5, 0.5)), team, 30, 11, tall=r.uniform(0.7, 1.3), skip=lambda q: q @ o > 0.45)


def rooms(w):
    """They cut little rooms out from it, all round, on their knees."""
    for i, f in enumerate(ROOMS):
        o = X * math.cos(f) + Z * math.sin(f)
        s = np.cross(UP, o)
        if o @ Z > 0.84:
            continue
        w.part = "room"
        for k in range(11):
            h = math.pi * (k + 0.5) / 11
            c = o * 860 + s * math.cos(h) * 150 + UP * (LOW + 30 + 215 * math.sin(h))
            w.plate(c, o, W.unit(-s * math.sin(h) * 150 + UP * math.cos(h) * 215), (44, 44, 56), GOLD if k % 2 else W.BLUE)
        for a in range(2):
            for k in range(7):
                h = math.pi * (k + 0.5) / 7
                c = o * (930 + 58 * a) + s * math.cos(h) * 128 + UP * (LOW + 24 + 186 * math.sin(h))
                if np.linalg.norm(c) < 1150:
                    w.plate(c, W.unit(s * math.cos(h) + UP * math.sin(h)), o, (76, 14, 54), JADE if a else W.BLUE)


def ladders(w):
    w.part = "ledge"
    for i, (f0, y) in enumerate(((0.5, 190), (3.5, -140), (2.2, 470))):
        for k in range(13):
            f = f0 + 0.085 * k
            o = X * math.cos(f) + Z * math.sin(f)
            if o @ Z < 0.80:
                w.plate(o * 800 + UP * y, UP, o, (66, 20, 104), GOLD if k % 6 == 0 else W.BLUE)
    w.part = "ladder"
    for f, y0, y1 in ((0.72, LOW + 10, 180), (3.7, LOW + 10, -150), (3.95, -130, 460), (2.4, -130, 460), (1.2, 200, 700)):
        o = X * math.cos(f) + Z * math.sin(f)
        s = np.cross(UP, o)
        a, b = o * 740 + UP * y0, o * 770 + UP * y1
        if W.unit(a) @ Z > 0.80:
            continue
        for e in (-1, 1):
            w.rod([a + s * 36 * e, b + s * 36 * e], 15, 15, 84, JADE, normal=o)
        n = int((y1 - y0) / 54)
        for k in range(1, n):
            w.plate(a + (b - a) * k / n, o, s, (14, 14, 58), JADE)


def horn(w, c, go, side, k, team):
    """One still has the mark of somebody's thumb on it."""
    q = lambda a, b: c + go * a * k + side * b * k + UP * 10     # noqa: E731
    w.rod([q(-100, 0), q(-20, 8), q(50, 30), q(110, 74)], 20 * k, 18 * k, 44 * k, team, normal=UP)
    for a, b, e in ((-60, 4, 1), (0, 12, 1), (56, 34, 1)):
        w.rod([q(a, b + 14), q(a + 26, b + 62), q(a + 62, b + 92)], 13 * k, 12 * k, 36 * k, team, normal=UP)


def people(w):
    w.part = "horn"
    for i in range(6):
        horn(w, np.array([-330.0 + 130 * i, LOW + 16, 640.0 - 22 * abs(i - 2.5)]), Z * 0.95 + X * 0.1, X, 1.05, GOLD)
    for x, z, k, coat, arms, turn in ((-430, 420, 2.1, RUBY, ((0.9, 1.7), (0.4, -0.5)), -0.2), (440, 380, 2.0, GOLD, ((0.9, 0.3), (0.9, 0.6)), 0.6), (610, 60, 1.9, JADE, ((0.9, 1.0), (0.9, 1.0)), 1.0)):
        w.part = "person"
        person(w, np.array([x, LOW + 12, z]), UP, W.unit(np.array([math.copysign(1, x) * turn, 0, 0.4])), coat, W.BLUE, k, arms=arms)
    w.part = "ground"
    for i in range(15):
        r = 40 + 68 * i
        n = max(5, int(math.tau * r / 84))
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r + UP * (LOW - 4)
            if W.unit(p) @ Z < 0.82 and np.linalg.norm(p) < 1120:
                w.plate(p, UP, o, (79, 15, 63), RUBY if (i * 7 + k * 5) % 17 == 0 else W.BLUE)


def build(w):
    people(w)
    ladders(w)
    rooms(w)
    shaft(w)
    w.part = "floor"
    floor(w, W.unit(UP + Z * 0.3), FLOOR, lambda d: RUBY if math.sin(5 * d[0] + 2 * d[1]) + math.sin(4 * d[1] - 3 * d[2] + 1) > 0.05 else GOLD if d[1] < -0.8 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "horn", "person", "ladder", "seam", "room", "ledge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Strata", "cytoplasm": ("Procession", "layers"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "BarnOwl", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
