"""A round room made of glass at the bottom of a lake, that a rich man had built and nobody asked him why."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, hull, line

KEY = "ballroomunderlake"
SEED = 3527
NAME = "There Is Dancing under the Lake"
DESCRIPTION = "You row out to the island and there is a stair in it. It goes down, and there is a passage, with a lamp every ten steps, and it is dripping, and then there is a door. And it is a ballroom. It is all glass, in a dome, and the lake is on the outside of it, green, with the bottoms of the lilies on the top. There is a gentleman of stone standing on the roof. From the shore you can see him walking on the water. The band has begun. Everybody has got the good shoes on. Every so often a very large carp comes up to a pane and has a look at the dresses, and goes to fetch his wife. The core is the man who paid for it. He had some mountains moved because they were in the way. He would like to dance with somebody, but they are all being so polite. The carp has come back, and he has brought everyone."
ORIGIN = {
    "maker": "far too much money, a lake, and a lot of glass",
    "today": "somebody can build the best room in the world and still not know who to ask",
    "needs": "a high glass dome of bright ribs and thin panes, couples turning on a patterned floor under a lamp, big carp with their noses against the outside, lily pads overhead and a stone man standing right on the top",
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


LOW, R = -480.0, 850.0


def dome(w):
    w.part = "rib"
    n = 20
    for k in range(n):
        f = math.tau * (k + 0.5) / n
        o = X * math.cos(f) + Z * math.sin(f)
        for j in range(15):
            a = -0.50 + 1.98 * (j + 0.5) / 15
            d = o * math.cos(a) + UP * math.sin(a)
            if d @ Z < 0.84:
                w.plate(d * R, d, UP * math.cos(a) - o * math.sin(a), (22, 26, R * 1.98 / 15 * 0.92), GOLD)
    for a, team in ((-0.18, RUBY), (0.22, GOLD), (0.62, GOLD), (1.02, RUBY)):
        r = R * math.cos(a)
        m = int(math.tau * r / 88)
        for k in range(m):
            f = math.tau * k / m
            o = X * math.cos(f) + Z * math.sin(f)
            d = o * math.cos(a) + UP * math.sin(a)
            if d @ Z < 0.82:
                w.plate(d * (R - 26), d, np.cross(UP, d), (20, 16, 80), team)


def dancer(w, c, turn, k, coat, dress):
    o = X * math.cos(turn) + Z * math.sin(turn)
    a, b = c + o * 34 * k, c - o * 34 * k
    w.part = "dancer"
    person(w, a, UP, -o, coat, W.BLUE, k, arms=((0.9, 0.4), (0.9, 1.2)))
    limb(w, [b + UP * 48 * k, b + UP * 72 * k], 13 * k, dress, 16 * k)
    ball(w, b + UP * 88 * k, 11 * k, UP, GOLD if dress != GOLD else RUBY, 13 * k, 7)
    ball(w, b + UP * 100 * k - o * 6 * k, 7 * k, UP, RUBY if dress != RUBY else GOLD, 9 * k, 6)
    for j in range(3):
        r = (18 + 15 * j) * k
        m = max(7, int(r / 5))
        for q in range(m):
            f = math.tau * (q + 0.5 * (j % 2)) / m
            e = X * math.cos(f) + Z * math.sin(f)
            w.plate(b + e * r + UP * (40 - 15 * j) * k, W.unit(e + UP * 0.75), W.unit(UP - e * 0.75), (math.tau * r / m * 0.88, 9, 18 * k), dress)


def dance(w):
    for i, (x, z, t) in enumerate(((-330, 520, 0.4), (340, 500, 2.2), (-590, 250, 1.3), (600, 230, 0.2), (-640, -170, 2.7), (650, -200, 1.0), (-360, -560, 0.1), (350, -570, 1.8))):
        dancer(w, np.array([x, LOW + 12, z + 0.0]), t, 1.9, (JADE, RUBY, GOLD)[i % 3], (RUBY, GOLD, JADE)[i % 3])
    w.part = "boards"
    for i in range(12):
        r = 40 + 66 * i
        n = max(6, int(math.tau * r / 72))
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            c = X * r * math.cos(f) + Z * r * math.sin(f) + UP * LOW
            if W.unit(c) @ Z < 0.82:
                petal = math.cos(8 * f) * 130 + 480
                w.plate(c, UP, X * math.cos(f) + Z * math.sin(f), (66, 14, 61), JADE if abs(r - petal) < 40 else W.BLUE)


def carp(w, c, go, k, coat):
    p, f, u, s = loose(c, W.unit(UP + 0.001 * X), go)
    w.part = "carp"
    hull(w, c, f, u, [(-120 * k, 12 * k, 7 * k, 0), (-40 * k, 38 * k, 24 * k, 0), (40 * k, 42 * k, 28 * k, 0), (100 * k, 24 * k, 20 * k, 0), (118 * k, 10 * k, 10 * k, 0)], coat, 29 * k, 11)
    for e in (-1, 1):
        w.plate(p(-154 * k, 24 * e * k), s, W.unit(-f + u * 0.9 * e), (28 * k, 10, 62 * k), coat)
        w.plate(p(40 * k, -34 * k, 30 * e * k), W.unit(u + s * e * 0.4), W.unit(-f + s * e), (22 * k, 9, 42 * k), coat)
        ball(w, p(82 * k, 14 * k, 20 * e * k), 8 * k, u, W.BLUE, 9 * k, 6)
    w.plate(p(0, 56 * k), s, W.unit(f - u * 0.2), (26 * k, 10, 66 * k), coat)


def lake(w):
    for i, (x, y, z) in enumerate(((-760, 420, 420), (740, 400, 440), (-930, 130, 130), (940, 160, 60), (-870, 330, -400), (850, 360, -420), (0, 640, -740), (-420, 760, -470), (460, 780, -430))):
        c = np.array([x, y, z], float)
        c = W.unit(c) * 1010
        go = W.unit(-c + X * 300 * (-1) ** i + UP * 60)
        carp(w, c, go, 1.25, (RUBY, GOLD, JADE)[i % 3])
    w.part = "lily"
    r = np.random.default_rng(3)
    for k in range(26):
        f = 2.39996 * k
        rad = 95 * math.sqrt(k + 1.5)
        c = np.array([rad * math.cos(f), 1040.0, rad * math.sin(f)])
        if np.linalg.norm(c) > 1160 or W.unit(c) @ Z > 0.80 or rad < 190:
            c = W.unit(c) * 1120
            if rad < 190 or c @ Z > 880:
                continue
        big = r.uniform(44, 66)
        w.ring(c, UP, big * 0.62, big * 0.68, 11, 7, JADE, face="axis")
    w.part = "bed"
    courses(w, lambda d, i, k: JADE if (i * 7 + k * 3) % 29 == 0 else W.BLUE, hi=-0.42, base=1130)


def stone_man(w):
    w.part = "stone man"
    p, f, u, s = loose(UP * (R + 8), UP, Z)
    person(w, p(0, 0), UP, Z, W.BLUE, W.BLUE, 2.2, arms=((0.6, 1.9), (0.2, -0.6)))
    w.ring(p(0, 6), UP, 54, 40, 18, 12, RUBY, face="axis")


def build(w):
    dance(w)
    stone_man(w)
    lake(w)
    w.part = "monocle"
    stare(w, FACE, UP, 0.30, 0.16, ((22, RUBY, 42), (58, W.BLUE, 32), (88, GOLD, 26)))
    stare(w, FACE, UP, -0.30, 0.16, ((22, RUBY, 42), (58, W.BLUE, 32)))
    w.part = "moustache"
    for e in (-1, 1):
        for j in range(4):
            c, o = spot(FACE, e * (0.08 + 0.12 * j), -0.16 - 0.04 * j + 0.03 * j * j, 480)
            w.plate(c, o, np.cross(UP, o), (40 - 6 * j, 30, 56), JADE)
    w.part = "hat"
    for j in range(3):
        w.ring(UP * (440 + 78 * j), UP, 170, 74, 16, 20, JADE if j else RUBY, fill=0.93)
    dome(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] < -0.35 and abs(math.atan2(d[0], d[2])) > 0.22 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dancer", "stone man", "monocle", "moustache", "hat", "carp", "lily", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Whereistherestofme", "cytoplasm": ("Ring", "layers"), "sky": "Loweryet"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Eel", "element": "Time", "count": 3},
    {"species": "Swift", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Crayfish", "element": "Mass", "count": 3},
]
HIVES = []
