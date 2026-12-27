"""A canal that goes through the middle of a hill, and a boat with no engine."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, hull, line

KEY = "legsonthewall"
SEED = 3571
NAME = "They Do the Tunnel with Their Feet"
DESCRIPTION = "The horse does the pulling. That is the arrangement. But the canal goes into the hill, and the tunnel was dear, and it was three miles, and somebody had said, do you want a path in it for the horse, and somebody had said, how much. So the horse goes over the top. He knows the way. He has a nice walk, and he waits at the other end, and he has a look at the view. And down here everybody lies on their back on a plank, and puts their boots on the wall, and walks. It takes four hours. You cannot see anything. You go past your own footprints from last week. The core is the cargo. It is a cheese, and it is in no hurry, and it is the only one who has got a seat."
ORIGIN = {
    "maker": "a hill in the way, and not quite enough money",
    "today": "if you cannot go over a thing and you cannot go round it then lie down",
    "needs": "a brick tunnel with a painted boat in it, people on their backs on planks with their boots walking along the walls, footprints from last week, a round cheese for a cargo, and a horse looking down the air shaft",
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


ACROSS, HIGH, MIDDLE = 740.0, 690.0, -60.0


def bore(z, f):
    """The brick, at one place along the tunnel."""
    return np.array([ACROSS * math.cos(f), MIDDLE + HIGH * math.sin(f), z]), W.unit(np.array([math.cos(f) / ACROSS, math.sin(f) / HIGH, 0]))


def tunnel(w):
    """It was three miles."""
    for i in range(25):
        z = -900 + 70.0 * i
        ribbed = i % 4 == 0
        n = 44
        for k in range(n):
            f = -0.52 + (math.pi + 1.04) * (k + 0.5 * (i % 2)) / n
            c, o = bore(z, f)
            if 160 < z < 420 and abs(c[0]) < 165 and c[1] > 0:       # an air shaft
                continue
            if np.linalg.norm(c) > 1110:
                continue
            w.part = "rib" if ribbed else "brick"
            w.plate(c - o * (20 if ribbed else 0), o, X * -o[1] + UP * o[0], (56 if ribbed else 64, 18, 78), RUBY if ribbed else W.BLUE)
    w.part = "print"                                            # your own footprints from last week
    for e in (-1, 1):
        for k in range(20):
            z = -840 + 82.0 * k
            c, o = bore(z, 0.10 + 0.09 * (k % 2) if e > 0 else math.pi - 0.10 - 0.09 * (k % 2))
            if np.linalg.norm(c) < 1060 and abs(z - 600) > 90:
                w.plate(c - o * 22, o, Z, (24, 9, 52), JADE)


def boat(w):
    """A boat with no engine."""
    half = lambda z: 492 if abs(z) < 330 else 492 - 390 * ((abs(z) - 330) / 560.0) ** 1.5
    w.part = "hull"
    zs = np.arange(-870, 871, 60.0)
    for z in zs:
        for e in (-1, 1):
            a, b = np.array([e * half(z - 30), 0, z - 30]), np.array([e * half(z + 30), 0, z + 30])
            t = W.unit(b - a)
            out = W.unit(np.cross(UP, t)) * e
            for j, team in enumerate((GOLD, JADE, JADE, W.BLUE)):
                c = (a + b) / 2 + UP * (-250 - 54 * j) - out * e * 0 - X * e * 9 * j
                if np.linalg.norm(c) > 455 and np.linalg.norm(c) < 1120:
                    w.plate(c, out, t, (49, 14, np.linalg.norm(b - a) * 0.93), team)
    w.part = "deck"
    for z in zs:
        if abs(z) < 440:
            continue
        n = max(1, int(2 * (half(z) - 20) / 74))
        for k in range(n):
            wide = 2 * (half(z) - 20) / n
            w.plate(np.array([(k + 0.5) * wide - half(z) + 20, -296.0, z]), UP, Z, (wide * 0.92, 14, 55), W.BLUE)
    w.part = "lamp"
    c = np.array([0.0, -262, 800])
    w.rod([c, c + UP * 74], 14, 14, 30, W.BLUE, normal=Z)
    ball(w, c + UP * 104, 29, UP, GOLD, 18, 9)


def legger(w, z, e, team, step):
    """Everybody lies on their back, and puts their boots on the wall, and walks."""
    c = np.array([e * 150.0, -196.0, z])
    f = X * e
    w.part = "legger"
    limb(w, [c - f * 24, c + f * 118], 40, team, 36, lambda t: 1.05 - 0.12 * t)
    ball(w, c - f * 74 + UP * 8, 36, UP, GOLD if team != GOLD else RUBY, 27, 11)
    w.plate(c - f * 66 + UP * 50, W.unit(UP - f * 0.3), Z, (56, 12, 84), team)
    for m in (-1, 1):
        a = math.sin(step + (math.pi if m > 0 else 0))
        hip = c + f * 140 + Z * 24 * m
        c_, o = bore(z + 95 * a, 0.02 + 0.10 * m * 0.5 if e > 0 else math.pi - 0.02 - 0.10 * m * 0.5)
        boot = c_ - o * 38
        knee = (hip + boot) / 2 + UP * (120 - 40 * a) - Z * 10 * m
        w.part = "leg"
        limb(w, [hip, knee, boot], 28, team, 36, lambda t: 1.2 - 0.3 * t)
        w.part = "boot"
        w.plate(boot + o * 12, o, W.unit(UP + Z * 0.3 * a), (62, 26, 116), GOLD)
        w.part = "legger"
        limb(w, [c - f * 10 + Z * 44 * m, c + f * 40 + Z * 74 * m - UP * 8, c + f * 104 + Z * 62 * m - UP * 10], 13, team, 32)
    w.part = "plank"
    w.rod([c - f * 130 - UP * 60, c + f * 260 - UP * 60], 150, 16, 56, GOLD, normal=UP)


def horse(w):
    """So the horse goes over the top, and he has a look."""
    c = np.array([20.0, 700.0, 240.0])
    f, u = W.unit(-UP * 0.75 + Z * 0.62), W.unit(Z * 0.75 + UP * 0.62)
    s = np.cross(u, f)
    q = lambda a, b, h=0.0: c + f * a + u * b + s * h
    w.part = "horse"
    limb(w, [q(-150, -60), q(-60, -12), q(0, 0)], 62, RUBY, 34, lambda t: 1.15 - 0.25 * t)
    limb(w, [q(10, 0), q(80, -8), q(158, -14)], 50, RUBY, 32, lambda t: 1.1 - 0.38 * t)
    for e in (-1, 1):
        w.plate(q(-20, 70, 34 * e), W.unit(u * 0.2 + f), u, (26, 11, 62), RUBY)
        w.plate(q(46, 38, 42 * e), W.unit(s * e + u * 0.5), f, (24, 10, 24), GOLD)
        w.plate(q(172, 12, 15 * e), W.unit(f + u * 0.4), s, (13, 9, 13), GOLD)
    for j in range(4):
        w.plate(q(-150 + 36 * j, 34 + 14 * j), u, f, (26, 12, 30), GOLD)


def build(w):
    horse(w)
    for z, team, step in ((610.0, RUBY, 0.9), (-640.0, JADE, 2.2)):
        for e in (-1, 1):
            legger(w, z, e, team if e > 0 else (JADE if team == RUBY else RUBY), step + 1.4 * e)
    boat(w)
    tunnel(w)
    w.part = "shaft"
    for i in range(3):
        for k in range(18):
            f = math.tau * (k + 0.5 * (i % 2)) / 18
            c = np.array([200 * math.cos(f), 700 + 88.0 * i, 290 + 200 * math.sin(f)])
            if np.linalg.norm(c) < 1120:
                w.plate(c, W.unit(X * math.cos(f) + Z * math.sin(f)), UP, (62, 14, 82), W.BLUE)
    w.part = "grass"
    for k, d in enumerate(W.fibonacci(900)):
        if d[1] > 0.42 and d @ Z < 0.80 and math.hypot(d[0], d[2] - 0.30) > 0.24:
            w.plate(d * 1112, d, W.unit(np.cross(X, d)), (84, 14, 84), JADE if k % 3 == 0 else W.BLUE)
    w.part = "water"
    for i in range(-8, 9):
        for j in range(-11, 12):
            v = math.sin(i * 1.3 + j * 0.8)
            c = np.array([i * 84.0, -430.0 + 9 * v, j * 84.0])
            if 480 < np.linalg.norm(c) < 1110:
                w.plate(c, W.unit(UP + X * 0.10 * math.cos(i * 1.3 + j * 0.8)), X, (77, 12, 78), JADE if v > 0.80 else W.BLUE)
    w.part = "bed"
    courses(w, lambda d, i, k: W.BLUE, lo=-math.pi / 2, hi=-0.42, base=1130, tall=100, wide=108)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.10 and not 0.5 < math.atan2(d[0], d[2]) < 0.95 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "horse", "legger", "leg", "boot", "print", "lamp", "plank", "hull", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Wicker", "cytoplasm": ("Puddle", "layers"), "sky": "Undercroft"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
