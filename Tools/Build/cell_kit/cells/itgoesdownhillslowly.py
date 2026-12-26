"""A mountain made of salt, going down a valley at about the speed of a fingernail."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itgoesdownhillslowly"
SEED = 4513
NAME = "It Is Coming, but Not Today"
DESCRIPTION = "The salt was at the bottom of an old sea. Then a good deal of rock came and sat on it, and salt does not like that, so it came up. It came up through three miles of rock like toothpaste, and out of the top, and now it is a mountain, and it is running down both sides. You cannot see it go. It does a yard in a year if there has been rain. It has got folds in it like a blanket that somebody has kicked off, red and white and green, and there are caves in the folds. The goats come up to lick it. There are two hundred goats, and they have licked a shelf right round the inside, just the height of a goat. The core is a very old lump of it that has been licked quite smooth. It is a bit sticky. It has asked if they would mind doing the back. They have started on the back."
ORIGIN = {
    "maker": "an old sea, three miles of rock and two hundred goats",
    "today": "if you push something down for long enough then it comes up somewhere else",
    "needs": "a cave of salt in great soft folds like a kicked off blanket, stripes of three colours running up and over and down in loops, clusters of clear square crystals in the hollows, goats of all sizes standing on a shelf that goes right round with their tongues out, one goat upside down for no reason, one on the very top of the core, a small salty stream with white edges, a bell on a string, a boy asleep in a hat, and a big smooth striped ball in the middle with lick marks",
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


def licked(w):
    """It has asked if they would mind doing the back."""
    w.part = "ball"
    for i in range(1500):
        y = 1 - 2 * (i + 0.5) / 1500
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        h = d[1] + 0.30 * math.sin(2.6 * d[0] + 1.0) + 0.22 * math.sin(3.4 * d[2] + 4 * d[1])
        q = math.sin(9.5 * h)
        grad = W.unit(np.array([0.30 * 2.6 * math.cos(2.6 * d[0] + 1.0), 1.0, 0.22 * 3.4 * math.cos(3.4 * d[2])]))
        along = np.cross(d, grad)
        w.plate(d * (494 + 7 * q), d, W.unit(along + 1e-3 * X), (31, 15, 52), RUBY if q > 0.45 else W.BLUE if q > -0.25 else JADE if q > -0.75 else GOLD)


def fold(la0, a, j):
    return la0 + 0.17 * math.sin(3 * a + 0.8 * j) + 0.10 * math.sin(5 * a - 0.5 * j + 1)


def folds(w):
    """Like a blanket that somebody has kicked off."""
    for j in range(15):
        la0 = -0.98 + 0.145 * j
        t = (RUBY, W.BLUE, JADE, W.BLUE, GOLD)[j % 5]
        if t is W.BLUE:
            continue
        w.part = "fold"
        n = max(16, int(math.tau * math.cos(la0) * 1070 / 74))
        for k in range(n):
            a0, a1 = math.tau * k / n, math.tau * (k + 1) / n
            R = lambda a: 1068 - 34 * math.sin(3 * a + 0.8 * j) - 24 * math.sin(7 * a + j)
            p, q = at(fold(la0, a0, j), a0) * R(a0), at(fold(la0, a1, j), a1) * R(a1)
            c = (p + q) / 2
            d = W.unit(c)
            if d @ Z > 0.88:
                continue
            f = W.unit(q - p)
            v = np.cross(d, f)
            for e in (-1, 0, 1):                                     # a rounded roll
                w.plate(c + v * 40 * e - d * (30 - 22 * abs(e)), W.unit(-d + v * 0.75 * e), f, (38, 18, np.linalg.norm(q - p) * 0.92), t)


def goat(w, c, u, f, t, k=1.0, lick=True):
    p, f, u, s = loose(c, u, f)
    w.part = "goat"
    limb(w, [p(-46 * k, 62 * k), p(0, 66 * k), p(44 * k, 66 * k)], 24 * k, t, 30 * k)
    for x in (-36, 34):
        for e in (-1, 1):
            w.rod([p(x * k, 46 * k, 14 * e * k), p(x * k, 2 * k, 15 * e * k)], 11 * k, 11 * k, 26 * k, t, normal=s)
    limb(w, [p(50 * k, 76 * k), p(72 * k, 104 * k)], 14 * k, t, 22 * k)
    w.part = "head"
    w.plate(p(88 * k, 112 * k), W.unit(u + f * 0.5), W.unit(f - u * 0.45), (24 * k, 24 * k, 44 * k), GOLD if t != GOLD else RUBY)
    w.part = "horn"
    for e in (-1, 1):
        w.rod([p(74 * k, 126 * k, 8 * e * k), p(62 * k, 156 * k, 14 * e * k), p(36 * k, 172 * k, 22 * e * k)], 9 * k, 9 * k, 24 * k, JADE if t != JADE else GOLD, normal=s, taper=lambda q: 1.2 - 0.6 * q)
    if lick:
        w.part = "tongue"
        w.plate(p(121 * k, 94 * k), W.unit(u + f * 0.3), W.unit(f + u * 0.1), (11 * k, 6 * k, 24 * k), RUBY if t != RUBY else JADE)
    w.part = "goat"
    w.plate(p(-64 * k, 84 * k), f, W.unit(u - f * 0.4), (9 * k, 8 * k, 22 * k), t)


def flock(w):
    """Just the height of a goat."""
    w.part = "shelf"
    n = 74
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.86:
            continue
        w.plate(on_(a, -190 + 40 * math.sin(2 * a), 930), W.unit(UP + on_(a, 0, 0.1)), np.cross(UP, on_(a, 0, 1)), (190, 20, math.tau * 930 / n * 0.93), W.BLUE)
    for i in range(19):
        a = math.tau * (i + 0.4) / 19
        if math.sin(a) > 0.80:
            continue
        o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1))
        g = 1.3 * math.sin(2.3 * i)
        f = W.unit(o * math.cos(g) + tan * math.sin(g))
        goat(w, on_(a, -178 + 40 * math.sin(2 * a), 900), UP, f, (GOLD, JADE, RUBY)[i % 3], 1.0 + 0.34 * math.sin(1.7 * i))
    goat(w, UP * 514, UP, W.unit(X * 0.75 + Z * 0.6), GOLD, 1.35)
    goat(w, np.array([-430.0, 850.0, 220.0]), W.unit(np.array([0.42, -0.9, -0.1])), W.unit(np.array([0.6, 0.2, 0.6])), RUBY, 1.3, False)
    for i, d in enumerate((spot(FACE, 0.72, -0.62, 1)[0], spot(FACE, -0.80, -0.42, 1)[0])):
        c = d * 690 - UP * 120
        w.part = "stone"
        w.plate(c - UP * 12, UP, X, (150, 24, 150), W.BLUE)
        goat(w, c, UP, W.unit(-d * np.array([1, 0, 1])), (JADE, GOLD)[i], 1.25)


def rest(w):
    r = np.random.default_rng(6)
    w.part = "cube"                                                  # clear square crystals in the hollows
    for i in range(26):
        d = at(-0.85 + 1.55 * ((i * 0.618) % 1), 2.39996 * i + 1)
        if d @ Z > 0.84:
            continue
        a, b = W.tangent_pair(d)
        for q in range(4):
            g = 2.39996 * q + i
            L = r.uniform(34, 66)
            w.plate(d * (1040 - 12 * q) + (a * math.cos(g) + b * math.sin(g)) * (18 + 27 * q), W.unit(d + r.normal(0, 0.35, 3)), W.unit(a + r.normal(0, 0.3, 3)), (L, L, L), (JADE, GOLD, W.BLUE)[(i + q) % 3])
    w.part = "stream"
    for i in range(64):
        t = i / 63
        c = on_(0.95 + 3.4 * t, -700 - 60 * math.sin(3 * t), 700 - 240 * t)
        t2 = t + 0.01
        f = W.unit(on_(0.95 + 3.4 * t2, -700 - 60 * math.sin(3 * t2), 700 - 240 * t2) - c)
        s = np.cross(UP, f)
        w.plate(c, UP, f, (62, 10, 34), JADE)
        for e in (-1, 1):
            w.plate(c + s * 49 * e + UP * 8, W.unit(UP + s * 0.4 * e), f, (22, 15, 32), GOLD if i % 3 else W.BLUE)
    p, f, u, s = loose(np.array([330.0, -640.0, 720.0]), W.unit(np.array([0, 0.94, 0.3])), np.array([-1.0, 0, 0.1]))
    w.part = "boy"                                                   # asleep in a hat
    limb(w, [p(-20, 20), p(40, 24), p(78, 28)], 22, RUBY, 26)
    for e in (-1, 1):
        limb(w, [p(-26, 16, 13 * e), p(-74, 42 + 10 * e, 14 * e), p(-116, 8, 16 * e)], 11, W.BLUE, 26)
    w.part = "hat"
    w.ring(p(108, 46), W.unit(u + f * 0.35), 38, 13, 26, 13, GOLD)
    w.ring(p(110, 58), W.unit(u + f * 0.35), 18, 24, 13, 8, GOLD)
    w.part = "bell"
    c = np.array([420.0, 330.0, 640.0])
    w.rod([c + UP * 60, c + UP * 330, c + UP * 480], 7, 7, 66, W.BLUE, normal=X)
    for q, R in enumerate((50, 44, 34, 20)):
        w.ring(c + UP * 24 * q, UP, R, 22, 10, 11, GOLD)
    w.plate(c - UP * 22, Z, UP, (16, 16, 34), RUBY)


def build(w):
    licked(w)
    flock(w)
    folds(w)
    rest(w)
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
    Q.first(w, "ball", "fold", "goat", "head", "horn", "tongue", "cube", "stream", "boy", "hat", "bell")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Constellation", "cytoplasm": ("Snowflake", "layers"), "sky": "Sierra"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Lacewing", "element": "Mass", "count": 4},
    {"species": "Hobby", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
