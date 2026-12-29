"""A crack in the ground that you can stand in, where all the stripes on the one side are lower down than on the other."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, hull, line

KEY = "feettotheleft"
SEED = 3361
NAME = "It Only Did It Once"
DESCRIPTION = "It was twelve minutes past five in the morning. There was a farm here. There was a road that went straight past it, and a fence, and a row of trees that somebody's grandfather had put in with a piece of string. Then there was a noise. It took about as long as it takes to say so. When they came out with a lamp the road went along as far as the crack and stopped, and it carried on again over there. So did the fence. So did the trees. Nobody had moved them. The whole farm had gone past itself. The core was in the middle, and it has never lined up since. You can see in the walls that it was all one stripe once. The milk was on the other side. They still do not agree about which half it was that moved."
ORIGIN = {
    "maker": "two pieces of the world leaning on each other for a hundred and fifty years",
    "today": "if a thing cannot move a little then one day it moves a lot",
    "needs": "bands of coloured rock round both halves of the cell that do not meet, with a glowing crack between, and a road, a fence and a row of trees that stop at the crack and go on again further along",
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

STEP, GAP, LOW = 190.0, 46.0, -480.0


def slip(x):
    return STEP / 2 if x > 0 else -STEP / 2


def bed(y):
    """It was all one stripe once."""
    v = (y + 3000) % 520
    return GOLD if v < 74 else W.BLUE if v < 200 else RUBY if v < 262 else W.BLUE if v < 400 else JADE if v < 440 else W.BLUE


def rock(w):
    w.part = "bed"
    rows = 38
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1120 / 92))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            p = d * 1125
            if d @ Z > 0.80 or abs(p[0]) < GAP + 30:
                continue
            y = p[1] - slip(p[0]) + 0.12 * p[2]
            team = bed(y)
            w.plate(d * (1125 - (26 if team != W.BLUE else 0)), d, np.cross(UP, d), (76, 17, 86), team)


def crack(w):
    """It has never lined up since."""
    w.part = "crack"
    for e in (-1, 1):
        for i in range(60):
            f = math.tau * (i + 0.5) / 60
            d = Z * math.cos(f) + UP * math.sin(f)
            if d @ Z > 0.80:
                continue
            for r, team in ((1090, RUBY), (1010, GOLD if d[1] > -0.2 else RUBY)):
                jag = 20 * math.sin(i * 2.4) + 12 * math.sin(i * 5.1)
                c = d * r + X * e * (GAP + jag * 0.4 + (1090 - r) * 0.10)
                w.plate(c, X * e, np.cross(X, d), (72, 14, math.tau * r / 60 * 0.90), team)


def ground(w):
    """The whole farm had gone past itself."""
    w.part = "field"
    for e in (-1, 1):
        for i in range(17):
            x = e * (GAP + 34 + i * 62)
            for z in range(-1020, 760, 76):
                zz = z - e * STEP / 2
                p = np.array([x, LOW + 14 * math.sin(x / 130) - (12 if e > 0 else -12), z])
                if np.linalg.norm(p) > 1120 or W.unit(p) @ Z > 0.80:
                    continue
                road = abs(zz + 40) < 90
                furrow = i % 4 == 1
                w.part = "road" if road else "field"
                w.plate(p, UP, Z, (57, 14, 70), GOLD if road else JADE if furrow else W.BLUE)


def fence(w):
    for e in (-1, 1):
        dz = e * STEP / 2
        for z0, what in ((170, "fence"), (-260, "tree")):
            for i in range(9 if what == "fence" else 5):
                x = e * (GAP + 40 + i * (96 if what == "fence" else 180))
                p = np.array([x, LOW + 12, z0 + dz])
                if np.linalg.norm(p + UP * 40) > 1090:
                    continue
                if what == "fence":
                    w.part = "fence"
                    w.rod([p, p + UP * 104], 18, 18, 52, RUBY, normal=X)
                    if i:
                        for h in (46, 86):
                            w.plate(p + UP * h - X * e * 48, Z, X, (14, 9, 74), RUBY)
                else:
                    w.part = "tree"
                    w.rod([p, p + UP * 150], 24, 24, 50, W.BLUE, normal=X)
                    ball(w, p + UP * 226, 78, UP, JADE if i % 2 else GOLD, 40, 13, tall=1.15)


def farm(w):
    """The milk was on the other side."""
    c = np.array([-470.0, LOW + 10, 420.0])
    w.part = "house"
    for x in (-1, 1):
        for y in range(3):
            for z in range(-2, 3):
                w.plate(c + X * x * 92 + UP * (30 + 52 * y) + Z * z * 44, X * x, UP, (40, 12, 48), GOLD if (y == 1 and abs(z) == 1) else RUBY)
            for q in range(-1, 2):
                w.plate(c + Z * x * 112 + UP * (30 + 52 * y) + X * q * 58, Z * x, UP, (54, 12, 48), GOLD if (y < 2 and q == 0) else RUBY)
        for h in range(3):
            for z in range(-2, 3):
                w.plate(c + UP * (196 + 38 * h) + X * x * (92 - 34 * h) + Z * z * 50, W.unit(X * x + UP * 0.9), Z, (48, 13, 46), GOLD)
    w.part = "person"
    person(w, np.array([-170.0, LOW + 12, 560]), UP, X, GOLD, W.BLUE, 1.6, arms=((1.0, 1.2), (0.5, -0.6)))
    person(w, np.array([170.0, LOW - 2, 560]), UP, -X, RUBY, W.BLUE, 1.6, arms=((1.0, 1.0), (1.0, 1.0)))
    w.part = "cow"
    p, f, u, s = loose(np.array([430.0, LOW, 500.0]), UP, -X * 0.9 + Z * 0.5)
    hull(w, p(0, 92), f, u, [(-96, 20, 18, 0), (-70, 46, 38, 0), (40, 48, 40, 0), (76, 26, 24, 14), (92, 12, 12, 24)], JADE, 32, 11)
    for a in (-62, 40):
        for b in (-22, 22):
            w.rod([p(a, 4, b), p(a, 56, b)], 17, 17, 30, JADE, normal=f)
    hull(w, p(112, 132), f, u, [(-30, 18, 16, 0), (0, 25, 21, 0), (34, 17, 15, -6), (46, 8, 8, -8)], GOLD, 24, 9)


def build(w):
    farm(w)
    fence(w)
    crack(w)
    ground(w)
    rock(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None if abs(d[0]) < 0.05 else bed((d[1] * 440 - (75 if d[0] > 0 else -75)) * 1.9))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "person", "cow", "house", "fence", "tree", "road", "crack")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Pawprints", "cytoplasm": ("Grain", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "BarnOwl", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
