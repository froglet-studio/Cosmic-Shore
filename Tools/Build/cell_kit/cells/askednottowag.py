"""A small china shop, on a Tuesday, with the bell still ringing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "askednottowag"
SEED = 5671
NAME = "He Has Been Asked Not to Wag"
DESCRIPTION = "The core is a very large dog. Nobody has ever let him come in before. They had the bull round last week, and he was no trouble at all, and he bought a gravy boat. The dog has put his feet exactly where he was told. He is holding his breath. He has seen a plate with a picture of a dog on it. The lady who has the shop has got her eyes shut and is holding on to her best teapot, and the bull has come over with his cup and his saucer to tell him that it is only a matter of thinking about something sad. He has tried to think about something sad. He has thought about the time when they were out all day, and then he thought about how they came back."
ORIGIN = {
    "maker": "a very large dog",
    "today": "who has never been so happy in his life",
    "needs": "a dog's face with floppy ears, a wet nose, a long tongue and a collar with a disc, a tail that has started, a lady in a bun with her eyes shut and a teapot in her arms, a bull in a waistcoat with a cup and saucer, shelves of plates and cups, a plate with a dog on it, a vase on its way down, a tower of teacups and a tiled floor",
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
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH.get(ch, "0" * 35)
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e
GROUND = -590.0


def look(w, h, f, k, skin, eye_t, mouth="smile", nose=True):
    """A head at h that faces f: eyes, nose and mouth first, then the ball. Gives its three directions."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 9) * k, f, 15.5 * k, 10, 9 * k, 11, eye_t); w.plate(h + (f * 46 + s * 18 * e + u * 9) * k, f, u, (12.5 * k, 8, 12.5 * k), W.BLUE)
    if nose:
        w.plate(h + (f * 59 - u * 6) * k, f, u, (17 * k, 14, 14 * k), skin)
    if mouth == "smile":
        for q in (-1, 0, 1):
            w.plate(h + (f * 47 + s * 13 * q - u * (28 - 6 * abs(q))) * k, f, W.unit(s + u * 0.4 * q), (8, 9, 12 * k), RUBY if skin != RUBY else JADE)
    elif mouth == "o":
        w.ring(h + (f * 47 - u * 26) * k, f, 10 * k, 9, 8, 8, RUBY if skin != RUBY else JADE)
    else:
        w.plate(h + (f * 47 - u * 26) * k, f, s, (8, 9, 24 * k), RUBY if skin != RUBY else JADE)
    orb(w, h, 41 * k, 18, skin, 10); return f, s, u


def coat(w, h, k, n, t, radii=(44, 60, 64, 66, 70, 74, 78, 82), neck=None):
    for m in range(n):
        w.ring(h - UP * (62 + 35 * m) * k, UP, radii[min(m, len(radii) - 1)] * k, 32 * k, 17, 14, (neck if neck is not None else t) if m == 0 else t)


def arm(w, h, s, e, f, k, elbow, hand, t):
    """Elbow and hand are (along s times e, up, forwards) from the middle of the head."""
    P = [h + (s * v[0] * e + UP * v[1] + f * v[2]) * k for v in ((62, -86, 0), elbow, hand)]; w.rod(P, 26 * k, 24, 48 * k, t, normal=f); return P[-1]


def brim(w, h, u, f, k, t, band, r=66, back=8, tall=2):
    w.ring(h + (u * 38 - f * back) * k, u, r * k, 11, 30 * k, 15, t)
    for m in range(tall):
        w.ring(h + (u * (60 + 32 * m) - f * back) * k, u, 41 * k, 30 * k, 14, 12, band if m == 0 else t)
    w.plate(h + (u * (48 + 32 * tall) - f * back) * k, u, f, (56 * k, 11, 56 * k), t)


def F(x, y):
    """A way out from the middle by its place on the face: x to the left and y up, in radians."""
    return W.unit(X * math.sin(x) * math.cos(y) + UP * math.sin(y) + Z * math.cos(x) * math.cos(y))


def shell(w, colour, rows=23, R=484.0, wide=66):
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = R * math.sin(v); n = max(5, int(2 * math.pi * r / wide))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); t = colour(d)
            if t is not None:
                w.plate(d * R, d, UP, (2 * math.pi * r / n - 3, 13, math.pi * R / rows - 3), t)


def lay(w, pts, wide, t, R=506.0):
    """A line drawn on the ball through places on its face."""
    P = [F(*p) * R for p in pts]
    for a, b in zip(P, P[1:]):
        c = (a + b) / 2; g = b - a; w.plate(c, W.unit(c), W.unit(g), (wide, 13, np.linalg.norm(g) * 0.94), t)


