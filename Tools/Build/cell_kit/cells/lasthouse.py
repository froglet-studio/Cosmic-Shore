"""The last house on an island in the Chesapeake bay, at high tide, in the autumn of 2008."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "lasthouse"
SEED = 5301
NAME = "Every Day He Put a Few More Stones round It"
DESCRIPTION = "There had been three hundred and sixty people on it, and a school, and a post office, and a baseball team that nobody could beat because of the boat trip. But the island was only made of mud. The water came a little further every year, and one by one they took their houses to bits, and put them on boats, and put them up again on the mainland. In the end there was one house. A man who had been a preacher bought it, because he had found a gravestone there. It was a girl of thirteen, and it said, forget me not, is all I ask. So he did not. He was more than sixty. He went out by himself with his wife's sandwiches and moved stones, and when the stones were gone he made sandbags, and when the bags burst he bought a barge and sank it on purpose. He did that for fifteen years. Everything that he put down in the summer was gone by the spring. In October 2010 there was a storm, and the house knelt down in the water, and that was that. The pelicans have it now. There are a great many of them, and they are doing very well. He had known from the start. He had only thought that somebody should. The core is the bay. It is coming in."
ORIGIN = {
    "maker": "a man who had read a gravestone",
    "today": "if you cannot win then you can still be there",
    "needs": "a great round swell of water with waves going round it in rows and white tops on them, a tall thin wooden house with two floors and a porch that stands in the water with its corner down, a ring of stones and sandbags round it, a man with a wheelbarrow with one stone in it, a barge that has been sunk on purpose, a small boat with sandwiches in it, a gravestone with flowers in the grass, dead trees with nests in them, pelicans on the roof and the posts, the tops of chimneys and a bed end and a piano that are nearly under, a row of posts from a landing stage, a baseball on the water, a line of houses going away on boats, crabs on the stones, and one lamp in the window upstairs",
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


def sea(x, z):
    return FL + 15 * math.sin(0.011 * x + 0.017 * z) + 10 * math.sin(0.021 * z - 0.013 * x + 1)


def swell(w):
    """rows of waves round a ball, every wave a bank of plates that lean, with a pale top that curls over"""
    r = np.random.default_rng(1910); rows = 13
    for j in range(rows):
        la = -1.25 + 2.5 * (j + 0.5) / rows; q = math.cos(la); n = int(math.tau * 500 * q / 64); m = 5 + j % 3
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; h = 0.5 + 0.5 * math.sin(m * a + 1.9 * j); lb = la + 0.05 * math.sin(m * a + 1.9 * j); d = np.array([math.cos(lb) * math.cos(a), math.sin(lb), math.cos(lb) * math.sin(a)]); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * (486 + 26 * h); w.part = "wave"
            w.plate(c - u * 24, W.unit(d + 0.35 * u), s, (62, 18, 60), W.BLUE if h < 0.80 else JADE); w.plate(c + u * 22 + d * 10, W.unit(d - 0.75 * u), s, (40, 16, 60), JADE if h > 0.35 else RUBY)
            if h > 0.72:
                w.part = "white top of a wave"; w.plate(c + u * 6 + d * (34 + 8 * r.random()), W.unit(d + 0.3 * r.normal(size=3)), s, (20, 15, 58), GOLD)
                for v in range(2):
                    w.plate(c + d * r.uniform(56, 92) + s * r.uniform(-26, 26) + u * r.uniform(-20, 10), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (11, 9, 15), GOLD if v else W.BLUE)


def house(w):
    c = np.array([40.0, FL - 26, 610.0]); u = W.unit(UP + 0.10 * X); s = W.unit(np.cross(u, Z)); s = s if s[0] > 0 else -s; f = W.unit(np.cross(s, u)); f = f if f[2] > 0 else -f; B = lambda x, y, z: c + s * x + u * y + f * z; wd, dp, rows = 176, 132, 16
    for j in range(rows):
        y = 26 + 17 * j; w.part = "wooden house"
        for i in range(4):
            x = -66 + 44 * i; hole = (3 <= j <= 6 or 10 <= j <= 13) and i in (0, 3) or (j <= 6 and i == 1)
            for e in (-1, 1):
                if e > 0 and hole:
                    continue
                w.plate(B(x, y, dp / 2 * e), f, s, (15, 10, 42), RUBY if (j * 3 + i) % 7 else W.BLUE)
        for e in (-1, 1):
            for v in (-1, 1):
                w.plate(B(wd / 2 * e, y, 32 * v), s, f, (15, 10, 60), RUBY if (j + v) % 5 else W.BLUE)
    w.part = "window"
    for x in (-66, 66):
        for y in (102, 221):
            lit = x > 0 and y > 200; w.part = "lamp in the window upstairs" if lit else "window"
            for v in (-1, 1):
                w.plate(B(x + 10 * v, y, 62), f, u, (18, 8, 62), GOLD if lit else JADE)
            w.part = "window"; w.plate(B(x, y + 37, 68), f, s, (8, 10, 48), GOLD)
    w.part = "door"; w.plate(B(-22, 84, 60), f, u, (36, 8, 112), JADE); w.part = "roof"
    for e in (-1, 1):
        for i in range(5):
            for v in range(2):
                w.plate(B(-84 + 42 * i, 384 - 42 * v - 26, (24 + 40 * v) * e), W.unit(u + f * 0.95 * e), s, (54, 10, 40), GOLD if (i + v) % 4 else RUBY)
    w.part = "chimney"; w.plate(B(48, 404, 0), f, u, (30, 30, 62), JADE); w.part = "porch"; w.plate(B(0, 148, 100), W.unit(u + f * 0.4), s, (74, 9, 200), GOLD); w.plate(B(0, 18, 100), u, s, (66, 10, 196), GOLD)
    for x in (-90, -30, 30, 90):
        w.plate(B(x, 80, 126), f, u, (9, 9, 116), W.BLUE)
    w.part = "pelican"
    for x in (-60, -12):
        pelican(w, B(x, 398, 0), X if x < -30 else -X, 0.62)


def pelican(w, c, f, k):
    f = W.unit(f); s = np.cross(UP, f); B = lambda x, y, z: c + (f * x + UP * y + s * z) * k; w.plate(B(0, 34, 0), W.unit(UP + f * 0.3), f, (40 * k, 36 * k, 72 * k), W.BLUE); w.plate(B(-40, 22, 0), UP, f, (22 * k, 10 * k, 30 * k), RUBY); w.rod([B(30, 46, 0), B(46, 74, 0), B(34, 104, 0)], 15 * k, 15 * k, 28 * k, W.BLUE, normal=s); w.plate(B(42, 114, 0), UP, f, (20 * k, 20 * k, 26 * k), RUBY); w.plate(B(78, 98, 0), W.unit(UP + f * 0.45), W.unit(f - UP * 0.4), (15 * k, 15 * k, 56 * k), GOLD)
    for e in (-1, 1):
        w.plate(B(-4, 36, 23 * e), s, W.unit(f - UP * 0.2), (28 * k, 7 * k, 62 * k), JADE); w.plate(B(4, 6, 9 * e), s, UP, (6 * k, 6 * k, 18 * k), GOLD)


def bank(w):
    r = np.random.default_rng(15); w.part = "stone round the house"; C = np.array([40.0, FL, 610.0])
    for i in range(84):
        a = math.tau * i / 28 + 0.11 * r.normal(); k = i // 28; T = (W.BLUE, W.BLUE, GOLD)[k]; w.part = "sandbag" if k == 2 else "stone round the house"
        if 1.2 < a % math.tau < 1.9 and k:
            continue
        p = C + on_(a, -8 + 27 * k + r.uniform(-4, 5), 218 - 16 * k + r.uniform(-7, 7)); w.plate(p, W.unit(UP + (0.08 if k == 2 else 0.35) * r.normal(size=3)), on_(a + 1.57 + 0.2 * r.normal(), 0, 1), (30, 25, 45), T)
    w.part = "crab"
    for i in range(6):
        a = 0.6 + 0.42 * i; p = C + on_(a, 30, 252); w.plate(p, UP, on_(a + 1.57, 0, 1), (18, 11, 27), RUBY)
        for e in (-1, 1):
            w.plate(p + on_(a + 1.57, 0, 21 * e) + on_(a, 6, 10), UP, on_(a, 0, 1), (9, 7, 16), RUBY)
    w.part = "man with a wheelbarrow"; p = np.array([-215.0, FL + 6, 740.0]); man(w, p, X, RUBY, 0.82, GOLD, ((0.8, 0.1), (0.8, 0.1)), JADE); w.part = "wheelbarrow with one stone in it"; b = p + X * 104 + UP * 48; w.plate(b, W.unit(UP + X * 0.12), X, (46, 11, 62), GOLD)
    for e in (-1, 1):
        w.plate(b + Z * 26 * e + UP * 12, Z, X, (24, 6, 66), GOLD); w.plate(b - X * 48 + Z * 20 * e - UP * 2, UP, X, (6, 6, 34), RUBY)
    w.ring(b + X * 46 - UP * 26, Z, 15, 9, 8, 9, JADE); w.plate(b + UP * 25, W.unit(UP + X * 0.3), X, (30, 24, 36), W.BLUE)


def water(w):
    r = np.random.default_rng(2010); w.part = "bay"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 90.0 * i, 90.0 * j + 45 * (i % 2)
            if x * x + z * z < 940 ** 2:
                h = sea(x, z); w.plate(np.array([x, h - 40, z]), W.unit(np.array([-0.165 * math.cos(0.011 * x + 0.017 * z), 1, -0.255 * math.cos(0.011 * x + 0.017 * z)])), X, (88, 15, 86), JADE if h > FL + 18 else W.BLUE)
    w.part = "barge sunk on purpose"; c = np.array([440.0, FL + 4, 520.0]); g = W.unit(np.array([0.5, 0.16, -0.85])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(5):
        w.plate(c + g * (-120 + 60 * q), u, g, (110, 14, 57), RUBY)
        for e in (-1, 1):
            w.plate(c + g * (-120 + 60 * q) + s * 60 * e + u * 20, s, g, (50, 11, 57), RUBY)
    w.part = "small boat with sandwiches in it"; c = np.array([-390.0, FL + 6, 620.0]); g = W.unit(np.array([0.9, 0, 0.42])); s = np.cross(UP, g); w.rod([c - g * 76 + UP * 14, c - g * 30, c + g * 36, c + g * 84 + UP * 22], 52, 14, 46, GOLD, normal=UP)
    for e in (-1, 1):
        w.rod([c - g * 74 + s * 24 * e + UP * 32, c + s * 34 * e + UP * 22, c + g * 78 + s * 10 * e + UP * 40], 8, 20, 50, JADE, normal=UP)
    w.plate(c + UP * 22 - g * 26, UP, g, (22, 15, 26), W.BLUE); w.part = "gravestone with flowers"; m = np.array([330.0, FL, 760.0])
    for q in range(8):
        a = math.tau * q / 8; w.plate(m + on_(a, -4, 48), W.unit(UP + 0.2 * on_(a, 0, 1)), on_(a, 0, 1), (42, 16, 58), JADE)
    w.plate(m + UP * 44, Z, UP, (52, 15, 84), W.BLUE); w.plate(m + UP * 88, Z, X, (15, 14, 36), W.BLUE)
    for q in range(3):
        w.plate(m + UP * (66 - 15 * q) + Z * 10, Z, X, (5, 5, 34 - 6 * (q % 2)), RUBY)
    for q in range(5):
        p = m + np.array([-34.0 + 17 * q, 22, 32]); w.plate(p - UP * 9, X, UP, (4, 4, 22), JADE); w.plate(p + UP * 7, Z, UP, (12, 9, 12), GOLD if q % 2 else RUBY)
    w.part = "dead tree"
    for a, R in ((0.05, 850.0), (-0.45, 880.0), (3.05, 860.0), (3.6, 890.0), (2.62, 880.0)):
        b = on_(a, FL - 30, R); w.part = "dead tree"; w.rod([b, b + UP * 150 + X * 10, b + UP * 330 - X * 14], 28, 28, 66, W.BLUE, normal=Z)
        for q in range(5):
            y = 150 + 44 * q; v = on_(a + 1.57 + 1.3 * q, 0.9, 1); w.rod([b + UP * y, b + UP * y + v * 74, b + UP * (y + 34) + v * 118], 12, 12, 46, RUBY, normal=np.cross(v, UP))
        w.part = "nest"; w.ring(b + UP * 346 - X * 14, UP, 34, 17, 16, 9, GOLD); w.part = "pelican"; pelican(w, b + UP * 352 - X * 14, -on_(a, 0, 1), 0.8)
    w.part = "post from a landing stage"
    for i in range(9):
        p = np.array([-560.0 + 26 * i, 0, 300.0 + 46 * i]); p[1] = sea(p[0], p[2]) - 4; w.part = "post from a landing stage"; w.plate(p + UP * 26, X, UP, (18, 18, 74), RUBY)
        if i in (1, 4, 7):
            w.part = "pelican"; pelican(w, p + UP * 64, X, 0.6)
    w.part = "things that are nearly under"
    for x, z, T in ((-300.0, 380.0, RUBY), (560.0, 160.0, RUBY), (-640.0, -100.0, RUBY)):
        w.plate(np.array([x, sea(x, z) + 6, z]), Z, UP, (54, 44, 78), T); w.plate(np.array([x, sea(x, z) + 52, z]), UP, X, (54, 12, 64), GOLD)
    c = np.array([-120.0, sea(-120, 800) - 2, 800.0]); w.plate(c + UP * 8, W.unit(UP + X * 0.3), X, (62, 34, 96), W.BLUE)
    for q in range(7):
        w.plate(c + UP * (32 - 2.6 * (q - 3)) + X * (-30 + 10 * q) + Z * 14, W.unit(UP + X * 0.3), Z, (8, 6, 24), GOLD if q % 2 else JADE)
    c = np.array([200.0, sea(200, 830) + 6, 830.0])
    for q in range(5):
        w.plate(c + X * (-32 + 16 * q), Z, UP, (6, 6, 44), GOLD)
    w.plate(c + UP * 24, Z, X, (9, 9, 80), GOLD); w.part = "baseball on the water"; c = np.array([30.0, sea(30, 850) + 4, 860.0]); w.plate(c, UP, X, (17, 17, 17), W.BLUE); w.ring(c, W.unit(X + UP), 12, 5, 5, 8, RUBY)
    w.part = "house going away on a boat"
    for i in range(6):
        a = -0.72 - 0.34 * i; p = on_(a, FL + 4, 860); g = on_(a - 1.5708, 0, 1); o = on_(a, 0, 1); w.plate(p, UP, g, (76, 24, 176), RUBY); w.plate(p + UP * 46, UP, g, (58, 62, 84), (W.BLUE, JADE)[i % 2])
        for e in (-1, 1):
            w.plate(p + UP * 92 + o * 19 * e, W.unit(UP + o * 0.8 * e), g, (46, 9, 94), GOLD)
        w.plate(p + UP * 50 - o * 32, o, UP, (18, 6, 30), GOLD)


def build(w):
    swell(w)
    house(w)
    bank(w)
    water(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wave", "white top of a wave", "wooden house", "lamp in the window upstairs", "window", "door", "roof", "chimney", "porch", "pelican", "stone round the house", "sandbag", "crab", "man with a wheelbarrow", "wheelbarrow with one stone in it", "bay", "barge sunk on purpose", "small boat with sandwiches in it", "gravestone with flowers", "dead tree", "nest", "post from a landing stage", "things that are nearly under", "baseball on the water", "house going away on a boat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Volcano", "membrane": "Hecametostay", "cytoplasm": ("Rockpool", "braid"), "sky": "Notbythehair"}
FLORA = [
    {"species": "SeaPalm", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.42},
    {"species": "CottonGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.65},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Crab", "element": "Time", "count": 4},
    {"species": "HorseshoeCrab", "element": "Charge", "count": 2},
    {"species": "Osprey", "element": "Space", "count": 4},
]
HIVES = []
