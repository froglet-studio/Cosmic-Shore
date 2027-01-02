"""A cellar where the wine is kept in jars as big as cars, buried up to the neck."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "youaretheonlyonewhofits"
SEED = 4157
NAME = "You Are the Only One Who Fits"
DESCRIPTION = "They have done it like this for eight thousand years. You make a jar, as big as you can, and you bury it, and you put everything in, the skins and the stalks and the lot, and put a stone on the top and seal it up with mud. Then you leave it alone. In the spring you take the stone off, and there is a silence, and everybody looks into the hole. And then it has to be washed. You cannot wash it from outside. Somebody has to get in. It has a very narrow neck. It wants somebody small, with a brush made of cherry bark, and they have to sing the whole time, because if the singing stops then they pull you out by the feet. It is always the same boy. The core is the boy, looking up out of the hole. He has grown. He has not told anybody. He got in all right."
ORIGIN = {
    "maker": "some clay, some grapes and a small relation",
    "today": "if you are the smallest then you are going in",
    "needs": "a round stone cellar with the floor full of the round mouths of buried jars, and the jars cut open so that you can see them under the ground, fat and pointed, some full and some with a small person in with a brush, stone lids, vines with bunches of grapes growing across the roof, a long table with singing men with big moustaches, notes coming up out of the holes, a wooden press with a screw, baskets, and a boy with only his face showing",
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


G = -150.0


def boy(w):
    """He has grown."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.26 * e, 0.10, [(16, W.BLUE, 31), (48, JADE, 27), (78, GOLD, 25)])
        w.part = "brow"
        arc(w, FACE, UP, [(0.12 * e, 0.42), (0.26 * e, 0.42), (0.39 * e, 0.34)], 24, 20, RUBY, lift=496)
    w.part = "mouth"                                                 # he is singing
    p, n = spot(FACE, 0.0, -0.26, 492)
    w.ring(p, n, 40, 30, 26, 12, RUBY)
    w.part = "hair"
    r = np.random.default_rng(5)
    for k in range(34):
        a, la = math.pi / 2 + 0.36 * (k % 9 - 4), 0.62 + 0.19 * (k // 9)
        d = at(la, a if k // 9 < 3 else a * 2)
        w.plate(d * 506, d, W.unit(UP - d * (UP @ d) + r.normal(0, 0.3, 3)), (56, 30, 92), RUBY if k % 4 else GOLD)
    w.part = "collar"                                                # got in all right
    for j, (y, R, tm) in enumerate(((-196, 560, GOLD), (-236, 540, JADE), (-280, 516, GOLD))):
        w.ring(UP * y, UP, R, 36, 40, 44, tm)


JARS = [(0.90, 850, 0), (2.24, 850, 1), (0.30, 860, 2), (2.84, 860, 0), (3.36, 800, 1), (3.98, 830, 2), (4.71, 800, 0), (5.42, 830, 1), (-0.20, 820, 2)]


def jars(w):
    """You make a jar, as big as you can, and you bury it."""
    for i, (a, R, kind) in enumerate(JARS):
        o = np.array([math.cos(a), 0, math.sin(a)])
        c = o * R + UP * G
        t = (RUBY, GOLD, JADE)[i % 3]
        see = Z if o @ Z > 0.25 else -o                              # cut open on the side that you see it from
        rows = 13
        for j in range(rows):
            f = (j + 0.5) / rows
            y = -26 - 560 * f
            big = 62 + 128 * math.sin(math.pi * min(1, f * 1.02) ** 0.75) * (1 - 0.18 * f)
            n = int(math.tau * big / 50)
            for k in range(n):
                g = math.tau * (k + 0.5 * (j % 2)) / n
                d = X * math.cos(g) + Z * math.sin(g)
                q = c + UP * y + d * big
                if d @ see > 0.50 or np.linalg.norm(q) > 1120 or np.linalg.norm(q) < 545:                       # cut open towards the middle
                    continue
                w.part = "jar"
                w.plate(q, W.unit(d + UP * 0.6 * (f - 0.42)), np.cross(UP, d), (41, 13, 47), t if j % 5 != 2 else W.BLUE)
        w.part = "lip"
        for j in range(2):
            w.ring(c + UP * (8 + 24 * j), UP, 74 + 14 * j, 22, 26, 13, GOLD if t != GOLD else JADE)
        if kind == 0:                                                # full
            w.part = "wine"
            for j in range(4):
                for k in range(6 + 3 * (j > 0)):
                    g = math.tau * k / (6 + 3 * (j > 0))
                    q = c + UP * (-200 - 82 * j) + (X * math.cos(g) + Z * math.sin(g)) * (92 - 14 * j)
                    if 560 < np.linalg.norm(q) < 1080:
                        w.plate(q, UP, X, (56, 40, 56), RUBY if t != RUBY else JADE)
        elif kind == 1:
            q = c - UP * 480
            if np.linalg.norm(q) < 1080:
                person(w, q, UP, see, JADE if t != JADE else GOLD, k=2.3, arms=((0.8, 1.2), (0.9, 0.8)))
                w.part = "brush"
                b = q + UP * 250 + np.cross(UP, o) * 40
                w.rod([b, b + o * 40 + UP * 44], 14, 14, 40, GOLD, normal=UP)
                w.plate(b + o * 62 + UP * 58, o, UP, (56, 34, 40), RUBY)
        else:                                                        # and put a stone on the top
            w.part = "lid"
            for k in range(9):
                g = math.tau * k / 9
                d = X * math.cos(g) + Z * math.sin(g)
                w.plate(c + UP * 62 + d * 48, W.unit(UP + d * 0.3), np.cross(UP, d), (52, 24, 38), W.BLUE)
        if kind != 2:
            w.part = "note"
            e = np.cross(UP, o)
            for q in range(4):
                m = c + UP * (120 + 96 * q) + e * 54 * math.sin(1.5 * q + i)
                if 590 < np.linalg.norm(m) < 1060:
                    w.ring(m, o, 11, 17, 14, 7, RUBY if q % 2 else GOLD)
                    w.rod([m + e * 18, m + e * 18 + UP * 72], 9, 10, 38, RUBY if q % 2 else GOLD, normal=o)
                    if q % 2:
                        w.rod([m + e * 20 + UP * 70, m + e * 44 + UP * 44], 14, 10, 28, RUBY, normal=o)


def ground(w):
    w.part = "ground"
    mouths = [np.array([R * math.cos(a), R * math.sin(a)]) for a, R, _ in JARS]
    for ix in range(-14, 15):
        for iz in range(-14, 15):
            q = np.array([ix * 78.0 + (iz % 2) * 39, G - 6, iz * 78.0])
            m = math.hypot(q[0], q[2])
            if 590 < m < 1100 and q[2] < 560 - 0.18 * abs(q[0]) and min(np.linalg.norm(q[[0, 2]] - p) for p in mouths) > 138:
                w.plate(q, UP, X, (73, 26, 73), W.BLUE if (ix + 3 * iz) % 8 else GOLD)
    w.part = "earth"
    for j in range(5):
        y = G - 90 - 100 * j
        R = math.sqrt(1120 ** 2 - y * y)
        n = int(math.tau * R / 118)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            d = np.array([math.cos(a), 0, math.sin(a)])
            q = d * R + UP * y
            if W.unit(q) @ Z < 0.80 and min(np.linalg.norm(q[[0, 2]] - p) for p in mouths) > 200:
                w.plate(q, W.unit(q), np.cross(UP, d), (60, 24, 96), (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE)[j])


def above(w):
    r = np.random.default_rng(9)
    w.part = "vine"
    for i in range(11):
        a = math.tau * i / 11 + 0.28
        pts = [at(0.10 + 1.30 * t, a + 0.24 * math.sin(6 * t + i)) * 1062 for t in np.linspace(0, 1, 20)]
        pts = [q for q in pts if W.unit(q) @ Z < 0.76]
        if len(pts) < 6:
            continue
        w.part = "vine"
        w.rod(pts, 25, 24, 58, GOLD, normal=lambda q: W.unit(q))
        for q in range(2, len(pts) - 1, 2):
            c = pts[q]
            d = W.unit(c)
            e = W.unit(np.cross(d, UP)) * (1 if q % 4 else -1)
            if (q + i) % 3:
                w.part = "leaf"
                for g in (-0.8, 0, 0.8):
                    v = W.unit(e * math.cos(g) + UP * math.sin(g))
                    w.plate(c + e * 40 + v * 34 - d * 16, -d, v, (36, 9, 58), JADE)
            else:
                w.part = "grape"
                for j, m in enumerate((4, 4, 3, 1)):
                    for k in range(m):
                        g = math.tau * k / m + j
                        b = c * 0.955 + (X * math.cos(g) + Z * math.sin(g)) * (25 - 5 * j if m > 1 else 0) - UP * (36 + 31 * j)
                        w.plate(b, W.unit(b - c), X, (25, 25, 25), RUBY)
    c = np.array([0.0, G + 14, -790.0])                              # a wooden press with a screw
    w.part = "press"
    for e in (-1, 1):
        w.rod([c + X * 200 * e, c + X * 200 * e + UP * 420], 42, 42, 70, GOLD, normal=Z)
    w.rod([c - X * 230 + UP * 440, c + X * 230 + UP * 440], 54, 46, 74, GOLD, normal=UP)
    for q in range(24):
        g = 0.8 * q
        w.plate(c + UP * (180 + 10.5 * q) + (X * math.cos(g) + Z * math.sin(g)) * 26, UP, X * math.cos(g) + Z * math.sin(g), (30, 9, 34), JADE)
    for j in range(3):
        w.ring(c + UP * (40 + 44 * j), UP, 112, 38, 16, 18, RUBY if j == 1 else GOLD)
    for i in range(7):                                               # singing men with big moustaches
        a = (0.60, 2.54, 0.05, 3.09, 3.68, 5.06, 5.76)[i]
        o = np.array([math.cos(a), 0, math.sin(a)])
        q = o * 985 + UP * (G + 12)
        if W.unit(q) @ Z > 0.88 or np.linalg.norm(q) > 1090:
            continue
        k = 2.2
        person(w, q, UP, -o, (JADE, GOLD, RUBY)[i % 3], k=k, arms=((0.9, 0.7), (0.9, 0.7)))
        w.part = "tash"
        s = np.cross(UP, o)
        for e in (-1, 1):
            w.rod([q + UP * 84 * k - o * 24 * k, q + UP * 80 * k - o * 24 * k + s * 24 * k * e, q + UP * 88 * k - o * 22 * k + s * 36 * k * e], 13, 11, 27, W.BLUE, normal=-o)


def build(w):
    boy(w)
    jars(w)
    ground(w)
    above(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.10, base=1148, tall=88, wide=140)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "mouth", "hair", "collar", "lip", "jar", "wine", "brush", "lid", "note", "grape", "leaf", "vine", "press", "tash", "ground")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Barrels", "membrane": "Cutlery", "cytoplasm": ("Candlelit", "clumps"), "sky": "Pantry"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Butterfly", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
