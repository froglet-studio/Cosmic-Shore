"""The sea between Java and Sumatra, on the twenty-seventh of August 1883, at two minutes past ten in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "heardfourhourslater"
SEED = 5291
NAME = "He Thought That It Was a Ship Firing Its Guns"
DESCRIPTION = "It is the loudest noise that anybody has ever written down. There was a mountain on an island, and then there was not. A captain forty miles off wrote that half of his crew had gone deaf, and that his last thoughts were with his wife. It was heard in the middle of Australia. It was heard on an island three thousand miles away, on the other side of the ocean, and a policeman there wrote in his book that there were guns to the east, and somebody must be in trouble. He was right, but it had taken four hours to get to him. After that you could not hear it, but it kept on going. It went round the whole world, and every barometer gave a little jump, and then it met itself coming the other way and went round again. It did that seven times. The dust went up and stayed there. The sunsets were so red for three years that the fire engines went out to them, with the horses at a gallop and the bell going, to put out the end of the street. There was so much stone floating on the sea that you could walk about on it. The core is the noise. This is the only place that you can go and look at it."
ORIGIN = {
    "maker": "a mountain that had been very quiet for two hundred years",
    "today": "if you hear guns then write down what time it is",
    "needs": "a ball of noise in jagged shells one inside another, seven great rings going round it, each a different way, that wave in and out like a line on a chart, a sea with a hole in it and high waves going outwards, black smoke going up in lumps with lightning in it, thick rafts of floating stone with people walking on them, a sailing ship with torn sails and a captain with both hands over his ears, a policeman on a small island writing in a book, six barometers all with the needle jumping, a fire engine with a boiler and two horses at a gallop, a street with a very red sunset at the end of it, and a parrot that has fallen off its perch",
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



FL = -560.0


def noise(w):
    r = np.random.default_rng(1883); w.part = "ball of noise"; coat(w, lambda x, y, d: RUBY if math.sin(9 * d[2] + 5 * x) > 0 else W.BLUE, 620, 452, size=(58, 11, 74)); w.part = "jagged shell"
    for i, d in enumerate(W.fibonacci(300)):
        k = math.sin(11 * math.acos(max(-1, min(1, float(d @ W.unit(np.array([0.2, 0.35, 0.9]))))))); s = W.unit(np.cross(d, r.normal(size=3))); w.plate(d * (498 + 32 * k), W.unit(d + 0.42 * s), s, (30, 12, 66), GOLD if k > 0.25 else RUBY if k > -0.4 else W.BLUE)


def rings(w):
    """seven rings: each one a line on a chart bent round into a circle"""
    AX = ((0.10, 1.0, 0.12), (0.75, 0.62, 0.18), (-0.75, 0.62, 0.18), (0.98, 0.16, 0.10), (-0.42, 0.90, -0.30), (0.45, 0.85, -0.40), (-0.98, 0.2, -0.2))
    for k, a in enumerate(AX):
        n = W.unit(np.array(a)); s = W.unit(np.cross(n, Z)); t = np.cross(n, s); R = 588 + 17 * k; m = 150; w.part = "ring of sound going round"; T = (JADE, GOLD, W.BLUE, JADE, RUBY, GOLD, W.BLUE)[k]
        def f(q):
            z = math.tau * q / m; return (s * math.cos(z) + t * math.sin(z)) * (R + 30 * math.sin(15 * z) * (0.45 + 0.55 * math.sin(z + k) ** 2))
        for q in range(m):
            A, B = f(q), f(q + 1)
            if A[2] > 610 and abs(A[1]) < 330:
                continue
            w.plate((A + B) / 2, n, W.unit(B - A), (13, 20, float(np.linalg.norm(B - A)) * 0.98), T)


def sea(w):
    r = np.random.default_rng(27); w.part = "wave going outwards"
    for ring in range(9):
        R = 250 + 78 * ring; n = int(math.tau * R / 86); h = 58 * max(0.0, math.sin(1.75 * ring + 0.6)) * (0.5 + ring / 9)
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n; w.plate(on_(a, FL - 8 + h, R), W.unit(UP + on_(a, 0, -0.42 if h > 20 else 0.24)), on_(a + 1.5708, 0, 1), (80, 18, math.tau * R / n * 0.97), JADE if h > 34 else W.BLUE)
    w.part = "floating stone"
    for a0, q0 in ((0.86, 760), (2.55, 790), (4.4, 780), (5.6, 760), (3.5, 770)):
        for i in range(17):
            p = on_(a0, FL + 62, q0) + np.array([r.uniform(-86, 86), r.uniform(-6, 10), r.uniform(-74, 74)]); w.plate(p, W.unit(UP + 0.3 * r.normal(size=3)), W.unit(r.normal(size=3)), (r.uniform(30, 52), 21, r.uniform(34, 58)), GOLD if i % 3 else W.BLUE)
    w.part = "somebody walking on the stone"
    for a0, q0, T in ((0.86, 760, RUBY), (2.50, 780, JADE), (4.4, 770, RUBY), (3.5, 760, JADE)):
        man(w, on_(a0, FL + 88, q0), on_(a0 + 2.4, 0, 1), T, 0.66, W.BLUE, ((0.7, 0.4), (-0.5, 0.4)), GOLD if T == RUBY else RUBY)


def smoke(w):
    r = np.random.default_rng(200); w.part = "lump of smoke"
    for i in range(26):
        t = i / 26; c = np.array([170 * math.sin(2.4 * i) * (0.4 + t), 660 + 300 * t, -60 + 150 * math.cos(2.4 * i) * (0.4 + t)]); ball(w, c, 44 + 26 * t, W.unit(r.normal(size=3)), RUBY if i % 3 == 0 else W.BLUE, 27, 14)
    w.part = "lightning"
    for e in (-1, 1):
        P = [np.array([120.0 * e, 880, 100])]
        for q in range(7):
            P.append(P[-1] + np.array([e * (62 if q % 2 else -8), -52, 16 if q % 2 else -10]))
        w.rod(P, 15, 13, 40, GOLD, normal=Z)


def ship(w):
    c = np.array([-420.0, FL + 86, 600.0]); f = W.unit(np.array([0.85, 0.16, 0.35])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "sailing ship"
    for q in range(7):
        x = -120 + 40 * q; b = (0.7, 0.95, 1, 1, 0.92, 0.65, 0.3)[q]
        for e in (-1, 1):
            for v in range(2):
                w.plate(c + f * x + s * e * (30 * b + 8 * v) + u * (-22 + 34 * v), W.unit(s * e - u * 0.3 * (1 - v)), f, (33, 10, 39), RUBY if v == 0 else GOLD)
        w.plate(c + f * x + u * 2, u, f, (54 * b + 6, 8, 38), W.BLUE)
    for x, H in ((-62, 210), (44, 240)):
        w.part = "sailing ship"; w.plate(c + f * x + u * (H / 2 + 6), s, u, (13, 13, H), GOLD); w.part = "torn sail"
        for v in range(3):
            w.plate(c + f * x + u * (72 + 56 * v), UP, s, (9, 9, 150 - 26 * v), GOLD)
            for z in range(4):
                if (z + v + int(x)) % 3 == 0:
                    continue
                w.plate(c + f * (x + 11) + s * (34 - 6 * v) * (z - 1.5) + u * (48 + 56 * v - 5 * (z % 2)), W.unit(f + 0.2 * s * (z - 1.5)), u, (31 - 5 * v, 7, 42 - 11 * (z % 2)), W.BLUE)
    w.part = "captain with both hands over the ears"; k = c - f * 104 + u * 8; man(w, k, Z, JADE, 0.86, GOLD, ((0.15, 1.05), (0.15, 1.05)), RUBY); w.plate(k + UP * 186, UP, Z, (44, 13, 44), RUBY)


def shore(w):
    w.part = "small island"; c = np.array([360.0, FL + 34, 700.0])
    for i in range(12):
        a = 2.4 * i; w.plate(c + on_(a, 8 - 1.4 * i, 27 * math.sqrt(i)), UP, on_(a, 0, 1), (58, 26, 58), GOLD)
    w.part = "policeman writing in a book"; f = W.unit(np.array([-0.55, 0, 0.8])); k = c + UP * 22 - X * 30; man(w, k, f, W.BLUE, 0.84, GOLD, ((0.6, 0.1), (0.6, 0.2)), RUBY); w.ring(k + UP * 178, UP, 21, 28, 10, 9, W.BLUE); w.plate(k + UP * 200, UP, f, (24, 16, 24), W.BLUE); w.plate(k + f * 70 + UP * 122, W.unit(UP - f * 0.6), f, (38, 7, 48), JADE); w.rod([k + f * 74 + UP * 128, k + f * 60 + UP * 156], 6, 6, 18, RUBY, normal=X)
    w.part = "parrot that has fallen off"; b = c + np.array([92.0, 22, 16.0]); w.plate(b + UP * 66, Z, UP, (9, 9, 132), RUBY); w.plate(b + UP * 134, UP, X, (9, 9, 70), RUBY); p = b + np.array([4.0, 13, 48.0]); w.plate(p, UP, X, (24, 20, 44), JADE); w.plate(p + X * 32, UP, X, (22, 20, 20), JADE); w.plate(p + X * 47, UP, X, (9, 10, 13), GOLD)
    for e in (-1, 1):
        w.plate(p + Z * 24 * e - X * 4, W.unit(UP + Z * 0.3 * e), W.unit(Z * e - X * 0.4), (22, 6, 36), JADE); w.plate(p - X * 12 + Z * 6 * e + UP * 20, X, UP, (5, 5, 20), GOLD)


def town(w):
    for a in (math.pi + 0.25, -0.25):
        o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); c = on_(a, FL + 150, 890); w.part = "ground of the street"
        for i in range(-2, 3):
            for j in range(2):
                w.plate(c + s * 92 * i - o * (100 - 92 * j) - UP * 12, UP, s, (89, 18, 89), W.BLUE)
        w.part = "very red sunset"
        for q in range(9):
            w.plate(c + o * 62 + UP * (22 + 34 * q), o, s, (24, 13, 470 - 30 * q - 20 * (q % 2)), RUBY if q % 3 != 1 else GOLD)
        w.part = "house in the street"
        for e in (-1, 1):
            for q in range(3):
                w.plate(c + s * e * 215 - o * 40 + UP * (30 + 62 * q), s, o, (59, 15, 160), W.BLUE); w.plate(c + s * e * 202 - o * 60 + UP * (32 + 62 * q), s, UP, (28, 7, 36), GOLD); w.plate(c + s * e * 202 - o * 6 + UP * (32 + 62 * q), s, UP, (28, 7, 36), GOLD)
    a = math.pi + 0.25; o = on_(a, 0, 1); f = on_(a + 1.5708, 0, -1); s = o; c = on_(a, FL + 152, 838); w.part = "horse at a gallop"
    for e in (-1, 1):
        h = c + f * 96 + s * 25 * e
        for q in range(2):
            w.plate(h + f * (-20 + 38 * q) + UP * 62, f, UP, (36, 28, 36), RUBY if e > 0 else GOLD)
        w.rod([h + f * 30 + UP * 72, h + f * 66 + UP * 104], 20, 16, 32, RUBY if e > 0 else GOLD, normal=s); w.plate(h + f * 78 + UP * 104, UP, f, (15, 17, 36), RUBY if e > 0 else GOLD)
        for x, l in ((-30, -32), (32, 34)):
            w.rod([h + f * x + UP * 44, h + f * (x + l) + UP * 14], 11, 11, 30, W.BLUE, normal=s)
    w.part = "fire engine with a boiler"; k = c - f * 40; w.plate(k + UP * 44, UP, f, (66, 12, 150), RUBY); w.ring(k - f * 30 + UP * 84, UP, 26, 64, 11, 10, JADE); w.ring(k - f * 30 + UP * 132, UP, 12, 34, 9, 8, GOLD)
    for x in (-50, 48):
        for e in (-1, 1):
            w.ring(k + f * x + s * 44 * e + UP * 26, s, 24, 9, 8, 10, GOLD)
    man(w, k + f * 40 + UP * 50, f, JADE, 0.5, GOLD, ((0.8, 0.1), (0.8, 0.2)), W.BLUE); w.part = "barometer with the needle jumping"
    for i in range(6):
        a = (0.52, 0.16, -0.62, math.pi - 0.52, math.pi - 0.12, math.pi + 0.68)[i]; o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, 250 - 60 * (i % 3), 900); w.ring(c, o, 74, 24, 15, 18, GOLD); w.plate(c - o * 8, o, UP, (98, 8, 98), W.BLUE); g = 0.7 if i % 2 else -0.7; v = UP * math.cos(g) + s * math.sin(g); w.plate(c + o * 6 + v * 22, o, v, (9, 7, 64), RUBY)
        for q in range(7):
            z = -1.5 + 0.5 * q; v = UP * math.cos(z) + s * math.sin(z); w.plate(c + o * 2 + v * 53, o, v, (6, 7, 13), JADE)


def build(w):
    noise(w)
    rings(w)
    ship(w)
    shore(w)
    town(w)
    smoke(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of noise", "jagged shell", "ring of sound going round", "wave going outwards", "floating stone", "somebody walking on the stone", "lump of smoke", "lightning", "sailing ship", "torn sail", "captain with both hands over the ears", "small island", "policeman writing in a book", "parrot that has fallen off", "very red sunset", "ground of the street", "house in the street", "horse at a gallop", "fire engine with a boiler", "barometer with the needle jumping")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Chandeliers", "cytoplasm": ("Ash", "rings"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Cinder", "element": "Mass", "count": 3},
    {"species": "Orca", "element": "Time", "count": 4},
    {"species": "Flyingfish", "element": "Charge", "count": 4},
    {"species": "Tern", "element": "Space", "count": 4},
]
HIVES = []
