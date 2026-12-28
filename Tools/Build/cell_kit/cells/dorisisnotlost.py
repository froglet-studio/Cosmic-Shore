"""The end of a new tunnel, under a city, on the day that it should have come out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned, line

KEY = "dorisisnotlost"
SEED = 4139
NAME = "Doris Is Not Lost"
DESCRIPTION = "She is a hundred and forty metres long and she weighs the same as two hundred elephants, and she has got a name, because it is bad luck if they have not. She has got teeth all over her face. She goes round, very slowly, and leans, and she can do a whole street before lunch, and behind her there is a tunnel with a floor and lights in it. She was meant to come up at the library. She has been through a wine cellar. She has been through the corner of a swimming bath. She has been through a Roman, who was lying down, and somebody's shed, from underneath. There are eleven men on the back with a very large map, and it is being turned round. The core is Doris. She is not lost. She knows exactly where she is. She is here."
ORIGIN = {
    "maker": "a library, a map and a very large set of teeth",
    "today": "if you go round and lean then you will come out somewhere",
    "needs": "the inside of a round concrete tunnel made of rings of curved blocks bolted together, a colossal turning wheel of steel with spokes and rolling cutters and teeth filling the end of it with gaps to fly through, pipes and cables and a moving belt of rubble along the walls, all the things she has gone through sticking in, wine racks, a diving board, a shed, a Roman, men in helmets turning a map round, lamps in rows, and one enormous calm face",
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


def doris(w):
    """She has got teeth all over her face."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.13, [(16, RUBY, 30), (47, W.BLUE, 28), (79, JADE, 25)], lid=0.48, colour=JADE)
    arc(w, FACE, UP, [(-0.28, -0.22), (-0.15, -0.31), (0.0, -0.34), (0.15, -0.31), (0.28, -0.22)], 34, 24, RUBY, lift=490)
    n = FACE
    w.part = "wheel"
    for r0, tm, wide in ((575, JADE, 58), (760, RUBY, 34), (965, GOLD, 74)):
        m = int(math.tau * r0 / 78)
        for k in range(m):
            g = math.tau * k / m
            d = s * math.cos(g) + UP * math.sin(g)
            w.plate(d * r0, d, np.cross(n, d), (92 if r0 != 760 else 50, wide * 0.55, 72), tm)
    for k in range(8):
        g = math.tau * k / 8 + math.pi / 8
        d = s * math.cos(g) + UP * math.sin(g)
        t = np.cross(n, d)
        w.part = "spoke"
        for e in (-1, 1):
            w.rod([d * 610 + t * 44 * e, d * 930 + t * 66 * e], 30, 84, 66, GOLD, normal=t)
        w.part = "cutter"                                            # she goes round, very slowly, and leans
        for q in range(4):
            c = d * (644 + 82 * q) + n * 26
            w.ring(c, t, 31, 26, 17, 9, JADE if q % 2 else W.BLUE)
            w.ring(c, t, 9, 60, 14, 5, RUBY)
        w.part = "tooth"
        h = g + math.pi / 8
        d = s * math.cos(h) + UP * math.sin(h)
        for q in range(-3, 4):
            f = s * math.cos(h + 0.085 * q) + UP * math.sin(h + 0.085 * q)
            w.rod([f * 958 + n * 48, f * 948 + n * 104], 42, 34, 32, RUBY, normal=f, taper=lambda t: 1.2 - 0.8 * t)
            if abs(q) < 3:
                w.rod([f * 590 + n * 46, f * 604 + n * 96], 32, 28, 28, RUBY, normal=f, taper=lambda t: 1.2 - 0.8 * t)


def lining(w):
    """Behind her there is a tunnel with a floor and lights in it."""
    w.part = "ringblock"
    for j in range(15):
        z = -1050 + 150 * j
        R = math.sqrt(max(0, 1136 ** 2 - z * z))
        if R < 330 or z > 880:
            continue
        m = 11 if R > 700 else 8
        for k in range(m):                                           # curved blocks, bolted together
            g0 = math.tau * (k + 0.31 * j) / m
            for q in range(4):
                g = g0 + math.tau * (q + 0.5) / m / 4.25
                d = X * math.cos(g) + UP * math.sin(g)
                nn = W.unit(d * R + Z * z)
                w.plate(d * R + Z * z, nn, np.cross(Z, d), (138, 20, math.tau * R / m / 4.3), W.BLUE)
            if R > 700:
                w.part = "bolt"
                g = g0 + math.tau * 0.10 / m
                d = X * math.cos(g) + UP * math.sin(g)
                w.plate(W.unit(d * R + Z * z) * 1112, W.unit(d * R + Z * z), Z, (22, 20, 22), GOLD)
                w.part = "ringblock"


