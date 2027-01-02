"""A desert in Peru, bent round so that all of it is above you."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onlyifyoucouldfly"
SEED = 5276
NAME = "You Could Only See It If You Could Fly"
DESCRIPTION = "It never rains there. It rains for about half an hour every two years. So if you move a stone, then it is moved. Two thousand years ago some people moved a great many stones, in long lines, and where they had been the ground was paler, and it still is. When there started to be a road there it went across somebody's tail, and nobody noticed, because from the ground it only looks like a path. Then a man went over in an aeroplane and looked out of the window, and there was a hummingbird. It was as long as a football pitch. There was a spider. There was a monkey with nine fingers and its tail in a coil, and each of them was one line that never crosses itself, so that you could walk all of it and come out where you went in. Nobody had ever seen them. The people who did it had not seen them. They had no way up. A teacher came to measure them for a week, and she stayed for fifty years. She lived in a hut and she swept the lines with a broom. She went through a lot of brooms. The people in the shop thought that she was a witch. The core is a hill, and there is a bird on it as well. Whoever it was for, they have got the best seat now. It is you."
ORIGIN = {
    "maker": "somebody with a rope and a great deal of patience",
    "today": "if nobody can see it from there then draw it anyway",
    "needs": "a brown desert that goes right round the inside like a bowl with a lid, drawings on it as big as streets, each one made of a single line, a hummingbird with long fingers for feathers, a monkey with a curled tail, a spider, a whale, two hands, a tree with roots, very long dead straight lines that go over everything and do not turn for hills, a lizard, a small aeroplane with somebody leaning out, a woman with a broom, a ladder that she stood on to see better, a little hut, a fox, and on the hill in the middle another hummingbird",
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



def bird():
    L = [(-0.03, 1.5), (-0.03, 0.75), (-0.13, 0.62), (-0.13, 0.48), (-0.25, 0.42), (-1.10, 0.78), (-1.13, 0.68), (-0.27, 0.31), (-1.20, 0.50), (-1.21, 0.40), (-0.26, 0.20), (-1.13, 0.23), (-1.12, 0.13), (-0.24, 0.09), (-0.96, -0.04), (-0.94, -0.13), (-0.21, -0.04), (-0.16, -0.42), (-0.46, -1.08), (-0.36, -1.13), (-0.09, -0.56), (-0.22, -1.26), (-0.12, -1.28), (0.0, -0.62)]
    return [L + [(-x, y) for x, y in reversed(L)]]


def monkey():
    S = [(0.62 + (0.05 + 0.115 * t) * math.cos(2.6 * math.pi - math.tau * t + 2.2), -0.05 + (0.05 + 0.115 * t) * math.sin(2.6 * math.pi - math.tau * t + 2.2)) for t in [i / 14 for i in range(53)]]
    H = [(-0.62 + 0.20 * math.cos(g), 0.56 + 0.20 * math.sin(g)) for g in [i * math.tau / 11 - 0.6 for i in range(12)]]; arm = lambda x, y: [(-0.28, y + 0.05), (x + 0.12, y), (x, y + 0.16), (x - 0.07, y + 0.10), (x - 0.02, y - 0.02), (x - 0.10, y - 0.02), (x - 0.02, y - 0.10), (x + 0.10, y - 0.09), (-0.24, y - 0.07)]
    return [S + [(0.12, -0.42), (-0.05, -0.18), (-0.22, 0.10), (-0.36, 0.36)] + H, arm(-0.86, 0.16), arm(-0.70, -0.14), [(0.10, -0.42), (-0.02, -0.80), (-0.20, -0.88), (-0.16, -0.95), (0.04, -0.92), (0.14, -0.60), (0.34, -0.86), (0.24, -0.98), (0.36, -1.00), (0.50, -0.86), (0.30, -0.50)]]


def spider():
    o = lambda cx, cy, a, b, n: [(cx + a * math.cos(i * math.tau / n), cy + b * math.sin(i * math.tau / n)) for i in range(n + 1)]
    leg = lambda e, y, a, b: [(0.13 * e, y), (0.52 * e, y + a), (0.80 * e, y + a + b), (0.76 * e, y + a + b * 1.35)]
    return [o(0, 0.36, 0.17, 0.21, 11), o(0, -0.30, 0.30, 0.42, 16), o(0, 0.66, 0.09, 0.08, 7)] + [leg(e, y, a, b) for e in (-1, 1) for y, a, b in ((0.50, 0.32, 0.40), (0.40, 0.10, 0.34), (0.28, -0.14, -0.30), (0.20, -0.36, -0.52))]


def whale():
    return [[(-1.2, 0.05), (-0.95, 0.30), (-0.5, 0.40), (0.1, 0.32), (0.62, 0.12), (0.95, 0.10), (1.25, 0.42), (1.18, 0.05), (1.30, -0.30), (0.95, -0.05), (0.60, -0.08), (0.1, -0.28), (-0.4, -0.36), (-0.9, -0.24), (-1.2, 0.05)], [(-0.1, 0.35), (0.05, 0.66), (0.24, 0.28)], [(-0.3, -0.35), (-0.2, -0.68), (0.0, -0.30)], [(-0.86, 0.12), (-0.78, 0.18), (-0.70, 0.12), (-0.78, 0.06), (-0.86, 0.12)], [(-1.16, 0.0), (-0.86, -0.06), (-0.62, -0.02)]]


def hands():
    H = lambda e: [(0.05 * e, -0.5), (0.30 * e, -0.20), (0.62 * e, -0.26), (0.66 * e, -0.16), (0.40 * e, -0.02), (0.84 * e, 0.10), (0.84 * e, 0.21), (0.42 * e, 0.12), (0.76 * e, 0.45), (0.68 * e, 0.53), (0.34 * e, 0.24), (0.48 * e, 0.68), (0.38 * e, 0.71), (0.22 * e, 0.28), (0.16 * e, 0.62), (0.07 * e, 0.60), (0.05 * e, 0.14)]
    return [H(-1), H(1)]


def plant():
    B = [[(0.0, -0.4), (0.0, 0.95)]]
    for y, L in ((-0.1, 0.75), (0.15, 0.85), (0.40, 0.75), (0.62, 0.5)):
        for e in (-1, 1):
            B.append([(0.0, y), (L * e, y + 0.22)]); B.append([(L * 0.55 * e, y + 0.12), (L * 0.68 * e, y + 0.36)])
    return B + [[(0.0, -0.4), (x, -0.62), (x * 1.25, -0.98)] for x in (-0.55, -0.22, 0.22, 0.55)]


def lizard():
    return [[(-1.3, 0.0), (-0.5, 0.07), (0.3, 0.13), (0.62, 0.10), (0.85, 0.0), (0.62, -0.10), (0.3, -0.13), (-0.5, -0.07), (-1.3, 0.0)]] + [[(x, 0.1 * e), (x + 0.10, 0.36 * e), (x + 0.24, 0.42 * e)] for x in (-0.25, 0.35) for e in (-1, 1)]


def draw(w, d, up, S, lines, R, team, wd=17, th=13):
    """lay a drawing down on a ball of radius R round the core, centred on the direction d"""
    d = W.unit(np.array(d, float)); u = W.unit(np.array(up, float) - d * float(np.array(up, float) @ d)); s = np.cross(u, d); sg = 1.0 if R < 700 else -1.0
    q = lambda p: W.unit(d * abs(R) + (s * p[0] * sg + u * p[1]) * S) * R
    for L in lines:
        for a, b in zip(L, L[1:]):
            m = max(1, int(math.dist(a, b) * S / 58))
            for i in range(m):
                A, B = q([a[k] + (b[k] - a[k]) * i / m for k in (0, 1)]), q([a[k] + (b[k] - a[k]) * (i + 1) / m for k in (0, 1)]); l = float(np.linalg.norm(B - A))
                if l > 4:
                    w.plate((A + B) / 2, W.unit(A + B), W.unit(B - A), (wd, th, l * 0.97 if l > 12 else 12), team)


def desert(w):
    r = np.random.default_rng(1941); w.part = "desert"; Q = 1026.0
    for d in W.fibonacci(1010):
        if (d[2] > 0.30 and abs(d[0]) < 0.80 and d[1] < 0.75 and d[1] > -0.50) or d[2] > 0.80:
            continue
        w.plate(d * (Q + r.uniform(-5, 5)), W.unit(d + 0.05 * r.normal(size=3)), W.unit(np.cross(UP, d) + 1e-3 * X), (96, 15, 122), RUBY if math.sin(5 * d[1] + 3 * d[0]) > 0.90 else W.BLUE)
    w.part = "drawing made of one line"; P = Q - 32
    for d, up, S, F, T in (((-0.80, 0.18, -0.10), UP, 330, monkey, GOLD), ((0.80, 0.16, -0.10), UP, 300, bird, JADE), ((-0.62, 0.52, -0.75), UP, 260, spider, JADE), ((0.60, 0.42, -0.80), UP, 270, whale, GOLD), ((0.0, 0.90, -0.60), -Z, 300, hands, GOLD), ((0.0, 0.05, -1.0), UP, 330, plant, JADE), ((-0.55, -0.70, 0.30), Z, 230, bird, GOLD), ((0.60, -0.72, -0.35), Z, 250, spider, GOLD), ((0.05, -0.95, 0.25), Z, 270, lizard, JADE)):
        draw(w, d, up, S, F(), P, T)
    w.part = "dead straight line"
    for a, b in (((-0.9, -0.45, 0.35), (-0.2, 0.75, -0.75)), ((0.95, -0.35, 0.15), (0.25, 0.72, -0.80)), ((-0.95, -0.30, -0.20), (0.95, -0.42, -0.25)), ((-0.6, 0.95, 0.10), (0.7, 0.93, 0.05))):
        a, b = W.unit(np.array(a)), W.unit(np.array(b)); m = 34
        for i in range(m):
            p, q = W.unit(a + (b - a) * i / m) * (P - 4), W.unit(a + (b - a) * (i + 1) / m) * (P - 4); mid = (p + q) / 2
            if abs(mid[0]) < 420 and mid[2] > 300:
                continue
            w.plate(mid, W.unit(mid), W.unit(q - p), (11, 11, float(np.linalg.norm(q - p)) * 0.98), RUBY)


def hill(w):
    w.part = "hill in the middle"; coat(w, lambda x, y, d: RUBY if math.sin(9 * y + 4 * math.sin(2.3 * x)) > 0.86 else W.BLUE, 1000, 486, size=(48, 16, 68)); w.part = "drawing made of one line"; draw(w, (0.0, -0.04, 1.0), UP, 262, bird(), 522, GOLD, 21, 20)
    for d in ((-1.0, 0.1, -0.2), (1.0, 0.0, -0.3)):
        draw(w, d, UP, 250, monkey() if d[0] < 0 else spider(), 520, JADE, 17, 18)


def visitors(w):
    w.part = "small aeroplane"; c = np.array([330.0, 380.0, 620.0]); f = W.unit(np.array([-0.9, 0.12, 0.35])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); s2 = W.unit(s + 0.25 * u); u = np.cross(f, s2); s = s2
    for i in range(7):
        w.ring(c + f * (-78 + 27 * i), f, (10, 14, 18, 23, 25, 23, 17)[i], 14, 26, 9, RUBY if i in (2, 6) else W.BLUE)
    for e in (-1, 1):
        for i in range(4):
            w.plate(c + f * 26 + s * e * (40 + 42 * i) + u * 25, u, s, (54, 10, 41), GOLD if i % 3 else RUBY)
        w.plate(c - f * 80 + s * 28 * e, u, s, (28, 8, 48), GOLD)
    w.plate(c - f * 80 + u * 32, s, u, (32, 8, 46), RUBY); w.plate(c + f * 100, f, W.unit(u + s), (13, 9, 96), JADE); w.part = "somebody leaning out"; ball(w, c + u * 40 + f * 4 + s * 12, 15, u, GOLD, 12, 9); w.rod([c + u * 24 + s * 22, c + u * 34 + s * 62], 10, 10, 24, JADE, normal=f)
    w.part = "woman with a broom"; g = -560.0; c = np.array([-190.0, g, 720.0]); f = W.unit(np.array([0.9, 0, 0.3])); man(w, c, f, JADE, 0.95, GOLD, ((0.7, -0.1), (0.6, -0.4)), RUBY); w.plate(c + UP * 200, UP, f, (92, 10, 92), GOLD); w.ring(c + UP * 214, UP, 27, 20, 9, 9, GOLD); b = c + f * 92; w.rod([b + UP * 160 - f * 26, b + UP * 34 + f * 16], 10, 10, 46, W.BLUE, normal=np.cross(UP, f))
    for q in range(5):
        w.plate(b + UP * 12 + f * (12 + 9 * (q - 2)), np.cross(UP, f), W.unit(UP - f * 0.25 * (q - 2)), (8, 13, 44), GOLD)
    w.part = "ground to stand on"
    for i in range(-5, 6):
        for j in range(-1, 3):
            x, z = 100.0 * i + 50 * (j % 2), 640 + 96.0 * j; w.plate(np.array([x, g - 14, z]), UP, Z, (96, 15, 92), W.BLUE)
    w.part = "ladder she stood on to see better"; c = np.array([250.0, g, 730.0])
    for e in (-1, 1):
        w.rod([c + X * 40 * e - Z * 30, c + X * 15 * e + UP * 230], 10, 10, 46, GOLD, normal=Z); w.rod([c + X * 40 * e + Z * 44, c + X * 15 * e + UP * 230 + Z * 8], 10, 10, 46, GOLD, normal=Z)
    for q in range(7):
        t = (q + 0.6) / 7; w.plate(c + UP * 230 * t - Z * 30 * (1 - t), Z, X, (9, 10, 80 - 48 * t), GOLD)
    w.plate(c + UP * 236, UP, X, (30, 9, 44), JADE); w.part = "little hut"; c = np.array([420.0, g, 640.0]); f = W.unit(np.array([-0.5, 0, 0.8])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + s * 58 * e + UP * 52, s, f, (96, 11, 94), RUBY); w.plate(c + f * 48 * e + UP * 52, f, s, (96, 11, 104), RUBY); w.plate(c + s * 34 * e + UP * 116, W.unit(UP + s * 0.5 * e), f, (76, 11, 118), JADE)
    w.plate(c + f * 57 + UP * 40, f, UP, (32, 9, 68), GOLD)
    w.part = "fox"; c = np.array([40.0, g + 6, 800.0]); f = W.unit(np.array([-0.8, 0, 0.5])); s = np.cross(UP, f); w.plate(c + UP * 30, UP, f, (21, 20, 52), RUBY); w.plate(c + f * 34 + UP * 44, f, UP, (21, 24, 20), RUBY); w.plate(c + f * 52 + UP * 39, UP, f, (9, 9, 15), GOLD); w.rod([c - f * 28 + UP * 30, c - f * 70 + UP * 22], 17, 15, 24, RUBY, normal=UP)
    for e in (-1, 1):
        w.plate(c + f * 30 + s * 8 * e + UP * 61, f, UP, (9, 7, 16), RUBY)
        for x in (-19, 18):
            w.plate(c + f * x + s * 7 * e + UP * 10, f, UP, (7, 7, 20), GOLD)


def build(w):
    hill(w)
    visitors(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "desert", "drawing made of one line", "dead straight line", "hill in the middle", "small aeroplane", "somebody leaning out", "woman with a broom", "ground to stand on", "ladder she stood on to see better", "little hut", "fox")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Camels", "membrane": "Lethimoutabit", "cytoplasm": ("Mirage", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Hoodia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.44},
    {"species": "BarrelCactus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.58},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hummingbird", "element": "Mass", "count": 4},
    {"species": "Vulture", "element": "Time", "count": 3},
    {"species": "Monitor", "element": "Charge", "count": 4},
    {"species": "PeacockSpider", "element": "Space", "count": 4},
]
HIVES = []
