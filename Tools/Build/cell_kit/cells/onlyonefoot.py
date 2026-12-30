"""The shore of Loch Ness, in December 1933, in a cold wind."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "onlyonefoot"
SEED = 5323
NAME = "A Lot of Footprints, and They Were All the Left One"
DESCRIPTION = "A newspaper had sent a famous hunter of big animals to find the monster. It took him two days. There were footprints in the soft ground at the edge of the water, quite new ones, about nine inches across, with four toes, and he said that they belonged to a very powerful animal about twenty feet long. It was on the front page. Special trains were put on. They made a plaster cast, and it was sent to the museum in London in a box, and everybody had to wait, because it was Christmas. The museum looked at it for a week. They said that it was a hippopotamus. They said that it was a dried one. They said that it was the same foot every time. In those days, if you had been to Africa and you had no sense, you could bring back the foot of a hippopotamus, and have it made into something for the hall. This one was for umbrellas. Two boys had borrowed it. The hunter went home and said that he had a cold. The core is the foot, and it has got the umbrellas in. The monster is over there, on the other side of the loch, where nobody is looking. She has got quite small feet."
ORIGIN = {
    "maker": "a newspaper that wanted a monster",
    "today": "if they are all the same foot then ask who has got it",
    "needs": "a great round foot with four big toes on the front of it and a brass band round the top with umbrellas and walking sticks standing up out of it, a line of footprints along the shore that are all the same, a long loch with waves and mountains all round it, a ruined castle on a rock, a monster far out with three humps and a small head, a hunter in a wide hat with a magnifying glass and a gun, a man pouring plaster, a box for the museum tied up with string, two boys behind a wall, a camera on three legs, a line of people with binoculars all looking the wrong way, a tent with a kettle, sheep, a dog with an umbrella, fir trees and a moon",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)


def foot(w):
    w.part = "hide of the foot"; n = 860; r = np.random.default_rng(33)
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)])
        if d[1] > 0.60:
            continue
        w.plate(d * (476 + 7 * (i % 3)), W.unit(d + 0.12 * r.normal(size=3)), W.unit(np.cross(UP, d) + 0.001 * X), (32, 13, 52), RUBY if i % 9 else W.BLUE)
    w.part = "big toe"
    for q in range(4):
        x = -330 + 220 * q; c = np.array([-x * 1.02, -215.0 - 26 * (q in (1, 2)), math.sqrt(500 ** 2 - (x * 0.86) ** 2 - 215 ** 2) + 36.0]); o = W.unit(np.array([-x * 0.0014, -0.05, 1.0]))
        for i in range(80):
            y = 1 - 2 * (i + 0.5) / 80; m = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([m * math.cos(a), y, m * math.sin(a)]); p = c + d * np.array([104, 124, 96])
            if np.linalg.norm(p) > 494:
                w.plate(p, d, W.unit(np.cross(d, UP) + 0.01 * X), (39, 13, 39), W.BLUE)
        w.part = "nail of a toe"; s = W.unit(np.cross(UP, o))
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                if abs(u) == 1 and v == 1:
                    continue
                w.plate(c + o * (112 - 11 * abs(u)) + s * 40 * u + UP * (40 * v - 34), W.unit(o + s * 0.35 * u + UP * 0.12 * v), UP, (38, 13, 38), GOLD)
        w.part = "big toe"
    w.part = "brass band round the top"
    for y in (300, 344):
        w.ring(UP * y, UP, math.sqrt(520 ** 2 - y * y), 42, 24, 52, GOLD)
    w.part = "lining of the stand"
    for i in range(90):
        t = math.sqrt((i + 0.5) / 90); a = 2.399963 * i; q = 372 * t; p = on_(a, math.sqrt(490 ** 2 - q * q) if q > 250 else 422, q); w.plate(p, UP, W.unit(on_(a, 0, 1)), (68, 12, 68), W.BLUE)


def umbrellas(w):
    for i, (x, z, lx, lz, T) in enumerate(((-210, 90, -0.42, 0.10, JADE), (-90, 170, -0.16, 0.22, W.BLUE), (60, 190, 0.10, 0.24, JADE), (200, 110, 0.40, 0.14, GOLD), (150, -120, 0.30, -0.2, JADE), (-140, -130, -0.3, -0.22, W.BLUE))):
        b = np.array([x, 440.0, z]); g = W.unit(np.array([lx, 1.0, lz])); s = W.unit(np.cross(g, Z)); t = np.cross(s, g); w.part = "rolled umbrella" if i % 3 != 1 else "walking stick"
        if i % 3 != 1:
            for q in range(6):
                R = 13 + 6.5 * q; w.ring(b + g * (24 + 48 * q), g, R, 47, 13, 7 + q // 2, T)
            top = b + g * 316; w.rod([top, top + g * 66], 13, 13, 32, GOLD if T != GOLD else RUBY, normal=t); h = top + g * 70
        else:
            w.rod([b, b + g * 360], 20, 20, 58, GOLD, normal=t); h = b + g * 366
        w.part = "handle of an umbrella"; e = 1 if x > 0 else -1; w.rod([h, h + g * 36 + s * 6 * e, h + g * 52 + s * 34 * e, h + g * 34 + s * 62 * e, h + g * 4 + s * 64 * e], 18, 18, 26, RUBY, normal=t)


def print_(w, p, g, k=1.0):
    s = np.cross(UP, g); w.plate(p, UP, g, (42 * k, 6, 34 * k), RUBY)
    for q in range(4):
        w.plate(p + g * (30 - 4 * abs(q - 1.5)) * k + s * (-21 + 14 * q) * k, UP, W.unit(g + s * 0.2 * (q - 1.5)), (11 * k, 6, 18 * k), RUBY)


def shore(w):
    r = np.random.default_rng(34); w.part = "shore"; edge = lambda x: 505 + 45 * math.sin(x / 150)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j
            if x * x + z * z > 890 ** 2:
                continue
            if z > edge(x):
                w.part = "shore"; w.plate(np.array([x, FL - 12, z]), W.unit(UP + 0.05 * r.normal(size=3)), Z, (77, 15, 77), W.BLUE if (i + 2 * j) % 5 else GOLD)
            else:
                w.part = "water of the loch"; w.plate(np.array([x, FL - 18 + 9 * math.sin(x / 55 + z / 90), z]), W.unit(UP - X * 0.15 * math.cos(x / 55 + z / 90)), X, (72, 9, 77), JADE if (i + 3 * j) % 4 else W.BLUE)
    w.part = "footprint of the same foot"
    for i in range(8):
        x = 470 - 134 * i; print_(w, np.array([x, FL, 590 + 40 * math.sin(x / 150)]), W.unit(np.array([-1.0, 0, 0.12])), 1.7)
    w.part = "mountain"; n = 58
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.72:
            continue
        h = 150 + 230 * abs(math.sin(1.9 * a + 0.4)) + 70 * abs(math.sin(5 * a)); R = 1010
        for j in range(int(h / 70) + 1):
            w.plate(on_(a, FL + 38 + 70 * j, R - 24), on_(a, 0.3, 1), on_(a + 1.57, 0, 1), (64, 24, math.tau * R / n * 0.92), W.BLUE if (i + 2 * j) % 6 else JADE)
    w.part = "ruined castle"; a = 0.05; C = on_(a, FL, 830); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for q in range(12):
        b = math.tau * q / 12; w.plate(C + on_(b, 26, 122), W.unit(on_(b, 0.6, 1)), on_(b + 1.57, 0, 1), (64, 40, 62), GOLD if q % 3 == 0 else W.BLUE)
    for x, h in ((-104, 5), (-52, 3), (0, 2), (52, 4), (104, 7)):
        for y in range(h):
            if (x, y) in ((-104, 3), (104, 4), (52, 2)):
                continue
            w.plate(C + s * x + UP * (78 + 48 * y), f, UP, (49, 44, 45), W.BLUE if (y + x // 52) % 3 else RUBY)
    for x in (88, 120):
        w.plate(C + s * x + UP * 416, f, UP, (16, 40, 26), W.BLUE)
    w.part = "fir tree"
    for a, R in ((2.52, 860), (2.66, 830), (2.80, 860), (3.0, 850), (3.3, 860), (0.40, 850), (0.55, 830), (5.6, 860)):
        b = on_(a, FL, R); w.plate(b + UP * 22, Z, UP, (16, 16, 44), RUBY)
        for q in range(5):
            w.ring(b + UP * (56 + 44 * q), UP, 44 - 8 * q, 42, 10, 11 - q, JADE)


def monster(w):
    a0 = 3.32; w.part = "monster"
    for q, (da, h) in enumerate(((0.0, 88), (0.17, 76), (0.33, 58))):
        c = on_(a0 + da, FL - 6, 700); g = on_(a0 + da + 1.57, 0, 1); n = 9
        for m in range(n):
            t = math.pi * (m + 0.5) / n; w.plate(c + g * h * 0.75 * math.cos(t) + UP * h * math.sin(t), W.unit(g * 0.75 * math.cos(t) + UP * math.sin(t)), W.unit(on_(a0 + da, 0, 1)), (h * 0.36, 26, 62), RUBY)
    c = on_(a0 - 0.13, FL, 700); g = on_(a0 - 0.13 + 1.57, 0, 1) * -1; P = [c, c + UP * 90 + g * 6, c + UP * 170 - g * 4, c + UP * 236 + g * 14]; w.rod(P, 34, 32, 40, RUBY, normal=on_(a0, 0, 1)); h = c + UP * 256 + g * 34; w.plate(h, UP, g, (40, 32, 78), RUBY); w.plate(h + g * 34 - UP * 4, UP, g, (32, 22, 34), GOLD)
    for e in (-1, 1):
        o = on_(a0, 0, 1) * e; w.plate(h + UP * 16 + o * 20 - g * 8, o, UP, (13, 8, 13), GOLD); w.plate(h + UP * 26 + o * 11 - g * 26, UP, g, (8, 20, 8), GOLD)


def everybody(w):
    c = np.array([-330.0, FL + 2, 660.0]); f = W.unit(np.array([0.75, 0, -0.45])); s = np.cross(UP, f); w.part = "hunter in a wide hat"; folk(w, c, f, JADE, 1.15, GOLD, ((0.8, -0.2), (0.4, -0.8)), JADE); w.plate(c + UP * 156, UP, f, (78, 7, 78), RUBY); w.plate(c + UP * 170, UP, f, (36, 22, 36), RUBY); w.rod([c - f * 28 + UP * 40 - s * 20, c - f * 30 + UP * 182 + s * 26], 8, 8, 48, W.BLUE, normal=f); w.part = "magnifying glass"; m = c + f * 66 + UP * 74; w.ring(m, W.unit(UP + f * 0.4), 22, 7, 8, 12, GOLD); w.plate(m - f * 32 + UP * 9, UP, f, (8, 8, 26), RUBY)
    w.part = "man pouring plaster"; c = np.array([-60.0, FL + 2, 690.0]); f = W.unit(np.array([0.5, 0, -0.8])); folk(w, c, f, W.BLUE, 1.0, GOLD, ((0.9, 0.0), (0.9, 0.0)), RUBY); p = c + f * 62 + UP * 92; w.ring(p, W.unit(UP + f * 0.9), 15, 30, 7, 9, GOLD)
    for q in range(4):
        w.plate(p + f * 24 - UP * (18 + 17 * q), Z, UP, (9 - q, 9 - q, 15), W.BLUE)
    w.part = "box for the museum"; c = np.array([130.0, FL + 34, 800.0]); w.plate(c, UP, X, (80, 66, 96), GOLD); w.plate(c + UP * 35, UP, X, (9, 7, 104), RUBY); w.plate(c + UP * 35, UP, Z, (9, 7, 88), RUBY); w.plate(c + Z * 42, Z, UP, (9, 7, 68), RUBY)
    for e in (-1, 1):
        w.ring(c + UP * 47 + X * 14 * e, W.unit(Z + X * 0.4 * e), 11, 7, 6, 8, RUBY)
    w.part = "stone wall"; g = W.unit(np.array([0.72, 0, -0.65])); c0 = np.array([330.0, FL, 760.0])
    for y in range(4):
        for x in range(6):
            w.plate(c0 + g * (44 * x + 22 * (y % 2)) + UP * (13 + 25 * y), W.unit(np.cross(g, UP)), g, (23, 30, 42), W.BLUE if (x + y) % 4 else JADE)
    w.part = "boy behind the wall"
    for q, T in ((1.2, JADE), (3.0, RUBY)):
        c = c0 + g * 44 * q + np.array([44.0, 0, 48]); w.plate(c + UP * 70, W.unit(np.cross(g, UP)), UP, (40, 26, 70), T); w.plate(c + UP * 122, W.unit(np.cross(g, UP)), UP, (32, 30, 32), GOLD); w.plate(c + UP * 142, UP, g, (40, 13, 40), T)
    w.part = "somebody with binoculars"
    for i in range(7):
        a = 0.60 - 0.10 * i; c = on_(a, FL + 2, 740); f = W.unit(on_(a, 0, 1)); T = (W.BLUE, RUBY, JADE)[i % 3]; w.part = "somebody with binoculars"; folk(w, c, f, T, 1.0, GOLD, ((0.6, 1.0), (0.6, 1.0)), W.BLUE); w.plate(c + UP * 150, UP, f, (44, 9, 44), T); w.part = "binoculars"; s = np.cross(UP, f)
        for e in (-1, 1):
            w.plate(c + UP * 134 + f * 36 + s * 9 * e, UP, f, (13, 13, 30), JADE if T != JADE else RUBY)
    w.part = "camera on three legs"; c = np.array([-500.0, FL + 128, 610.0]); f = W.unit(np.array([0.9, 0, -0.1])); w.plate(c, f, UP, (58, 44, 56), RUBY); w.ring(c + f * 34, f, 14, 22, 9, 9, GOLD)
    for q in range(3):
        d = on_(0.6 + 2.09 * q, 0, 1); w.rod([c - UP * 30, c - UP * 122 + d * 46], 7, 7, 46, GOLD, normal=on_(2.17 + 2.09 * q, 0, 1))
    w.part = "tent"; c = np.array([-600.0, FL, 440.0])
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + X * 42 * e + Z * (-52 + 52 * q) + UP * 54, W.unit(UP * 0.62 + X * e), W.unit(UP - X * 0.62 * e), (49, 8, 122), GOLD if q % 2 else W.BLUE)
    w.part = "kettle on a fire"; c = np.array([-200.0, FL + 3, 820.0]); w.ring(c + UP * 42, UP, 20, 28, 9, 10, JADE); w.plate(c + UP * 60, UP, X, (30, 7, 30), JADE); w.rod([c + UP * 40 + X * 28, c + UP * 58 + X * 48], 9, 9, 20, JADE, normal=Z)
    for q in range(6):
        w.plate(c + on_(1.05 * q, 13, 13), on_(1.05 * q, 0, 1), UP, (11, 6, 25), GOLD)
    w.part = "dog with an umbrella"; c = np.array([10.0, FL + 2, 850.0]); w.plate(c + UP * 34, UP, X, (24, 26, 58), W.BLUE); w.plate(c + X * 40 + UP * 56, UP, X, (24, 24, 30), W.BLUE); w.plate(c + X * 60 + UP * 50, UP, X, (13, 12, 13), RUBY); w.plate(c - X * 38 + UP * 52, Z, W.unit(UP - X * 0.5), (7, 7, 30), W.BLUE); w.plate(c + X * 58 + UP * 38, UP, Z, (9, 9, 118), JADE)
    for x in (-20, 20):
        for z in (-8, 8):
            w.plate(c + X * x + Z * z + UP * 11, Z, UP, (8, 8, 21), W.BLUE)
    w.part = "sheep"
    for a, R in ((2.42, 720), (2.60, 700), (3.05, 730)):
        c = on_(a, FL + 2, R); g = on_(a + 1.2, 0, 1); s = np.cross(UP, g)
        for q in range(9):
            b = 2.4 * q; w.plate(c + UP * (42 + 13 * math.sin(b)) + g * (-26 + 6.5 * q) + s * 17 * math.cos(b), W.unit(UP * math.sin(b) + s * math.cos(b) + 0.01 * g), g, (24, 13, 24), W.BLUE)
        w.plate(c + UP * 50 + g * 42, UP, g, (18, 20, 24), RUBY)
        for x in (-16, 16):
            w.plate(c + g * x + UP * 11, g, UP, (22, 7, 21), RUBY)
    w.part = "moon"; c = on_(0.62, 520, 800); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for i in range(40):
        t = math.sqrt((i + 0.5) / 40); b = 2.399963 * i; w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 80 * t, o, u, (23, 10, 23), GOLD)


def build(w):
    foot(w)
    umbrellas(w)
    monster(w)
    everybody(w)
    shore(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hide of the foot", "big toe", "nail of a toe", "brass band round the top", "lining of the stand", "rolled umbrella", "walking stick", "handle of an umbrella", "shore", "water of the loch", "footprint of the same foot", "mountain", "ruined castle", "fir tree", "monster", "hunter in a wide hat", "magnifying glass", "man pouring plaster", "box for the museum", "stone wall", "boy behind the wall", "somebody with binoculars", "binoculars", "camera on three legs", "tent", "kettle on a fire", "dog with an umbrella", "sheep", "moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Croziers", "membrane": "Northwind", "cytoplasm": ("Umbrella", "streams"), "sky": "Backintheday"}
FLORA = [
    {"species": "ElephantEar", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Lotus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Casuarius", "element": "Mass", "count": 3},
    {"species": "Hippo", "element": "Time", "count": 4},
    {"species": "Raphus", "element": "Charge", "count": 2},
    {"species": "Apteryx", "element": "Space", "count": 4},
]
HIVES = []
