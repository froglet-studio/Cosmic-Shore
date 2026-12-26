"""A river that goes into a hill, a bucket of dye, and four villages who would like to know."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "supposedtobeus"
SEED = 4373
NAME = "That Was Not Supposed to Be Us"
DESCRIPTION = "The river goes into the hill at the top, and it goes in very fast, and it does not say where it is going. There are four villages round the bottom, and each one has got a spring, and each one has always said that the river is theirs. So one Sunday the schoolmaster went up with a bucket of green dye, which is quite safe, and tipped it in. And everybody went home, and sat round their own spring, and waited. They had made sandwiches. It took five days. The first village had put up some flags. The second village had a band. The third village had written a song about it. The core is the place in the middle where all of the water goes round and round and makes up its mind. It came out in the fourth village. They had not been told. It was wash day. Every sheet that they have got is green now, and so is the vicar."
ORIGIN = {
    "maker": "a river, a hill and an argument",
    "today": "if you want to know where it goes then put something in it",
    "needs": "the inside of a hill as a great tangle of round water pipes made by the river, all striped hoops you can see through with running water in the bottom of them, looping and crossing round the middle, one of them bright green all the way from the top to the bottom, a whirlpool in the core with three arms, four small villages on their ledges with houses and a church, one with flags, one with a band, one with a choir, and one with a long line of washing and some very surprised people",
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


def whirl(w):
    """Goes round and round and makes up its mind."""
    s = np.cross(UP, FACE)
    w.part = "whirl"
    rows = 27
    for i in range(rows):
        th = math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.sin(th) * 497 / 60))
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = s * math.cos(g) + UP * math.sin(g)
            d = FACE * math.cos(th) + o * math.sin(th)
            v = ((g + 2.1 * th * 1.6) * 3 / math.tau) % 3
            t = (JADE, GOLD, RUBY)[int(v)]
            if v % 1 > 0.62:
                continue
            f = W.unit(np.cross(d, o)) if i else s
            f = W.unit(f * 0.86 - W.unit(o * math.cos(th) - FACE * math.sin(th)) * 0.50)
            w.plate(d * (494 + 30 * math.sin(math.pi * (v % 1) / 0.62)), W.unit(d + np.cross(f, d) * 0.25 * math.cos(math.pi * (v % 1) / 0.62)), f, (52, 15, 58), t)


VILL = [(0.36, -330), (2.62, -400), (4.05, -300), (5.35, -380)]


def tunnel(w, pts, R, t, t2, water, gap=62):
    """Hoops that you can see through, with the water in the bottom."""
    q = W.resample(pts, gap)
    w.part = "tube"
    for i in range(len(q) - 1):
        c, f = (q[i] + q[i + 1]) / 2, W.unit(q[i + 1] - q[i])
        if c @ Z > 830 and abs(c[0]) < 330 and abs(c[1]) < 260:
            continue
        w.ring(c, f, R * (1 + 0.10 * math.sin(1.7 * i)), 27, 13, max(9, int(R / 6)), t if i % 4 else t2)
    w.part = "flow"
    z = W.resample(pts, 54)
    for i in range(len(z) - 1):
        c, f = (z[i] + z[i + 1]) / 2, W.unit(z[i + 1] - z[i])
        u = UP - f * (UP @ f)
        u = W.unit(u) if np.linalg.norm(u) > 0.25 else W.unit(-c + f * (c @ f))
        s = np.cross(u, f)
        for e in (-1, 0, 1):
            w.plate(c - u * (R * (0.52 - 0.12 * abs(e))) + s * R * 0.42 * e, W.unit(u - s * 0.4 * e), f, (R * 0.36, 9, 46), water)


def loop(a0, y0, a1, y1, k, turns, over):
    pts = []
    for t in np.linspace(0, 1, 60):
        a = a0 + (a1 - a0 + math.tau * turns) * t
        y = y0 + (y1 - y0) * t + 170 * math.sin(math.pi * t) * math.sin(2 * math.tau * t * k + a0)
        near = (a - math.pi / 2 + math.pi) % math.tau - math.pi       # keep the way in clear
        g = math.exp(-(near / 0.62) ** 2)
        if abs(y) < 480:
            y = y * (1 - g) + 480 * over * g
        R = min(math.sqrt(1050 ** 2 - y * y) - 60, 690 + 105 * math.sin(3 * math.pi * t + 2 * k))
        pts.append(on_(a, y, R))
    return pts


def water(w):
    top = np.array([0.0, 1040.0, 0.0])
    ends = [on_(a, y + 40, 850) for a, y in VILL]
    cols = [(RUBY, GOLD, W.BLUE), (GOLD, RUBY, W.BLUE), (RUBY, W.BLUE, W.BLUE), (JADE, JADE, JADE)]
    for i, (a, y) in enumerate(VILL):
        a0 = 0.9 + 1.6 * i
        pts = loop(a0, 660, a, y + 90, (0.9, 1.2, 0.7, 1.0)[i], (0.55, -0.75, 0.8, -0.9)[i], (1, 1, -1, 1)[i])
        pts = [on_(a0, 900, 330)] + pts + [ends[i] + UP * 10]
        tunnel(w, pts, 74 if i < 3 else 82, *cols[i])
    w.part = "fall"
    for k in range(11):
        a = math.tau * k / 11
        w.rod([on_(a, 1050, 150), on_(a, 940, 130), on_(a + 0.3, 800, 250), on_(a + 0.5, 690, 420)], 34, 10, 58, JADE if k % 3 else W.BLUE, normal=on_(a, 0, 1))
    c = on_(0.72, 735, 610)                                          # which is quite safe
    w.part = "ledge"
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(c + X * 62 * i + Z * 62 * j - UP * 14, UP, X, (58, 20, 58), W.BLUE)
    f = W.unit(-c * np.array([1, 0, 1]))
    person(w, c, UP, f, RUBY, k=1.7, arms=((1.3, 0.4), (1.2, 0.2)))
    w.part = "bucket"
    b = c + f * 104 + UP * 128
    o = W.unit(f * 0.8 - UP * 0.5)
    w.ring(b, o, 32, 52, 9, 11, GOLD)
    for q in range(3):
        w.rod([b + o * 30, b + o * 80 - UP * 40 + X * 12 * (q - 1), b + o * 100 - UP * 130 + X * 18 * (q - 1)], 17, 9, 44, JADE, normal=X)


def house(w, c, f, k, t, t2, church=False):
    p, f, u, s = loose(c, UP, f)
    w.part = "house"
    for a, b, wide in ((f, s, 1.0), (-f, s, 1.0), (s, f, 1.0), (-s, f, 1.0)):
        for y in range(2):
            for e in (-1, 1):
                w.plate(c + a * 44 * k + b * 22 * k * e + u * (22 + 41 * y) * k, a, u, (40 * k, 9, 38 * k), t)
    w.part = "roof"
    for e in (-1, 1):
        for q in range(2):
            for z in (-1, 1):
                w.plate(p((42 - 24 * q) * e * k, (92 + 22 * q) * k, 27 * z * k), W.unit(f * e + u * 1.05), s, (31 * k, 10, 50 * k), t2)
    w.part = "door"
    w.plate(p(51 * k, 18 * k), f, u, (22 * k, 8, 34 * k), t2)
    if church:
        w.part = "house"
        for y in range(5):
            w.ring(p(0, (24 + 44 * y) * k, 84 * k), u, 27 * k, 40 * k, 9, 6, t)
        for y in range(4):
            w.ring(p(0, (236 + 26 * y) * k, 84 * k), u, (27 - 7 * y) * k, 24 * k, 9, 6, t2)


def villages(w):
    for i, (a, y) in enumerate(VILL):
        o, s = -on_(a, 0, 1), np.cross(UP, -on_(a, 0, 1))
        g = on_(a, y, 850)
        w.part = "ledge"
        for x in range(-3, 4):
            for z in range(-2, 3):
                c = g + s * 74 * x + o * 66 * z - UP * 18
                if np.linalg.norm(c) < 1090:
                    w.plate(c, UP, s, (62, 24, 70), W.BLUE)
        t, t2 = ((GOLD, RUBY), (RUBY, GOLD), (GOLD, JADE), (RUBY, JADE))[i]
        house(w, g + s * 168 + o * 20, o, 1.0, t, t2, church=i % 2 == 0)
        house(w, g - s * 172 - o * 10, W.unit(o + s * 0.5), 0.95, t2 if i != 3 else GOLD, t)
        for q in range(4):
            c = g + o * 112 + s * (66 * q - 100)
            person(w, c, UP, W.unit(o * (1 if i < 3 else -1) + s * 0.3 * (q - 1.5)), (JADE, RUBY, GOLD, RUBY)[(q + i) % 4], k=1.25, arms=((0.6, 1.4), (0.6, 1.4)) if i == 3 else ((0.9, 0.4), (0.7, -0.4)))
            if i == 1:
                w.part = "horn"
                m = c + o * 34 + UP * 104
                w.rod([m, m + o * 46 + UP * 10], 9, 9, 24, GOLD, normal=s)
                w.ring(m + o * 60 + UP * 13, o, 19, 13, 8, 9, GOLD)
            if i == 2:
                w.part = "song"
                w.plate(c + o * 46 + UP * 86, W.unit(-o + UP * 0.5), s, (26, 6, 38), W.BLUE)
        w.part = "flag"
        if i == 0:
            A, B = g + s * 230 + UP * 250, g - s * 230 + UP * 230
            for q in range(15):
                e = A + (B - A) * (q + 0.5) / 15 - UP * 60 * math.sin(math.pi * (q + 0.5) / 15) + o * 70
                w.plate(e, o, UP, (22, 6, 36), (RUBY, JADE, GOLD)[q % 3])
                w.plate(e + UP * 24, o, s, (6, 6, 28), W.BLUE)
        if i == 3:                                                   # it was wash day
            A, B = g + s * 235 + UP * 240 + o * 60, g - s * 235 + UP * 240 + o * 60
            w.rod([A, (A + B) / 2 - UP * 26, B], 7, 7, 50, W.BLUE, normal=UP)
            for q in range(6):
                e = A + (B - A) * (q + 0.5) / 6 - UP * (22 * math.sin(math.pi * (q + 0.5) / 6) + 8)
                for y_ in range(3 if q % 2 == 0 else 2):
                    for x in (-1, 1):
                        w.plate(e + s * 16 * x - UP * (20 + 35 * y_), W.unit(o + UP * 0.2 * math.sin(q + y_)), UP, (29, 7, 32), JADE)


def build(w):
    whirl(w)
    villages(w)
    water(w)
    w.part = "hill"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138, hole=lambda d: d[1] > 0.97)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "whirl", "tube", "flow", "fall", "bucket", "house", "roof", "door", "horn", "flag")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "CaveFish", "element": "Space", "count": 4},
]
HIVES = []
