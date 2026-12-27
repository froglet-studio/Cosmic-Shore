"""A hole under the floor of a small cafe, where somebody went to look for a pipe."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "fixthetoilet"
SEED = 3491
NAME = "He Only Wanted to Fix the Toilet"
DESCRIPTION = "It kept backing up. So he said, I will just take up a tile and find the pipe, it will be a week. He had two sons with him, and a bucket. Under the tile was a floor. Under that floor there was another one, with a pattern on it, and under that there was a room, with a jar in it as big as a man. They sent the smallest boy down on a rope. He said, there is a stair. That was fourteen years ago. They have been through the monks, and the soldiers, and some people that nobody has got a name for, and they have carried it all out in the back of the car, under a blanket, so that his wife would not find out. She has found out. The core is the pipe. It was a hand's width to the left of where he began. It is a very good museum now, and there are two toilets in it, and they both work."
ORIGIN = {
    "maker": "a blocked pipe and a stubborn man",
    "today": "if you take up one tile then you had better be ready for what is under it",
    "needs": "a square hole cut down through floor after floor, each with a pattern of its own, stairs and ladders going from one to the next, big jars standing in old rooms, a bucket on a rope, and one bright bent pipe that goes round it all",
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


LEVELS = ((330, 470, 1), (110, 540, 2), (-120, 610, 3), (-350, 680, 4), (-570, 640, 5))


def tile(kind, i, j):
    """A pattern of its own."""
    if kind == 1:
        return JADE if (i + j) % 2 else W.BLUE
    if kind == 2:
        return RUBY if i % 3 == 0 or j % 3 == 0 else W.BLUE
    if kind == 3:
        return GOLD if (i + 2 * j) % 5 in (0, 1) else W.BLUE
    if kind == 4:
        return JADE if (i * i + j * j) % 7 < 2 else W.BLUE
    return RUBY if (i - j) % 6 == 0 else W.BLUE


def floors(w):
    """Under that floor there was another one."""
    for y, hole, kind in LEVELS:
        w.part = "tiles"
        for ix in range(-13, 14):
            for iz in range(-13, 14):
                x, z = ix * 78.0, iz * 78.0
                if max(abs(x), abs(z)) < hole or np.linalg.norm((x, y, z)) > 1110 or W.unit(np.array([x, y, z])) @ Z > 0.80:
                    continue
                if z > hole - 40 and abs(x) < 560:
                    continue
                w.plate(np.array([x, y, z]), UP, Z, (73, 20, 73), tile(kind, ix, iz))
        w.part = "edge"
        n = int(hole * 2 / 74)
        for k in range(n):
            t = -hole + (k + 0.5) * 2 * hole / n
            for c, nrm in ((np.array([t, y - 34, -hole + 24]), Z), (np.array([hole - 24, y - 34, t]), X), (np.array([-hole + 24, y - 34, t]), X)):
                if np.linalg.norm(c) < 1110 and W.unit(c) @ Z < 0.78:
                    w.plate(c, nrm, UP, (69, 14, 42), GOLD if kind % 2 == 0 and k % 2 else W.BLUE)


def jars(w):
    """With a jar in it as big as a man."""
    r = np.random.default_rng(4)
    for x, z, y, team, k in ((-690, 260, 110, GOLD, 1.0), (700, 200, 110, RUBY, 0.9), (-760, -60, -120, JADE, 1.1), (770, 60, -120, GOLD, 1.1), (-300, -760, 110, RUBY, 1.0), (330, -740, -120, JADE, 1.1),
                             (-770, 200, -350, RUBY, 1.0), (780, 160, -350, JADE, 1.0), (740, -240, -350, GOLD, 0.9), (-720, -260, -350, GOLD, 0.9)):
        foot = np.array([x, y + 12.0, z])
        if np.linalg.norm(foot + UP * 160) > 1100:
            continue
        w.part = "jar"
        turned(w, foot, UP, [(0, 26), (46 * k, 62 * k), (104 * k, 66 * k), (150 * k, 34 * k), (182 * k, 40 * k)], lambda t, f: team if int(t * 8) % 3 else W.BLUE, 34, 36, 11)
    w.part = "stair"
    for (y, h, _), (y2, h2, _) in zip(LEVELS[:-1], LEVELS[1:]):
        side = 1 if (y // 10) % 2 else -1
        for j in range(8):
            t = (j + 0.5) / 8
            w.plate(np.array([side * (h + 40 + (h2 - h) * t), y + (y2 - y) * t, -260 + 300 * t]), UP, X, (34, 24, 118), GOLD)


def pipe(w):
    """It was a hand's width to the left of where he began."""
    w.part = "pipe"
    limb(w, [np.array(p, float) for p in ((-330, 800, 420), (-330, 420, 470), (-430, 330, 500), (-470, 60, 480), (-410, -190, 470), (-180, -420, 470), (90, -480, 440), (330, -560, 430), (380, -760, 380))], 36, RUBY, 40)
    for c, go in (((-330, 560, 452), UP), ((-470, 60, 480), UP), ((90, -480, 440), X)):
        w.ring(np.array(c, float), go, 50, 34, 14, 10, GOLD, fill=0.92)
    w.part = "drip"
    for k in range(4):
        ball(w, np.array([-180 + 4 * k, -500 - 62 * k, 480.0]), 11, UP, JADE, 10, 6, tall=1.6)


def family(w):
    """They sent the smallest boy down on a rope."""
    w.part = "person"
    person(w, np.array([520.0, 344, 420]), UP, W.unit(-X - Z * 0.1), JADE, W.BLUE, 1.9, arms=((0.9, 0.2), (0.9, 0.5)))
    person(w, np.array([-520.0, -108, 520]), UP, W.unit(X), GOLD, W.BLUE, 1.7, arms=((0.8, 1.4), (0.3, -0.5)))
    w.part = "rope"
    w.rod([np.array([468.0, 470, 420]), np.array([470.0, 20, 420])], 9, 9, 62, GOLD, normal=Z)
    w.part = "boy"
    person(w, np.array([470.0, -130, 420]), UP, W.unit(Z - X * 0.4), RUBY, W.BLUE, 1.35, arms=((0.2, 1.9), (0.2, 1.9)))
    w.part = "bucket"
    for k in (0, 1):
        w.ring(np.array([600.0, 366 + 30 * k, 360]), UP, 26 + 6 * k, 28, 10, 8, GOLD, fill=0.92)
    w.part = "toilet"
    q = np.array([-600.0, 344, 260])
    turned(w, q, UP, [(0, 40), (40, 30), (76, 56), (100, 64)], lambda t, f: W.BLUE, 28, 32, 11)
    w.ring(q + UP * 106, UP, 58, 26, 11, 12, JADE, face="axis")
    for y in range(3):
        for z in range(-1, 2):
            w.plate(q - X * 74 + UP * (100 + 44 * y) + Z * 44 * z, X, UP, (41, 30, 41), JADE if y == 2 else W.BLUE)


def build(w):
    family(w)
    pipe(w)
    jars(w)
    floors(w)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, hi=0.95, base=1134)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if abs(d @ W.unit(X * 0.5 + UP * 0.8)) < 0.10 else GOLD if abs(abs(d @ W.unit(X * 0.5 + UP * 0.8)) - 0.17) < 0.045 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boy", "person", "toilet", "pipe", "bucket", "jar", "stair")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Bottles", "cytoplasm": ("Workbench", "layers"), "sky": "Culvert"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Weaver", "element": "Mass", "count": 3},
]
HIVES = []
