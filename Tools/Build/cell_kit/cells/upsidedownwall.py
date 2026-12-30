"""A very smart gallery, at the party on the first night, with a piece of a cave in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "upsidedownwall"
SEED = 5996
NAME = "It Has Got Its Legs in the Air"
DESCRIPTION = "The core is the wall. It is seventeen thousand years old, and it has never been out before. It took four lorries and a letter from a minister. They have put a rope round it, and a light on it, and everybody has come in their good shoes, and there is a glass each and something on a stick. And there is the deer. Oh, they say. The professor has got his hand up. He says that you must look at the legs. He says that they reach up, and up, they reach for the sky, it is a deer who has let go of the world. A lady has gone home to think about it. And there is Ben. He is the one who hung it. He is by the door with the ladder. He has just had another look at the paper that came with it, and there is an arrow on it, and there is a word by the arrow, and the word is up. There are nine men and a crane, and they have all gone home. He looks at the deer. The deer looks at him. It would like to say that it is all going to its head."
ORIGIN = {
    "maker": "a piece of the cave wall",
    "today": "the wrong way up",
    "needs": "a great round piece of rock with a gold deer on it that has got its legs in the air, a rope on posts round it, white walls with a picture in every frame, people in good clothes who hold up a glass, lights on rails overhead, a young man seen from behind with both hands up at his head, a step ladder, a spirit level, a glass, something on a stick",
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


def rock(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    P = ["..#...#......",
         "#.#.#.#......",
         "#.###.#......",
         "#..#..#......",
         "#######......",
         "...###.......",
         "..####.......",
         "######......#",
         "#############",
         "..###########",
         "...##########",
         "...##########",
         "...##.....##.",
         "...##.....##.",
         "...#.#....#.#",
         "...#.#....#.#"]
    q = 0.074; w.part = "deer the wrong way up"
    for j, row in enumerate(P):
        for i, ch in enumerate(row):
            if ch == '#': on((6 - i) * q, -(7.5 - j) * q, 0, (q * 508 * 0.93, 38, q * 508 * 0.93), GOLD)
    w.part = "dot on the rock"; [on(x, y, 0.4, (40, 34, 40), GOLD) for x, y in ((0.70, 0.30), (0.62, 0.44), (0.78, 0.14), (-0.66, -0.42), (-0.56, -0.56), (-0.74, -0.26), (0.72, -0.02), (-0.76, -0.08))]
    w.part = "edge of the rock"
    for i in range(48): h = 2 * math.pi * i / 48; R = 532 + 26 * math.sin(5 * h) + 14 * math.sin(9 * h + 1); w.plate(np.array([math.cos(h) * R, math.sin(h) * R, 60 + 20 * math.sin(4 * h)]), W.unit(np.array([0.2 * math.sin(6 * h), 0.2 * math.cos(6 * h), 1])), np.array([-math.sin(h), math.cos(h), 0]), (78, 110, 2 * math.pi * R / 48 * 0.92), W.BLUE if i % 4 else JADE)
    w.part = "piece of the cave wall"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def gallery(w):
    g = 2 * math.pi - 1.44; r = 930; n = 26
    for k in range(6):
        y = GROUND + 130 + 128 * k; R = min(960.0, math.sqrt(1086 ** 2 - (abs(y) + 64) ** 2) - 34); m = round(g * R / 150); w.part = "white wall of the gallery"
        for i in range(m): a = 0.72 + g * (i + 0.5) / m; o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * R + UP * y, o, np.cross(UP, o), (122, 34, g * R / m * 0.97), JADE if k == 0 else W.BLUE)
    for i in range(19):
        a = 0.86 + (2 * math.pi - 1.72) * i / 18; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * 850 + UP * (-70 + 60 * (i % 2)); h, b = (96, 76) if i % 3 else (74, 104); t = (RUBY, JADE, GOLD)[i % 3]; w.part = "picture frame"; [w.plate(c + UP * h * v, o, s, (20, 28, 2 * b + 20), GOLD) for v in (-1, 1)]; [w.plate(c + s * b * v, o, UP, (20, 28, 2 * h - 24), GOLD) for v in (-1, 1)]; w.part = "picture"; z = i % 4
        if z == 0: [w.plate(c + UP * y + s * x, o, s, (44, 16, 44), RUBY if (x > 0) ^ (y > 0) else JADE) for x in (-25, 25) for y in (-25, 25)]
        elif z == 1: w.ring(c, o, 34, 16, 24, 12, RUBY); w.plate(c, o, UP, (24, 16, 24), GOLD)
        elif z == 2: [w.plate(c + UP * (44 - 29 * j), o, s, (20, 16, 2 * b - 50 - 22 * (j % 2)), (RUBY, W.BLUE, JADE, RUBY)[j]) for j in range(4)]
        else: w.plate(c - s * 12 + UP * 10, o, W.unit(UP + 0.7 * s), (16, 16, 110), RUBY); w.plate(c + s * 26 - UP * 34, o, UP, (30, 16, 30), JADE)
    m = 22
    for i in range(m):
        a = 0.86 + (2 * math.pi - 1.72) * i / (m - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (690 + 50 * (i % 2)) + UP * (GROUND + 34); t = (RUBY, JADE, W.BLUE)[i % 3]; w.part = "person in good clothes"; [w.ring(c + UP * (16 + 40 * j), UP, 34 - 4 * j if i % 2 else 40 - 8 * j, 38, 20, 8, t) for j in range(4)]; w.rod([c + s * 34 + UP * 122, c + s * 54 - o * 30 + UP * 150], 13, 13, 34, t); w.part = "head of a person in good clothes"; w.ring(c + UP * 178, UP, 22, 40, 19, 7, GOLD); w.part = "glass that is held up"; h = c + s * 58 - o * 38 + UP * 176; w.plate(h, o, UP, (7, 7, 30), W.BLUE); w.ring(h + UP * 28, UP, 11, 22, 9, 6, GOLD)
    w.part = "post of the rope"; q = 26
    for i in range(q):
        a = 2 * math.pi * i / q; o = np.array([math.sin(a), 0, math.cos(a)]); c = o * 575 + UP * GROUND; w.plate(c + UP * 74, o, UP, (15, 15, 104), GOLD); w.part = "red rope"; b = 2 * math.pi * (i + 1) / q; e = np.array([math.sin(b), 0, math.cos(b)]) * 575 + UP * GROUND; p = [c + (e - c) * t + UP * (122 - 34 * math.sin(math.pi * t)) for t in (0.08, 0.36, 0.64, 0.92)]; [w.rod([x, y], 14, 14, 60, RUBY) for x, y in zip(p, p[1:])]; w.part = "post of the rope"
    for k in (0, 1):
        R = 560 + 200 * k; y = 760 - 130 * k; w.part = "rail for the lights"; w.ring(UP * y, UP, R, 14, 18, 40 + 10 * k, W.BLUE); w.part = "light on a rail"; N = 14 + 4 * k
        for i in range(N): a = 2 * math.pi * (i + 0.5) / N; o = np.array([math.sin(a), 0, math.cos(a)]); d = W.unit(-0.6 * o - UP); w.ring(o * R + UP * (y - 44), d, 20, 40, 16, 7, JADE if i % 2 else RUBY); w.plate(o * R + UP * (y - 44) + d * 32, d, UP + 0.01 * X, (22, 14, 22), GOLD)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, JADE, W.BLUE, None, (142, 142), "young man"); s = np.cross(UP, f); w.part = "hair of the young man"; w.ring(c + UP * 330, UP, 50, 28, 16, 13, RUBY)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "step ladder"
    for v in (-1, 1): w.rod([k + X * 58 * v + Z * 74, k + X * 40 * v + UP * 320 + Z * 6], 17, 17, 58, GOLD); w.rod([k + X * 58 * v - Z * 82, k + X * 40 * v + UP * 310 - Z * 14], 14, 14, 58, W.BLUE)
    [w.plate(k + UP * (52 + 62 * j) + Z * (66 - 13 * j), UP, X, (42, 13, 88 - 7 * j), RUBY) for j in range(4)]; w.plate(k + UP * 338, UP, X, (78, 18, 108), RUBY)
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "spirit level"; [w.plate(b + X * (-76 + 38 * j) + UP * 14, UP, X, (34, 28, 35), GOLD if j != 2 else JADE) for j in range(5)]; w.part = "glass on the floor"; g = b + X * 74 - Z * 60; w.ring(g + UP * 4, UP, 16, 9, 26, 9, W.BLUE); w.plate(g + UP * 38, X, UP, (9, 9, 56), W.BLUE); w.ring(g + UP * 88, UP, 25, 42, 12, 9, W.BLUE); w.part = "something on a stick"; h = b + X * 70 + Z * 36 + UP * 16; w.plate(h, UP, X, (7, 7, 86), W.BLUE); [w.ring(h - X * x, X, 11, 24, 18, 6, t) for x, t in ((-18, RUBY), (16, JADE))]; w.part = "floor of the gallery"; ground(w, lambda m, q: JADE if (m + q) % 2 else W.BLUE)


def build(w):
    rock(w)
    front(w)
    gallery(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "deer the wrong way up", "dot on the rock", "edge of the rock", "piece of the cave wall", "hair of the young man", "head of a young man", "young man", "leg of a young man", "arm of a young man", "step ladder", "spirit level", "glass on the floor", "something on a stick", "post of the rope", "red rope", "glass that is held up", "head of a person in good clothes", "person in good clothes", "picture", "picture frame", "light on a rail", "rail for the lights", "white wall of the gallery", "floor of the gallery")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Pawprints", "cytoplasm": ("Star", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Lycosa", "element": "Charge", "count": 3},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
