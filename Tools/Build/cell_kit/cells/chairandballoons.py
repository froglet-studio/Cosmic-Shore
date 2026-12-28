"""Three miles over Los Angeles, in July 1982, in a garden chair."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "chairandballoons"
SEED = 5179
NAME = "He Had Only Wanted to Go Up about Thirty Feet"
DESCRIPTION = "He drove a lorry. He had always wanted to fly, and his eyes were not good enough. So he bought a chair, for the garden, a nice one with arms, and forty-two weather balloons, and tied it all to the bumper of the car. He took sandwiches, and something to drink, and a camera, and an air gun, because the plan was to float about over the back fence for an hour or two and have his lunch, and then shoot one or two of the balloons and come down. When they cut the rope he went up like a lift. He did not stop at thirty feet. He stopped at sixteen thousand. He did not like to shoot anything after that, in case it tipped. So he sat there, and it was very cold, and very quiet. He forgot about the camera. A pilot coming in to land told the tower that he had just gone past a man in a chair, and there was a bit of a silence. In the end he did shoot some, and then he dropped the gun, and he came down very slowly over somebody's garden, and got caught in the wires, and put the lights out all over that part of town. A policeman was waiting. Somebody asked him why he had done it. He said, well, a man can't just sit there. The core is the biggest balloon. He was right about the sandwiches."
ORIGIN = {
    "maker": "a man who wanted to have his lunch in the air",
    "today": "if you want to come down then shoot one, but not that one",
    "needs": "the sky, very high up, with a floor of small round clouds and through the gaps a town with streets and square gardens and blue pools, forty-two fat balloons crowded round one another with strings, a garden chair hanging under them on ropes with a man in it holding on, water bottles tied to the sides, a sandwich, an air gun falling, one burst balloon, an aeroplane going by with a face at every window, two birds who have never seen this before, and in the middle the biggest balloon of all with a shine on it and a knot",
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



FACE = Z


def balloons(w):
    """He did not like to shoot anything after that, in case it tipped."""
    hi = W.unit(X * 0.5 + UP * 0.55 + Z * 0.7)
    w.part = "biggest balloon"
    coat(w, lambda x, y, d: GOLD if float(d @ hi) > 0.978 or 0.945 < float(d @ hi) < 0.957 and d[1] > 0.4 else RUBY, 2100, 490)
    w.part = "knot"
    w.ring(np.array([0.0, -512.0, 0.0]), UP, 44, 34, 24, 9, GOLD); w.ring(np.array([0.0, -546.0, 0.0]), UP, 62, 20, 22, 11, GOLD)
    n = 0; spots = []
    for d in W.fibonacci(400):
        if n >= 38:
            break
        if d[1] < 0.02 or (d[2] > 0.60 and d[1] < 0.52):
            continue
        for R in (770, 870, 940):
            r_ = 128 + 26 * math.sin(7.7 * n + R); c = d * R
            if R + r_ < 1120 and all(float(np.linalg.norm(c - q)) > r_ + s_ + 9 for q, s_ in spots):
                spots.append((c, r_)); n += 1
                break
    for q, (c, r_) in enumerate(spots):
        t = (JADE, GOLD, W.BLUE, JADE, RUBY)[q % 5]; o = W.unit(c)
        if q == 5:
            w.part = "burst balloon"
            for z in range(9):
                g = math.tau * z / 9; v = W.unit(np.array([math.cos(g), math.sin(g), 0.4 * math.sin(3 * g)])); w.rod([c + v * 30, c + v * (80 + 30 * (z % 2))], 34, 8, 32, t, normal=o, taper=lambda s_: 1.1 - 0.7 * s_)
            continue
        w.part = "balloon"; ball(w, c, r_, UP, t, 47, 11); w.ring(c - UP * (r_ + 14), UP, 14, 20, 11, 6, GOLD if t != GOLD else RUBY)
    w.part = "string"
    for q, (c, r_) in enumerate(spots):
        a = c - UP * (r_ + 26); h = math.atan2(a[2], a[0]); R0 = math.hypot(a[0], a[2]); P = []
        for t in np.linspace(0, 1, 14):
            y = a[1] + (-640 - a[1]) * t; R = max(R0 * (1 - t) + 60 * t, math.sqrt(max(0, 548 ** 2 - y * y)) if abs(y) < 548 else 0); P.append(on_(h, y, R))
        if q % 2 == 0:
            w.rod(P, 6, 6, 74, W.BLUE, normal=on_(h + 1.57, 0, 1))


def chair(w):
    c = np.array([0.0, -790.0, 420.0]); f = W.unit(Z + X * 0.45); s = np.cross(UP, f)
    w.part = "garden chair"
    for q in range(5):
        w.plate(c + UP * 60 + s * (-56 + 28 * q), UP, f, (22, 9, 122), JADE if q % 2 else GOLD); w.plate(c + UP * 142 - f * 66 + s * (-56 + 28 * q), f, UP, (22, 9, 150), JADE if q % 2 else GOLD)
    for e in (-1, 1):
        w.rod([c + s * 78 * e - f * 66 - UP * 16, c + s * 78 * e - f * 66 + UP * 222], 13, 13, 56, W.BLUE, normal=s); w.rod([c + s * 78 * e + f * 62 - UP * 16, c + s * 78 * e + f * 62 + UP * 112, c + s * 78 * e - f * 60 + UP * 116], 13, 13, 56, W.BLUE, normal=s)
        for b in (-1, 1):
            w.rod([c + s * 78 * e + f * 62 * b + UP * (118 if b > 0 else 226), np.array([34.0 * e, -596.0, 14.0 * b])], 9, 9, 52, W.BLUE, normal=f)
    w.part = "man in the chair"
    for e in (-1, 1):
        w.rod([c + s * 26 * e + UP * 84 - f * 30, c + s * 28 * e + UP * 88 + f * 64, c + s * 28 * e - UP * 6 + f * 84], 32, 32, 40, W.BLUE, normal=s); w.plate(c + s * 28 * e - UP * 26 + f * 100, UP, f, (34, 17, 66), RUBY)
        w.rod([c + s * 52 * e + UP * 172 - f * 20, c + s * 76 * e + UP * 150 + f * 8, c + s * 76 * e + UP * 132 + f * 48], 22, 22, 34, RUBY, normal=UP)
    for j in range(3):
        w.ring(c + UP * (106 + 34 * j) - f * 20, UP, 42, 31, 17, 10, RUBY)
    ball(w, c + UP * 230 - f * 14, 36, UP, GOLD, 20, 11)
    for e in (-1, 1):
        w.ring(c + UP * 236 + f * 28 + s * 16 * e, f, 13, 9, 7, 8, JADE)
    w.part = "bottle of water"
    for e in (-1, 1):
        for b in range(3):
            p = c + s * 108 * e + f * (-44 + 44 * b) + UP * 10; w.ring(p, UP, 17, 44, 9, 7, JADE); w.plate(p + UP * 34, UP, f, (13, 20, 13), W.BLUE)
    w.part = "sandwich"
    p = c + s * 60 + f * 62 + UP * 138; w.plate(p, UP, f, (52, 8, 52), GOLD); w.plate(p + UP * 9, UP, f, (56, 6, 56), JADE); w.plate(p + UP * 18, UP, f, (52, 8, 52), GOLD)
    w.part = "air gun"
    p = np.array([330.0, -640.0, 620.0]); v = W.unit(X * 0.6 - UP * 0.75 + Z * 0.2); w.rod([p, p + v * 250], 17, 17, 60, W.BLUE, normal=Z); w.rod([p, p - v * 60, p - v * 120 + X * -40], 44, 24, 50, RUBY, normal=Z)


def sky(w):
    r = np.random.default_rng(21)
    w.part = "small round cloud"
    k = 0
    for d in W.fibonacci(150):
        if d[1] > 0.10 or d[1] < -0.70 or (abs(d[0]) < 0.34 and d[2] > 0) or (d[2] > 0.72 and d[1] > -0.5):
            continue
        k += 1
        if k % 3 == 2 and d[1] > -0.25:
            continue
        c = d * 1000; t = W.unit(np.cross(UP, d))
        for q in range(4):
            R = (72, 54, 50, 40)[q]; p = c + t * (-66 + 62 * q if q else 0) + UP * (20 if q == 0 else -14)
            for o in W.fibonacci(int(24 * (R / 60) ** 2)):
                if o @ d < 0.35 and float(np.linalg.norm(p + o * R)) < 1120 and o[1] > -0.6:
                    w.plate(p + o * R, o, np.cross(o, d + 0.01), (30, 11, 30), W.BLUE)
    w.part = "town a long way down"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 74.0 * i, 74.0 * j; R = math.hypot(x, z)
            if R > 660 or (i % 4 == 0) or (j % 5 == 0):
                continue
            y = -math.sqrt(1125 ** 2 - R * R) + 22; n = W.unit(-np.array([x, y, z])); pool = (3 * i + 7 * j) % 11 == 0; w.plate(np.array([x, y, z]), n, X, (62, 12 if (i * j) % 3 else 26, 62), JADE if pool and i * i + j * j > 20 else W.BLUE)
    w.part = "aeroplane"
    c = np.array([-560.0, -330.0, 700.0]); f = W.unit(X * 0.86 - Z * 0.30 + UP * 0.05); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    c = np.array([-800.0, -120.0, 420.0]); f = W.unit(Z * 0.9 + X * 0.25); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(9):
        R = (24, 44, 54, 56, 56, 56, 52, 40, 24)[q]; w.ring(c + f * (200 - 50 * q), f, R, 47, 12, max(8, int(R / 4.4)), W.BLUE if q not in (3, 4, 5) else GOLD)
    for e in (-1, 1):
        w.rod([c + s * 50 * e, c + s * 190 * e - f * 80] if e > 0 else [c + s * 50 * e, c + s * 150 * e - f * 66], 80, 12, 46, GOLD, normal=u, taper=lambda t: 1.1 - 0.5 * t)
    for q in range(6):
        w.plate(c + f * (120 - 44 * q) + s * 62 + u * 20, s, u, (20, 8, 24), JADE)
    w.plate(c - f * 190 + u * 70, s, u - f * 0.4, (62, 10, 90), RUBY)
    w.part = "bird"
    for x, y, z in ((640, -170, 560), (740, -80, 430)):
        c = np.array([float(x), float(y), float(z)]); w.rod([c - X * 34, c + X * 34], 22, 20, 32, GOLD, normal=UP)
        for e in (-1, 1):
            w.rod([c + Z * 10 * e, c + Z * 54 * e + UP * 34, c + Z * 100 * e + UP * 20], 30, 7, 34, GOLD, normal=UP, taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    balloons(w)
    chair(w)
    sky(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "biggest balloon", "knot", "balloon", "burst balloon", "string", "garden chair", "man in the chair", "bottle of water", "sandwich", "air gun", "small round cloud", "town a long way down", "aeroplane", "bird")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Washingline", "membrane": "Lethimoutabit", "cytoplasm": ("Movingday", "whorl"), "sky": "Atouchoffthetop"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Butterfly", "element": "Space", "count": 4},
]
HIVES = []
