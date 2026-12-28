"""A dancing class for beginners, over the bank, at half past six."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "twoleftfeet"
SEED = 5676
NAME = "He Was Fine Until Somebody Asked"
DESCRIPTION = "The core is the head of a centipede who has come to learn to tap. He has bought fifty pairs of shoes. It took him until four o'clock to do up the laces. He was wonderful. He came in at the door like a hailstorm, and everybody clapped. Then the flamingo who takes the class asked him, only to be nice, which one he starts with. He has never thought about it. He has looked round at them, all the way back to the end, and they have looked at him. Now not one of them will go until another one does. Number thirty has gone by itself, and has been spoken to. The spider at the piano has played the same four bars eleven times. She has eight, and she knows just what it is like, and she has told him to look at the wall and think about lunch."
ORIGIN = {
    "maker": "a centipede in a bow tie",
    "today": "who is trying not to look at his feet",
    "needs": "a worried face with feelers, a long body going away behind him with a tap shoe on every leg, a flamingo with a cane and a headband, a spider at an upright piano, a mirror with a rail in front of it, footprints on the floor with numbers, a gramophone, a stack of shoe boxes, and the boards",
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


def head(w):
    w.part = "eye of the centipede"; [disc(w, 0.28 * e, 0.14, ((86, 28, W.BLUE), (56, 26, W.BLUE), (24, 26, JADE)), 516) for e in (-1, 1)]; w.part = "brow of the centipede"; [lay(w, [(0.12 * e, 0.46), (0.27 * e, 0.44), (0.42 * e, 0.34)], 26, JADE, 516) for e in (-1, 1)]; w.part = "mouth of the centipede"; lay(w, [(-0.22, -0.30), (-0.12, -0.24), (0.0, -0.28), (0.12, -0.24), (0.22, -0.30)], 24, JADE, 516); w.part = "tooth of the centipede"; [w.plate(F(0.05 * e, -0.33) * 522, F(0, -0.33), UP, (22, 16, 34), W.BLUE) for e in (-1, 1)]
    w.part = "cheek of the centipede"; [disc(w, 0.55 * e, -0.12, ((44, 15, GOLD), (28, 15, GOLD)), 512) for e in (-1, 1)]; w.part = "feeler of the centipede"
    for e in (-1, 1): P = [np.array([e * (170 + 52 * i), 455.0 + 66 * i - 9 * i * i, 180.0]) for i in range(7)]; [w.ring(p, W.unit(P[min(i + 1, 6)] - P[max(i - 1, 0)]), 30 - 3 * i, 56, 15, 10 - i, JADE if i % 2 else GOLD) for i, p in enumerate(P)]
    w.part = "bow tie of the centipede"; c = np.array([0.0, -452.0, 465.0]); [w.plate(c + X * e * (40 + 40 * m), Z, UP, (37, 20, 56 + 44 * m), GOLD if m == 1 else JADE) for e in (-1, 1) for m in range(3)]; w.ring(c + Z * 10, Z, 18, 26, 18, 9, GOLD); w.part = "centipede"; shell(w, lambda d: RUBY if d[1] > -0.7 else JADE, 25, 482.0, 60)
    N = 23
    for e in (-1, 1):
        for i in range(10):
            t = i / 9; P = lambda t: np.array([e * (560 + 265 * math.sin(math.pi * min(1, t * 1.05)) - 40 * t), -400 + 930 * t, 250.0 - 170 * t]); p = P(t); d = W.unit(P(t + 0.03) - P(t - 0.03)); w.part = "body of the centipede"; w.ring(p, d, 84 - 2.6 * i, 80, 24, 18, RUBY if i % 2 else GOLD)
            q = W.unit(np.cross(d, Z))
            for v in (-1, 1): a = p + q * v * 84 + Z * 20; b = p + q * v * 128 - UP * 6 + Z * 50; g = b - UP * 50 + Z * 26; w.part = "tap shoe"; w.plate(g + Z * 10, W.unit(UP + Z * 0.3), W.unit(Z + q * v * 0.5), (36, 26, 72), JADE if i % 2 else W.BLUE); w.part = "leg of the centipede"; w.rod([a, b, g + UP * 14], 19, 19, 34, RUBY, normal=Z)


def class_(w):
    h = np.array([362.0, -120.0, 655.0]); f = W.unit(np.array([-0.42, 0.10, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the flamingo"; [(w.ring(h + f * 58 + s * 36 * e + u * 18, W.unit(f + s * e * 0.3), 24, 16, 16, 12, W.BLUE), w.ring(h + f * 66 + s * 36 * e + u * 16, W.unit(f + s * e * 0.3), 9, 14, 11, 6, JADE), [w.plate(h + f * 60 + s * (38 * e + 14 * v) + u * 50, f, W.unit(u + s * 0.4 * v), (6, 9, 22), JADE) for v in (-1, 0, 1)]) for e in (-1, 1)]; w.part = "bent beak of the flamingo"; [w.ring(h + f * (72 + 26 * m - 5 * m * m) - u * (8 + 5 * m + 7 * m * m), W.unit(f - u * (0.2 + 0.55 * m)), 34 - 5 * m, 28, 17, 12 - m, W.BLUE if m < 3 else JADE) for m in range(5)]
    w.part = "headband of the flamingo"; [w.ring(h + u * 34, u, 66, 22, 15, 18, JADE)]; [w.plate(h + u * (66 + 28 * j) - f * 4 + s * 18 * v, f, W.unit(u + s * 0.4 * v), (17, 12, 30), GOLD) for v in (-1, 0, 1) for j in (0, 1)]; w.part = "flamingo"; orb(w, h, 58, 28, RUBY, 14); P = [h - UP * 60 - g0 * 10, h - UP * 110 - g0 * 46, h - UP * 160 - g0 * 52, h - UP * 204 - g0 * 10]; [w.ring(P[0] + (P[1] - P[0]) * 0, UP, 30, 26, 15, 10, RUBY)]; w.rod(P, 52, 52, 30, RUBY, normal=s); [w.ring(h - UP * (228 + 27 * m) - g0 * (18 + 4 * m), UP, (62, 92, 108, 112, 100, 72)[m], 25, 22, (14, 19, 22, 23, 21, 15)[m], RUBY if m != 2 else GOLD) for m in range(6)]
    w.part = "wing of the flamingo"; a = h - UP * 250 + s * 112; hand = h - UP * 190 + g0 * 140 + s * 110; w.rod([a, a - UP * 10 + g0 * 70 + s * 20, hand], 40, 16, 40, RUBY, normal=UP); [w.rod([h - UP * (250 + 26 * i) - s * 108 + g0 * 20, h - UP * (270 + 26 * i) - s * 150 - g0 * 40, h - UP * (270 + 30 * i) - s * 176 - g0 * 110], 25, 13, 42, GOLD if i == 1 else RUBY, normal=UP) for i in range(3)]; w.part = "cane"; w.rod([hand + UP * 60, hand - UP * 210], 14, 14, 48, W.BLUE, normal=g0); orb(w, hand + UP * 74, 17, 10, GOLD, 8)
    c = np.array([-375.0, -455.0, 640.0]); n = W.unit(np.array([0.55, 0, 0.83])); s = W.unit(np.cross(UP, n)); w.part = "key of the piano"; [w.plate(c + n * 78 + s * (-126 + 21 * i) + UP * 70, UP, n, (18, 12, 58), W.BLUE) for i in range(13)]; [w.plate(c + n * 68 + s * (-116 + 21 * i) + UP * 84, UP, n, (10, 12, 36), RUBY) for i in range(12) if i % 7 not in (2, 6)]; w.part = "piano"; [w.plate(c + s * 50 * i + UP * 62 * j - n * 0, n, UP, (47, 22, 58), GOLD if j in (-2, 2) or abs(i) == 3 else JADE) for i in range(-3, 4) for j in range(-2, 3)]; [w.plate(c + n * 72 + s * 50 * i + UP * 50, UP, s, (72, 12, 47), GOLD) for i in range(-3, 4)]
    h = c + UP * 235 - n * 40 + s * 10; f = W.unit(np.array([0.30, 0.16, 0.94])); q = W.unit(np.cross(UP, f)); u = np.cross(f, q); w.part = "eye of the spider"; [w.ring(h + f * 70 + q * 27 * e + u * 14, f, 21, 15, 15, 11, W.BLUE) for e in (-1, 1)]; [w.ring(h + f * 80 + q * 25 * e + u * 10, f, 8, 13, 10, 6, JADE) for e in (-1, 1)]; [w.ring(h + f * 60 + q * 20 * e + u * 48, f, 10, 13, 9, 7, W.BLUE) for e in (-1, 1)]; w.part = "smile of the spider"; [w.plate(h + f * 70 + q * 13 * v - u * (28 - 2.4 * v * v), f, W.unit(q + u * 0.3 * v), (9, 12, 14), JADE) for v in range(-2, 3)]; w.part = "hat of the spider"; [w.ring(h + u * (58 + 20 * m), u, (54, 34, 34)[m], 13 if m == 0 else 21, 28 if m == 0 else 15, (15, 11, 11)[m], JADE if m != 1 else GOLD) for m in range(3)]; w.part = "spider"; orb(w, h, 64, 30, RUBY, 14)
    w.part = "leg of the spider"; [[w.rod([h + q * e * 56 - u * 10, h + q * e * (112 + 16 * i) + UP * (54 - 30 * i), c + n * 92 + s * e * (118 - 28 * i) + UP * 98], 13, 13, 42, RUBY, normal=f) for i in range(4)] for e in (-1, 1)]


def studio(w):
    w.part = "rail"; Q = [p + UP * -90 + n * 60 for q, p, n in back(900.0, 26, 0.95, 2.05)]; [w.rod([Q[i], Q[i + 1]], 18, 18, 60, GOLD, normal=UP) for i in range(len(Q) - 1)]; w.part = "mirror"; [[w.plate(p + UP * (-300 + 100 * j), n, UP, (98, 11, 95), JADE if j in (0, 8) else W.BLUE) for j in range(9) if np.linalg.norm(p + UP * (-300 + 100 * j)) < 1010] for q, p, n in back(925.0, 28, 0.95, 2.05)]
    w.part = "footprint"
    for i, (x, z, a) in enumerate(((-62.0, 700.0, 0.3), (40.0, 735.0, -0.2), (-40.0, 800.0, 0.5), (76.0, 830.0, -0.5), (-10.0, 880.0, 0.1), (110.0, 670.0, 0.7))): d = np.array([math.sin(a), 0, math.cos(a)]); o = np.array([x, GROUND + 26, z]); w.plate(o + d * 14, UP, d, (32, 11, 46), GOLD); w.plate(o - d * 26, UP, d, (24, 11, 22), GOLD)
    w.part = "gramophone"; c = np.array([640.0, -470.0, 380.0]); [w.plate(c + np.array([44.0 * i, 0, 60.0]), Z, UP, (42, 15, 72), JADE) for i in (-1, 0, 1)]; w.ring(c + UP * 46, UP, 34, 10, 52, 12, RUBY); a = W.unit(np.array([-0.35, 0.45, 0.82])); [w.ring(c + UP * 100 + a * 26 * m, a, 16 + 6 * m + 3.4 * m * m, 24, 10, 8 + 4 * m, GOLD) for m in range(5)]; w.rod([c + UP * 46 + X * 30, c + UP * 84 + X * 20, c + UP * 100], 13, 13, 26, GOLD, normal=Z); [w.rod([c + np.array([56.0 * x, -40.0, 56.0 * z]), c + np.array([56.0 * x, -110.0, 56.0 * z])], 13, 13, 40, GOLD, normal=X) for x in (-1, 1) for z in (-1, 1)]
    w.part = "shoe box"; r = np.random.default_rng(2)
    for j in range(5):
        for i in range(2 if j < 4 else 1): b = np.array([-660.0 - 118 * i + r.uniform(-10, 10), -552.0 + 62 * j, 330.0 - 60 * i]); t = (W.BLUE, JADE, RUBY, GOLD)[(i + j) % 4]; w.plate(b + Z * 42, Z, X, (54, 14, 106), t); w.plate(b + UP * 27, UP, X, (80, 11, 110), t); w.plate(b + Z * 54, Z, X, (20, 9, 38), W.BLUE if t != W.BLUE else RUBY)
    w.part = "board of the floor"; ground(w, lambda m, q: JADE if q % 3 == 0 else W.BLUE if (q + m) % 2 else GOLD if m % 2 else JADE)


def build(w):
    head(w)
    class_(w)
    studio(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the centipede", "brow of the centipede", "mouth of the centipede", "tooth of the centipede", "cheek of the centipede", "feeler of the centipede", "bow tie of the centipede", "centipede", "eye of the flamingo", "bent beak of the flamingo", "headband of the flamingo", "cane", "flamingo", "wing of the flamingo", "eye of the spider", "smile of the spider", "hat of the spider", "spider", "key of the piano", "leg of the spider", "piano", "tap shoe", "body of the centipede", "leg of the centipede", "footprint", "gramophone", "shoe box", "rail", "mirror", "board of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Palazzo", "cytoplasm": ("Seventyeight", "rings"), "sky": "Toedancers"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Cicada", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
