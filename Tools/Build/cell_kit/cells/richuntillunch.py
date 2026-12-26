"""A crack in a hill where everything is shiny, and square."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "richuntillunch"
SEED = 4691
NAME = "They Were All Rich Until Lunch"
DESCRIPTION = "They found it at about nine o'clock. It was sticking out of the wall, and it was gold, and there was a lot of it. So they all threw their hats up. One of them has been dancing. One of them has bought a horse, or he has at least told a man that he is going to. One of them has written a letter to his wife and it says, dear Ann, sell the pig. Only it is a bit square, for gold. Every bit of it has got corners. You could play a game with it. It has got very thin lines on it, all going one way on this side and all going the other way on the next side, as if somebody had been round with a comb. There is an old man sitting at the back who has seen some before. He has not said anything yet. He is going to let them have their dinner first. The core is the big one. It did not tell them that it was gold. Nobody asked. It is iron, mostly, and it is very proud of its corners."
ORIGIN = {
    "maker": "iron, some bad smelling water and a lot of time",
    "today": "if it has got corners then it is not gold",
    "needs": "shining cubes growing out of dark rock on every side, big ones and little ones and ones half way through each other, every face combed with fine lines that turn the other way on the next face, men with picks and lamps throwing up their hats, one of them dancing on a barrel, an old man on a box with his chin on his hand, a wheelbarrow heaped with little cubes, a ladder, a letter, and one enormous cube in the middle with smaller ones growing out of its sides",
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


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def cube(w, c, ax, h, t, rows, skip=None, t2=None):
    """Six faces, each combed at right angles to the next. ax = three directions."""
    for i in range(3):
        n0, a, b = ax[i], ax[(i + 1) % 3], ax[(i + 2) % 3]
        for e in (-1, 1):
            n = n0 * e
            if skip is not None and n @ skip > 0.55:
                continue
            for j in range(rows):
                y = h * (2 * (j + 0.5) / rows - 1)
                m = max(1, int(round(2 * h / 92)))
                for k in range(m):
                    x = h * (2 * (k + 0.5) / m - 1)
                    q = t2 if t2 is not None and j % 2 else t
                    w.plate(c + n * h + a * y + b * x, n, b, (2 * h / rows * 0.88, 9 if q == GOLD else 19, 2 * h / m * 0.95), q)


def turn(seed):
    r = np.random.default_rng(seed)
    a = W.unit(r.normal(0, 1, 3))
    b = W.unit(np.cross(a, W.unit(r.normal(0, 1, 3))))
    return a, b, np.cross(a, b)


def big(w):
    """It is very proud of its corners."""
    w.part = "big"
    a = W.unit(np.array([0.62, 0.30, 0.72]))
    b = W.unit(np.cross(UP + X * 0.12, a))
    c = np.cross(a, b)
    ax = (a, c, b)
    cube(w, np.zeros(3), ax, 432, GOLD, 11, None, W.BLUE)
    w.part = "bud"                                                   # growing out of its sides
    for i, (n, p, q, h) in enumerate(((a, 0.55, -0.45, 96), (a, -0.35, 0.60, 62), (c, 0.40, 0.30, 110), (b, -0.45, 0.35, 90), (-b, 0.35, -0.45, 104), (b, 0.55, -0.60, 54), (-c, 0.3, 0.2, 90), (-a, -0.2, 0.4, 100))):
        k = [v for v in ax if abs(v @ n) < 0.5]
        o = n * 452 + k[0] * 432 * p + k[1] * 432 * q
        s = 0.5 + 0.3 * i
        u = W.unit(k[0] * math.cos(s) + k[1] * math.sin(s))
        cube(w, o + n * h * 0.62, (n, u, np.cross(n, u)), h, RUBY if i % 3 == 0 else JADE if i % 3 == 1 else GOLD, 4)


def seam(w):
    w.part = "cube"
    n = 0
    for i, d in enumerate(W.fibonacci(74)):
        if d @ Z > 0.58 or d[1] < -0.70:
            continue
        n += 1
        h = (46, 74, 58, 104, 40, 88)[n % 6]
        t = GOLD if n % 5 not in (0, 2) else (JADE if n % 2 else RUBY)
        cube(w, d * (1085 - h * 0.55), turn(i), h, t, 3 if h < 60 else 4 if h < 90 else 5, d, W.BLUE)
        if n % 3 == 0:                                               # half way through each other
            a, b = W.tangent_pair(d)
            cube(w, d * (1085 - h * 0.5) + a * h * 1.35 + b * h * 0.5, turn(i + 500), h * 0.62, t, 3, d, W.BLUE)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1152, tall=110, wide=140)


def hats(w):
    w.part = "miner"
    who = ((np.array([-430.0, -600.0, 620.0]), RUBY, 2.2), (np.array([-600.0, -560.0, 420.0]), JADE, 2.1), (np.array([420.0, -520.0, 640.0]), RUBY, 2.2), (np.array([620.0, -560.0, 330.0]), JADE, 2.0))
    for i, (c, t, k) in enumerate(who):
        person(w, c, UP, W.unit(-c * np.array([1, 0, 1]) + Z * 500), t, k=k, arms=((0.4, 1.7), (0.7, 1.4)))
        q = c + UP * (270 + 34 * (i % 2)) + X * (30 - 20 * i)
        n = W.unit(UP + X * (0.5 - 0.35 * i))
        w.ring(q, n, 48, 11, 26, 11, GOLD if i % 2 else W.BLUE)
        w.ring(q + n * 22, n, 25, 32, 13, 8, GOLD if i % 2 else W.BLUE)
    w.part = "barrel"
    for q, r_ in enumerate((46, 56, 56, 46)):
        w.ring(np.array([420.0, -640 + 30 * q, 640.0]), UP, r_, 27, 15, 11, JADE if q in (0, 3) else W.BLUE)
    w.part = "barrow"
    p, f, u, s = loose(np.array([-190.0, -720.0, 640.0]), UP, W.unit(np.array([0.9, 0, 0.3])))
    for e in (-1, 1):
        w.rod([p(-150, 60, 40 * e), p(0, 40, 44 * e), p(110, 0, 12 * e)], 12, 12, 56, RUBY, normal=u)
        w.plate(p(0, 74, 62 * e), s, f, (54, 11, 150), JADE)
    w.ring(p(126, -8), s, 32, 14, 13, 10, RUBY)
    for i in range(7):
        cube(w, p(-54 + 36 * (i % 4), 104 + 38 * (i // 4), 24 * (-1) ** i), turn(900 + i), 17, GOLD, 1)
    w.part = "old"                                                   # he has seen some before
    c = np.array([150.0, -700.0, 660.0])
    p, f, u, s = loose(c, UP, W.unit(np.array([-0.35, 0, 0.9])))
    w.plate(p(-6, 26), u, s, (72, 50, 84), W.BLUE)
    limb(w, [p(-4, 60), p(8, 142)], 31, RUBY, 28)
    ball(w, p(24, 186), 27, u, GOLD, 21, 9)
    for q in range(3):
        w.plate(p(50, 166 - 17 * q), W.unit(f + u * 0.2), u, (34 - 8 * q, 10, 22), W.BLUE)
    w.rod([p(10, 122, 32), p(56, 84, 30), p(52, 150, 10)], 12, 12, 30, RUBY, normal=s)
    for e in (-1, 1):
        w.rod([p(0, 58, 18 * e), p(62, 58, 20 * e), p(66, -10, 20 * e)], 17, 17, 38, JADE, normal=s)
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([np.array([700.0 + 40 * e, -420.0, -100.0]), np.array([760.0 + 40 * e, 480.0, -180.0])], 14, 14, 80, JADE, normal=Z)
    for q in range(11):
        t = (q + 0.5) / 11
        w.plate(np.array([700 + 60 * t, -420 + 900 * t, -100 - 80 * t]), Z, X, (13, 13, 60), JADE)


def build(w):
    big(w)
    hats(w)
    seam(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "big", "bud", "cube", "stone", "miner", "barrel", "barrow", "old", "ladder")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Masonry", "cytoplasm": ("Burr", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
