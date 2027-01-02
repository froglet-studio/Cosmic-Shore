"""A wet street in London, in about 1750, with one dry man in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "umbrellaman"
SEED = 5357
NAME = "It Was All Right for a Lady"
DESCRIPTION = "Umbrellas were for ladies, and mostly in other countries. Then a man called Jonas came home from Persia with a cough, and began to go about London under one. Nobody had seen a man do that. Boys ran after him. The men who drove the cabs hated him the most, because everybody took a cab when it rained, and if this went on then they would not, and so they shouted at him, and drove through the puddles as near to him as they could, and one of them tried to run him down, and he is said to have used the umbrella on that one. He went on with it for thirty years. He did not mind. He was dry. After that it was every man in London, and it has been ever since. He did also write a long book against tea, and nobody took any notice of that at all. The core is standing under it with him. There is room."
ORIGIN = {
    "maker": "a man with a cough, just back from Persia",
    "today": "be the only one until you are not",
    "needs": "one very big umbrella with ribs and a crook handle and a dry round patch under it, rain everywhere else, a street of tall houses with crooked chimneys, a man with a small umbrella who is quite calm, a cab going through a puddle on purpose with the driver shaking his fist, wet people with hats running, a man with a newspaper on his head, boys pointing, a lady in a chair being carried by two wet men, a window with somebody laughing at it, a gutter with water coming out of a stone face, a cat under a barrel, a dog shaking itself, a duck who is having a good day, a teapot that he does not approve of, and a shop with a man in it who has just had an idea",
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
STREET = -800.0
SPAN = 860.0


def canopy(t, a):
    """The umbrella: t from the tip (0) to the edge (1), with the cloth hanging in between its ribs."""
    n = 10; sag = 34 * t * t * abs(math.sin(n * a / 2)); R = SPAN * math.sin(t * 1.17) / math.sin(1.17); return np.array([R * math.cos(a) * (1 - 0.05 * t * abs(math.sin(n * a / 2))), 860 - 500 * (1 - math.cos(t * 1.17)) / (1 - math.cos(1.17)) * 0.93 + sag, R * math.sin(a)])


def umbrella(w):
    w.part = "umbrella"
    for k in range(12):
        t = (k + 0.7) / 12.2; m = 10 * max(1, round(math.tau * SPAN * math.sin(t * 1.17) / 0.92 / 620))
        for q in range(m):
            a = math.tau * (q + 0.5) / m; c = canopy(t, a); u = canopy(t + 0.03, a) - canopy(t - 0.03, a); s = canopy(t, a + 0.02) - canopy(t, a - 0.02); h = np.linalg.norm(canopy(t + 0.041, a) - canopy(t - 0.041, a)); wide = np.linalg.norm(canopy(t, a + math.pi / m) - canopy(t, a - math.pi / m)); g = int(10 * a / math.tau); w.plate(c, W.unit(np.cross(s, u)), W.unit(s), (h * 0.93, 9, wide * 0.94), RUBY if g % 2 else W.BLUE)
    w.part = "rib of the umbrella"
    for q in range(10):
        a = math.tau * q / 10; w.rod([canopy(t, a) - UP * 15 for t in np.linspace(0.05, 1.0, 9)], 11, 9, 88, GOLD, normal=on_(a + 1.57, 0, 1)); p = canopy(1.0, a); w.plate(p - UP * 16, on_(a, 0, 1), UP, (12, 12, 26), GOLD); e = canopy(0.62, a) - UP * 18; w.rod([UP * 585, (UP * 585 + e) / 2, e], 8, 7, 74, GOLD, normal=on_(a + 1.57, 0, 1))
    w.part = "stick of the umbrella"; w.rod([UP * 850, UP * 700, UP * 525], 30, 30, 56, GOLD, normal=Z); w.ring(UP * 585, UP, 28, 26, 12, 9, JADE); w.plate(UP * 900, Z, UP, (18, 18, 70), GOLD); w.rod([-UP * 525, -UP * 600, -UP * 660], 34, 34, 46, GOLD, normal=Z); w.part = "crook of the umbrella"; w.rod([np.array([58 - 58 * math.cos(b), -660 - 62 * math.sin(b), 0]) for b in np.linspace(0, 3.6, 9)], 38, 38, 32, JADE, normal=Z)


def rain(w):
    r = np.random.default_rng(1750); w.part = "rain"
    for q in range(1500):
        a, R = r.uniform(0, math.tau), r.uniform(560, 1050); y = r.uniform(STREET + 20, 760); p = on_(a, y, R)
        if not 540 < np.linalg.norm(p) < 1120:
            continue
        roof = math.asin(min(1, R / SPAN * math.sin(1.17))) / 1.17
        if R < 880 and y < canopy(min(1, roof), a)[1] + 30:
            if R < 790 or r.random() < 0.7:
                continue
        if 1.1 < a < 2.04 and y > -330 and R > 700 and r.random() < 0.65:
            continue
        w.plate(p, on_(a, 0, 1), W.unit(UP + 0.10 * X), (5, 5, r.uniform(34, 60)), JADE)
    w.part = "drop from the edge"
    for q in range(10):
        a = math.tau * q / 10; b = canopy(1.0, a)
        for k in range(6):
            w.plate(b - UP * (62 + 92 * k + 20 * (q % 3)), on_(a, 0, 1), UP, (12, 12, 20), JADE)


def houses(w):
    r = np.random.default_rng(6)
    for q in range(17):
        a = math.pi / 2 + 0.62 + (math.tau - 1.24) * (q + 0.5) / 17; c = on_(a, STREET, 815); f = on_(a + math.pi, 0, 1); s = np.cross(UP, f); n = 7 + q * 5 % 4; T = JADE if q in (4, 11) else GOLD if q in (2, 14) else W.BLUE
        for k in range(n):
            for e in range(-2, 3):
                p = c + s * 47 * e + UP * (28 + 50 * k)
                if k and k % 2 == 1 and e in (-1, 1):
                    w.part = "window"; w.plate(p - f * 5, f, UP, (28, 6, 34), GOLD if (q * 3 + k + e) % 4 == 0 else W.BLUE); w.plate(p + f * 5 - UP * 22, UP, s, (14, 7, 42), JADE); continue
                if k == 0 and e == 0:
                    w.part = "door"; w.plate(p + UP * 4, f, UP, (34, 9, 58), JADE if q % 2 else RUBY); continue
                w.part = "house"; w.plate(p, f, s, (47, 15, 45), T)
        w.part = "roof"; h = 28 + 50 * n - 25
        for k in range(3):
            w.plate(c + UP * (h + 14 + 25 * k) - f * 16 * k, W.unit(f + UP * 0.6), s, (31, 11, 236 - 44 * k), RUBY if q % 4 == 1 else W.BLUE)
        w.part = "crooked chimney"; b = c + UP * (h + 70) + s * 58 * (-1) ** q - f * 24; w.rod([b, b + UP * 40, b + UP * 78 + s * 14 * (-1) ** q], 30, 28, 38, W.BLUE, normal=f)


def street(w):
    r = np.random.default_rng(3)
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j; R = math.hypot(x, z)
            if R < 770:
                dry = R < 400; w.part = "dry patch" if dry else "wet street"; w.plate(np.array([x + 6 * (j % 2), STREET - 10 + r.uniform(-4, 4), z]), W.unit(np.array([r.normal(0, 0.05), 1, r.normal(0, 0.05)])), X, (69, 13, 69), GOLD if dry and (i + j) % 2 == 0 else W.BLUE)
    y = STREET; w.part = "puddle"
    for x, z, R in ((-250.0, 560.0, 96), (330.0, 640.0, 66), (40.0, 720.0, 58), (-520.0, 380.0, 60)):
        for k in range(3):
            w.ring(np.array([x, y + 4, z]), UP, R * (k + 0.6) / 3, R / 3.4, 5, 8 + 6 * k, JADE)
    w.part = "splash"
    for q in range(18):
        a = math.tau * q / 18
        for k in range(3):
            t = (k + 0.6) / 3; w.plate(np.array([-250.0, y, 560]) + on_(a, 150 * t * (1.25 - t), 96 + 62 * t), W.unit(on_(a, 0.6, 1)), W.unit(on_(a, 1.4 - 2 * t, 0.9)), (13, 6, 30), JADE)
    w.part = "cab"; c = np.array([-330.0, y, 520.0]); g = W.unit(np.array([0.82, 0, 0.57])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + s * 46 * e + UP * 72, s, g, (42, 9, 104), RUBY); w.plate(c + s * 46 * e + UP * 116 - g * 36, s, UP, (30, 9, 44), RUBY); w.plate(c + s * 46 * e + UP * 116 + g * 36, s, UP, (30, 9, 44), RUBY)
        for k, R in ((-1, 44), (1, 34)):
            w.ring(c + s * 60 * e + g * 58 * k + UP * R, s, R, 13, 10, 15, GOLD); w.plate(c + s * 60 * e + g * 58 * k + UP * R, s, UP, (7, 7, 2 * R - 14), GOLD); w.plate(c + s * 60 * e + g * 58 * k + UP * R, s, g, (7, 6, 2 * R - 14), GOLD)
    w.plate(c + UP * 146, UP, g, (108, 11, 122), RUBY); w.plate(c + UP * 46, UP, g, (88, 10, 110), W.BLUE); w.part = "driver shaking his fist"; folk(w, c + g * 82 + UP * 62, W.unit(s * 0.8 + g * 0.5) * (1 if s[2] > 0 else -1), W.BLUE, 0.85, GOLD, ((0.4, 1.0), (0.7, 0.1)), RUBY); w.part = "cab horse"; h = c + g * 200
    w.plate(h + UP * 78, UP, g, (38, 42, 100), W.BLUE); w.plate(h + UP * 116 + g * 60, s, W.unit(UP + g * 0.8), (30, 24, 64), W.BLUE); w.plate(h + UP * 134 + g * 96, UP, g, (22, 24, 46), W.BLUE)
    for e in (-1, 1):
        for k in (-1, 1):
            w.plate(h + s * 12 * e + g * (38 * k + 9 * e) + UP * 28, W.unit(g + UP * 0.2 * e), UP, (12, 12, 56), W.BLUE)
    w.part = "calm man"; c = np.array([110.0, y, 600.0]); folk(w, c, W.unit(np.array([-0.3, 0, 1.0])), JADE, 1.1, GOLD, ((0.5, 0.35), (0.2, -0.3)), W.BLUE); u = c + np.array([-34.0, 0, 34]); w.rod([u + UP * 96, u + UP * 160, u + UP * 232], 6, 6, 40, GOLD, normal=Z); w.part = "small umbrella"
    for q in range(10):
        a = math.tau * (q + 0.5) / 10; w.plate(u + on_(a, 226, 34), W.unit(on_(a, 1.7, 1)), on_(a + 1.57, 0, 1), (46, 6, 27), RUBY if q % 2 else W.BLUE); w.plate(u + on_(a, 200, 74), W.unit(on_(a, 0.9, 1)), on_(a + 1.57, 0, 1), (42, 6, 46), RUBY if q % 2 else W.BLUE)
    w.part = "wet person running"
    for q, (a, R) in enumerate(((0.75, 600), (0.95, 700), (2.45, 660), (2.2, 720), (0.45, 610), (2.75, 600))):
        c = on_(a, y, R); g = on_(a + 1.57 * (-1) ** q, 0, 1); folk(w, c, g, (GOLD, RUBY, JADE)[q % 3], 0.9, GOLD, ((0.9, 0.2), (-0.6, 0.0)) if q != 2 else ((0.2, 1.0), (0.2, 1.0)), W.BLUE); w.part = "newspaper on his head" if q == 2 else "wet hat"; w.plate(c + UP * (132 if q == 2 else 124), W.unit(UP + g * 0.1), g, (36, 6, 58) if q == 2 else (38, 7, 38), W.BLUE if q == 2 else JADE); w.part = "wet person running"
    w.part = "boy pointing"
    for q in range(3):
        c = np.array([215.0 + 44 * q, y, 655.0 - 16 * q]); folk(w, c, W.unit(np.array([-1.0, 0, -0.2])), (RUBY, GOLD, JADE)[q], 0.6, GOLD, ((1.0, 0.35), (0.3, 0.5)), W.BLUE)
    w.part = "lady in a chair"; c = np.array([480.0, y, 330.0]); g = W.unit(np.array([0.5, 0, -0.85])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + s * 32 * e + UP * 88, s, UP, (56, 8, 104), RUBY); w.rod([c + s * 40 * e + UP * 70 - g * 118, c + s * 40 * e + UP * 70, c + s * 40 * e + UP * 70 + g * 118], 8, 8, 58, GOLD, normal=UP); folk(w, c + g * 96 * e, g, W.BLUE, 0.9, GOLD, ((0.1, -0.5), (0.1, -0.5)), RUBY)
    w.plate(c + UP * 146, UP, g, (74, 11, 74), GOLD); w.plate(c + UP * 96, UP, g, (22, 24, 22), GOLD); w.plate(c + UP * 66, UP, g, (34, 34, 32), JADE); w.part = "stone face on the gutter"; c = np.array([-640.0, y + 330, 250.0]); w.ring(c, W.unit(X * 0.9 - Z * 0.3), 26, 24, 14, 10, W.BLUE); w.part = "water out of the gutter"
    for k in range(9):
        t = k / 8; w.plate(c + np.array([30 + 90 * t, -12 - 300 * t * t, -20 * t]), Z, W.unit(np.array([0.5, -0.2 - 3 * t, 0])), (17, 15, 40), JADE)
    w.part = "cat under a barrel"; c = np.array([560.0, y, 120.0])
    for k in range(4):
        w.ring(c + UP * (52 + 27 * k), UP, 42 + (7 if k in (1, 2) else 0), 25, 9, 13, GOLD if k % 2 else RUBY)
    for q in range(3):
        w.plate(c + on_(2.1 * q, 18, 38), on_(2.1 * q, 0, 1), UP, (17, 17, 36), W.BLUE)
    w.plate(c + UP * 12 - X * 10, UP, X, (22, 20, 34), RUBY); w.part = "dog shaking itself"; c = np.array([-40.0, y, 640.0]); w.plate(c + UP * 34, UP, X, (30, 28, 60), GOLD); w.plate(c + UP * 52 - X * 42, W.unit(UP + Z * 0.5), X, (24, 24, 30), GOLD)
    for e in (-1, 1):
        w.plate(c + X * 22 * e + UP * 11, Z, UP, (10, 22, 22), GOLD); w.plate(c + UP * (52 + 12 * e) - X * 44 + Z * 20 * e, Z, W.unit(Z * 0.2 + UP), (9, 6, 20), RUBY)
    for q in range(16):
        a = math.tau * q / 16; w.plate(c + np.array([0, 38 + 54 * math.sin(a), 0]) + X * (54 * math.cos(a) + 5) + Z * 16 * (-1) ** q, Z, np.array([math.cos(a), math.sin(a), 0]), (7, 6, 17), JADE)
    w.part = "duck having a good day"; c = np.array([330.0, y + 12, 640.0]); w.plate(c + UP * 8, UP, X, (24, 18, 40), W.BLUE); w.plate(c + UP * 30 + X * 17, UP, X, (16, 18, 18), JADE); w.plate(c + UP * 28 + X * 33, UP, X, (11, 5, 15), GOLD); w.part = "shop"; c = np.array([-420.0, y, 330.0]); f = W.unit(np.array([0.5, 0, 0.86])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + s * 64 * e + UP * 72, f, UP, (16, 18, 144), JADE)
    w.plate(c + UP * 150, f, s, (26, 14, 146), JADE); w.plate(c + UP * 38, UP, s, (36, 10, 118), GOLD); folk(w, c - f * 34, f, RUBY, 0.9, GOLD, ((0.3, 1.0), (0.6, 0.2)), W.BLUE); w.ring(c + UP * 186 + f * 8, f, 15, 13, 9, 9, GOLD); w.part = "teapot he does not approve of"; c = c + UP * 56 + s * 34; w.ring(c, UP, 14, 24, 7, 8, W.BLUE); w.plate(c + UP * 15, UP, X, (17, 6, 17), W.BLUE); w.plate(c + s * 24 + UP * 3, f, W.unit(s + UP * 0.6), (8, 8, 20), W.BLUE)


def coat_of_core(w):
    w.part = "coat"
    for i in range(330):
        v = -1 + 1.02 * (i + 0.5) / 330; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d[2] > 0.3 and abs(d[0]) < 0.05:
            continue
        w.plate(d * 484, d, W.unit(np.cross(d, X) + 0.001), (52, 12, 58), JADE if d[2] > 0.55 and abs(abs(d[0]) - 0.16) < 0.07 and v < -0.04 else W.BLUE)
    w.part = "scarf"
    for q in range(56):
        a = math.tau * q / 56; w.plate(on_(a, 26 + 12 * math.sin(3 * a), 490), on_(a, 0, 1), on_(a + 1.57, 0, 1), (62, 15, 52), RUBY if q % 4 < 2 else GOLD)
    w.part = "button"
    for k in range(4):
        t = -0.16 - 0.19 * k; w.ring(np.array([0.0, math.sin(t), math.cos(t)]) * 492, np.array([0.0, math.sin(t), math.cos(t)]), 15, 12, 10, 8, GOLD)
    w.part = "face"
    for e in (-1, 1):
        d = W.unit(np.array([0.27 * e, 0.42, 1.0])); w.ring(d * 490, d, 36, 26, 9, 12, W.BLUE); w.plate(d * 492, d, UP, (28, 9, 34), JADE)
    for q in range(7):
        b = -0.8 + 0.27 * q; d = W.unit(np.array([0.27 * math.sin(b), 0.28 - 0.13 * math.cos(b), 1.0])); w.plate(d * 490, d, np.array([math.cos(b), 0.8 * math.sin(b), 0.001]), (12, 8, 34), RUBY)


def build(w):
    coat_of_core(w)
    umbrella(w)
    street(w)
    houses(w)
    rain(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coat", "scarf", "button", "face", "umbrella", "rib of the umbrella", "stick of the umbrella", "crook of the umbrella", "rain", "drop from the edge", "window", "door", "house", "roof", "crooked chimney", "dry patch", "wet street", "puddle", "splash", "cab", "driver shaking his fist", "cab horse", "calm man", "small umbrella", "wet person running", "newspaper on his head", "wet hat", "boy pointing", "lady in a chair", "stone face on the gutter", "water out of the gutter", "cat under a barrel", "dog shaking itself", "duck having a good day", "shop", "teapot he does not approve of")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Oneumbrella", "cytoplasm": ("Rain", "streams"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "Hogweed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Cannonball", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.42},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Greyhound", "element": "Mass", "count": 2},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "Poodle", "element": "Charge", "count": 2},
    {"species": "Threskiornis", "element": "Space", "count": 2},
]
HIVES = []
