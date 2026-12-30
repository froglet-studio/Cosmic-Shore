"""A hole in a council car park in Leicester, on the first morning of the dig, in August 2012."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "underthecarpark"
SEED = 5167
NAME = "There Was a Letter R on the Ground"
DESCRIPTION = "They had lost a king. He had been in a battle, in 1485, and it had gone badly, and some monks had put him in the ground in a hurry. Then the church fell down, and somebody made a garden, and then there was a school, and in the end there was a car park, for the people who work at the council. Everybody said that his bones had been thrown in the river. There was a lady called Philippa, and she went to have a look at the car park, for a film that she was writing. She stood in one place, and she went cold all over, in the sun, and she said, I am standing on him. She went back the next year. Somebody had painted a letter R on the ground, just there. It is for Reserved. So she saved up, and she got them to dig, and they said that there was hardly any chance. They found him on the first morning, in the first hole, nearly straight away. He had a bend in his back, just as people had said, but it was not as bad as they had said. They found a man in Canada who made cupboards, and he was the king's sister's great, great, and so on, and it was the same blood. He made the coffin. The core is the king. He has been listening to people trying to park for thirty years. He never had a horse in the end, but there were a hundred and forty of them in a Vauxhall Astra."
ORIGIN = {
    "maker": "a lady who went cold all over in the sun",
    "today": "if you have looked everywhere else then look under the car",
    "needs": "a deep square hole cut down through layers, tarmac, bricks, a garden with roots, the tiles of an old church floor, and clay, with cars parked round the edge overhead so that you can see underneath them, a huge white letter R, a ticket machine, people in yellow hats with trowels and brushes and buckets and string, a ladder, a tent, a tape measure, a bent line of back bones laid out on the clay, broken arches and one leaf from a window, a white rose, and in the middle a big quiet old skull with a gap in its teeth and a thin gold ring of light above it where the crown would have been",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -700.0


def king(w):
    """He has been listening to people trying to park."""
    w.part = "king"
    def skin_(x, y, d):
        if d @ FACE > 0.2:
            if ((abs(x) - 0.34) / 0.215) ** 2 + ((y - 0.10) / 0.20) ** 2 < 1:
                return None
            if abs(x) < 0.12 * (0.18 - (y + 0.12)) / 0.18 * 0.9 and -0.27 < y < 0.0 and abs(x) < 0.12:
                return None
        return GOLD
    coat(w, skin_, 2100, 492)
    w.part = "dark behind the bone"
    for d in W.fibonacci(700):
        if d @ FACE > 0.4 and abs(d[1]) < 0.5:
            w.plate(d * 440, d, UP, (52, 9, 52), W.BLUE)
    w.part = "edge of the eye"
    for e in (-1, 1):
        for k in range(26):
            g = math.tau * k / 26; f = lambda g: spot(FACE, e * 0.34 + 0.235 * math.cos(g), 0.10 + 0.22 * math.sin(g), 526); p, n = f(g); q = f(g + math.tau / 26)[0]; w.plate(p, n, q - p, (24, 32, 0.92 * float(np.linalg.norm(q - p))), RUBY)
        w.part = "somebody at home"; c, n = spot(FACE, 0.34 * e, 0.09, 462); w.ring(c, n, 22, 11, 12, 9, JADE); w.part = "edge of the eye"
    w.part = "cheek bone"
    for e in (-1, 1):
        w.rod([spot(FACE, e * (0.30 + 0.46 * t), -0.19 + 0.10 * t, 530)[0] for t in np.linspace(0, 1, 9)], 44, 34, 32, GOLD, normal=FACE)
    w.part = "tooth"
    for s_ in (1, -1):
        for q in range(-6, 7):
            if s_ > 0 and q == 2:
                continue
            c, n = spot(FACE, 0.066 * q, -0.47 + s_ * 0.052 + 0.0022 * q * q, 520); w.plate(c, n, UP, (28, 26, 46), W.BLUE)
    w.part = "jaw"
    for y in (-0.62, -0.72):
        w.rod([spot(FACE, 0.52 * t, y + 0.20 * t * t, 526)[0] for t in np.linspace(-1, 1, 15)], 44, 28, 36, GOLD, normal=FACE)
    w.part = "where the crown would have been"
    for k in range(40):
        a = math.tau * k / 40; w.plate(on_(a, 535, 330), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (13, 11, 46), JADE)
        if k % 5 == 0:
            for t in (0.25, 0.6, 0.95):
                w.plate(on_(a, 545 + 70 * t, 332), on_(a, 0, 1), UP, (13, 11, 24), JADE)
            w.ring(on_(a, 632, 332), on_(a, 0, 1), 15, 9, 9, 8, JADE)


def hole(w):
    """Down through all of it."""
    r = np.random.default_rng(13); n = 52
    L = [("clay", W.BLUE, -650, 5), ("church floor", JADE, -170, 1), ("garden", W.BLUE, -74, 2), ("brick", RUBY, 118, 1), ("tarmac", W.BLUE, 214, 1)]
    for name, t, y0, rows in L:
        for j in range(rows):
            y = y0 + 96 * j; R = min(985, math.sqrt(1106 ** 2 - (abs(y) + 48) ** 2) - 20)
            m = n if name != "brick" else 74
            for k in range(m):
                a = math.tau * (k + 0.5 * (j % 2)) / m
                if math.sin(a) > 0.74:
                    continue
                w.part = name; o = on_(a, 0, 1); nn = W.unit(o + 0.12 * r.normal(0, 1, 3)) if name in ("clay", "garden") else o; tt = t if name != "church floor" else (JADE if k % 2 else GOLD)
                if name == "brick":
                    for h in (-24, 24):
                        w.plate(on_(a + (0.04 if h > 0 else 0), y + h, R), o, np.cross(UP, o), (42, 22, math.tau * R / m * 0.90), RUBY if (k + h) % 5 else W.BLUE)
                else:
                    w.plate(on_(a, y, R), nn, UP, (math.tau * R / m * 0.95, 20, 90), tt)
    w.part = "root"
    for k in range(16):
        a = math.pi / 2 + 0.8 + (math.tau - 1.6) * k / 15; P = [on_(a + 0.05 * math.sin(3 * t + k), 90 - 260 * t, 930 - 40 * math.sin(3 * t + 2 * k)) for t in np.linspace(0, 1, 8)]; w.rod(P, 17, 17, 36, JADE, normal=on_(a, 0, 1), taper=lambda t: 1.3 - 0.8 * t)
    w.part = "broken arch"
    for a in (-0.35, math.pi + 0.35, -1.05, math.pi + 1.05):
        o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); c = on_(a, -420, 860)
        for e in (-1, 1):
            w.rod([c + t * 110 * e - UP * 220, c + t * 110 * e + UP * 40], 40, 40, 62, GOLD, normal=o)
        w.rod([c + UP * 40 + t * 110 * math.cos(g) + UP * 150 * math.sin(g) for g in np.linspace(0, 2.2, 9)], 38, 38, 42, GOLD, normal=o)
    w.part = "floor of the hole"
    for i in range(-9, 10):
        for j in range(-9, 10):
            if (i * i + j * j) * 90 ** 2 < 780 ** 2:
                w.plate(np.array([90.0 * i, FL - 13 + 7 * math.sin(3 * i + 5 * j), 90.0 * j]), W.unit(UP + 0.06 * r.normal(0, 1, 3)), X, (85, 16, 85), W.BLUE)


def above(w):
    for q, a in enumerate((-0.12, -0.62, -1.12, -1.57, -2.02, math.pi + 0.62, math.pi + 0.12)):
        o = on_(a, 0, 1); t = np.cross(UP, o); c = on_(a, 420, 780); tt = (RUBY, JADE, GOLD)[q % 3]
        w.part = "car, from underneath"
        for i in range(-2, 3):
            for e in (-1, 1):
                w.plate(c + o * 62 * i + t * 38 * e, UP, o, (72, 22, 58), W.BLUE if abs(i) < 2 else tt)
            for e in (-1, 1):
                w.plate(c + o * 62 * i + t * 84 * e + UP * 38, t, o, (58, 14, 58), tt)
        w.plate(c - o * 160 + UP * 34, o, t, (62, 13, 160), tt); w.plate(c - o * 168 + UP * 40, o, t, (24, 11, 74), W.BLUE)
        for e in (-1, 1):
            w.ring(c - o * 170 + t * 62 * e + UP * 44, o, 15, 11, 13, 8, GOLD if tt != GOLD else JADE)
            for i in (-1, 1):
                w.ring(c + o * 92 * i + t * 74 * e - UP * 20, t, 34, 26, 15, 11, JADE if tt != JADE else RUBY)
        w.rod([c - o * 100 + t * 14, c + o * 130 + t * 14], 13, 13, 56, GOLD, normal=UP)
    w.part = "letter R"
    c = np.array([0.0, 880.0, 330.0]); n = W.unit(-c + Z * 700); r_ = -X; u = W.unit(np.cross(n, r_)); u = u if u[1] > 0 else -u; k = 1.5
    S = [((-60, -110), (-60, 110))] + [((-60, 110), (20, 110)), ((20, 110), (62, 84)), ((62, 84), (62, 30)), ((62, 30), (20, 4)), ((20, 4), (-60, 4)), ((4, 4), (72, -110))]
    for (x0, y0), (x1, y1) in S:
        a, b = c + r_ * x0 * k + u * y0 * k, c + r_ * x1 * k + u * y1 * k; m = max(1, int(np.linalg.norm(b - a) / 60)); w.rod([a + (b - a) * q / m for q in range(m + 1)], 50, 16, 60, GOLD, normal=n)


def dig(w):
    w.part = "bend in his back"
    for q in range(17):
        t = q / 16; c = np.array([-250.0 + 500 * t, FL + 22, 700.0 + 70 * math.sin(math.pi * t * 1.6)]); d = W.unit(np.array([500.0, 0, 70 * math.pi * 1.6 * math.cos(math.pi * t * 1.6)])); w.plate(c, UP, d, (40, 26, 22), GOLD); s = np.cross(UP, d)
        if 4 < q < 13:
            for e in (-1, 1):
                w.rod([c + s * 26 * e + UP * 4, c + s * 62 * e + UP * 22, c + s * 92 * e + UP * 4], 11, 11, 32, GOLD, normal=d)
    w.part = "string and peg"
    A = [np.array(p) for p in ((-420.0, FL + 40, 620.0), (420.0, FL + 40, 620.0), (300.0, FL + 40, 830.0) , (-300.0, FL + 40, 830.0))]
    for q in range(4):
        a, b = A[q], A[(q + 1) % 4]; m = int(np.linalg.norm(b - a) / 60); w.rod([a + (b - a) * z / m for z in range(m + 1)], 7, 7, 54, JADE, normal=UP); w.rod([a - UP * 34, a + UP * 26], 13, 13, 50, RUBY, normal=X)
    for x, z, fx, fz, t, k, hands in ((-560, 420, 0.8, 0.5, RUBY, 1.25, ((0.7, -0.8), (0.6, 0.2))), (560, 420, -0.8, 0.5, JADE, 1.25, ((0.7, -0.8), (0.5, 0.9))), (-640, -60, 0.9, 0.4, JADE, 1.1, ((0.9, -0.2), (0.9, -0.2))), (650, -80, -0.9, 0.4, RUBY, 1.1, ((0.6, 0.9), (0.6, -0.5)))):
        w.part = "person with a trowel"; p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * fz), t, k, W.BLUE, hands, W.BLUE); w.part = "yellow hat"; w.ring(p(0, 350, 0), u, 66 * k, 11, 22, 14, GOLD); w.ring(p(0, 378, 0), u, 40 * k, 24, 15, 11, GOLD); w.plate(p(0, 402, 0), u, f, (42, 11, 42), GOLD)
    w.part = "bucket"
    for x, z in ((-420, 560), (430, 540)):
        c = np.array([float(x), FL, float(z)])
        for j in range(3):
            w.ring(c + UP * (16 + 28 * j), UP, 34 + 6 * j, 26, 10, 12, JADE)
        w.rod([c + UP * 86 + X * 46 * math.cos(g) + UP * 44 * math.sin(g) for g in np.linspace(0, math.pi, 8)], 8, 8, 20, GOLD, normal=Z)
    w.part = "white rose"
    c = np.array([0.0, FL + 30, 850.0])
    for row, (R, m) in enumerate(((44, 8), (26, 6), (10, 3))):
        for q in range(m):
            g = math.tau * (q + 0.5 * row) / m; w.plate(c + on_(g, 12 * row, R), W.unit(UP + on_(g, 0, 0.7)), on_(g, 0, 1), (30 - 5 * row, 8, 30 - 4 * row), W.BLUE if row < 2 else GOLD)
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([np.array([-690.0 - 50 * t + 26 * e, FL + 10 + 900 * t, 330.0 - 60 * t + 26 * e]) for t in np.linspace(0, 1, 15)], 15, 15, 58, GOLD, normal=Z)
    for q in range(12):
        t = (q + 0.5) / 12; c = np.array([-690.0 - 50 * t, FL + 10 + 900 * t, 330.0 - 60 * t]); w.rod([c - (X + Z) * 22, c + (X + Z) * 22], 11, 11, 48, GOLD, normal=UP)


def build(w):
    king(w)
    dig(w)
    above(w)
    hole(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "king", "dark behind the bone", "edge of the eye", "somebody at home", "cheek bone", "tooth", "jaw", "where the crown would have been", "clay", "church floor", "garden", "brick", "tarmac", "root", "broken arch", "floor of the hole", "car, from underneath", "letter R", "bend in his back", "string and peg", "person with a trowel", "yellow hat", "bucket", "white rose", "ladder")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bones", "membrane": "Prisonbreak", "cytoplasm": ("Coronation", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Centipede", "element": "Time", "count": 2},
    {"species": "MoleCricket", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
