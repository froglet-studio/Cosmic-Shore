"""A gymnasium for bears, in a cave above a salmon river, in the second week of October."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "beargym"
SEED = 6370
NAME = "He Has Put On Four Stone and They All Clapped"
DESCRIPTION = "The core is the big weights. They are doughnuts. It is six at each end, with the jam, and you have to lift it, and you have to keep on lifting it until it is gone. They have only got three weeks. After that it is the winter, and you can not go in to a winter thin. There are a hundred and twenty bears, and they are flat on their backs in rows, and they are working ever so hard. There is one on the honey. There is one who has got a personal trainer, she stands over him and she says, one more, one more, and he says that he can not, and she says, that is only your mind talking. She is a hedgehog. She is called Tamsin. She blows the whistle if anybody gets up. There was somebody caught on the stairs. And there is Humbert. He has always been a slim bear, it is his mother's side. He came in with a towel round his neck and he could not look at anybody. He has been every day. He has cried. And this morning he got on the scales, and they all went quiet, and the needle went round, and it went round again, and it came off. He has put on four stone. And they clapped, they clapped lying down. He can not get out of the door. It is what he has always dreamed of."
ORIGIN = {
    "maker": "weights that are made out of doughnuts",
    "today": "a gymnasium where bears are trying to get fat before the winter",
    "needs": "a very large round picture of a bar with doughnuts on both ends, bears lying on their backs on benches with things to eat in rows all the way round a cave, a very large bear from behind with a towel, a hedgehog with a whistle, a set of scales with the needle off",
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


def weights(w):
    w.part = "bar of the weights"; [on(w, 0.075 * i, 0.10, 0.0, (34, 34, 35), GOLD, 505) for i in range(-9, 10) if not 0.20 < abs(0.075 * i) < 0.60]
    for v in (-1, 1):
        for n, (x, h) in enumerate(((0.265, 0.36), (0.40, 0.30), (0.525, 0.235))):
            m = max(3, round(2 * h / 0.072))
            for i in range(m):
                y = 0.10 - h + 2 * h * (i + 0.5) / m; wide = (0.110 if 0 < i < m - 1 else 0.078)
                w.part = "icing on a doughnut"; on(w, v * (x - wide / 4), y, 0.0, (h / m * 940, 32, wide * 235), RUBY if n != 1 else W.BLUE, 505); w.part = "doughnut on the bar"; on(w, v * (x + wide / 4), y, 0.0, (h / m * 940, 28, wide * 235), GOLD, 503)
    w.part = "sprinkle on a doughnut"; [on(w, v * (x - 0.028), 0.10 + y, y * 9, (9, 12, 20), GOLD if n != 1 else RUBY, 526) for v in (-1, 1) for n, (x, ys) in enumerate(((0.265, (-0.25, -0.12, 0.02, 0.14, 0.27)), (0.40, (-0.2, -0.05, 0.08, 0.2)), (0.525, (-0.13, 0.0, 0.13)))) for y in ys]
    w.part = "drip of icing"; [on(w, v * x, -0.335 - 0.06 * j, 0.0, (22 - 4 * j, 24, 28), RUBY, 503) for v, x in ((-1, 0.25), (1, 0.22)) for j in range(2)]
    w.part = "crumb under the weights"; [on(w, x, y, x * 5, (20, 20, 22), GOLD, 501) for x, y in ((-0.45, -0.42), (-0.10, -0.50), (0.06, -0.40), (0.33, -0.50), (0.48, -0.36), (-0.27, -0.55))]
    w.part = "dark behind the weights"; shell(w, lambda d: JADE, 27, 474.0, 56)


def bear(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 45) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o) * (1 if (k // 2) % 2 else -1); t, t2 = ((RUBY, GOLD), (GOLD, RUBY), (JADE, GOLD), (GOLD, JADE), (RUBY, JADE), (RUBY, GOLD), (JADE, RUBY))[k % 7]; c = o * r + UP * (y - 2); P = lambda x, z, q=0.0: c + g * x + UP * z - o * q; m = (k + k // 7) % 4
    w.part = "bench of a bear"; w.plate(P(0, 15), o, g, (8, 38, 112), W.BLUE); [w.plate(P(36 * v, 5), o, UP, (10, 26, 12), W.BLUE) for v in (-1, 1)]; w.part = "bear on a bench"; w.plate(P(-2, 38), o, g, (36, 38, 42), t); [w.plate(P(-2 + 27 * v, 34), o, g, (27, 34, 14), t) for v in (-1, 1)]; w.part = "foot of a bear"; w.plate(P(47, 30), o, UP, (20, 30, 18), t); w.plate(P(48, 48), o, UP, (16, 26, 17), t)
    w.part = "head of a bear"; w.plate(P(-47, 36), o, UP, (24, 30, 26), t); w.plate(P(-52, 54), o, UP, (9, 24, 9), t); w.part = "nose of a bear"; w.plate(P(-43, 40, 19), o, UP, (9, 9, 9), t2); w.part = "arm of a bear"; [w.plate(P(-14 + 15 * i, 66, 10 * i), o, UP, (10, 13, 20), t) for i in (0, 1)]
    w.part = "thing to eat"
    if m == 0: [w.plate(P(-7 + 34 * v, 84), o, UP, (22, 24, 34), t2) for v in (-1, 1)]; w.plate(P(-7, 84), o, g, (7, 12, 44), W.BLUE)
    elif m == 1: w.plate(P(-7, 86), o, g, (18, 24, 42), t2); w.plate(P(-7, 102), o, g, (12, 20, 28), t2); w.plate(P(-7, 113), o, UP, (9, 10, 9), t)
    elif m == 2: w.plate(P(-9, 87), o, g, (20, 17, 42), t2); [w.plate(P(20, 87 + 7 * v), o, W.unit(g + UP * 0.8 * v), (9, 13, 19), t2) for v in (-1, 1)]
    else: w.plate(P(-7, 88), o, UP, (30, 28, 24), t2); w.plate(P(-7, 104), o, g, (6, 30, 34), t)


def cave(w):
    k = 0
    for q, y in enumerate((-398, -248, -98, 52, 202, 352, 502, 648)):
        r = math.sqrt(1002.0 ** 2 - (y + 45) ** 2); n = int(math.tau * r / 158)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.50: bear(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "floor of the gymnasium"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13), UP, np.cross(UP, o), (72, 13, 88), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock over the river"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), RUBY if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "foot of Humbert"; [w.plate(c + s * 50 * v + UP * 12, UP, f, (46, 22, 60), RUBY) for v in (-1, 1)]; w.part = "back of Humbert"; [w.ring(c + UP * (42 + 35 * j), UP, (84, 102, 106, 96, 74)[j], 34, 36, (16, 18, 19, 17, 14)[j], RUBY) for j in range(5)]; w.part = "tail of Humbert"; w.plate(c - f * 128 + UP * 66, f, UP, (28, 18, 26), GOLD); h = c + UP * 220; w.part = "head of Humbert"; [w.ring(h + UP * 29 * j, UP, (48, 46)[j], 28, 32, 11, RUBY) for j in range(2)]; w.part = "ear of Humbert"; [w.plate(h + s * 42 * v + UP * 60, f, UP, (28, 16, 30), RUBY) for v in (-1, 1)]; w.part = "towel of Humbert"; w.ring(h - UP * 6, UP, 88, 16, 18, 18, GOLD); [w.plate(c - f * 118 + s * 34 * v + UP * (168 - 29 * j), f, UP, (30, 11, 27), GOLD if j != 1 else JADE) for v in (-1, 1) for j in range(3)]
    w.part = "arm of Humbert"; [w.rod([c + s * 100 * v + UP * 176, c + s * 132 * v + UP * 214, c + s * 116 * v + UP * 264], 27, 27, 32, RUBY) for v in (-1, 1)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "shoe of Tamsin"; [w.plate(p + X * 26 * v + Z * 12 + UP * 9, UP, Z, (30, 16, 48), GOLD) for v in (-1, 1)]; w.part = "shorts of Tamsin"; [w.ring(p + UP * (36 + 30 * j), UP, (48, 54)[j], 29, 28, (11, 12)[j], JADE) for j in range(2)]; w.part = "vest of Tamsin"; [w.ring(p + UP * (96 + 30 * j), UP, (52, 46)[j], 29, 28, (12, 10)[j], GOLD) for j in range(2)]; h = p + UP * 156; w.part = "head of Tamsin"; [w.ring(h + UP * 26 * j, UP, (38, 40, 28)[j], 25, 28, (10, 10, 8)[j], GOLD) for j in range(3)]; w.part = "nose of Tamsin"; w.plate(h + Z * 68 + UP * 14, Z, X, (20, 30, 24), GOLD); w.plate(h + Z * 88 + UP * 16, Z, UP, (13, 12, 13), RUBY); w.part = "eye of Tamsin"; [w.plate(h + Z * 60 + X * 21 * v + UP * 36, Z, UP, (16, 10, 14), RUBY) for v in (-1, 1)]
    w.part = "spine of Tamsin"
    for j in range(5):
        for i in range(-4, 5): b = i * 0.42; d = X * math.sin(b) - Z * math.cos(b); up = 0.25 + 0.16 * j; w.plate(p + UP * (74 + 33 * j) + d * (76, 80, 76, 74, 62)[j], np.cross(d, UP), W.unit(d + UP * up), (13, 13, 44), RUBY if (i + j) % 2 else JADE)
    w.part = "band on her head"; [w.plate(h + UP * 46 + (X * math.sin(b) + Z * math.cos(b)) * 60, X * math.sin(b) + Z * math.cos(b), X * math.cos(b) - Z * math.sin(b), (10, 8, 24), JADE) for b in np.linspace(-1.3, 1.3, 7)]; w.part = "arm of Tamsin"; w.rod([p + X * 56 + UP * 134, p + X * 92 + UP * 114 + Z * 22, p + X * 70 + UP * 82 + Z * 44], 16, 16, 29, GOLD); w.rod([p - X * 56 + UP * 134, p - X * 100 + UP * 150 + Z * 22, p - X * 128 + UP * 196 + Z * 40], 16, 16, 29, GOLD); w.part = "whistle of Tamsin"; w.plate(p + Z * 84 + UP * 116, Z, X, (17, 17, 26), RUBY); [w.plate(p + Z * 72 + X * 16 * v + UP * 136, Z, W.unit(UP + X * 0.6 * v), (6, 8, 24), RUBY) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "scales of the gymnasium"; w.plate(q + UP * 8, UP, X, (70, 15, 84), JADE); w.plate(q - Z * 26 + UP * 38, Z, UP, (15, 15, 42), JADE); w.ring(q - Z * 26 + UP * 90, Z, 25, 14, 13, 10, GOLD); w.plate(q - Z * 28 + UP * 90, Z, X, (30, 10, 30), JADE); w.part = "needle that came off"; w.plate(q + X * 12 + Z * 14 + UP * 20, UP, W.unit(X + Z * 0.7), (8, 7, 34), RUBY)
    w.part = "ground of the gymnasium"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    weights(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sprinkle on a doughnut", "icing on a doughnut", "doughnut on the bar", "bar of the weights", "drip of icing", "crumb under the weights", "dark behind the weights", "towel of Humbert", "ear of Humbert", "tail of Humbert", "head of Humbert", "arm of Humbert", "foot of Humbert", "back of Humbert", "whistle of Tamsin", "band on her head", "eye of Tamsin", "nose of Tamsin", "spine of Tamsin", "head of Tamsin", "arm of Tamsin", "shoe of Tamsin", "shorts of Tamsin", "vest of Tamsin", "needle that came off", "scales of the gymnasium", "thing to eat", "nose of a bear", "arm of a bear", "foot of a bear", "head of a bear", "bear on a bench", "bench of a bear", "floor of the gymnasium", "rock over the river", "ground of the gymnasium")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Pawprints", "cytoplasm": ("Cherries", "rings"), "sky": "Shallows"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Osprey", "element": "Space", "count": 4},
]
HIVES = []