def disc(w, x, y, rings, R=507.0):
    d = F(x, y)
    for r, b, t in rings:
        w.ring(d * R, d, r, 17, b, max(5, int(2 * math.pi * r / 26)), t)


def ground(w, colour, step=104.0, y=GROUND - 6):
    for m in range(9):
        R = 60 + step * m; n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([R * math.cos(a), y, R * math.sin(a)])
            if np.linalg.norm(p) < 1045:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (step - 6, 13, 2 * math.pi * R / n - 6), colour(m, q))


def back(R, n, lo=1.0, hi=2.0):
    """Places on the far half of a circle: the place on the floor, and the way in from it."""
    for q in range(n):
        a = math.pi * (lo + (hi - lo) * (q + 0.5) / n); d = np.array([math.cos(a), 0, math.sin(a)]); yield q, d * R, -d


def cup(w, c, k, t, ax=None, T2=None):
    ax = UP if ax is None else W.unit(np.array(ax, float)); sd = W.unit(np.cross(ax, Z)); [w.ring(np.array(c, float) + ax * (14 + 19 * m) * k, ax, (22, 31, 36)[m] * k, 18 * k, 11, (8, 11, 13)[m], t if m != 1 else (T2 or t)) for m in range(3)]; [w.plate(np.array(c, float) + ax * (34 + 13 * v) * k + sd * (51 - 7 * v * v) * k, Z, ax, (9, 10, 13 * k), t) for v in (-1, 0, 1)]


def dog(w):
    w.part = "eye of the dog"; [disc(w, 0.29 * e, 0.20, ((74, 28, W.BLUE), (48, 26, RUBY), (22, 24, RUBY)), 516) for e in (-1, 1)]; [w.plate(F(0.29 * e + 0.03, 0.24) * 534, F(0.29 * e, 0.2), UP, (20, 13, 22), W.BLUE) for e in (-1, 1)]; w.part = "eyebrow of the dog"; [lay(w, [(0.15 * e, 0.46), (0.28 * e, 0.50), (0.41 * e, 0.42)], 26, RUBY, 514) for e in (-1, 1)]
    d = F(0, -0.32); u = W.unit(np.cross(d, X)); u = u if u[1] > 0 else -u; w.part = "nose of the dog"
    for m in range(4): n_ = (22, 20, 14, 7)[m]; [w.plate(d * (600 + 16 * m) + u * 92 + X * math.cos(a) * (88, 76, 50, 24)[m] + u * math.sin(a) * (58, 50, 32, 14)[m], W.unit(d + (X * math.cos(a) + u * math.sin(a)) * (1.4, 0.7, 0.3, 0.1)[m]), W.unit(-X * math.sin(a) * 88 + u * math.cos(a) * 58), (28, 18, (19, 18, 17, 17)[m]), RUBY) for a in 2 * math.pi * np.arange(n_) / n_]
    w.part = "tongue of the dog"; [w.plate(d * (600 + 6 * j) + X * 34 * i - u * (62 + 40 * j), W.unit(d - u * 0.1 * j), u, (32, 16, 38), RUBY if i else GOLD) for i in (-1, 0, 1) for j in range(5) if not (j == 4 and i)]; w.part = "smile of the dog"; [w.plate(d * 602 + X * (14 + 30 * q) * e - u * (34 - 5 * q * q + 14 * q), d, W.unit(X * e + u * (0.32 * q - 0.45)), (17, 18, 31), RUBY) for e in (-1, 1) for q in range(0, 5)]; [w.plate(d * 604 + u * (20 - 24 * q), d, u, (15, 17, 22), RUBY) for q in (0, 1)]
    w.part = "muzzle of the dog"
    for m, (rx, ry, z) in enumerate(((190, 138, 505), (186, 134, 535), (170, 122, 562), (142, 98, 584))): n_ = 34 - 4 * m; [w.plate(d * z + X * math.cos(a) * rx + u * math.sin(a) * ry, W.unit(X * math.cos(a) * ry + u * math.sin(a) * rx + d * 90 * m), W.unit(-X * math.sin(a) * rx + u * math.cos(a) * ry), (30, 26, 2 * math.pi * (rx + ry) / 2 / n_ * 0.94), W.BLUE) for a in 2 * math.pi * np.arange(n_) / n_]
    [w.plate(d * 586 + X * 42 * i + u * 40 * j, d, u, (39, 13, 37), W.BLUE) for i in range(-3, 4) for j in range(-2, 3) if (42 * i / 134) ** 2 + (40 * j / 92) ** 2 < 1]
    w.part = "ear of the dog"
    for e in (-1, 1):
        for i in range(9): c = np.array([e * (400 + 235 * math.sin(0.30 * i + 0.1)), 440.0 - 66 * i, 120.0 + 12 * i]); W_ = (90, 130, 160, 182, 194, 196, 184, 150, 96)[i]; [w.plate(c + X * e * W_ * v / 3 + Z * (14 - 12 * v * v), W.unit(Z + X * e * 0.3 * v), UP, (W_ / 3 - 4, 20, 61), RUBY if i < 7 else JADE) for v in (-1, 0, 1)]
    w.part = "collar of the dog"; [w.plate(np.array([math.sin(a) * 300, -462.0 + 26 * (1 - math.cos(a)), math.cos(a) * 330]), W.unit(np.array([math.sin(a), -0.35, math.cos(a)])), UP, (56, 18, 46), RUBY if q % 2 else JADE) for q, a in enumerate(np.linspace(-1.5, 1.5, 17))]; w.ring(np.array([0, -505.0, 375.0]), Z, 28, 15, 40, 10, GOLD)
    w.part = "tail that has started"
    for v, t in ((0, GOLD), (1, W.BLUE), (2, W.BLUE)): P = [np.array([-190.0 - (36 + 15 * v) * i, 500.0 + (43 - 7 * v) * i, -40.0]) for i in range(9)]; ([w.ring(p, W.unit(P[min(i + 1, 8)] - P[max(i - 1, 0)]), 40 - 2.4 * i, 42, 20, 11, GOLD if i < 7 else W.BLUE) for i, p in enumerate(P)] if v == 0 else [w.plate(p, Z, W.unit(P[min(i + 1, 8)] - P[max(i - 1, 0)]), (11, 10, 33), t) for i, p in enumerate(P) if i > 3])
    w.part = "dog"; shell(w, lambda d: RUBY if d[1] < -0.8 else GOLD, 25, 482.0, 60)


