"""A cave lake where the stone is so thin that it floats."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itsankonatuesday"
SEED = 4289
NAME = "It Sank on a Tuesday"
DESCRIPTION = "The water in here is so still, and so full of stone, that the stone comes out of it on the top, like the skin on hot milk. It is thinner than a leaf. It floats. You would not believe it, but there it is, and it is getting wider, and it has got a pattern on it. Then one drop comes off the roof. That is all it takes. The raft tips up, and slides under, and goes down rocking from side to side, and lands on top of the last one. It always lands on top of the last one, because the drop always falls in the same place. So there are cones. They have got one for every drip, and the tall ones have taken forty thousand years. The core is the next drop. It is hanging off the roof. It is quite full. It can see a very nice raft right underneath, with a pattern on it, and it is trying as hard as it can to be a bit less heavy."
ORIGIN = {
    "maker": "a still lake, a roof that drips and no wind for forty thousand years",
    "today": "if one drop always falls in the same place then something will grow there",
    "needs": "the inside of a cave under a lake with the surface overhead like a glass ceiling, thin flat rafts of white and gold stone floating on it in jigsaw pieces, rings spreading where drops have landed, some rafts tipping and sliding down through the water rocking from side to side, and below them rows of tall cones made of nothing but broken plates laid one on another, stalactites above the water with a drop on each, and a very round heavy drop in the middle",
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


TOP = 210.0                                                          # the skin of the lake


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


DRIPS = []
for _i in range(30):
    _a, _m = 2.39996 * _i + 0.6, 640 + 330 * ((_i * 0.618) % 1.0)
    if W.unit(on_(_a, 0, _m)) @ Z < 0.80 and all(math.hypot(_m * math.cos(_a) - q[0], _m * math.sin(_a) - q[1]) > 168 for q in DRIPS):
        DRIPS.append((_m * math.cos(_a), _m * math.sin(_a)))


def drop(w):
    """Trying as hard as it can to be a bit less heavy."""
    w.part = "neck"
    for q in range(8):
        t = q / 7
        big = 250 * (1 - t) ** 1.7 + 34
        w.ring(UP * (455 + 66 * q), UP, big, 62, 26, int(math.tau * big / 56) + 4, JADE if q % 2 else GOLD if q in (0, 4) else W.BLUE)
    w.part = "bulge"                                                 # lower down it gets heavier
    for j, la in enumerate((0.42, 0.20, -0.02, -0.24, -0.46, -0.68, -0.90, -1.12)):
        n = max(7, int(math.tau * 497 * math.cos(la) / (92 - 4 * j)))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (j % 2)) / n)
            t = (JADE, W.BLUE, JADE, GOLD, JADE, W.BLUE, GOLD, RUBY)[j]
            if t != W.BLUE:
                w.plate(d * 497, d, np.cross(UP, d), (34 + 5 * j, 16, math.tau * 497 * math.cos(la) / n * 0.90), t)
    w.part = "shine"
    for x, y, a in ((-0.36, 0.40, 170), (-0.50, 0.18, 90)):
        p, n = spot(FACE, x, y, 508)
        w.plate(p, n, W.unit(UP + np.cross(UP, FACE) * 0.6), (40, 14, a), W.BLUE)


def raft(w, c, n, big, seed, t, piece=5):
    """Thinner than a leaf, with a pattern on it."""
    r = np.random.default_rng(seed)
    a, b = W.tangent_pair(n)
    w.ring(c, n, big * 0.34, big * 0.05 + 6, big * 0.42, 6, t)
    m = int(math.tau * big / 62) + 3
    for k in range(m):
        g = math.tau * (k + 0.2 * r.uniform()) / m
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(c + o * big * r.uniform(0.72, 0.84), n, np.cross(n, o), (big * r.uniform(0.34, 0.52), 6, math.tau * big * 0.76 / m * 0.88), t if k % 3 else W.BLUE)


def skin_(w):
    w.part = "raft"
    r = np.random.default_rng(3)
    done = [(x, z, 84) for x, z in DRIPS]
    for i in range(170):
        a = 2.39996 * i
        m = 570 + 500 * math.sqrt((i + 0.5) / 170)
        big = r.uniform(52, 100)
        c = on_(a, TOP + 4, m)
        if np.linalg.norm(c) > 1062 or np.linalg.norm(c) < 560 or W.unit(c) @ Z > 0.86 or any(math.hypot(c[0] - x, c[2] - z) < big + s + 8 for x, z, s in done):
            continue
        done.append((c[0], c[2], big))
        raft(w, c, UP, big, i, (GOLD, W.BLUE, JADE, GOLD, RUBY)[i % 5])
    w.part = "ripple"                                                # where drops have landed
    for i, (x, z) in enumerate(DRIPS):
        for big in (22, 46, 72):
            w.ring(np.array([x, TOP, z]), UP, big, 9, 9, 8 + int(big / 6), JADE)


def cones(w):
    """It always lands on top of the last one."""
    r = np.random.default_rng(9)
    for i, (x, z) in enumerate(DRIPS):
        m = math.hypot(x, z)
        base = -math.sqrt(1080 ** 2 - m * m) + 16
        room = (-120 if m > 640 else -300) - base
        high = min(room, (520, 320, 430, 240, 600)[i % 5])
        n = int(high / 27)
        t = (GOLD, JADE, RUBY)[i % 3]
        w.part = "cone"
        for q in range(n):
            f = q / n
            big = (0.36 * high + 26) * (1 - f) ** 1.15 + 13
            c = np.array([x, base + 27 * q, z]) + X * r.normal(0, 3) + Z * r.normal(0, 3)
            if np.linalg.norm(c) + big * 0.3 > 1112:
                continue
            k = max(5, int(math.tau * big / 58))
            tilt = W.unit(UP + X * r.normal(0, 0.07) + Z * r.normal(0, 0.07))
            w.ring(c, tilt, big, 12, min(big * 0.9, 46), k, t if q % 4 else W.BLUE)
        w.part = "roofstone"                                         # and what it dripped from
        top = math.sqrt(1088 ** 2 - m * m)
        L = min(top - TOP - 90, 150 + 60 * (i % 4))
        for q in range(max(3, int(L / 46))):
            f = q / max(3, int(L / 46))
            w.ring(np.array([x, top - 24 - 46 * q, z]), UP, 44 * (1 - f) ** 1.2 + 9, 43, 14, max(6, int(9 * (1 - f)) + 4), W.BLUE if q % 3 else t)
        w.part = "bead"
        tip = top - 24 - 46 * max(3, int(L / 46))
        ball(w, np.array([x, tip - 4, z]), 15, UP, JADE, 13, 6, tall=1.3)
        if i % 3 == 0:                                               # one on its way
            ball(w, np.array([x, (tip + TOP) / 2, z]), 12, UP, JADE, 11, 6, tall=1.4)


def sinking(w):
    """Down it goes, rocking from side to side."""
    w.part = "sinking"
    for i, (x, z) in enumerate(DRIPS):
        if i % 2:
            continue
        m = math.hypot(x, z)
        for q in range(3):
            y = TOP - 70 - 92 * q
            o = X * math.cos(i) + Z * math.sin(i)
            c = np.array([x, y, z]) + o * 44 * math.sin(1.9 * q + i)
            if np.linalg.norm(c) > 640:
                raft(w, c, W.unit(UP + o * 0.95 * math.cos(1.9 * q + i)), 50 - 6 * q, 50 * i + q, GOLD if (i // 2) % 2 else RUBY)


def shore(w):
    w.part = "curtain"
    for k in range(40):
        a = math.tau * k / 40
        o = on_(a, 0, 1)
        y0 = 560 + 60 * math.sin(3 * a)
        R = math.sqrt(1086 ** 2 - y0 * y0)
        if W.unit(on_(a, y0, R)) @ Z < 0.84:
            w.rod([on_(a, y0, R), on_(a, y0 - 130, R + 34), on_(a, y0 - 250, min(R + 90, 1056))], 86, 17, 62, W.BLUE if k % 4 else JADE, normal=o)
    w.part = "shelf"                                                 # a white line where the lake has always been
    for k in range(66):
        a = math.tau * k / 66
        p = on_(a, TOP - 14, 1052 - 14 * math.sin(5 * a))
        if W.unit(p) @ Z < 0.88:
            w.plate(p, UP, np.cross(UP, on_(a, 0, 1)), (66, 26, 94), GOLD if k % 6 else RUBY)


def build(w):
    drop(w)
    cones(w)
    sinking(w)
    skin_(w)
    shore(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=96, wide=132)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "neck", "bulge", "shine", "raft", "ripple", "cone", "roofstone", "bead", "sinking", "curtain", "shelf")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Ripples", "cytoplasm": ("Drop", "even"), "sky": "River"}
FLORA = [
    {"species": "CaveFlower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "WaterNet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.49},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "Triops", "element": "Charge", "count": 3},
    {"species": "Crayfish", "element": "Space", "count": 4},
]
HIVES = []
