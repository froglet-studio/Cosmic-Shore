"""The picture room at a hospital that is built into a hill, at twenty to nine at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "skeletonxray"
SEED = 6372
NAME = "She Can See Right through Him"
DESCRIPTION = "The core is his chest. It has come out very well. It is the clearest one that Doctor Isobel has ever had. She has got it up on the light, and she has got him stood next to it, and she has been looking from the one to the other for about ten minutes. They are the same. He had only come in for a cough. He filled in the form, and where it said weight he put, light. And the nurse asked him to take off his coat, and he took it off, and she asked him to hold his breath, and he did his best. They have had him from the front and they have had him from the side. There are a hundred and twenty of them up round the wall, and there is not a thing wrong with him that they can find. There is nothing in him. And Doctor Isobel has asked him how he feels in himself. And he has thought about it. He said that he often feels that people look at him and there is nobody there. He said that he feels a draught. She has written it all down. She has told him to put on a vest. And there is a small dog that belongs to the porter, he came in with the trolley, and he sat down in front of him. He has not barked. He has not blinked. He has been very good for ten minutes, and he is shaking all over."
ORIGIN = {
    "maker": "a picture of the inside of a chest",
    "today": "a hospital room, where a skeleton is having his picture taken",
    "needs": "a very large round picture of the bones of a chest, lit pictures of hands and feet and skulls and fish in rows all the way round a cave, a doctor from behind holding up a picture, a skeleton in a pair of spotted shorts, a small dog",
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


def chest(w):
    w.part = "back bone in the picture"; [on(w, 0.0, 0.50 - 0.082 * j, 0.0, (34, 34, 42 - 8 * (j % 2)), GOLD, 508) for j in range(13)]
    w.part = "rib in the picture"
    for j in range(6):
        y0 = 0.33 - 0.125 * j; wide = (0.32, 0.41, 0.46, 0.46, 0.41, 0.30)[j]
        for v in (-1, 1):
            path = [(0.075 + (wide - 0.075) * math.sin(u * math.pi / 2), y0 + 0.055 * math.sin(u * math.pi) - 0.115 * u * u) for u in np.linspace(0, 1, 7)] + [(wide - 0.05, y0 - 0.175)]
            for (x, y), (x2, y2) in zip(path, path[1:]): on(w, v * (x + x2) / 2, (y + y2) / 2, math.atan2(y2 - y, (x2 - x) * v), (24, 28, math.hypot(x2 - x, y2 - y) * 505), GOLD, 505)
    w.part = "collar bone in the picture"; [on(w, v * (0.10 + 0.085 * i), 0.455 + 0.012 * i, 0.14 * v, (27, 32, 41), JADE, 505) for v in (-1, 1) for i in range(4)]
    w.part = "corner of the picture"; [on(w, 0.56 * u - 0.062 * a * u, 0.50 * v - 0.062 * b * v, 0.0, (28, 28, 28), JADE, 501) for u in (-1, 1) for v in (-1, 1) for a, b in ((0, 0), (0, 1), (0, 2), (1, 0))]
    w.part = "light behind the picture"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def picture(w, a, th, k):
    y = 1002.0 * math.sin(th); r = 1002.0 * math.cos(th); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (JADE, GOLD), (RUBY, JADE), (JADE, GOLD), (GOLD, RUBY), (JADE, GOLD), (GOLD, JADE))[k % 7]; c = o * r + UP * y; m = (k + k // 7) % 6; P = lambda x, z: c + g * x + UP * z - o * 10
    w.part = "lit glass"; [w.plate(c + g * 20.5 * v + UP * 26 * j, o, g, (50, 9, 39), t) for v in (-1, 1) for j in (-1, 1)]; w.part = "clip on a picture"; [w.plate(P(22 * v, 53), o, UP, (9, 13, 9), W.BLUE) for v in (-1, 1)]; B = lambda x, z, hx, hz, wd, L: w.plate(P(x, z), o, W.unit(g * hx + UP * hz), (wd, 9, L), t2); w.part = "bone in a picture"
    if m == 0: B(0, -30, 1, 0, 14, 30); [B(-21 + 10.5 * i, -8 + 6 * (i in (1, 2, 3)), (i - 2) * 0.12, 1, 7, 24) for i in range(1, 5)]; [B(-21 + 10.5 * i + (i - 2) * 2, 19 + 7 * (i in (2, 3)), (i - 2) * 0.12, 1, 7, 20) for i in range(1, 5)]; B(-25, -20, -0.9, 1, 7, 20)
    elif m == 1: B(0, 14, 1, 0, 34, 46); B(0, -11, 1, 0, 11, 28); [B(9 * i, -22, 0, 1, 6, 9) for i in (-1, 0, 1)]; w.part = "eye in a picture"; [w.plate(P(11 * v, 13) - o * 15, o, UP, (12, 8, 12), t) for v in (-1, 1)]
    elif m == 2: B(0, 0, 0, 1, 8, 84); [B(v * 15, 26 - 15 * j, v, -0.25, 6, 24 - 4 * (j in (0, 3))) for v in (-1, 1) for j in range(4)]
    elif m == 3: B(0, 0, 1, 0, 7, 40); B(26, 0, 0, 1, 24, 16); [B(-14 + 9 * j, 11 * v, 0.3, v, 5, 14) for v in (-1, 1) for j in range(4)]; [B(-26, 8 * v, -0.9, v, 8, 18) for v in (-1, 1)]
    elif m == 4: B(0, 0, 0.25, 1, 11, 56); [B(8 * u + 6 * v, 33 * u + 2 * v, 0, 1, 14, 14) for u in (-1, 1) for v in (-1, 1)]
    else: B(-4, 18, 0, 1, 13, 48); B(-10, -14, 1, 0, 15, 22); B(8, -16, 1, -0.25, 9, 16); [B(24, -24 + 9 * i, 1, -0.3 + 0.1 * i, 5, 14) for i in range(3)]


def cave(w):
    k = 0
    for q, th in enumerate(np.arange(-0.385, 0.90, 0.142)):
        cr = math.cos(th); n = int(math.tau * 1002 * cr / 124)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * cr < 0.51: picture(w, a, th, i * 5 + q * 3 + k // 11)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "wall of the hospital"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "shoe of the doctor"; [w.plate(c + s * 26 * v + UP * 9, UP, f, (28, 16, 50), RUBY) for v in (-1, 1)]; w.part = "leg of the doctor"; [w.ring(c + s * 26 * v + UP * 31, UP, 10, 26, 17, 6, GOLD) for v in (-1, 1)]; w.part = "white coat"; [w.ring(c + UP * (62 + 31 * j), UP, (64, 58, 52, 54, 44)[j], 30, 30, (13, 12, 11, 11, 10)[j], JADE) for j in range(5)]; w.part = "belt of the white coat"; w.plate(c - f * 74 + UP * 124, f, s, (14, 11, 54), GOLD); h = c + UP * 226; w.part = "head of the doctor"; w.ring(h, UP, 32, 26, 25, 9, GOLD); w.part = "hair of the doctor"; w.ring(h + UP * 27, UP, 36, 23, 30, 10, RUBY); w.ring(h + UP * 49, UP, 18, 18, 30, 7, RUBY); [w.plate(h - f * 56 + UP * (12 - 22 * j), f, UP, (26 - 5 * j, 18, 21), RUBY) for j in range(3)]
    w.part = "arm of the doctor"; w.rod([c + s * 58 + UP * 190, c + s * 98 + UP * 196, c + s * 112 + UP * 240 + f * 8], 19, 19, 31, JADE); w.rod([c - s * 58 + UP * 190, c - s * 92 + UP * 156, c - s * 74 + UP * 122 + f * 40], 19, 19, 31, JADE); w.part = "glass held up"; e = c + s * 116 + UP * 302 + f * 14; [w.plate(e + s * 20 * v + UP * 24 * j, f, UP, (39, 9, 46), RUBY) for v in (-1, 1) for j in (-1, 1)]; w.part = "bone in the glass"; [w.plate(e - f * 10 + s * 14 * v + UP * (24 - 16 * j), f, W.unit(s * v - UP * 0.25), (7, 8, 22), GOLD) for v in (-1, 1) for j in range(4)]; w.plate(e - f * 10, f, UP, (6, 8, 82), GOLD)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of the skeleton"; [w.plate(p + X * (30 * v + 10 * i) + Z * 22 + UP * 7, UP, W.unit(Z + X * 0.2 * i), (7, 12, 48), GOLD) for v in (-1, 1) for i in (-1, 0, 1)]; w.part = "leg of the skeleton"; [w.plate(p + X * 30 * v + UP * z, Z, UP, (wd, wd, L), GOLD) for v in (-1, 1) for z, wd, L in ((32, 14, 38), (59, 24, 15))]; w.part = "spotted shorts"; [w.ring(p + X * 30 * v + UP * 84, UP, 20, 32, 22, 8, RUBY) for v in (-1, 1)]; w.ring(p + UP * 116, UP, 50, 28, 30, 11, RUBY); w.part = "spot on the shorts"; [w.plate(p + X * x + Z * z + UP * y, Z, UP, (14, 9, 14), JADE) for x, y, z in ((-22, 114, 68), (18, 122, 69), (-34, 86, 36), (28, 80, 36))]
    w.part = "back bone of the skeleton"; [w.plate(p + UP * (142 + 22 * j), Z, UP, (22, 22, 19), GOLD) for j in range(5)]; w.part = "rib of the skeleton"; [w.ring(p + Z * 4 + UP * (154 + 23 * j), UP, (42, 48, 46)[j], 10, 19, (11, 12, 12)[j], GOLD) for j in range(3)]; w.part = "shoulder of the skeleton"; w.plate(p + UP * 222, Z, X, (15, 22, 124), GOLD); w.part = "arm of the skeleton"; [w.rod([p + X * 70 * v + UP * 220, p + X * 92 * v + UP * 168, p + X * 78 * v + UP * 122 + Z * 26], 12, 12, 27, GOLD) for v in (-1, 1)]
    h = p + UP * 252; w.part = "skull of the skeleton"; w.ring(h + UP * 2, UP, 30, 16, 26, 9, GOLD); [w.ring(h + UP * (26 + 27 * j), UP, (40, 34)[j], 26, 28, (10, 9)[j], GOLD) for j in range(2)]; w.plate(h + UP * 72, UP, X, (48, 11, 48), GOLD); w.part = "eye of the skeleton"; [w.plate(h + Z * 62 + X * 19 * v + UP * 31, Z, UP, (24, 10, 21), RUBY) for v in (-1, 1)]; w.part = "teeth of the skeleton"; [w.plate(h + Z * 50 + X * 9 * i + UP * 1, Z, UP, (6, 9, 14), JADE) for i in range(-2, 3)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "body of the dog"; [w.ring(q + UP * (16 + 25 * j) - X * 6 * j, UP, (28, 23)[j], 24, 22, (8, 8)[j], GOLD) for j in range(2)]; w.part = "head of the dog"; u = W.unit(X - Z * 0.3); w.plate(q + UP * 76, u, UP, (38, 40, 34), GOLD); w.plate(q + UP * 69 + u * 31, u, UP, (20, 22, 18), GOLD); w.plate(q + UP * 74 + u * 46, u, UP, (10, 9, 10), RUBY); w.part = "ear of the dog"; [w.plate(q + UP * 76 + np.cross(UP, u) * 25 * v, np.cross(UP, u), UP, (18, 9, 32), RUBY) for v in (-1, 1)]; w.part = "tail of the dog"; w.plate(q - u * 42 + UP * 22, u, W.unit(UP - u * 0.8), (9, 9, 34), GOLD)
    w.part = "floor of the hospital"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else GOLD if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    chest(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "back bone in the picture", "rib in the picture", "collar bone in the picture", "corner of the picture", "light behind the picture", "bone in the glass", "glass held up", "hair of the doctor", "head of the doctor", "belt of the white coat", "arm of the doctor", "shoe of the doctor", "leg of the doctor", "white coat", "eye of the skeleton", "teeth of the skeleton", "skull of the skeleton", "spot on the shorts", "spotted shorts", "rib of the skeleton", "back bone of the skeleton", "shoulder of the skeleton", "arm of the skeleton", "leg of the skeleton", "foot of the skeleton", "ear of the dog", "tail of the dog", "head of the dog", "body of the dog", "eye in a picture", "bone in a picture", "clip on a picture", "lit glass", "wall of the hospital", "floor of the hospital")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Fishbones", "cytoplasm": ("Bone", "rays"), "sky": "Leadlight"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