def customers(w):
    k = 1.42; h = np.array([356.0, -172.0, 655.0]); f, s, u = look(w, h, (-0.36, 0.16, 0.92), k, GOLD, RUBY, "shut"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "hair in a bun"; [w.ring(h + (u * (30 + 18 * m) - f * 12) * k, u, (58, 50, 34)[m] * k, 25, 19 if m < 2 else 34, (22, 19, 13)[m], JADE) for m in range(3)]; orb(w, h + u * 104 * k - f * 8, 40, 20, JADE, 13); w.part = "tight mouth"; [w.plate(h + (f * 60 + s * 8 * q - u * 34) * k, f, s, (9, 12, 11), RUBY) for q in (-1, 0, 1)]
    w.part = "lady of the shop"; coat(w, h, k, 6, RUBY, (40, 62, 70, 76, 84, 92), W.BLUE); g1 = arm(w, h, s, 1, f, k, (112, -122, 26), (40, -132, 118), RUBY); g2 = arm(w, h, s, -1, f, k, (112, -122, 26), (40, -110, 118), RUBY); w.part = "best teapot"; c = (g1 + g2) / 2 + UP * 28 + g0 * 18; [w.ring(c + UP * (-34 + 23 * m), UP, (36, 52, 56, 46, 28)[m], 22, 15 if m < 4 else 24, (12, 16, 17, 14, 9)[m], W.BLUE if m % 2 else JADE) for m in range(5)]; orb(w, c + UP * 82, 13, 8, GOLD, 7); w.rod([c + s * 58, c + s * 92 + UP * 20, c + s * 106 + UP * 52], 19, 19, 25, JADE, normal=g0); w.rod([c - s * 60 + UP * 26, c - s * 98 + UP * 10, c - s * 62 - UP * 26], 11, 13, 26, JADE, normal=g0)
    h = np.array([-356.0, -196.0, 655.0]); f = W.unit(np.array([0.36, 0.19, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the bull"; [(w.ring(h + f * 80 + s * 40 * e + u * 34, f, 23, 16, 17, 12, W.BLUE), w.plate(h + f * 90 + s * 38 * e + u * 32, f, u, (13, 13, 18), RUBY)) for e in (-1, 1)]; w.part = "nose of the bull"; [w.ring(h + f * (84 + 24 * m) - u * (30 + 5 * m), W.unit(f - u * 0.15), 52 - 7 * m, 24, 24, 16 - 2 * m, W.BLUE) for m in range(2)]; [w.ring(h + f * 124 - u * 32 + s * 19 * e, f, 9, 13, 10, 6, RUBY) for e in (-1, 1)]; w.ring(h + f * 128 - u * 66, f, 17, 11, 9, 9, GOLD)
    w.part = "horn of the bull"; [w.rod([h + s * e * 66 + u * 52, h + s * e * 118 + u * 62, h + s * e * 146 + u * 112], 29, 29, 34, W.BLUE, normal=f) for e in (-1, 1)]; w.part = "bull"; orb(w, h, 78, 38, JADE, 15); w.part = "waistcoat of the bull"; coat(w, h - UP * 12, k, 6, GOLD, (52, 78, 88, 92, 94, 92), W.BLUE); g1 = arm(w, h, s, 1, f, k, (128, -124, 26), (58, -112, 112), JADE); g2 = arm(w, h, s, -1, f, k, (128, -124, 26), (62, -142, 104), JADE); w.part = "cup and saucer of the bull"; w.ring(g1 + g0 * 26 - UP * 4, UP, 38, 10, 26, 13, W.BLUE); cup(w, g1 + g0 * 26 + UP * 2, 0.85, RUBY, None, W.BLUE)


def shop(w):
    r = np.random.default_rng(3); w.part = "plate with a dog on it"; c = np.array([730.0, 385.0, -40.0]); n = W.unit(np.array([-0.55, 0.0, 0.83])); s = W.unit(np.cross(UP, n)); [w.ring(c + n * 8 * m, n, 118 - 40 * m, 15, 38, 24 - 6 * m, (JADE, W.BLUE)[m]) for m in range(2)]; [w.plate(c + n * 22 + s * x + UP * y, n, UP, (a, 10, b), GOLD) for x, y, a, b in ((0, -8, 56, 26), (34, 24, 27, 27), (-30, -34, 11, 26), (-12, -34, 11, 26), (22, -34, 11, 26), (-36, 12, 10, 28))]
    w.part = "thing on a shelf"; S = []
    for q, p, n in back(870.0, 26, 0.96, 2.04):
        s = np.cross(UP, n)
        for j in range(6):
            b = p + UP * (-370 + 145 * j)
            if np.linalg.norm(b + UP * 60) > 1000: continue
            S.append((b, n, s)); t = (JADE, W.BLUE, RUBY, GOLD)[(q + 2 * j) % 4]
            (w.ring(b + n * 26 + UP * 60, W.unit(n + UP * 0.12), 38, 11, 26, 13, t), w.ring(b + n * 28 + UP * 60, W.unit(n + UP * 0.12), 13, 9, 17, 7, W.BLUE)) if (q + j) % 2 else cup(w, b + n * 30 + UP * 6, 1.15, t, None, W.BLUE)
    w.part = "shelf"; [(w.plate(b + n * 26, UP, s, (92, 15, 102), GOLD), w.plate(b + UP * 70 - n * 24, n, UP, (100, 9, 134), JADE if q % 2 else RUBY)) for q, (b, n, s) in enumerate(S)]
    w.part = "vase on its way down"; c = np.array([-690.0, 340.0, 150.0]); a = W.unit(np.array([0.75, 0.6, 0.2])); [w.ring(c + a * (-86 + 29 * m), a, (28, 44, 58, 60, 48, 28, 24, 38)[m], 28, 17, (9, 13, 16, 17, 14, 9, 8, 12)[m], RUBY if m in (2, 5) else W.BLUE) for m in range(8)]; [w.plate(c + a * 142 + W.unit(np.cross(a, Z)) * 24 * v, Z, W.unit(a + W.unit(np.cross(a, Z)) * 0.4 * v), (18, 10, 52), JADE) for v in (-1, 0, 1)]; [w.plate(c + np.array([-60.0 - 24 * i, 105.0 + 8 * i, -40]), Z, W.unit(X + UP * 0.7), (8, 8, 44), W.BLUE) for i in range(3)]
    w.part = "tower of teacups"; [cup(w, np.array([x, GROUND + 14 + 66 * j, 800.0]) + X * 0, 1.0, (JADE, RUBY, W.BLUE, GOLD)[(i + j) % 4], None, W.BLUE) for j in range(3) for i, x in enumerate(np.linspace(-108 + 54 * j, 108 - 54 * j, 3 - j) if j < 2 else [0.0])]
    w.part = "tile of the floor"; ground(w, lambda m, q: JADE if (q + m) % 2 else W.BLUE if q % 3 else RUBY)


def build(w):
    dog(w)
    customers(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the dog", "eyebrow of the dog", "nose of the dog", "tongue of the dog", "smile of the dog", "muzzle of the dog", "ear of the dog", "collar of the dog", "dog", "tail that has started", "tight mouth", "hair in a bun", "best teapot", "lady of the shop", "eye of the bull", "nose of the bull", "horn of the bull", "bull", "cup and saucer of the bull", "waistcoat of the bull", "plate with a dog on it", "vase on its way down", "tower of teacups", "thing on a shelf", "shelf", "tile of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Cutlery", "cytoplasm": ("Teacup", "layers"), "sky": "Allfrill"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Gallus", "element": "Charge", "count": 3},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
