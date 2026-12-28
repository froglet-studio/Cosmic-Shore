"""Six round stone huts on a rock in the sea, and six hundred and eighteen steps."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "sixhundredsteps"
SEED = 4931
NAME = "Brother Fintan Has Gone Down for the Milk"
DESCRIPTION = "They wanted to be somewhere quiet. So they rowed out for a day until there was one sharp rock with nothing on it, and they thought, yes. There are six huts. They made them out of flat stones, going round and round and in and in until there was no more hole, and there is no glue, and in fourteen hundred years not one drop has come in. There are twelve monks and an abbot. They get up at two in the morning to sing. The puffins get up as well, because there is no choice about it. A puffin will live in anything that has got a door. The goat lives at the bottom, as it will not do the steps. So every day somebody goes down for the milk. It is six hundred and eighteen down and six hundred and eighteen up, there is no rail, and on Tuesday he got right to the top and somebody said good morning. The core is the biggest hut. It has got one small door and one lamp. From a long way off, in the dark, it is the only light there is, and it does not seem to know that."
ORIGIN = {
    "maker": "some men who found the village rather loud",
    "today": "if a puffin is in it then it is hers",
    "needs": "six beehive huts of flat stones on ledges all round, each going in and in to a point with a small square door and a light in it, puffins standing in the doorways, a stair of hundreds of steps winding down and round the rock to the sea, one monk far down it with two pails, others singing in a row with their mouths open, a bell, stone crosses, a goat, waves breaking up the rock, gannets diving, a leather boat, a storm coming, and in the middle the biggest hut of all with a lamp in its door",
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


def hut(w, d_, base, R, H, up, door, t, lit, n=11):
    """Flat stones, round and round and in and in."""
    s = W.unit(np.cross(up, door))
    for q in range(n):
        x = q / n
        r = R * math.sqrt(max(0.02, 1 - x ** 1.7))
        m = max(5, int(math.tau * r / 44))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m
            o = door * math.cos(g) + s * math.sin(g)
            if q < n * 0.44 and o @ door > 0 and abs(o @ s) * r < R * 0.27:
                continue
            w.plate(d_ + up * (H * (x + 0.5 / n)) + o * r, o, np.cross(up, o), (H / n * 0.86, 34, 41), t if q % 4 == 3 else W.BLUE)
    for e in (-1, 1):
        w.rod([d_ + door * R * 1.02 + s * R * 0.30 * e, d_ + door * R * 0.94 + s * R * 0.30 * e + up * H * 0.44], 17, 24, 30, t, normal=door)
    w.rod([d_ + door * R * 0.98 - s * R * 0.42 + up * H * 0.49, d_ + door * R * 0.98 + s * R * 0.42 + up * H * 0.49], 21, 30, 36, t, normal=door)


def big(w):
    """It does not seem to know that."""
    w.part = "hut"
    n = 23
    for q in range(n):
        la = -1.42 + 2.90 * (q + 0.5) / n
        r = math.cos(la)
        m = max(6, int(math.tau * r * 492 / 62))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (q % 2)) / m)
            x, y = d @ W.unit(np.cross(UP, FACE)), d @ UP
            if d @ FACE > 0 and abs(x) < 0.40 and -0.70 < y < 0.27:
                continue
            w.plate(d * (490 + 9 * math.sin(7 * k + 3 * q)), W.unit(d + UP * 0.12), np.cross(UP, d), (54, 24, 58), RUBY if q % 6 == 5 else W.BLUE)
    w.part = "door"
    for e in (-1, 1):
        for q in range(9):
            p, n_ = spot(FACE, 0.31 * e, -0.60 + 0.092 * q, 506)
            w.plate(p, n_, UP, (56, 34, 41), GOLD)
    for q in range(9):
        p, n_ = spot(FACE, -0.32 + 0.08 * q, 0.235, 508)
        w.plate(p, n_, UP, (36, 36, 50), GOLD)
    w.part = "lamp"
    c, n_ = spot(FACE, 0, -0.26, 470)
    ball(w, c, 58, UP, GOLD, 24, 14, tall=1.25)
    for q in range(14):
        g = math.tau * q / 14
        o = X * math.cos(g) + UP * math.sin(g)
        w.rod([c + FACE * 30 + o * 82, c + FACE * 34 + o * (112 if q % 2 else 128)], 12, 10, 24, GOLD, normal=FACE)
    w.part = "cross"
    c = UP * 520
    for q in range(4):
        w.plate(c + UP * (20 + 44 * q), Z, UP, (34, 30, 42), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 118 + X * 40 * e, Z, X, (32, 30, 42), W.BLUE)
    w.ring(c + UP * 118, Z, 48, 16, 12, 14, GOLD)


HUTS = [(0.42, -160, 830), (2.66, -120, 830), (3.42, 40, 850), (4.22, 170, 800), (5.05, 60, 830), (5.86, -60, 850)]


def huts(w):
    for i, (a, y, r) in enumerate(HUTS):
        door = W.unit(-on_(a, 0, 1) + Z * 0.55)
        c = on_(a, y, r)
        w.part = "small"
        hut(w, c, None, 132, 262, UP, door, (JADE, RUBY, GOLD)[i % 3], True)
        w.part = "puffin"
        puffin(w, c + door * 158, door, 1.35)
        w.part = "ledge"
        for q, R in enumerate((60, 120, 176)):
            w.ring(c - UP * 16, UP, R, 17, 52, max(6, int(math.tau * R / 62)), W.BLUE)


def puffin(w, c, f, k):
    s = W.unit(np.cross(UP, f))
    w.rod([c + UP * 14 * k, c + UP * 58 * k], 40 * k, 36 * k, 26 * k, RUBY, normal=f)
    w.plate(c + UP * 34 * k + f * 23 * k, f, UP, (28 * k, 8, 42 * k), W.BLUE)
    w.plate(c + UP * 78 * k, UP, f, (32 * k, 28 * k, 30 * k), W.BLUE)
    w.plate(c + UP * 96 * k, UP, f, (30 * k, 9, 32 * k), RUBY)
    for q, t in enumerate((GOLD, JADE, GOLD)):
        w.plate(c + UP * 76 * k + f * (22 + 11 * q) * k, f, UP, (12 * k, 9 * k, (30 - 8 * q) * k), t)
    for e in (-1, 1):
        w.plate(c + s * 10 * e * k + f * 10 * k, UP, f, (15 * k, 8, 26 * k), GOLD)


def stair(w):
    w.part = "step"
    N = 300
    turns = 1.72
    for i in range(N):
        t = i / N
        a = 2.62 + math.tau * turns * t
        y = 430 - 1010 * t
        R = 1010 if abs(y) < 420 else math.sqrt(1080 ** 2 - y * y)
        if math.sin(a) > 0.80:
            continue
        w.plate(on_(a, y, R), UP, on_(a, 0, 1), (34, 19, 128), GOLD if i % 6 == 0 else RUBY)
    w.part = "fintan"
    t = 0.80
    a = 2.62 + math.tau * turns * t
    y = 430 - 1010 * t
    c = on_(a, y + 10, 960)
    g = on_(a - math.pi / 2, 0, 1)
    person(w, c, UP, g, RUBY, legs=RUBY, k=1.7, arms=((0.3, 0.2), (0.3, 0.2)))
    for e in (-1, 1):
        b = c + on_(a, 0, 1) * 60 * e + UP * 30
        for q in range(2):
            w.ring(b + UP * 24 * q, UP, 24 + 4 * q, 21, 9, 9, GOLD)
    w.part = "monk"                                                  # at two in the morning
    for i in range(7):
        c = np.array([-540.0 + 82 * i, -700.0 - 10 * (i % 2), 560.0 + 34 * math.sin(math.pi * i / 6)])
        g = W.unit(np.array([0.25 * (3 - i) / 3, 0, 1]))
        for q in range(4):
            w.ring(c + UP * (18 + 34 * q), UP, 42 - 5 * q, 30, 13, 9, JADE if i % 2 else RUBY)
        ball(w, c + UP * 172, 28, UP, W.BLUE, 16, 9)
        w.ring(c + UP * 164 + g * 31, g, 11, 9, 7, 7, GOLD)
        w.plate(c + UP * 112 + g * 48, W.unit(UP + g * -0.6), g, (56, 9, 36), GOLD)
    w.part = "goat"
    p, f, u, s = loose(np.array([440.0, -745.0, 600.0]), UP, W.unit(np.array([-0.8, 0, 0.55])))
    w.rod([p(-62, 84), p(0, 88), p(54, 92)], 58, 50, 38, W.BLUE, normal=UP)
    w.rod([p(56, 100), p(86, 146)], 30, 28, 32, W.BLUE, normal=s)
    w.rod([p(88, 156), p(136, 138)], 30, 28, 30, W.BLUE, normal=s, taper=lambda t: 1.15 - 0.35 * t)
    w.plate(p(124, 108), f, u, (13, 12, 34), GOLD)
    for e in (-1, 1):
        w.rod([p(84, 174, 13 * e), p(66, 214, 20 * e), p(28, 226, 28 * e)], 13, 12, 26, GOLD, normal=s, taper=lambda t: 1.2 - 0.7 * t)
        for x in (-48, 44):
            w.rod([p(x, 56, 19 * e), p(x, 4, 19 * e)], 15, 15, 28, JADE, normal=f)


def sea(w):
    w.part = "wave"
    for i in range(4):
        y0 = -520 - 100 * i
        R = math.sqrt(1080 ** 2 - y0 * y0) - 60
        for k in range(58):
            a = math.tau * k / 58
            h = 150 * abs(math.sin(3.5 * a + 0.9 * i)) ** 3 * (1 if i < 2 else 0.4)
            c = on_(a, y0 + h, R)
            if math.sin(a) > 0.90 and i < 2:
                continue
            w.plate(c, W.unit(UP + on_(a, 0, -0.5 - h / 160)), on_(a + math.pi / 2, 0, 1), (88, 17, math.tau * R / 58 * 0.9), GOLD if h > 118 else (JADE if i % 2 == 0 else W.BLUE))
    w.part = "gannet"
    for i in range(12):
        a = 2.55 + 0.42 * i
        c = on_(a, 560 - 90 * (i % 4), 600 + 60 * math.sin(2 * i))
        if np.linalg.norm(c) < 640:
            continue
        f = W.unit(-UP + on_(a + math.pi / 2, 0, 0.5 if i % 3 else 1.6))
        s = W.unit(np.cross(f, on_(a, 0, 1)))
        w.rod([c - f * 46, c, c + f * 40], 26, 23, 34, W.BLUE, normal=s, taper=lambda t: 0.7 + 0.5 * t)
        w.plate(c + f * 62, f, s, (13, 26, 13), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 14 * e, c + s * 70 * e - f * 30, c + s * 108 * e - f * 84], 33, 7, 48, RUBY if i % 2 else W.BLUE, normal=np.cross(f, s), taper=lambda t: 1.1 - 0.6 * t)
    w.part = "cloud"                                                 # a storm coming
    for i in range(34):
        d = at(0.62 + 0.24 * (i % 4) * 0.8, 0.5 + 2.399 * i)
        if d @ Z > 0.70:
            continue
        s = W.unit(np.cross(UP, d))
        for q in range(3):
            c = d * 1090 + d * -20 * q - UP * 0 + W.unit(np.cross(d, s)) * 34 * (q - 1)
            L = 120 - 30 * abs(q - 1)
            w.rod([c - s * L, c + s * L], 32, 16, 74, W.BLUE if i % 5 else RUBY, normal=d)


def build(w):
    big(w)
    stair(w)
    huts(w)
    sea(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hut", "door", "lamp", "cross", "small", "puffin", "ledge", "step", "fintan", "monk", "goat", "wave", "gannet", "cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Captainsbeard", "cytoplasm": ("Guidinglight", "rays"), "sky": "Backintheday"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
