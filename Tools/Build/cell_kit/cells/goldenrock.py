"""The top of a mountain in Burma, just as it is getting light."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "goldenrock"
SEED = 5348
NAME = "It Is Held On by One Hair"
DESCRIPTION = "It is a boulder, as big as a house, and it is on the edge of another boulder, and it is hanging over. You would think that it had been going to fall off about ten minutes ago. It has been about to do that for something like two and a half thousand years. They say that a hermit had one hair that the Buddha had given him, and he kept it in his own hair, and he asked the king for a rock that was the same shape as his head. The king found one at the bottom of the sea. They put it up here, and put the hair in it, and that is what keeps it on. The boat that they brought it in turned to stone, and it is still there. People walk up through the night to see it, and they bring gold leaf, a square about as big as a stamp, and they rub it on with a thumb. So it is gold all over, and it is slowly getting bigger. There have been earthquakes. The core is the rock. You can put a string under it, and pull it backwards and forwards, and see it come out at the other side."
ORIGIN = {
    "maker": "one hair",
    "today": "do not lean on it",
    "needs": "a huge golden boulder that leans out over the edge of a shelf of rock and touches it in one small place, a small golden tower with rings and a point on the top of it, a string going under it with somebody at each end, people pressing on small squares of gold, a stone boat, monks in a line with bowls and umbrellas, a great many candles in rows, bells with leaves that ring in the wind, incense smoke in curls, a family with a flask and blankets who came up in the night, men who carry people up in chairs, small shrines with roofs like flames, lions at the gate, cloud below, and the tops of other hills",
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

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def rock(w):
    r = np.random.default_rng(78); n = 900
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); lump = 16 * math.sin(3 * d[0] + 2 * d[1]) + 12 * math.sin(4 * d[2] - 3 * d[1]) + 26 * max(0, y); split = abs(d[1] + 0.22 * math.sin(3 * t) - 0.1) < 0.018; w.part = "crack in the rock" if split else "gold leaf"; w.plate(d * (486 + max(0, lump) - (12 if split else 0)), W.unit(d + 0.10 * r.normal(size=3)), W.unit(np.cross(d, UP) + 0.01 * X), (41, 15, 41), RUBY if split else GOLD)
    w.part = "square of gold that has just been put on"
    for i in range(60):
        a, y = r.uniform(0.3, 2.84), r.uniform(-0.75, 0.05); q = math.sqrt(1 - y * y); d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(d * 536, d, W.unit(UP - d * d[1] + 0.3 * X), (20, 7, 20), W.BLUE if i % 3 else JADE)
    w.part = "small golden tower"; y = 520.0
    for R, h, T in ((132, 26, GOLD), (118, 26, RUBY), (102, 26, GOLD), (92, 34, GOLD), (80, 34, GOLD), (62, 32, GOLD), (46, 26, RUBY), (36, 26, GOLD), (28, 24, RUBY), (22, 24, GOLD), (17, 22, RUBY)):
        w.ring(np.array([0.0, y + h / 2, 0]), UP, R, h * 0.92, 22, max(9, int(R / 7)), T); y += h
    for q in range(3):
        w.plate(np.array([0.0, y + 20 + 42 * q, 0]), Z, UP, (17 - 5 * q, 17 - 5 * q, 40), GOLD)
    w.ring(np.array([0.0, y + 46, 0]), UP, 34, 9, 13, 11, JADE)


def shelf(w):
    r = np.random.default_rng(79); w.part = "shelf of rock"
    for i in range(9):
        for j in range(11):
            x, z = 34.0 + 62 * i, 470.0 - 66 * j; top = -500 + 13 * max(0, i - 2) ** 1.35
            for y in range(4):
                p = np.array([x + 9 * math.sin(2 * j + y), top - 34 - 38 * y, z + 7 * math.sin(3 * i + y)])
                if 512 < np.linalg.norm(p) < 860 and p[1] > FL - 6 and (y == 0 or i == 0 or j == 0):
                    w.plate(p, W.unit(UP + 0.06 * r.normal(size=3)), X, (62, 35, 58), W.BLUE if (i + j + y) % 4 else JADE)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j; R = math.hypot(x, z)
            if R > 880:
                continue
            if x < -20 + 26 * math.sin(z / 90) and z < 520 or z < -420:
                w.part = "cloud below"; w.ring(np.array([x, FL - 30 + 12 * math.sin(x / 70 + z / 50), z]), UP, 26, 22, 26, 7, W.BLUE)
            else:
                w.part = "floor of tiles"; w.plate(np.array([x, FL - 12, z]), UP, X, (75, 14, 75), W.BLUE if (i + j) % 3 else JADE)


def hills(w):
    w.part = "top of another hill"; n = 40
    for i in range(n):
        a = 2.36 + 4.70 * i / n
        if math.sin(a) > 0.72:
            continue
        for k, (R, b, T) in enumerate(((1000, 0.0, JADE), (930, 1.7, RUBY))):
            h = (190 if k == 0 else 90) + 110 * math.sin(1.9 * a + b) + 50 * math.sin(5.1 * a + b)
            for y in range(int(max(0, h) / 62) + 1):
                w.plate(on_(a + 0.05 * k, FL + 20 + 62 * y, R - 14 * y), on_(a, 0.3, 1), on_(a + 1.57, 0.12 * math.sin(3 * i), 1), (57, 20, 4.70 * R / n * 0.9), T if (i + y) % 4 else W.BLUE)
    w.part = "tree"
    for a, R, k in ((0.03, 860, 1.0), (3.05, 860, 1.1), (3.4, 850, 0.9), (6.1, 850, 1.0), (5.7, 860, 1.1)):
        b = on_(a, FL, R); w.rod([b, b + UP * 90 * k, b + UP * 190 * k], 22 * k, 22 * k, 56, RUBY, normal=Z); leafy(w, b + UP * 250 * k, 82 * k, 40, JADE, 1.0 * k)
    w.part = "sun that is not up yet"; c = on_(2.30, -90, 1040); o = W.unit(-c * np.array([1, 0, 1])); s = np.cross(UP, o)
    for i in range(50):
        t = math.sqrt((i + 0.5) / 50); b = 2.399963 * i; p = c + (s * math.cos(b) + UP * abs(math.sin(b))) * 100 * t; w.plate(p, o, UP, (22, 9, 22), GOLD)


def shrine(w, a, R, k):
    b = on_(a, FL, R); f = -on_(a, 0, 1); s = np.cross(UP, f); w.part = "small shrine"
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(b + s * 44 * e * k + f * 30 * g * k + UP * 66 * k, f, UP, (15 * k, 15 * k, 124 * k), RUBY)
    w.plate(b + UP * 24 * k, UP, s, (70 * k, 14, 100 * k), W.BLUE)
    for q in range(4):
        w.plate(b + UP * (138 + 32 * q) * k, UP, s, ((100 - 22 * q) * k, 13, (134 - 30 * q) * k), RUBY if q % 2 else GOLD); w.part = "roof like a flame"
        for e in (-1, 1):
            w.plate(b + UP * (156 + 32 * q) * k + s * (66 - 14 * q) * e * k, f, W.unit(UP + s * 0.6 * e), (13, 9, 34 * k), GOLD)
        w.part = "small shrine"
    w.plate(b + UP * 276 * k, f, UP, (11, 11, 66 * k), GOLD); w.part = "somebody sitting very still"; c = b + UP * 32 * k; w.plate(c + UP * 9 * k, UP, s, (40 * k, 17 * k, 62 * k), GOLD); w.plate(c + UP * 40 * k, f, UP, (36 * k, 24 * k, 42 * k), GOLD); w.ring(c + UP * 74 * k, UP, 9 * k, 22 * k, 8, 8, GOLD)


def everybody(w):
    w.part = "somebody pressing on gold"
    for x, z, T in ((-150.0, 590.0, W.BLUE), (190.0, 560.0, JADE), (30.0, 610.0, RUBY)):
        c = np.array([x, FL + 4, z]); f = W.unit(np.array([-x * 0.4, 0, -z])); folk(w, c, f, T, 1.2, GOLD, ((1.1, 1.3), (0.3, 0.2)), W.BLUE); w.ring(c + UP * 164, UP, 23, 14, 13, 9, JADE if T != JADE else RUBY)
    w.part = "somebody with an end of the string"; ends = []
    for x, z in ((-330.0, 590.0), (330.0, 590.0)):
        c = np.array([x, FL + 4, z]); f = W.unit(np.array([-x, 0, -z * 0.5])); folk(w, c, f, RUBY, 1.1, GOLD, ((0.9, -0.4), (0.9, -0.4)), GOLD); ends.append(c + f * 66 + UP * 40)
    w.part = "string under the rock"; m = np.array([-10.0, -520.0, 300.0]); w.rod([ends[0], m, ends[1]], 7, 7, 66, W.BLUE, normal=UP)
    w.part = "stone boat"; c = np.array([500.0, FL + 6, 600.0]); g = W.unit(np.array([0.5, 0, 0.86])); s = np.cross(UP, g)
    for q in range(8):
        t = (q - 3.5) / 4.0; h = 46 * (1 - t * t) ** 0.6 + 6
        for e in (-1, 1):
            w.plate(c + g * 33 * (q - 3.5) + s * h * e + UP * (24 + 26 * t * t), W.unit(s * e - UP * 0.4), g, (46, 13, 32), W.BLUE)
        w.plate(c + g * 33 * (q - 3.5) + UP * (8 + 26 * t * t), UP, g, (2 * h * 0.8, 12, 31), JADE)
    w.part = "monk with a bowl"
    for q in range(7):
        c = np.array([-560.0 + 46 * q, FL + 4, 600.0 + 34 * q]); f = W.unit(np.array([0.8, 0, 0.6])); folk(w, c, f, RUBY, 1.0 - 0.04 * (q == 6) * 5, GOLD, ((0.8, 0.0), (0.8, 0.0)), RUBY); w.ring(c + f * 50 + UP * 76, UP, 15, 18, 8, 8, JADE)
        if q % 3 == 1:
            for i in range(9):
                o = on_(math.tau * i / 9, 0, 1); w.plate(c + UP * 200 + o * 36, W.unit(UP + o * 0.5), W.unit(o - UP * 0.5), (30, 5, 58), GOLD if i % 2 else JADE)
            w.plate(c + UP * 160 + X * 26, Z, UP, (6, 6, 76), W.BLUE)
    w.part = "candle"
    for q in range(66):
        i, j = q % 22, q // 22; c = np.array([-190.0 + 21 * i, FL + 4 + 13 * (2 - j), 760.0 + 30 * j]); w.plate(c + UP * 13, Z, UP, (8, 8, 25), W.BLUE); w.plate(c + UP * 33, Z, UP, (7, 7, 12), GOLD)
    w.part = "bell with a leaf"
    for q in range(9):
        a = 0.35 + 2.44 * q / 8; p = on_(a, 70 + 40 * math.sin(math.pi * q / 8), 720)
        if 2 < q < 6:
            continue
        w.ring(p, UP, 17, 27, 8, 9, GOLD); w.plate(p + UP * 22, UP, X, (20, 11, 20), GOLD); w.plate(p - UP * 46, on_(a, 0, 1), UP, (24, 5, 32), JADE); w.plate(p - UP * 22, Z, UP, (4, 4, 20), W.BLUE); w.plate(p + UP * 60, Z, UP, (4, 4, 60), W.BLUE)
    w.part = "curl of smoke"
    for x, z in ((250.0, 700.0), (-240.0, 710.0)):
        w.ring(np.array([x, FL + 24, z]), UP, 24, 38, 10, 10, RUBY)
        for q in range(26):
            t = q / 25; a = 7 * t; w.plate(np.array([x + (8 + 38 * t) * math.cos(a), FL + 60 + 330 * t, z + (8 + 38 * t) * math.sin(a)]), on_(a, 0, 1), W.unit(on_(a + 1.57, 0, 1) + UP * 0.9), (10 + 6 * t, 5, 26), W.BLUE)
    w.part = "family who came up in the night"
    for x, z, k, T in ((300.0, 830.0, 0.95, JADE), (370.0, 800.0, 1.0, RUBY), (345.0, 860.0, 0.6, GOLD)):
        c = np.array([x, FL + 4, z]); w.plate(c + UP * 28 * k, UP, X, (58 * k, 48 * k, 72 * k), T); w.ring(c + UP * 72 * k, UP, 14 * k, 27 * k, 9 * k, 8, GOLD)
    w.plate(np.array([340.0, FL + 3, 830.0]), UP, X, (120, 6, 170), W.BLUE); w.ring(np.array([405.0, FL + 26, 860.0]), UP, 11, 40, 7, 8, JADE)
    w.part = "chair that people are carried in"; c = np.array([590.0, FL + 60, 260.0]); g = W.unit(np.array([-0.3, 0, 0.95])); s = np.cross(UP, g); w.plate(c, UP, g, (54, 9, 60), GOLD); w.plate(c - g * 28 + UP * 36, g, UP, (54, 8, 64), GOLD)
    for e in (-1, 1):
        w.rod([c + s * 34 * e - g * 150, c + s * 34 * e, c + s * 34 * e + g * 150], 9, 9, 70, RUBY, normal=UP); folk(w, np.array([c[0], FL + 4, c[2]]) + g * 160 * e, g, W.BLUE, 0.95, GOLD, ((0.2, -0.6), (0.2, -0.6)), JADE)
    w.part = "lion at the gate"
    for x in (-430.0, 410.0):
        c = np.array([x, FL + 4, 740.0]); w.plate(c + UP * 14, UP, X, (84, 26, 84), RUBY); w.plate(c + UP * 74, W.unit(Z + UP * 0.35), UP, (62, 60, 92), W.BLUE); w.ring(c + UP * 140 + Z * 18, Z, 40, 40, 20, 12, GOLD); w.plate(c + UP * 140 + Z * 30, Z, UP, (52, 48, 52), W.BLUE); w.plate(c + UP * 126 + Z * 58, Z, X, (13, 9, 36), RUBY)
        for e in (-1, 1):
            w.plate(c + UP * 154 + Z * 57 + X * 14 * e, Z, UP, (13, 9, 13), JADE); w.plate(c + UP * 46 + Z * 44 + X * 20 * e, Z, UP, (20, 22, 46), W.BLUE)


def build(w):
    rock(w)
    shelf(w)
    everybody(w)
    for a, R, k in ((0.30, 830, 1.0), (2.84, 830, 1.0), (3.75, 830, 0.95)):
        shrine(w, a, R, k)
    hills(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "gold leaf", "crack in the rock", "square of gold that has just been put on", "small golden tower", "shelf of rock", "floor of tiles", "cloud below", "top of another hill", "tree", "sun that is not up yet", "small shrine", "roof like a flame", "somebody sitting very still", "somebody pressing on gold", "somebody with an end of the string", "string under the rock", "stone boat", "monk with a bowl", "candle", "bell with a leaf", "curl of smoke", "family who came up in the night", "chair that people are carried in", "lion at the gate")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Cathedralworks", "cytoplasm": ("Candle", "rings"), "sky": "Trilithons"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "JadeVine", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.51},
    {"species": "Banyan", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Bamboo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hylobates", "element": "Mass", "count": 2},
    {"species": "Buceros", "element": "Time", "count": 3},
    {"species": "Elephant", "element": "Charge", "count": 4},
    {"species": "Caligo", "element": "Space", "count": 2},
]
HIVES = []