def runs(w):
    r = np.random.default_rng(14)
    line = lambda g, R: [(X * math.cos(g) + UP * math.sin(g)) * min(R, math.sqrt(1060 ** 2 - z * z)) + Z * z for z in np.linspace(-820, 860, 30)]
    for g, tm, wide in ((0.42, JADE, 30), (0.50, RUBY, 30), (0.58, GOLD, 30), (2.62, JADE, 44), (2.74, W.BLUE, 24)):
        w.part = "pipe"
        w.rod(line(g, 1010), wide, wide * 0.8, 62, tm, normal=lambda q: W.unit(q * np.array([1, 1, 0])))
    w.part = "lamp"
    for g in (1.15, 1.99):
        for q in line(g, 1000)[1::2]:
            w.plate(q, W.unit(q * np.array([1, 1, 0])), Z, (32, 16, 74), GOLD)
    w.part = "belt"
    P = line(3.40, 930)
    w.rod([q - X * 0 for q in P], 118, 13, 58, RUBY, normal=UP)
    w.part = "rubble"
    for q in P[1:]:
        for j in range(2):
            b = r.uniform(24, 46)
            w.plate(q + X * r.uniform(-36, 36) + UP * (16 + b / 2) + Z * 27 * j, W.unit(r.normal(0, 1, 3)), r.normal(0, 1, 3), (b, b, b), (W.BLUE, JADE, GOLD)[int(r.integers(3))])
    w.part = "track"
    for e in (-1, 1):
        w.rod([X * 105 * e + UP * -(math.sqrt(1050 ** 2 - z * z) if abs(z) > 700 else 770) + Z * z for z in np.linspace(-690, 880, 28)], 15, 17, 60, GOLD, normal=UP)
    for z in np.arange(-690, 890, 74.0):
        y = -(math.sqrt(1050 ** 2 - z * z) if abs(z) > 700 else 770) - 18
        w.plate(np.array([0, y, z]), UP, X, (26, 13, 290), W.BLUE if int(z) % 3 else JADE)


def been(w):
    """She has been through a wine cellar."""
    w.part = "wine"
    c = np.array([-690.0, -300.0, 470.0])
    n = W.unit(np.array([0.72, 0.25, 0.10]))
    s = W.unit(np.cross(UP, n))
    v = np.cross(n, s)
    for x in range(-2, 3):
        for y in range(-2, 2):
            q = c + s * 74 * x + v * 74 * y
            w.ring(q, n, 25, 34, 13, 8, GOLD if (x + y) % 2 else RUBY)
            if (x * 3 + y) % 4:
                w.rod([q - n * 30, q + n * 40, q + n * 78], 19, 19, 40, JADE, normal=v, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "bath"                                                  # the corner of a swimming bath
    c = np.array([740.0, 430.0, 330.0])
    for x in range(-2, 3):
        for z in range(-2, 3):
            w.plate(c + np.array([62.0 * x, 0, 62.0 * z]), UP, X, (57, 15, 57), JADE if (x + z) % 2 else W.BLUE)
    w.rod([c - X * 60 + UP * 26, c - X * 300 + UP * 34], 60, 13, 56, GOLD, normal=UP)
    person(w, c - X * 262 + UP * 42, UP, -X, RUBY, k=1.7, arms=((0.8, 1.1), (0.9, 1.1)))
    w.part = "shed"                                                  # somebody's shed, from underneath
    c = np.array([-420.0, 830.0, 260.0])
    for x in range(-2, 3):
        for e in (-1, 1):
            w.plate(c + np.array([42.0 * x, 0, 92.0 * e]), Z, UP, (38, 12, 150), GOLD)
            w.plate(c + np.array([42.0 * x, 104, 48.0 * e]), W.unit(UP + Z * 0.8 * e), X, (118, 13, 40), RUBY)
    w.part = "roman"                                                 # who was lying down
    c = np.array([735.0, -330.0, 440.0])
    d = W.unit(np.array([-0.25, 0.05, -1.0]))
    s = np.cross(UP, d)
    for x in (-1, 0, 1):
        w.rod([c - d * 200 + s * 74 * x - UP * 26, c + d * 170 + s * 74 * x - UP * 26], 68, 18, 70, W.BLUE, normal=UP)
    w.rod([c - d * 90, c + d * 50], 70, 36, 46, GOLD, normal=UP)
    for e in (-1, 1):
        w.rod([c - d * 92 + s * 20 * e, c - d * 200 + s * 24 * e], 27, 26, 48, GOLD, normal=UP)
    ball(w, c + d * 96, 34, UP, GOLD, 21, 10)
    w.rod([c + d * 96 + UP * 36 - s * 40, c + d * 96 + UP * 56, c + d * 96 + UP * 36 + s * 40], 46, 15, 30, RUBY, normal=d)
    G = -775.0                                                       # it is being turned round
    w.part = "map"
    m = np.array([0.0, -560.0, 640.0])
    for x in range(-3, 4):
        for z in range(-2, 3):
            w.plate(m + np.array([50.0 * x, 10 * math.sin(1.4 * x), 50.0 * z]), UP, X, (47, 7, 47), JADE if (x + 2 * z) % 4 == 0 else W.BLUE if (x + z) % 3 else GOLD)
    for i in range(7):
        a = 0.45 + math.tau * i / 7
        o = np.array([math.cos(a), 0, math.sin(a)])
        q = m + o * np.array([225, 0, 175]) + UP * -140
        if np.linalg.norm(q) < 1080:
            person(w, q, UP, -o, (GOLD, RUBY, JADE)[i % 3], k=1.7, arms=((0.8, 0.5), (0.9, 0.5)))


def build(w):
    doris(w)
    been(w)
    runs(w)
    lining(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None if d @ Z > -0.3 else (RUBY, None, JADE, None)[int((math.atan2(d[1], d[0]) + 7) * 2.2) % 4])
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "face", "wheel", "spoke", "cutter", "tooth", "wine", "bath", "shed", "roman", "map", "pipe", "lamp", "belt", "rubble", "track", "bolt")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Clockwork", "cytoplasm": ("Digdeep", "layers"), "sky": "Knockingoff"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "StarMole", "element": "Mass", "count": 3},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
