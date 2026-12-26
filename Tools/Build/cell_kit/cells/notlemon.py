"""The cellar where a man makes scent, with four hundred little bottles all round his chair."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "notlemon"
SEED = 5089
NAME = "It Needs Something and It Is Not Lemon"
DESCRIPTION = "He sits in the middle and they go round him in steps, like people at a theatre. There is rose, and there is rose from the other side of the hill, which is a different thing altogether. There is wet dog. There is the inside of a violin. There is one called Tuesday. He dips a strip of paper in and he waves it under his nose with his eyes shut, and he says no. He has been making this one for eleven years. A lady wants it to smell of her grandmother's garden just after somebody has left. He has got the garden. He has got the gate, and the rain that was going to come. It is nearly right. It is so nearly right that he has had to go and sit in the yard. There are sacks and sacks of petals over there, and it takes four tons of them to fill a thing like an egg cup. The copper pot is dripping. It drips all night. A bee has got in and has lost her mind completely. The core is his nose. It is insured for more than the house. He has just thought of it. It is toast. It was toast, all along."
ORIGIN = {
    "maker": "a man with a very good nose and a very bad cold every February",
    "today": "if it is nearly right then go and sit in the yard",
    "needs": "a round cellar with eleven steps of shelves going up all round like a theatre, each packed with small bottles with round stoppers in every colour, a fat copper pot with a long bent neck dripping into a flask, sacks with petals pouring out of them in heaps, strips of paper standing in a fan, a pair of scales, funnels, a bee going round and round, long ribbons of scent winding through the air and all going to the same place, and in the middle a face with his eyes shut and an enormous nose",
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


def the_nose(w):
    """It is insured for more than the house."""
    w.part = "face"
    def skin_(x, y, d):
        if d[1] > 0.62:
            return JADE if int((d[0] + 2) * 9) % 3 else W.BLUE        # what is left of his hair
        if d @ FACE > 0 and any(math.hypot(x - 0.58 * e, y + 0.18) < 0.15 for e in (-1, 1)):
            return RUBY
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "nose"
    P = [spot(FACE, 0, 0.30, 505)[0], FACE * 560 + UP * 70, FACE * 610 - UP * 10, FACE * 640 - UP * 84, FACE * 610 - UP * 140]
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        f = W.unit(b - a); u = W.unit(np.cross(X, f))
        R0, R1 = (38, 56, 74, 96, 84)[i], (38, 56, 74, 96, 84)[i + 1]
        m = max(2, int(np.linalg.norm(b - a) / 46))
        for q in range(m):
            t = (q + 0.5) / m
            R = R0 + (R1 - R0) * t
            n = max(8, int(math.tau * R / 52))
            for k in range(n):
                g = math.tau * (k + 0.5 * (q % 2)) / n
                d = X * math.cos(g) + u * math.sin(g)
                c = a + (b - a) * t + d * R
                if np.linalg.norm(c) > 508:
                    w.plate(c, d, f, (math.tau * R / n * 0.88, 20, 42), GOLD)
    for e in (-1, 1):                                                # and the ends of it, working
        c = FACE * 560 - UP * 116 + X * 104 * e
        for k in range(26):
            z = 1 - 1.7 * (k + 0.5) / 26; g = 2.39996 * k; s = math.sqrt(max(0, 1 - z * z))
            d = W.unit(X * e * z + (UP * math.cos(g) + FACE * math.sin(g)) * s)
            w.plate(c + d * 52, d, W.unit(np.cross(d, UP + 0.1 * X)), (28, 15, 28), GOLD)
        w.ring(FACE * 590 - UP * 176 + X * 56 * e, W.unit(-UP + FACE * 0.35), 28, 22, 16, 8, RUBY)
    w.part = "eye"                                                   # shut
    for e in (-1, 1):
        w.rod([spot(FACE, 0.44 * e + 0.17 * math.cos(g), 0.20 - 0.13 * math.sin(g), 528)[0] for g in np.linspace(0.0, math.pi, 9)], 46, 34, 36, RUBY, normal=FACE)
        w.rod([spot(FACE, 0.44 * e + (t - 0.5) * 0.44, 0.46 + 0.08 * math.sin(math.pi * t) + 0.05 * e * (0.5 - t), 528)[0] for t in np.linspace(0, 1, 6)], 50, 34, 36, GOLD, normal=FACE)
    w.part = "moustache"
    for e in (-1, 1):
        P = [spot(FACE, 0.08 * e, -0.50, 525)[0], spot(FACE, 0.30 * e, -0.56, 545)[0], spot(FACE, 0.54 * e, -0.52, 545)[0], spot(FACE, 0.66 * e, -0.36, 550)[0], spot(FACE, 0.58 * e, -0.28, 552)[0]]
        w.rod(P, 58, 34, 40, JADE, normal=FACE, taper=lambda t: 1.15 - 0.75 * t)


def bottle(w, c, o, v, k, t, i):
    kind = i % 4
    H = (62, 48, 78, 54)[kind] * k
    B = (34, 46, 26, 40)[kind] * k
    w.plate(c + UP * H / 2, o, UP, (B, 22 * k, H), t)
    if kind == 1:
        w.plate(c + UP * H * 0.45 + o * 13 * k, o, W.unit(UP + v), (B * 0.5, 8, B * 0.5), W.BLUE)
    w.plate(c + UP * (H + 9 * k), o, UP, (13 * k, 13 * k, 15 * k), W.BLUE)
    w.plate(c + UP * (H + 26 * k), W.unit(o + 0.4 * v), W.unit(UP + (v if kind % 2 else 0 * v)), (20 * k, 18 * k, 20 * k), GOLD if t != GOLD else RUBY)


def cellar(w):
    A0, A1 = math.pi / 2 + 0.68, math.pi / 2 + math.tau - 0.68
    i = 0
    for q in range(9):
        y = -520 + 122 * q
        r = min(700 + 40 * q, math.sqrt(1050 ** 2 - (abs(y) + 100) ** 2))
        n = int((A1 - A0) * r / 78)
        w.part = "shelf"
        m = int((A1 - A0) * r / 100)
        for k in range(m):
            a = A0 + (A1 - A0) * (k + 0.5) / m
            w.plate(on_(a, y - 10, r + 14), UP, on_(a + math.pi / 2, 0, 1), (84, 15, 94), W.BLUE)
        w.part = "bottle"
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            i += 1
            if (k * 7 + q * 3) % 17 == 4:
                continue
            band = int(((a - A0) / (A1 - A0)) * 9 + q * 0.6) % 4
            t = (RUBY, W.BLUE, JADE, GOLD)[band] if (k + q) % 5 else W.BLUE
            bottle(w, on_(a, y, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), 1.05, t, i * 3 + q)
    w.part = "back"
    for q in range(9):
        y = -470 + 122 * q
        r = min(780 + 40 * q, math.sqrt(1105 ** 2 - (abs(y) + 60) ** 2))
        m = int((A1 - A0) * r / 134)
        for k in range(m):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / m
            w.plate(on_(a, y, r), on_(a, 0, 1), UP, (116, 14, 104), W.BLUE)


def work(w):
    w.part = "copper pot"
    c = np.array([-560.0, -500.0, 560.0])
    for q in range(7):
        t = q / 6
        w.ring(c + UP * (-100 + 40 * q), UP, 60 + 74 * math.sin(math.pi * (0.18 + 0.72 * t)), 41, 18, 14, GOLD)
    w.rod([c + UP * 150, c + UP * 250, c + UP * 300 + X * 60, c + UP * 260 + X * 170, c + UP * 90 + X * 260, c - UP * 20 + X * 290], 50, 46, 42, GOLD, normal=Z, taper=lambda t: 1.2 - 0.75 * t)
    f = c + X * 292 - UP * 130
    ball(w, f, 52, UP, JADE, 25, 11)
    for q in range(3):
        w.rod([f + UP * (88 - 4 * q) - X * 0 + UP * -8 * q, f + UP * (74 - 12 * q)], 12, 11, 16, JADE, normal=Z)
    w.part = "sack"
    for i, (c, t) in enumerate(((np.array([600.0, -560.0, 420.0]), RUBY), (np.array([720.0, -540.0, 190.0]), GOLD), (np.array([400.0, -640.0, 620.0]), RUBY))):
        for q in range(4):
            w.ring(c + UP * (-60 + 44 * q), UP, (84, 94, 84, 70)[q], 45, 18, 12, W.BLUE)
        for k in range(26):
            g = 2.39996 * k; r = 26 * math.sqrt(k)
            p = c + UP * (128 - 1.05 * r) + np.array([r * math.cos(g), 0, r * math.sin(g)]) - (UP * 60 if r > 100 else 0)
            w.plate(p, W.unit(np.array([math.cos(3 * k), 1.0, math.sin(5 * k)])), W.unit(np.array([math.cos(k), 0.2, math.sin(k)])), (27, 9, 36), t if k % 4 else W.BLUE)
    w.part = "paper strip"
    c = np.array([-120.0, -610.0, 690.0])
    for i in range(9):
        g = math.pi * (0.12 + 0.76 * i / 8)
        d = X * math.cos(g) + UP * math.sin(g)
        for q in range(3):
            w.plate(c + d * (60 + 62 * q), Z, d, (20, 8, 58), W.BLUE if q < 2 else (RUBY, GOLD, JADE)[i % 3])
    w.part = "scent"                                                 # and all going to the same place
    N = FACE * 690 - UP * 230
    for j, (s, t) in enumerate(((np.array([-900.0, 330.0, 200.0]), RUBY), (np.array([900.0, 420.0, 120.0]), JADE), (np.array([-330.0, 860.0, -260.0]), GOLD), (np.array([760.0, -330.0, 480.0]), RUBY), (np.array([-700.0, -160.0, 520.0]), JADE))):
        P = []
        for q in np.linspace(0, 1, 26):
            g = 1.5 * math.tau * q + j
            p = s + (N - s) * q + UP * 80 * math.sin(math.pi * q) * math.sin(g) + np.array([math.cos(g), 0, math.sin(g)]) * 70 * math.sin(math.pi * q)
            L = np.linalg.norm(p)
            if L < 600:
                p = p * 600 / max(L, 1)
            P.append(p)
        w.rod(P, 30, 10, 44, t, normal=UP, taper=lambda q: 0.5 + 0.8 * math.sin(math.pi * min(1, 0.1 + 0.8 * q)))
    w.part = "bee"
    c = np.array([330.0, 330.0, 640.0])
    w.rod([c - X * 44, c, c + X * 44], 44, 40, 24, GOLD, normal=UP, taper=lambda t: 0.6 + 0.6 * math.sin(math.pi * t)); w.plate(c, X, UP, (48, 14, 50), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 34 + Z * 30 * e, W.unit(UP + Z * e), Z, (30, 7, 56), W.BLUE)


def build(w):
    the_nose(w)
    work(w)
    cellar(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "nose", "eye", "moustache", "shelf", "bottle", "back", "copper pot", "sack", "paper strip", "scent", "bee")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flasks", "membrane": "Bunting", "cytoplasm": ("Petal", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
