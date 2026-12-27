"""A town that hangs from the roof of a cave, over nothing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "thegoodspoon"
SEED = 5702
NAME = "That Was the Good Spoon"
DESCRIPTION = "The core is the town hall. It is the oldest house here, and it was the first to be hung. They started at the roof and they built down. If you want another room you put it underneath. The rich live up at the top where it does not swing, and the young people have the ends. The streets are rope. The washing hangs, the same as everybody else. You do get used to it, they say, and a baby here will hold on to anything. The only trouble is if you let go of something. It is a long way, and nobody has heard it land. So they have put a net under the whole of the town, and on the last Friday of the month they wind it up. There are eleven hats in it this time, and a chair, and a cat who has been down there on purpose. There is no spoon."
ORIGIN = {
    "maker": "the town hall",
    "today": "which was the first to be hung up",
    "needs": "a round town hall with rows of arched windows and a balcony, tall thin houses hanging from the roof like icicles with points at the bottom and lit windows, rope bridges sagging from one to the next with people on them, washing on lines, baskets on pulleys, a great net underneath with hats and a chair and a boot and a cat in it, lanterns and the rock of the roof",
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


def walker(w, c, f, k, t, t2, hat, arms=(-20, -20), name="walker"):
    """Somebody small, from the feet up: c between the feet, f the way they face."""
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def arch(w, d, k, t):
    d = W.unit(d); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.part = "window of the town hall"; [w.plate(d * 506 + u * (y * k), d, u, (38 * k, 14, 34 * k), t) for y in (-18, 18)]; w.part = "arch of the town hall"; [w.plate(d * 508 + s * 28 * v * k - u * 2, d, u, (14 * k, 18, 72 * k), W.BLUE) for v in (-1, 1)]; [w.plate(d * 508 + u * (40 + 20 * math.cos(a)) * k + s * 26 * math.sin(a) * k, d, W.unit(s * math.cos(a) - u * math.sin(a)), (14 * k, 18, 26 * k), W.BLUE) for a in (-0.8, 0.0, 0.8)]


def hall(w):
    for y, n_, k in ((0.52, 13, 1.0), (0.18, 17, 1.3), (-0.22, 17, 1.3), (-0.58, 12, 1.0)): [arch(w, np.array([math.sin(a) * math.sqrt(1 - y * y), y, math.cos(a) * math.sqrt(1 - y * y)]), k, GOLD) for a in 2 * math.pi * np.arange(n_) / n_]
    w.part = "balcony"; [w.ring(UP * -10, UP, 512, 18, 50, 46, RUBY)]; [w.plate(np.array([math.sin(a) * 560, 22, math.cos(a) * 560]), np.array([math.sin(a), 0, math.cos(a)]), UP, (10, 10, 44), GOLD) for a in 2 * math.pi * np.arange(60) / 60]; w.part = "town hall"; shell(w, lambda d: RUBY if d[1] < -0.80 or d[1] > 0.80 else JADE, 25, 482.0, 60); w.part = "point of the town hall"; [w.ring(-UP * (505 + 30 * m), UP, 96 - 30 * m, 28, 30, 16 - 5 * m, RUBY) for m in range(3)]; w.part = "chain of the town hall"; [w.ring(UP * (520 + 62 * m), Z if m % 2 else X, 36, 26, 19, 11, GOLD) for m in range(7)]


SPOT = [(e * a, R, top, n_) for e in (-1, 1) for a, R, top, n_ in ((0.62, 700.0, 660.0, 5), (0.98, 760.0, 640.0, 8), (1.38, 690.0, 700.0, 6), (1.78, 780.0, 620.0, 9), (2.2, 700.0, 680.0, 7), (2.64, 790.0, 600.0, 8), (1.16, 900.0, 420.0, 6), (1.60, 930.0, 380.0, 8), (2.05, 920.0, 400.0, 5))]


def houses(w):
    door = []
    for i, (a, R, top, n_) in enumerate(SPOT):
        n_ += (i * 5) % 3 - 1; o = np.array([math.sin(a), 0, math.cos(a)]); g = -o if abs(a) > 1.5 else W.unit(np.array([-math.sin(a) * 0.8, 0, 0.7])); s = np.cross(UP, g); c = o * R; t = (GOLD, RUBY, JADE)[i % 3]; k = 66.0 - 4 * (i % 3); w.part = "house"
        for m in range(n_):
            y = top - 74 * m; kk = k * (1 - 0.045 * m)
            for q, (n, e) in enumerate(((g, s), (-g, s), (s, g), (-s, g))): w.part = "house"; w.plate(c + n * kk + UP * y, n, e, (68, 18, 2 * kk - 20), t if m % 3 else W.BLUE)
            if (m + i) % 2 == 0: w.part = "lit window"; [w.plate(c + g * (kk + 14) + s * 26 * v + UP * y, g, UP, (24, 10, 38), GOLD if t != GOLD else W.BLUE) for v in (-1, 1)]
        w.part = "point of a house"; kk = k * (1 - 0.045 * n_); yb = top - 74 * n_; [w.ring(c + UP * (yb + 12 - 34 * m), UP, kk * (0.92 - 0.27 * m), 32, 22, max(4, 9 - 2 * m), RUBY if t != RUBY else JADE) for m in range(4)]; w.part = "neck of a house"; [w.ring(c + UP * (top + 54 + 40 * m), UP, 36 + 10 * m, 38, 26, 9 + m, W.BLUE) for m in range(3) if np.linalg.norm(c + UP * (top + 54 + 40 * m)) < 1060]; door.append((c, g, s, top, n_, kk))
        if i % 2: w.part = "basket on a pulley"; b = c + s * 104 + UP * (yb + 20); w.rod([c + s * 70 + UP * top, c + s * 104 + UP * top, b + UP * 40], 9, 9, 48, W.BLUE, normal=g); [w.ring(b + UP * 18 * m, UP, 17 + 4 * m, 17, 11, 7, GOLD) for m in range(2)]
    P = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 6), (6, 7), (7, 8), (9, 10), (10, 11), (11, 12), (12, 13), (10, 15), (15, 16), (16, 17), (5, 14)]
    for q, (i, j) in enumerate(P):
        A, B = SPOT[i], SPOT[j]
        for lev in range(2):
            y = min(A[2], B[2]) - 150 - 230 * lev - 40 * (q % 2); a, b = [np.array([math.sin(v[0]) * v[1], y, math.cos(v[0]) * v[1]]) for v in (A, B)]; d = b - a; L = np.linalg.norm(d); d = d / L; a, b = a + d * 88, b - d * 88; L -= 176
            if L < 60: continue
            s = np.cross(UP, d); N = int(L / 25); C = [a + (b - a) * t - UP * 0.16 * L * 4 * t * (1 - t) for t in (np.arange(N) + 0.5) / N]
            if min(np.linalg.norm(c) for c in C) < 610: continue
            if (q + lev) % 3 == 2: w.part = "washing"; w.rod([a, (a + b) / 2 - UP * 0.10 * L, b], 7, 7, 40, W.BLUE, normal=s); [w.plate(c - UP * (6 + 34) + UP * 0.06 * L * 4 * (k_ / N) * (1 - k_ / N), s, UP, (30, 9, 50 + 10 * (k_ % 3)), (W.BLUE, RUBY, JADE, GOLD)[k_ % 4]) for k_, c in enumerate(C) if k_ % 2]
            else:
                w.part = "rope bridge"; [w.plate(c, UP, s, (19, 11, 62), GOLD if k_ % 2 else RUBY) for k_, c in enumerate(C)]; [w.rod([C[0] + s * 34 * v + UP * 46, C[N // 3] + s * 34 * v + UP * 46, C[2 * N // 3] + s * 34 * v + UP * 46, C[-1] + s * 34 * v + UP * 46], 8, 8, 42, W.BLUE, normal=s) for v in (-1, 1)]
                if (q + lev) % 2 == 0: walker(w, C[N // 2] + UP * 8, d, 0.5, (JADE, RUBY)[q % 2], W.BLUE, GOLD, (-40, -40), "neighbour")


def net(w):
    f = lambda x, z: -575 + 70 * (x * x + z * z) / 810000 + 0; w.part = "net"
    for i in range(-9, 10):
        for v in (0, 1):
            Q = [np.array([100.0 * i, 0, t]) if v else np.array([t, 0, 100.0 * i]) for t in np.linspace(-880, 880, 23)]; Q = [q + UP * f(q[0], q[2]) for q in Q if q[0] ** 2 + q[2] ** 2 < 880 ** 2]
            if len(Q) > 2: w.rod(Q, 12, 12, 78, W.BLUE if i % 3 else JADE, normal=UP)
    for i, (x, z, t) in enumerate(((-250.0, 720.0, RUBY), (240.0, 640.0, GOLD), (-430.0, 560.0, JADE), (420.0, 720.0, RUBY), (560.0, 380.0, GOLD), (-620.0, 300.0, RUBY))): c = np.array([x, f(x, z) + 24, z]); w.part = "hat in the net"; w.ring(c, UP, 34, 13, 34, 13, t); [w.ring(c + UP * (18 + 20 * m), UP, 30, 19, 15, 9, t) for m in range(2)]
    w.part = "chair in the net"; c = np.array([330.0, -500.0, 800.0]); A = W.unit(np.array([0.5, 0.6, 0.5])); B = W.unit(np.cross(A, UP)); C_ = np.cross(A, B); w.plate(c, A, B, (76, 15, 76), GOLD); [w.rod([c + B * 30 * p + C_ * 30 * q, c + B * 32 * p + C_ * 32 * q - A * 76], 13, 13, 34, GOLD, normal=B) for p in (-1, 1) for q in (-1, 1)]; [w.plate(c + C_ * 34 + A * (26 + 30 * m), C_, B, (18, 11, 76), GOLD) for m in range(3)]
    w.part = "cat in the net"; c = np.array([-60.0, -508.0, 770.0]); s = W.unit(np.array([1.0, 0, 0.2])); [w.ring(c + s * (24 * m - 60), s, (27, 38, 41, 38, 28)[m], 23, 16, (8, 11, 12, 11, 8)[m], RUBY if m % 2 else GOLD) for m in range(5)]; h = c + s * 88 + UP * 26 + Z * 14; orb(w, h, 36, 17, GOLD, 12); [w.plate(h + UP * 38 + X * 20 * v, Z, W.unit(UP + X * 0.3 * v), (22, 12, 28), RUBY) for v in (-1, 1)]; w.rod([c - s * 72, c - s * 120 + UP * 20, c - s * 134 + UP * 74], 15, 15, 30, RUBY, normal=Z)
    w.part = "boot in the net"; c = np.array([110.0, -520.0, 850.0]); [w.ring(c + UP * 24 * m, UP, 26, 23, 15, 9, RUBY) for m in range(3)]; w.plate(c + X * 44 - UP * 2, UP, X, (44, 26, 56), RUBY)


def roof(w):
    w.part = "rock of the roof"
    for i, p in enumerate(W.fibonacci(640)):
        if p[1] < 0.40 or p[2] > 0.70: continue
        w.plate(p * (1062 + 24 * math.sin(i * 1.9)), W.unit(p + 0.3 * np.array([math.sin(i * 2.4), 0, math.cos(i * 1.1)])), W.unit(np.cross(p, UP + 0.02 * X)), (88, 40, 98), JADE if i % 3 == 0 else RUBY if i % 3 == 1 else W.BLUE)


def build(w):
    hall(w)
    houses(w)
    net(w)
    roof(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "window of the town hall", "arch of the town hall", "balcony", "town hall", "point of the town hall", "chain of the town hall", "lit window", "house", "point of a house", "neck of a house", "basket on a pulley", "rope bridge", "washing", "head of a neighbour", "hat of a neighbour", "neighbour", "leg of a neighbour", "arm of a neighbour", "hat in the net", "chair in the net", "cat in the net", "boot in the net", "net", "rock of the roof")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Lampions", "cytoplasm": ("Spoon", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
