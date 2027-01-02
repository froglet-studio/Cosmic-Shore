"""A small hotel in a maze, a long way under an island, that is open all the year round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "mazehotel"
SEED = 6366
NAME = "Nobody Has Ever Checked Out"
DESCRIPTION = "The core is the key to number seven. It is the only one on the hook. They are full. They have been full since the spring of 1911. And Asterion runs it on his own. He has got the head of a bull, and people do get a bit of a start, but he has got lovely manners, and there is always a biscuit on your pillow. He had thought that nobody would come. It is a maze, there are a hundred and twenty rooms, and you go left, and you go left, and you go down past the fern. And they all came, and not one of them has ever left. He is so proud. He tells everybody. He has never had one complaint. He thinks that it must be the towels. They go by the door in a line sometimes, with their coats on and all of their bags. They are looking for the desk. They have been looking for a good while. They have got a flag. There was a man who found breakfast once, in 1954, it was still warm, and people ask him about it. And tonight somebody has come round the corner. He has got a beard down to his case. He has put both of his hands flat on the desk, and he can not speak. And Asterion has looked in the book, and he has smiled all over his face. He has asked him if he would like to stay on."
ORIGIN = {
    "maker": "the key to a hotel room",
    "today": "a hotel in a maze, where the guests can not find the desk to leave",
    "needs": "a very large round picture of a key with a tag on it, doors with numbers and shoes outside them in rows all the way round a maze, a minotaur from behind at a desk, a man with a very long beard and a case, a bell on a stand",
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


def key(w):
    ring = lambda x0, y0, r, n, a, T, R, th=32: [on(w, x0 + r * math.cos(b), y0 + r * math.sin(b), b + math.pi / 2, (a, th, math.tau * r / n * 500 * 0.95), T, R) for b in (np.arange(n) + 0.5) * math.tau / n]
    w.part = "ring of the key"; ring(0.22, 0.36, 0.215, 17, 44, GOLD, 505); ring(0.22, 0.36, 0.135, 11, 30, GOLD, 503, 22); w.part = "stem of the key"; [on(w, 0.22 + 0.033 * u, 0.08 - 0.066 * j, 0.0, (31, 32, 31), GOLD, 505) for j in range(11) for u in (-1, 1)]; w.part = "collar of the key"; [on(w, 0.22 + 0.062 * i, y, 0.0, (28, 38, 29), JADE, 509) for i in (-2, -1, 0, 1, 2) for y in (0.105, -0.17)]
    w.part = "tooth of the key"; [on(w, 0.22 + 0.066 * i + 0.033, -0.33 - 0.066 * j, 0.0, (31, 34, 31), GOLD, 505) for i, j in ((1, 0), (2, 0), (3, 0), (1, 1), (1, 2), (2, 2), (3, 2), (1, 3), (1, 4), (2, 4))]
    w.part = "string of the tag"; [on(w, 0.06 - 0.055 * i, 0.32 - 0.02 * i * i, 0.4 + 0.2 * i, (13, 30, 30), W.BLUE, 508) for i in range(4)]
    w.part = "tag of the key"; [on(w, -0.33 + 0.064 * i, 0.10 - 0.064 * j, 0.0, (30, 9, 30), JADE, 491) for i in range(-3, 4) for j in range(8) if not (j == 0 and abs(i) == 3)]
    w.part = "number on the tag"
    for x, y, x2, y2 in ((-0.21, 0.0, -0.45, 0.0), (-0.425, -0.075, -0.30, -0.275)):
        L = math.hypot(x2 - x, y2 - y); n = max(1, round(L / 0.08)); [on(w, x + (x2 - x) * (i + 0.5) / n, y + (y2 - y) * (i + 0.5) / n, math.atan2(y2 - y, x2 - x), (32, 26, L / n * 497), GOLD, 509) for i in range(n)]
    w.part = "dark behind the key"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def door(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 60) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (JADE, GOLD), (GOLD, RUBY), (GOLD, JADE), (JADE, RUBY), (RUBY, GOLD), (JADE, GOLD))[k % 7]; c = o * r + UP * (y - 2); P = lambda x, z, q=0.0: c + g * x + UP * z - o * q; v0 = 1 if k % 2 else -1; m = (k + k // 7) % 5
    w.part = "door of a room"; [w.plate(P(13 * v, 24 + 44 * j), o, UP, (24, 16, 42), t) for v in (-1, 1) for j in range(2)]; w.part = "frame of a door"; [w.plate(P(33 * v, 23 + 45 * j), o, UP, (10, 26, 43), W.BLUE) for v in (-1, 1) for j in range(2)]; w.plate(P(0, 98), o, g, (12, 26, 78), W.BLUE); w.part = "number of a room"; w.plate(P(0, 74, 11), o, g, (15, 7, 22), t2); w.part = "knob of a door"; w.plate(P(17 * v0, 42, 13), o, UP, (9, 12, 9), t2)
    if m in (0, 3): w.part = "shoe at a door"; [w.plate(P(53 * v0 + 9 * v, 5, 6), UP, W.unit(-o + g * 0.12 * v), (11, 11, 27), t2) for v in (-1, 1)]
    elif m == 1: w.part = "tray at a door"; w.plate(P(52 * v0, 5, 4), UP, g, (32, 7, 34), t2); w.plate(P(52 * v0 - 6, 16, 4), o, UP, (13, 13, 15), t); w.plate(P(52 * v0 + 9, 12, 4), o, UP, (9, 9, 8), t)
    elif m == 2: w.part = "case at a door"; w.plate(P(54 * v0, 19), o, g, (32, 17, 36), t2); w.plate(P(54 * v0, 40), o, g, (7, 8, 16), t)
    else: w.part = "notice on a door"; w.plate(P(17 * v0 - 2 * v0, 27, 12), o, W.unit(UP + g * 0.15), (13, 6, 19), t2)


def cave(w):
    k = 0
    for q, y in enumerate((-398, -244, -90, 64, 218, 372, 526, 672)):
        r = math.sqrt(1002.0 ** 2 - (y + 60) ** 2); n = int(math.tau * r / 142)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: door(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "passage of the maze"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 12), UP, np.cross(UP, o), (80, 13, 88), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "stone of the maze"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "hoof of Asterion"; [w.plate(c + s * 34 * v + UP * 11, UP, f, (36, 20, 46), GOLD) for v in (-1, 1)]; w.part = "trousers of Asterion"; [w.ring(c + s * 36 * v + UP * (36 + 30 * j), UP, 17, 29, 23, 8, JADE) for v in (-1, 1) for j in range(2)]; w.part = "waist coat of Asterion"; [w.ring(c + UP * (98 + 33 * j), UP, (68, 76, 80)[j], 32, 32, (13, 15, 15)[j], GOLD) for j in range(3)]; w.part = "buckle of Asterion"; w.plate(c - f * 98 + UP * 112, f, s, (15, 12, 50), RUBY); w.part = "shoulder of Asterion"; w.ring(c + UP * 198, UP, 74, 34, 38, 14, RUBY)
    h = c + UP * 244; w.part = "head of Asterion"; [w.ring(h + UP * 30 * j, UP, (50, 48)[j], 29, 32, 11, RUBY) for j in range(2)]; [w.ring(h + f * (84 + 25 * j) - UP * 6, f, 18 - 3 * j, 24, 20, 8, RUBY) for j in range(2)]; w.part = "ear of Asterion"; [w.plate(h + s * 84 * v + UP * 12, f, W.unit(s * v - UP * 0.35), (24, 14, 42), RUBY) for v in (-1, 1)]; w.part = "horn of Asterion"; [w.rod([h + s * 60 * v + UP * 40, h + s * 108 * v + UP * 52, h + s * 128 * v + UP * 100], 19, 19, 29, GOLD) for v in (-1, 1)]
    w.part = "arm of Asterion"; w.rod([c + s * 90 + UP * 196, c + s * 122 + UP * 152, c + s * 78 + UP * 128 + f * 66], 25, 25, 32, RUBY); w.rod([c - s * 90 + UP * 196, c - s * 124 + UP * 164, c - s * 92 + UP * 176 + f * 62], 25, 25, 32, RUBY); w.part = "desk of the hotel"; [w.plate(c + f * 122 + s * 50 * i + UP * (28 + 54 * j), f, s, (52, 20, 48), W.BLUE if (i + j) % 2 else JADE) for i in (-2, -1, 0, 1, 2) for j in range(2)]; [w.plate(c + f * 120 + s * 64 * i + UP * 117, UP, s, (56, 13, 62), JADE) for i in (-2, -1, 0, 1, 2)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "shoe of the guest"; [w.plate(p + X * 26 * v + Z * 10 + UP * 9, UP, Z, (28, 16, 50), RUBY) for v in (-1, 1)]; w.part = "coat of the guest"; [w.ring(p + UP * (36 + 33 * j), UP, (58, 54, 52, 54, 44)[j], 32, 30, (12, 12, 11, 12, 10)[j], JADE) for j in range(5)]; h = p + UP * 208; w.part = "head of the guest"; [w.ring(h + UP * 27 * j, UP, (33, 36)[j], 26, 26, 9, GOLD) for j in range(2)]; w.part = "eye of the guest"; [w.plate(h + Z * 57 + X * 18 * v + UP * 24, Z, UP, (24, 10, 20), RUBY) for v in (-1, 1)]; w.part = "very long beard"; [w.plate(h + Z * (62 + (0, 6, 16, 22, 24, 24, 24)[j]) + X * (18 * i) - UP * (6 + 27 * j), W.unit(Z + UP * 0.1), W.unit(UP + X * 0.12 * i), (17, 14, 26), GOLD) for j in range(7) for i in ((-1, 0, 1) if j < 5 else (0,))]
    w.part = "hat of the guest"; w.ring(h + UP * 48, UP, 48, 11, 36, 12, RUBY); w.ring(h + UP * 65, UP, 30, 22, 28, 9, RUBY); w.ring(h + UP * 84, UP, 12, 13, 24, 6, RUBY); w.part = "arm of the guest"; w.rod([p + X * 58 + UP * 176, p + X * 92 + UP * 140 + Z * 10, p + X * 98 + UP * 96 + Z * 24], 18, 18, 30, JADE); w.rod([p - X * 58 + UP * 176, p - X * 98 + UP * 180 + Z * 24, p - X * 112 + UP * 214 + Z * 54], 18, 18, 30, JADE); w.part = "flag of the guest"; w.rod([p - X * 113 + UP * 206 + Z * 58, p - X * 118 + UP * 300 + Z * 58], 9, 9, 30, W.BLUE); [w.plate(p - X * (90 - 27 * i) + UP * (286 + 5 * (-1) ** i) + Z * 58, Z, X, (36, 9, 26), RUBY if i else GOLD) for i in (0, 1)]
    w.part = "case of the guest"; b = p + X * 104 + Z * 30; [w.plate(b + X * 24 * v + UP * (20 + 29 * j), Z, X, (27, 36, 46), RUBY if j else GOLD) for v in (-1, 1) for j in range(2)]; w.plate(b + UP * 72, Z, X, (10, 13, 30), GOLD)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "stand of the bell"; [w.plate(q + UP * (12 + 22 * j), Z, UP, (20, 20, 21), JADE) for j in range(2)]; w.plate(q + UP * 54, UP, X, (62, 13, 62), JADE); w.part = "bell of the hotel"; [w.ring(q + UP * (68 + 13 * j), UP, (25, 18)[j], 12, 18, (9, 7)[j], GOLD) for j in range(2)]; w.plate(q + UP * 94, UP, X, (13, 13, 13), RUBY)
    w.part = "floor of the maze"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    key(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "number on the tag", "tooth of the key", "collar of the key", "string of the tag", "ring of the key", "stem of the key", "tag of the key", "dark behind the key", "horn of Asterion", "ear of Asterion", "buckle of Asterion", "head of Asterion", "arm of Asterion", "hoof of Asterion", "trousers of Asterion", "shoulder of Asterion", "waist coat of Asterion", "desk of the hotel", "eye of the guest", "very long beard", "flag of the guest", "hat of the guest", "head of the guest", "arm of the guest", "shoe of the guest", "case of the guest", "coat of the guest", "bell of the hotel", "stand of the bell", "number of a room", "knob of a door", "shoe at a door", "tray at a door", "case at a door", "notice on a door", "door of a room", "frame of a door", "passage of the maze", "stone of the maze", "floor of the maze")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Labyrinths", "cytoplasm": ("Key", "rays"), "sky": "Murk"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
