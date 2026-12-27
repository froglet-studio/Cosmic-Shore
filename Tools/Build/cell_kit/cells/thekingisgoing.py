"""The inside of a waxworks, on the third day of the hot weather."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "thekingisgoing"
SEED = 5076
NAME = "It Is Thirty-Four Degrees and the King Is Going"
DESCRIPTION = "It always starts with the ears. There are forty famous people in here, and they were all very like, and that was on Monday. The opera singer has been holding the same note since 1962, and now it is running down her front. The pirate has got two hooks. That is not a hook, that is his other hand. The man who went to the moon is looking at his boots, because that is where his chin is. The night watchman has got one fan. He goes round and gives them each a minute. He knows that he ought to start with the queens, but he goes to the cook first, because nobody ever comes to see the cook. The ropes are up, and the little cards are out, and it is quite hard to say who they are about. Two gentlemen on the end have been shaking hands for sixty years and now they can not stop. The core is the king. His crown is over one ear, and then it was over the other, and he has never once let go of his expression. He is not melting. He is leaning."
ORIGIN = {
    "maker": "a lady with some candles and a very good memory for faces",
    "today": "if his chin moves then fetch the fan",
    "needs": "a round hall with velvet curtains and gold rope, famous people standing on boxes all round the wall with cards in front of them, each one leaning a different way with drips running off it and a pool on the floor, a pirate, a lady singing with her mouth open, a man in a round space helmet, a cook with a tall hat, two gentlemen joined at the hand, a big fan on a stand with ribbons blowing from it, a thermometer that has gone right up, a chandelier with bent candles, and in the middle the head of a king with one eye lower than the other, and his crown sliding off",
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


def king(w):
    """He is not melting. He is leaning."""
    w.part = "king"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if math.hypot(x + 0.36, y - 0.26) < 0.15 or math.hypot(x - 0.38, y - 0.02) < 0.15:
                return None
            run = 0.10 * math.sin(9 * x) + 0.06 * math.sin(23 * x)
            if y < -0.42 + run + 0.20 * abs(x):
                return GOLD                                          # a beard, on its way
            if math.hypot(x - 0.60, y + 0.20) < 0.14 or math.hypot(x + 0.62, y + 0.02) < 0.14:
                return RUBY
            return W.BLUE
        return GOLD if d[1] > -0.5 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "drip"
    for i in range(17):
        x = -0.72 + 1.44 * i / 16
        L = 90 + 130 * abs(math.sin(2.7 * i)) + 40 * math.sin(i)
        p, n = spot(FACE, x, -0.60 + 0.16 * abs(x), 512)
        t = GOLD if i % 4 else W.BLUE
        w.rod([p, p - UP * L * 0.5 + FACE * 34, p - UP * L + FACE * 38], 42, 36, 42, t, normal=FACE, taper=lambda s: 1.15 - 0.55 * s + 0.35 * s ** 6)
        if i % 3 == 1:
            ball(w, p - UP * (L + 66) + FACE * 38, 22, UP, t, 16, 10, tall=1.4)
    w.part = "eye"
    round_eye(w, -0.36, 0.26, [(78, 22, JADE), (52, 24, W.BLUE), (24, 24, RUBY)], 512)
    round_eye(w, 0.38, 0.02, [(78, 22, JADE), (52, 24, W.BLUE), (24, 24, RUBY)], 512)
    for e, y0 in ((-1, 0.50), (1, 0.24)):
        P = [spot(FACE, 0.37 * e + (t - 0.5) * 0.42, y0 + 0.06 * math.sin(math.pi * t) - 0.13 * t, 524)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, 46, 34, 40, GOLD, normal=FACE)
    w.part = "nose"
    P = [spot(FACE, 0.0, 0.16, 508)[0], spot(FACE, 0.03, -0.06, 566)[0], spot(FACE, 0.10, -0.30, 590)[0], spot(FACE, 0.13, -0.52, 580)[0]]
    w.rod(P, 74, 62, 42, W.BLUE, normal=FACE, taper=lambda t: 0.8 + 0.5 * t - 0.75 * t ** 5)
    w.part = "crown"
    n = W.unit(UP + X * 0.62 + FACE * 0.10)
    u = W.unit(np.cross(n, FACE)); v = np.cross(u, n)
    o = n * 420
    for q in range(3):
        for k in range(30):
            g = math.tau * k / 30
            d = u * math.cos(g) + v * math.sin(g)
            c = o + d * (372 + 10 * q) + n * (30 + 44 * q)
            if np.linalg.norm(c) < 508:
                c = c * 508 / np.linalg.norm(c)
            w.plate(c, d, n, (math.tau * 372 / 30 * 0.88, 24, 39), (GOLD, RUBY if k % 2 else JADE, GOLD)[q])
    for k in range(10):
        g = math.tau * k / 10
        d = u * math.cos(g) + v * math.sin(g)
        c = o + d * 394 + n * 150
        L = 150 - 40 * (k % 3 == 1)
        w.rod([c, c + n * L * 0.6 + d * 14, c + n * L + d * (30 + 44 * (k % 3 == 1)) - UP * 20 * (k % 3 == 1)], 62, 24, 40, GOLD, normal=d, taper=lambda t: 1.2 - 0.85 * t)
        ball(w, c + n * (L + 36) + d * 34, 20, n, RUBY if k % 2 else JADE, 15, 9)


def figure(w, i, a, y, r, k, t, kind):
    """Very like, on Monday."""
    o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    c = on_(a, y, r)
    w.part = "box"
    for q in range(3):
        for j in range(3):
            w.plate(c + v * (j - 1) * 56 * k + o * 62 * k + UP * (-22 - 34 * q), o, UP, (50 * k, 16, 31), (RUBY, W.BLUE, RUBY)[q])
    w.plate(c - UP * 4, UP, v, (126 * k, 13, 164 * k), W.BLUE)
    w.plate(c + o * 124 * k - UP * 50, W.unit(o + UP * 0.6), v, (40, 9, 66), GOLD)
    w.part = "pool"
    for q, R in enumerate((34, 70)):
        w.ring(c + UP * 8, UP, R * k, 32 * k, 9, 7 + 6 * q, t)
    w.part = "famous person"
    lean = v * (0.34 * math.sin(2.3 * i + 1)) + o * 0.12
    up = W.unit(UP + lean)
    b = c + UP * 14
    w.rod([b, b + UP * 70 * k, b + up * 160 * k], 96 * k, 74 * k, 42 * k, t, normal=o, taper=lambda s: 1.25 - 0.45 * s)
    h = b + up * 160 * k
    w.rod([h, h + W.unit(up + lean) * 90 * k], 92 * k, 60 * k, 44 * k, JADE if t != JADE else RUBY, normal=o)
    head = h + W.unit(up + lean) * 132 * k + lean * 30 * k
    ball(w, head, 42 * k, UP, W.BLUE, 24 * k, 12 * k, tall=1.25)
    for e in (-1, 1):
        s0 = h + up * 76 * k + v * 44 * k * e
        out = 0.9 if (kind == "singer" or e > 0) else 0.3
        w.rod([s0, s0 + (v * e * out - UP * 0.4) * 70 * k + o * 20 * k, s0 + (v * e * out * 1.2 - UP * (0.2 if kind == "singer" else 1.5)) * 96 * k + o * 40 * k, s0 + (v * e * out * 1.25 - UP * (0.9 if kind == "singer" else 2.3)) * 100 * k + o * 42 * k], 26 * k, 24 * k, 36 * k, t, normal=o, taper=lambda s: 1.15 - 0.6 * s)
        w.plate(head + v * 17 * k * e + o * 46 * k + UP * (8 + 9 * e) * k, o, UP, (11 * k, 10, 13 * k), RUBY)
    top = head + UP * 58 * k
    if kind == "pirate":
        for j in range(5):
            w.plate(top + v * (j - 2) * 30 * k + UP * (14 - 7 * abs(j - 2)) * k + o * 12, o, UP, (27 * k, 14, 40 * k), GOLD)
    elif kind == "cook":
        w.rod([top, top + UP * 60 * k, top + UP * 92 * k + v * 46 * k], 64 * k, 60 * k, 38 * k, GOLD, normal=o)
    elif kind == "moon":
        w.ring(head + o * 14 * k, o, 66 * k, 24 * k, 20, 13, GOLD); w.ring(head, UP, 74 * k, 20 * k, 14, 13, GOLD)
    elif kind == "singer":
        w.ring(head + o * 50 * k - UP * 20 * k, o, 15 * k, 11 * k, 10, 6, GOLD)
        for j in range(5):
            w.rod([top + v * (j - 2) * 14 * k, top + v * (j - 2) * 30 * k + UP * 60 * k], 17 * k, 13 * k, 34 * k, GOLD, normal=o)
    elif kind == "queen":
        w.ring(top + UP * 6 * k, UP, 32 * k, 20 * k, 22 * k, 9, GOLD)
    else:
        w.ring(top, UP, 50 * k, 30 * k, 10, 9, GOLD); w.rod([top, top + UP * 62 * k + v * 10], 52 * k, 48 * k, 34 * k, GOLD, normal=o)
    w.part = "running"
    for j in range(5):
        p = b + up * (60 + 24 * j) * k + v * (j - 2) * 23 * k + o * 62 * k
        w.rod([p, p - UP * (40 + 16 * ((i + j) % 3)) * k], 15 * k, 14, 34, W.BLUE, normal=o)


def hall(w):
    KIND = ("pirate", "singer", "moon", "cook", "queen", "hat")
    A0, A1 = math.pi / 2 + 0.74, math.pi / 2 + math.tau - 0.74
    B0, B1 = math.pi / 2 + 1.02, math.pi / 2 + math.tau - 1.32
    for i in range(10):
        figure(w, i, B0 + (B1 - B0) * i / 9, -400, 745, 1.28, (RUBY, GOLD, JADE)[i % 3], KIND[i % 6])
    for i in range(9):
        a = A0 + (A1 - A0) * (i + 1.0) / 10
        figure(w, i + 11, a, 150, 830, 1.1, (JADE, RUBY, GOLD)[i % 3], KIND[(i * 5 + 1) % 6])
    w.part = "curtain"
    n = 76
    for k in range(n):
        a = A0 - 0.1 + (A1 - A0 + 0.2) * (k + 0.5) / n
        rr = 985 + 22 * math.cos(k * math.pi / 2)
        for q in range(8):
            y = -540 + 134 * q
            if math.hypot(y, rr) > 1120:
                continue
            w.plate(on_(a, y, rr), W.unit(on_(a, 0, 1) + 0.6 * math.sin(k * math.pi / 2 + 0.4) * on_(a + math.pi / 2, 0, 1)), UP, (62, 14, 118), GOLD if q in (0, 7) else RUBY if k % 19 < 5 else W.BLUE)
    w.part = "gold rope"
    m = 26
    for k in range(m):
        a = A0 + (A1 - A0) * (k + 0.5) / m
        c = on_(a, -560, 560)
        w.rod([c - UP * 20, c + UP * 90], 17, 17, 40, GOLD, normal=X)
        ball(w, c + UP * 104, 15, UP, GOLD, 14, 9)
        if k < m - 1:
            b = on_(a + (A1 - A0) / m, -560, 560)
            w.rod([c + UP * 84 + (b - c) * t - UP * 40 * math.sin(math.pi * t) for t in np.linspace(0.06, 0.94, 5)], 17, 17, 34, RUBY, normal=UP)
    w.part = "fan"                                                   # they each get a minute
    c = np.array([-430.0, -480.0, 640.0])
    o = W.unit(np.array([-0.55, 0.1, 0.6])); u = W.unit(np.cross(UP, o)); v = np.cross(o, u)
    w.rod([c - UP * 130, c - UP * 10], 24, 24, 42, JADE, normal=X)
    w.ring(c - UP * 140, UP, 56, 34, 18, 10, JADE)
    h = c + UP * 110
    for R in (118, 62):
        w.ring(h + o * 20, o, R, 13, 14, int(R / 5), JADE)
    for j in range(4):
        for q in range(3):
            g = math.tau * j / 4 + 0.2 * q
            d = u * math.cos(g) + v * math.sin(g)
            w.plate(h + d * (30 + 28 * q), W.unit(o + 0.5 * np.cross(o, d)), d, (34 + 12 * q, 10, 27), GOLD)
    for j in range(5):
        p = h + u * (j - 2) * 44 + o * 40
        w.rod([p + o * 160 * t + UP * 18 * math.sin(7 * t + j) for t in np.linspace(0, 1, 6)], 12, 10, 30, RUBY, normal=UP)
    person(w, c + np.array([120.0, -140.0, 40.0]), UP, W.unit(np.array([-0.7, 0, 0.3])), W.BLUE, legs=JADE, k=1.7, arms=((1.2, 0.2), (0.4, -0.5)))
    w.part = "thermometer"
    c = np.array([800.0, -330.0, 330.0])
    ball(w, c - UP * 180, 52, UP, RUBY, 25, 13)
    w.rod([c - UP * 120, c + UP * 250], 34, 34, 54, RUBY, normal=Z)
    for e in (-1, 1):
        w.rod([c - UP * 110 + X * 38 * e, c + UP * 260 + X * 38 * e], 11, 40, 60, W.BLUE, normal=Z)
    for q in range(8):
        w.plate(c + X * 78 + UP * (-90 + 46 * q), Z, X, (11, 12, 54 if q % 2 else 34), GOLD)
    w.part = "chandelier"
    for q, (R, y) in enumerate(((330, 690), (210, 770))):
        w.ring(UP * y, UP, R, 34, 20, 30 - 9 * q, GOLD)
        for k in range(12 - 4 * q):
            g = math.tau * k / (12 - 4 * q)
            c = on_(g, y + 14, R); v = on_(g + 1.0, 0, 1)
            w.rod([c, c + UP * 60, c + UP * 92 + v * 44, c + UP * 60 + v * 86], 26, 24, 32, W.BLUE, normal=np.cross(UP, v), taper=lambda t: 1.1 - 0.35 * t)
    w.rod([UP * 790, UP * 1080], 20, 20, 60, JADE, normal=X)


def build(w):
    king(w)
    hall(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "king", "drip", "eye", "nose", "crown", "box", "pool", "famous person", "running", "curtain", "gold rope", "fan", "thermometer", "chandelier", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Hats", "membrane": "Suits", "cytoplasm": ("Coronation", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
