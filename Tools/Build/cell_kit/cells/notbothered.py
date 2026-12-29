"""A hairdresser's on a Friday, with the good chair taken."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "notbothered"
SEED = 5651
NAME = "He Would Like It to Look As If He Had Not Bothered"
DESCRIPTION = "The core is his head. It takes four hours. He is a lion, and he would like it to look as if he had got up like that, and gone out, and there had been a bit of a wind. She has been doing him for years. She is a monkey, and she can do the back while she does the front. He has got forty two curlers in. He was asked if he was going anywhere nice, and he said oh, only the plain. He has brought a magazine to hold up in front of him, and it is about fishing. There is a poodle under the dryer who knows exactly who he is, and she has not said, and she is going to tell absolutely everybody. She has only got to think how to start."
ORIGIN = {
    "maker": "his head",
    "today": "which has got forty two curlers in it",
    "needs": "a lion with a mane in curlers, a broad nose and whiskers, a monkey with a comb and a long tail, a poodle with a pompom under a hair dryer, tall mirrors with light bulbs round them, bottles and brushes on shelves, a trolley of curlers, basins, the big chair, a pair of scissors on a hook and a checked floor",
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


def lion(w):
    w.part = "eye of the lion"
    for e in (-1, 1): disc(w, 0.29 * e, 0.17, ((60, 26, W.BLUE), (35, 24, JADE), (13, 24, RUBY)), 512); [w.plate(F(0.29 * e + 0.056 * i, 0.315 - 0.008 * i * i) * 526, F(0.29 * e, 0.31), W.unit(X - UP * 0.12 * i), (22, 24, 28), RUBY) for i in range(-3, 4)]
    w.part = "nose of the lion"; [[w.plate(F(0.074 * i, -0.075 - 0.062 * j) * (560 - 6 * abs(i)), F(0.074 * i, -0.12), UP, (35, 26, 30), RUBY) for i in range(-(2 - j), 3 - j)] for j in range(3)]; w.plate(F(0, -0.285) * 556, F(0, -0.28), UP, (13, 20, 44), RUBY)
    w.part = "muzzle of the lion"; [[w.ring(F(0.155 * e, -0.30) * (505 + 21 * m), F(0.155 * e, -0.30), (88, 80, 60, 28)[m], 24, 27, (22, 20, 16, 8)[m], W.BLUE) for m in range(4)] for e in (-1, 1)]; w.part = "whisker"; [w.rod([F(0.30 * e, -0.30 + 0.07 * i) * 560, F(0.52 * e, -0.31 + 0.12 * i) * 572, F(0.72 * e, -0.34 + 0.17 * i) * 590], 8, 8, 46, W.BLUE, normal=Z) for e in (-1, 1) for i in (-1, 0, 1)]; w.part = "chin of the lion"; orb(w, F(0, -0.56) * 505, 52, 22, W.BLUE, 17)
    w.part = "ear of the lion"; [disc(w, 0.62 * e, 0.62, ((52, 24, GOLD), (26, 24, RUBY)), 520) for e in (-1, 1)]; w.part = "stripe between the eyes"; [w.plate(F(x, 0.42 + 0.07 * j) * 514, F(x, 0.45), W.unit(UP + X * x * 2), (16, 14, 32), RUBY) for x in (-0.09, 0, 0.09) for j in range(3)]
    w.part = "curler"
    for r_, n, off, R in ((0, 15, 0.0, 640), (1, 15, 0.5, 790), (2, 12, 0.25, 620)):
        for q in range(n):
            a = 2 * math.pi * (q + off) / n; d = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-math.sin(a), math.cos(a), 0]); c = d * R + Z * (120, 20, -170)[r_]
            if d[1] < -0.72: continue
            [w.ring(c + t * 40 * i, t, 60, 37, 19, 17, ((RUBY, JADE, RUBY), (JADE, W.BLUE, JADE), (W.BLUE, RUBY, W.BLUE))[r_][i + 1]) for i in (-1, 0, 1)]; w.plate(c + d * 80 + Z * 4, d, t, (15, 9, 136), GOLD)
    w.part = "mane of the lion"
    for q in range(66): a = 2 * math.pi * q / 66; d = np.array([math.cos(a), math.sin(a), 0]); (w.plate(d * (500 + 10 * (q % 2)) + Z * 175, W.unit(Z + d * 0.5), W.unit(d - Z * 0.4), (40, 17, 76), GOLD if q % 3 else RUBY) if d[1] < 0.95 else None)
    w.part = "lion"; shell(w, lambda d: GOLD, 24, 482.0, 64)


def people(w):
    k = 1.42; h = np.array([-358.0, -185.0, 655.0]); f = W.unit(np.array([0.38, 0.18, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the monkey"; [w.ring(h + f * 82 + s * 29 * e + u * 16, f, 21, 14, 17, 11, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 91 + s * 27 * e + u * 15, f, u, (15, 12, 17), RUBY) for e in (-1, 1)]; w.part = "face of the monkey"; [w.ring(h + f * 66 + s * 29 * e + u * 15, f, 39, 17, 18, 15, GOLD) for e in (-1, 1)]; [w.ring(h + f * (72 + 14 * m) - u * 40, f, 43 - 13 * m, 16, 26, 16 - 5 * m, GOLD) for m in range(3)]; [w.plate(h + f * 112 + s * 9 * q - u * (54 - 1.5 * q * q), f, W.unit(s + u * 0.25 * q), (8, 9, 11), RUBY) for q in range(-3, 4)]
    w.part = "ear of the monkey"; [[w.ring(h + s * e * 96 + f * 8 * m, f, 34 - 17 * m, 15, 17, 12 - 5 * m, GOLD if m else RUBY) for m in range(2)] for e in (-1, 1)]; w.part = "monkey"; orb(w, h, 72, 34, RUBY, 15); coat(w, h, k, 7, W.BLUE, (44, 62, 70, 74, 80, 88, 96), JADE); arm(w, h, s, 1, f, k, (112, -124, 24), (66, -150, 104), W.BLUE); g = arm(w, h, s, -1, f, k, (118, -74, 24), (112, 14, 74), W.BLUE); w.part = "comb"; d = W.unit(s * -0.35 + u); w.rod([g - d * 20, g + d * 150], 20, 14, 42, JADE, normal=f); [w.plate(g + d * (42 + 13 * i) - s * -1 * -30, f, s, (7, 8, 40), JADE) for i in range(9)]
    w.part = "tail of the monkey"; P = [np.array(p) for p in ((-470.0, -520.0, 560.0), (-600.0, -500.0, 520.0), (-700.0, -400.0, 470.0), (-715.0, -270.0, 440.0), (-650.0, -190.0, 430.0), (-590.0, -225.0, 440.0), (-600.0, -280.0, 445.0))]; w.rod(P, 28, 28, 40, RUBY, normal=Z)
    h = np.array([356.0, -215.0, 655.0]); f = W.unit(np.array([-0.36, 0.22, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the poodle"; [w.ring(h + f * 60 + s * 32 * e + u * 16, f, 19, 14, 15, 10, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 68 + s * (30 * e - 6) + u * 16, f, u, (13, 12, 15), RUBY) for e in (-1, 1)]; [w.plate(h + f * 66 + s * (33 * e + 13 * i) + u * 40, f, W.unit(u + s * 0.3 * i), (8, 8, 19), RUBY) for e in (-1, 1) for i in (-1, 0, 1)]
    w.part = "nose of the poodle"; [w.ring(h + f * (74 + 19 * m) - u * 20, f, 28 - 2 * m, 18, 19, 11, GOLD) for m in range(3)]; w.plate(h + f * 134 - u * 12, f, s, (22, 14, 28), RUBY); w.part = "curl of the poodle"; [w.ring(h + s * e * (78 + 8 * (m % 2)) - u * (12 + 34 * m) + f * 10, W.unit(s * e + f * 0.5), 26, 18, 21, 9, GOLD if m % 2 else W.BLUE) for e in (-1, 1) for m in range(4)]; w.part = "poodle"; orb(w, h, 60, 28, GOLD, 15)
    w.part = "hair dryer"; [w.ring(h + UP * (112 + 32 * m) - g0 * 40, UP, (88, 92, 80, 54, 20)[m], 32, 17 if m < 3 else 36, (24, 25, 21, 14, 7)[m], JADE if m != 1 else W.BLUE) for m in range(5)]; o = h - g0 * 150 + UP * 170; w.rod([h + UP * 262 - g0 * 40, o + UP * 110, o - UP * 520], 21, 21, 56, JADE, normal=s); w.part = "hot air"; [w.plate(h + s * (24 * i) + UP * (78 + 6 * (i % 2)) + g0 * 30, g0, UP, (7, 7, 26), RUBY) for i in range(-3, 4)]
    w.part = "pompom of the poodle"; [w.ring(h - UP * 108 + g0 * 12 + np.array([math.cos(a), 0, math.sin(a)]) * 74, np.array([math.cos(a), 0.2, math.sin(a)]), 24, 18, 20, 8, W.BLUE) for a in 2 * math.pi * np.arange(9) / 9]; w.part = "cape of the poodle"; [w.ring(h - UP * (142 + 33 * m) - g0 * 6 * m, UP, 84 + 15 * m, 29, 16, 18 + 3 * m, RUBY if m % 2 else GOLD) for m in range(7)]


def salon(w):
    for q, p, n in back(890.0, 11, 0.90, 2.10):
        s = np.cross(UP, n); w.part = "mirror"; o = p + UP * 95; [w.plate(o + s * 52 * i + UP * 64 * j, n, UP, (47, 9, 59), W.BLUE if (i + j) % 2 else JADE) for i in (-1, 0, 1) for j in range(-3, 4)]; w.part = "frame of the mirror"; [w.plate(o + s * 90 * e + UP * 58 * j, n, UP, (20, 20, 54), GOLD) for e in (-1, 1) for j in range(-4, 5)]; [w.plate(o + UP * 250 * e + s * 50 * i, n, s, (20, 20, 46), GOLD) for e in (-1, 1) for i in (-1, 0, 1)]
        w.part = "light bulb"; [w.ring(o + s * 90 * e + UP * 116 * j + n * 23, n, 15, 18, 13, 7, W.BLUE) for e in (-1, 1) for j in (-2, -1, 0, 1, 2)]; w.part = "shelf of bottles"; w.plate(p + UP * -215 + n * 26, UP, s, (76, 15, 205), RUBY); w.part = "bottle"
        for i in range(-2, 3): t = (JADE, RUBY, GOLD, W.BLUE)[(i + q) % 4]; c = p + UP * -205 + n * 30 + s * 39 * i; [w.ring(c + UP * (18 + 28 * m), UP, 15, 26, 8, 7, t) for m in range(1 + (i + q) % 3)]; w.ring(c + UP * (38 + 28 * ((i + q) % 3)), UP, 8, 15, 8, 5, W.BLUE if t != W.BLUE else RUBY)
        w.part = "basin"; [w.ring(p + UP * (-300 - 24 * m) + n * 48, UP, (66, 60, 42)[m], 22, 15, (17, 15, 11)[m], W.BLUE) for m in range(3)]; w.rod([p + UP * -372 + n * 48, p + UP * -560 + n * 48], 30, 30, 58, JADE, normal=n)
    c = np.array([0.0, -500.0, 735.0]); w.part = "trolley"; [w.plate(c + X * 52 * i + UP * (0, -78)[j], UP, Z, (48, 13, 120), JADE) for i in range(-2, 3) for j in (0, 1)]; [w.rod([c + np.array([118.0 * a, 46.0, 52.0 * b]), c + np.array([118.0 * a, -100.0, 52.0 * b])], 11, 11, 44, GOLD, normal=Z) for a in (-1, 1) for b in (-1, 1)]; w.part = "curler on the trolley"; [w.ring(c + np.array([46.0 * i, 26 + 34 * (1 if abs(i) < 2 and j == 0 else 0), 40.0 * j]), Z, 15, 34, 9, 7, (RUBY, JADE, W.BLUE)[(i + j) % 3]) for i in (-2, -1, 0, 1, 2) for j in (-1, 0, 1)]
    w.part = "scissors on a hook"; o = np.array([745.0, 190.0, 230.0]); [w.rod([o - UP * 5 + X * 26 * e * -1, o - UP * 60, o - UP * 190 + X * 34 * e], 19, 11, 48, W.BLUE, normal=Z) for e in (-1, 1)]; [w.ring(o + UP * 26 + X * 30 * e, Z, 26, 13, 13, 11, RUBY) for e in (-1, 1)]
    w.part = "checked floor"
    for i in range(-10, 11):
        for j in range(-10, 11): p = np.array([92.0 * i, GROUND, 92.0 * j]); (w.plate(p, UP, X, (87, 14, 87), RUBY if (i + j) % 2 else W.BLUE if i % 2 else JADE) if np.linalg.norm(p) < 1005 else None)


def build(w):
    lion(w)
    people(w)
    salon(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the lion", "nose of the lion", "muzzle of the lion", "whisker", "chin of the lion", "ear of the lion", "stripe between the eyes", "curler", "mane of the lion", "lion", "eye of the monkey", "face of the monkey", "ear of the monkey", "comb", "monkey", "tail of the monkey", "eye of the poodle", "nose of the poodle", "curl of the poodle", "poodle", "hot air", "hair dryer", "pompom of the poodle", "cape of the poodle", "trolley", "curler on the trolley", "scissors on a hook", "light bulb", "mirror", "frame of the mirror", "bottle", "shelf of bottles", "basin", "checked floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Beads", "cytoplasm": ("Onthestoop", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
