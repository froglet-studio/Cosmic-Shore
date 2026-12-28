"""A hotel that is cut into a cave, in the second week of August, at the front desk."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onewithawindow"
SEED = 6244
NAME = "Can We Have One with a Window"
DESCRIPTION = "The core is the window. There was not one. It is a hotel in a cave, there are a hundred rooms and they are all very quiet and they have all got a kettle, and there is a quarter of a mile of rock in every direction. And Mr. and Mrs. Tranter came down in the morning, and they said, it is very nice, but could we have one with a window. The porter is called Lucien. He said that he would see what he could do. He had a think about it. He got a brush, and when they were at their dinner he went into forty one and he did them a window. He did the frame and he did a cross in it, and he did the sea. He put a sun in. And they came up, and they never said a word. She drew the curtain. She said, oh, look, Ronald. And in the morning, while they were at their egg, he went in and he put a boat. He put it on the left. And the next day it was in the middle. And it rained on the Thursday, he did that with a sponge, and they stayed in and they played cards. They could hear it, she said. They had a fortnight, and he never missed. And on the last day there was a man in the boat, and he had got a cap on, with a bit of gold on it, and he was waving. They have booked it for next year. They want the same room. She has asked him if you can get to the beach."
ORIGIN = {
    "maker": "a window with the sea in it",
    "today": "a hotel in a cave, where the porter has painted a window",
    "needs": "a very large round window with a frame and a cross in it and the sea and a sun and a boat with a sail, walls of rock with rows and rows of small arched doors all the way round and up, long balconies with rails under each row, lamps by the doors, a porter from behind in a round cap with a paint brush, a front desk with a bell and keys on a board, a suit case",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def on(w, x, y, a, size, t, n=508):
    d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)


def pixels(w, rows, q, y0, t, tall=1.0, n=512):
    mid = (len(rows[0]) - 1) / 2; [on(w, (mid - i) * q, y0 - j * q * tall, 0, (q * 508 * 0.95 * tall, 26, q * 508 * 0.95), t, n) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == '#']


def hanging(w, teams=((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD)), low=0.80):
    for i, d in enumerate(W.fibonacci(520)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")


def window(w):
    w.part = "frame of the window"; [on(w, 0.885 * math.cos(h), 0.885 * math.sin(h), h + math.pi / 2, (44, 16, 66), GOLD, 499) for h in np.arange(40) * 2 * math.pi / 40]; [(on(w, e, 0.02, 0.0, (28, 16, 60), GOLD, 500), abs(e) > 0.09 and on(w, 0.0, e + 0.02, math.pi / 2, (28, 16, 60), GOLD, 500)) for e in np.arange(-6, 7) * 0.128]
    w.part = "sun in the window"; [on(w, 0.36 + r * math.cos(h), 0.44 + r * math.sin(h), h + math.pi / 2, (38, 16, 40), GOLD, 496) for r, m in ((0.135, 9), (0.045, 2)) for h in np.arange(m) * 2 * math.pi / m]
    w.part = "sea in the window"
    for j in range(7):
        y = -0.13 - 0.098 * j; half = math.sqrt(0.80 ** 2 - y * y); n = int(2 * half / 0.105)
        for i in range(n): x = -half + 2 * half * (i + 0.5) / n; abs(x) > 0.06 and on(w, x, y + 0.016 * math.sin(9 * x + 2 * j), 0.25 * math.cos(9 * x + 2 * j), (36, 16, 46), W.BLUE if (i + j) % 3 else JADE, 496)
    w.part = "boat in the window"; [on(w, -0.41 + 0.085 * i, 0.10 + 0.085 * j, 0.0, (40, 16, 40), JADE, 497) for j in (0, 1) for i in range(-2 - j, 3 + j) if abs(-0.41 + 0.085 * i) > 0.1 and i > -4]; [on(w, -0.32 - 0.080 * i, 0.28 + 0.085 * j, 0.0, (39, 16, 38), W.BLUE, 497) for j in range(4) for i in range(4 - j)]
    w.part = "wall behind the window"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def hotel(w):
    TI = [(-0.46, 19), (-0.21, 22), (0.04, 23), (0.29, 22), (0.54, 18), (0.79, 13)]; R = 985.0; DO = []
    for k, (th, n) in enumerate(TI):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2) + 0.25) / n; d = np.array([math.sin(a) * math.cos(th), math.sin(th), math.cos(a) * math.cos(th)])
            if d[2] < 0.55: DO.append((d, a, th, k, i))
    for d, a, th, k, i in DO:
        o = np.array([math.sin(a), 0, math.cos(a)]); t = np.cross(UP, o); u = np.cross(d, t); c = d * 962; col = (JADE, RUBY, JADE)[(i * 2 + k) % 3]; ac = GOLD if (i + k) % 3 else W.BLUE; w.part = "door of a room"; [w.plate(c + d * 34 + t * 32 * v + u * (-46 + 50 * j), d, u, (60, 14, 47), col) for v in (-1, 1) for j in range(3)]; w.part = "arch of a door"; [w.plate(c + t * 80 * v + u * (-46 + 56 * j), d, u, (24, 40, 53), ac) for v in (-1, 1) for j in range(2)]; [w.plate(c + u * 44 + (t * math.cos(h) + u * math.sin(h)) * 82, d, -t * math.sin(h) + u * math.cos(h), (24, 40, 44), ac) for j, h in enumerate(np.linspace(0.32, math.pi - 0.32, 5))]; w.part = "lamp by a door"; (i + k) % 2 == 0 and w.ring(c + t * 114 + u * 26 - d * 14, u, 10, 26, 13, 5, GOLD)
    w.part = "balcony"
    for k, (th, n) in enumerate(TI[1:]):
        q = th - 0.107; r = 905 * math.cos(q); y = 905 * math.sin(q); m = int(2 * math.pi * r / 92)
        for i in range(m):
            a = 2 * math.pi * (i + 0.5) / m; o = np.array([math.sin(a), 0, math.cos(a)]); c = o * r + UP * y
            if c[2] / 905 > 0.56: continue
            w.part = "balcony"; w.plate(c, UP, np.cross(UP, o), (84, 16, 2 * math.pi * r / m * 0.93), W.BLUE if i % 3 else JADE); w.part = "rail of the balcony"; g = c - o * 40; w.plate(g + UP * 44, UP, np.cross(UP, o), (12, 12, 2 * math.pi * (r - 40) / m * 0.93), RUBY); w.plate(g + UP * 23, o, UP, (12, 12, 26), RUBY)
    w.part = "rock round the doors"; M = 27
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * 1000 * cr / 100))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); b = 14 * math.sin(5 * a + 3 * th) + 12 * math.sin(9 * th)
            if d[2] > 0.62 or d[1] * 1000 < GROUND + 30 or th > 1.42: continue
            t = np.cross(UP, o); w.plate(d * (1036 + b), W.unit(d + t * 0.12 * math.sin(7 * a + k)), t, (math.pi * 1036 / M * 0.93, 20, 2 * math.pi * 1036 * cr / n * 0.93), JADE if (3 * i + 5 * k) % 17 == 0 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "leg of Lucien"; [w.ring(c + s * 24 * v + UP * (20 + 36 * j), UP, 18, 34, 20, 6, JADE) for v in (-1, 1) for j in range(2)]; w.part = "Lucien the porter"; [w.ring(c + UP * (92 + 33 * j), UP, (48, 46, 48, 50, 44)[j], 32, 28, (11, 10, 11, 12, 10)[j], RUBY) for j in range(5)]; w.part = "braid on Lucien"; [w.plate(c + UP * (104 + 40 * j) - f * 72, f, s, (12, 11, 52), GOLD) for j in range(3)]; w.part = "head of Lucien"; [w.ring(c + UP * (254 + 28 * j), UP, (31, 33)[j], 27, 27, 8, GOLD) for j in range(2)]; w.part = "round cap of Lucien"; [w.ring(c + UP * (308 + 22 * j), UP, 34, 20, 28, 9, (JADE, RUBY)[j]) for j in range(2)]
    w.part = "arm of Lucien"; w.rod([c + s * 58 + UP * 214, c + s * 98 + UP * 252, c + s * 104 + UP * 318], 19, 19, 38, RUBY); w.rod([c - s * 58 + UP * 214, c - s * 96 + UP * 172, c - s * 92 + UP * 138 + f * 20], 19, 19, 36, RUBY); w.part = "paint brush of Lucien"; g = c + s * 104 + UP * 342; w.rod([g, g + (UP + f * 0.4) * 74], 12, 12, 38, GOLD); w.plate(g + (UP + f * 0.4) * 98, s, W.unit(UP + f * 0.4), (26, 22, 38), JADE)
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "front desk"; q = p + X * 24; [w.plate(q + X * 62 * (i - 1.5) + Z * 58 + UP * (28 + 50 * j), Z, X, (46, 16, 58), JADE if j == 1 else W.BLUE) for i in range(4) for j in range(3)]; [w.plate(q + X * 66 * (i - 1.5) + UP * 164 + Z * 26, UP, X, (92, 16, 62), GOLD) for i in range(4)]; w.part = "bell on the front desk"; g = q - X * 66 + UP * 182 + Z * 30; [w.ring(g + UP * 17 * j, UP, (30, 24, 10)[j], 15, 20, (9, 7, 4)[j], RUBY) for j in range(3)]
    w.part = "board of keys"; [w.plate(q + X * 62 * (i - 1.5) - Z * 58 + UP * (150 + 56 * j), Z, X, (52, 14, 58), RUBY if (i + j) % 2 else W.BLUE) for i in range(4) for j in range(3)]; [(w.ring(q + X * 62 * (i - 1.5) - Z * 40 + UP * (258 - 56 * j), Z, 9, 10, 9, 5, GOLD), w.plate(q + X * 62 * (i - 1.5) - Z * 40 + UP * (232 - 56 * j), Z, UP, (11, 10, 24), GOLD)) for i in range(4) for j in range(1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "suit case"; [w.plate(q + X * 38 * (i - 1) + UP * (22 + 40 * j), Z, X, (38, 34, 36), GOLD if i == 1 else RUBY) for i in range(3) for j in range(2)]; w.plate(q + UP * 92, Z, X, (12, 14, 42), JADE)
    w.part = "floor of the hotel"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 11 == 0 else JADE if (m + 2 * q) % 9 == 0 else W.BLUE)


def build(w):
    window(w)
    front(w)
    hotel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "frame of the window", "boat in the window", "sun in the window", "sea in the window", "wall behind the window", "head of Lucien", "round cap of Lucien", "braid on Lucien", "Lucien the porter", "arm of Lucien", "leg of Lucien", "paint brush of Lucien", "bell on the front desk", "front desk", "board of keys", "suit case", "lamp by a door", "arch of a door", "door of a room", "rail of the balcony", "balcony", "rock round the doors", "floor of the hotel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Lampions", "cytoplasm": ("Key", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Cicada", "element": "Time", "count": 4},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
