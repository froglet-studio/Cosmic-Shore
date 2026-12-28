"""A cave with curtains up, in the wet half of November, with a unicorn staying in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "unicornbuns"
SEED = 6384
NAME = "It Is Only for Indoors"
DESCRIPTION = "The core is the doughnut. It is the one that worked. Fergus is a unicorn, and he is no trouble at all, he is very clean, but he will turn round to see who is at the door. He has had the curtains down twice. He has had a hole in the sofa. He went to look at the baby and there was a bit of a scream. So Mrs Tarrant said that he would have to have something on the end of it, it is only for indoors, and she has tried a hundred and forty things. She tried a cork, and he sneezed, and it went through the clock. She tried an apple, and he could smell it, and he went round in a circle for an hour with his eyes crossed. A thimble was too small and a bucket was too sad. And then she had a doughnut in her hand, and he put his head down, and it went all the way on. It is soft and it does not fall off. He looks very nice in it, it has got the pink on. And there is only one thing wrong with it. He goes out for a walk after his tea, and she says, have you got your doughnut on, and he says yes. And he comes back in without it. And it is always the same four children that he has seen, and they are always ever so pleased with him."
ORIGIN = {
    "maker": "a doughnut with sprinkles",
    "today": "a cave with curtains in it, where a unicorn has to wear something on his horn",
    "needs": "a very large round picture of a doughnut with sprinkles, corks and apples and buns and thimbles and doughnuts on ledges all the way round a cave, a lady from behind holding up an apple, a unicorn with a doughnut on his horn, a plate of doughnuts",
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


def doughnut(w):
    w.part = "icing of the doughnut"
    for j, (R, n) in enumerate(((0.30, 20), (0.375, 25), (0.45, 30), (0.525, 35), (0.60, 40))): [on(w, R * math.cos(b), R * math.sin(b), b + math.pi / 2, (36, 26, math.tau * R / n * 480), RUBY, 499) for b in (np.arange(n) + 0.5 * (j % 2)) * math.tau / n]
    w.part = "dough of the doughnut"; [on(w, (0.685 + 0.024 * math.sin(6 * b)) * math.cos(b), (0.685 + 0.024 * math.sin(6 * b)) * math.sin(b), b + math.pi / 2, (46, 28, 50), GOLD, 500) for b in np.arange(38) * math.tau / 38]
    w.part = "sprinkle on the doughnut"; [on(w, R * math.cos(b), R * math.sin(b), 2.4 * i, (14, 14, 36), JADE if i % 3 else GOLD, 522) for i, (R, b) in enumerate([((0.34, 0.45, 0.56)[m % 3], m * 2.399) for m in range(26)])]
    w.part = "plate behind the doughnut"; shell(w, lambda d: JADE, 27, 474.0, 56)


def thing(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); c = o * r + UP * (y - 2); P = lambda x, z, q=0.0: c + g * x + UP * z - o * q; m = (k + k // 5) % 5; T, T2 = ((RUBY, JADE), (JADE, RUBY), (RUBY, GOLD))[k % 3]
    if m == 0:
        w.part = "small doughnut"; [w.plate(P(29 * math.cos(b), 39 + 29 * math.sin(b)), o, W.unit(-g * math.sin(b) + UP * math.cos(b)), (22, 26, 21), T) for b in np.arange(8) * math.tau / 8]; w.part = "sprinkle on a small doughnut"; [w.plate(P(30 * math.cos(b), 39 + 30 * math.sin(b), 17), o, W.unit(g * math.cos(2 * b) + UP * math.sin(2 * b + 1)), (6, 7, 14), T2) for b in np.arange(5) * math.tau / 5]
    elif m == 1: w.part = "cork"; [w.plate(P(0, 12 + 23 * j), o, g, (21, 34, 36 + 6 * j), GOLD) for j in range(3)]
    elif m == 2: w.part = "apple"; [w.plate(P(16 * v, 14 + 24 * j), o, UP, (30 + 2 * j, 34, 22), T) for v in (-1, 1) for j in range(2)]; [w.plate(P(13 * v, 57), o, UP, (23, 28, 13), T) for v in (-1, 1)]; w.part = "leaf of an apple"; w.plate(P(3, 74), o, UP, (7, 12, 17), GOLD); w.plate(P(18, 78), o, W.unit(g + UP * 0.4), (13, 10, 21), JADE if T != JADE else RUBY)
    elif m == 3: w.part = "bun"; w.plate(P(0, 10), o, g, (18, 36, 56), GOLD); w.plate(P(0, 30), o, g, (18, 38, 70), GOLD); w.plate(P(0, 48), o, g, (15, 32, 50), GOLD); w.part = "cherry on a bun"; w.plate(P(0, 64), o, UP, (17, 19, 15), RUBY)
    else: w.part = "thimble"; w.plate(P(0, 6), o, g, (11, 34, 52), JADE); [w.plate(P(0, 23 + 20 * j), o, g, (18, 32, 42 - 5 * j), JADE) for j in range(3)]; w.part = "dimple of a thimble"; [w.plate(P(11 * i, 24 + 20 * j, 19), o, UP, (6, 7, 6), RUBY) for i in (-1, 0, 1) for j in range(2)]


def cave(w):
    k = 0
    for q, y in enumerate((-398, -270, -142, -14, 114, 242, 370, 498, 626)):
        r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); n = int(math.tau * r / 114)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: thing(w, a, y, i * 3 + q * 2 + k // 11)
        m = int(math.tau * r / 92); w.part = "ledge of the cave"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13 + 3 * math.sin(2.1 * i)), W.unit(UP + o * 0.08 * math.sin(1.7 * i)), np.cross(UP, o), (62, 12, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), GOLD if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "slipper of Mrs Tarrant"; [w.plate(c + s * 24 * v + f * 6 + UP * 10, UP, f, (28, 18, 50), JADE) for v in (-1, 1)]; w.part = "leg of Mrs Tarrant"; [w.ring(c + s * 24 * v + UP * 33, UP, 11, 25, 18, 6, GOLD) for v in (-1, 1)]; w.part = "frock of Mrs Tarrant"; [w.ring(c + UP * (62 + 30 * j), UP, (70, 62, 52, 52, 42)[j], 29, 30, (14, 13, 11, 11, 9)[j], RUBY) for j in range(5)]; w.part = "bow of the apron"; [w.plate(c - f * 76 + s * 20 * v + UP * 124, f, W.unit(s * v + UP * 0.35), (22, 12, 32), JADE) for v in (-1, 1)]; [w.plate(c - f * 80 + s * 10 * v + UP * 92, f, W.unit(UP - s * 0.2 * v), (12, 10, 32), JADE) for v in (-1, 1)]
    h = c + UP * 222; w.part = "head of Mrs Tarrant"; w.ring(h, UP, 30, 25, 25, 8, GOLD); w.part = "hair of Mrs Tarrant"; w.ring(h + UP * 25, UP, 36, 23, 30, 10, GOLD); w.plate(h + UP * 40, UP, s, (44, 12, 44), GOLD); w.part = "curler of Mrs Tarrant"; [w.plate(h + UP * 57 + s * 22 * i - f * 12 * (i == 0), UP, s, (17, 18, 19), JADE) for i in (-1, 0, 1)]; [w.plate(h - f * 56 + s * 22 * i + UP * 26, f, s, (17, 14, 19), JADE) for i in (-1, 0, 1)]; w.part = "arm of Mrs Tarrant"; w.rod([c + s * 54 + UP * 188, c + s * 96 + UP * 200, c + s * 114 + UP * 246], 20, 20, 31, GOLD); w.rod([c - s * 54 + UP * 188, c - s * 94 + UP * 160, c - s * 62 + UP * 128], 20, 20, 31, GOLD); w.part = "apple in her hand"; e = c + s * 116 + UP * 280; w.ring(e, UP, 15, 26, 18, 7, RUBY); w.plate(e + UP * 24, f, UP, (8, 9, 19), JADE)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "hoof of Fergus"; [w.plate(p + X * 28 * v + Z * z + UP * 11, UP, Z, (28, 20, 30), RUBY) for v in (-1, 1) for z in (44, -40)]; w.part = "leg of Fergus"; [w.plate(p + X * 28 * v + Z * z + UP * (42 + 38 * j), Z, UP, (24, 26, 36), JADE) for v in (-1, 1) for z in (42, -40) for j in range(2)]; w.part = "body of Fergus"; [w.ring(p + Z * (-58 + 29 * j) + UP * 134, Z, (36, 42, 44, 42, 36)[j], 27, 30, (9, 10, 10, 10, 9)[j], JADE) for j in range(5)]; w.part = "neck of Fergus"; [w.plate(p + Z * (64 + 6 * j) + UP * (180 + 28 * j), W.unit(Z - UP * 0.2), UP, (48 - 5 * j, 44, 27), JADE) for j in range(2)]
    h = p + Z * 78 + UP * 252; w.part = "head of Fergus"; w.plate(h, Z, UP, (50, 48, 46), JADE); w.plate(h + Z * 38 - UP * 14, Z, UP, (36, 26, 32), JADE); w.part = "nostril of Fergus"; [w.plate(h + Z * 55 + X * 9 * v - UP * 16, Z, UP, (7, 7, 9), RUBY) for v in (-1, 1)]; w.part = "eye of Fergus"; [w.plate(h + Z * 29 + X * 16 * v + UP * 10, Z, UP, (11, 9, 15), RUBY) for v in (-1, 1)]; w.part = "ear of Fergus"; [w.plate(h + X * 25 * v + UP * 36, Z, W.unit(UP + X * 0.4 * v), (13, 12, 27), JADE) for v in (-1, 1)]
    w.part = "horn of Fergus"; [w.plate(h + UP * (36 + 21 * j) + Z * (10 + 9 * j), W.unit(Z - UP * 0.42), W.unit(UP + Z * 0.42), (15 - 2 * j, 15 - 2 * j, 21), GOLD) for j in range(5)]; w.part = "doughnut on his horn"; w.ring(h + UP * 96 + Z * 36, W.unit(UP + Z * 0.42), 27, 21, 22, 8, RUBY); w.part = "mane of Fergus"; [w.plate(h - Z * (34 + 4 * j) - UP * (-28 + 24 * j), Z, UP, (30, 18, 22), RUBY if j % 2 else GOLD) for j in range(4)]; w.part = "tail of Fergus"; [w.plate(p - Z * (90 + 9 * j) + UP * (142 - 24 * j) + X * 5 * (-1) ** j, Z, UP, (20, 16, 23), RUBY if j % 2 else GOLD) for j in range(4)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "plate on the floor"; w.ring(q + UP * 8, UP, 44, 11, 18, 13, JADE); w.plate(q + UP * 7, UP, X, (62, 10, 62), JADE); w.part = "doughnut on the plate"; [w.ring(q + X * x + Z * z + UP * y, UP, 14, 16, 15, 7, T) for x, z, y, T in ((-24, 0, 24, RUBY), (24, 4, 24, GOLD), (0, 2, 43, RUBY))]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    doughnut(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sprinkle on the doughnut", "icing of the doughnut", "dough of the doughnut", "plate behind the doughnut", "apple in her hand", "curler of Mrs Tarrant", "hair of Mrs Tarrant", "head of Mrs Tarrant", "arm of Mrs Tarrant", "bow of the apron", "slipper of Mrs Tarrant", "leg of Mrs Tarrant", "frock of Mrs Tarrant", "doughnut on his horn", "horn of Fergus", "nostril of Fergus", "eye of Fergus", "ear of Fergus", "mane of Fergus", "head of Fergus", "neck of Fergus", "tail of Fergus", "hoof of Fergus", "leg of Fergus", "body of Fergus", "doughnut on the plate", "plate on the floor", "leaf of an apple", "apple", "cherry on a bun", "bun", "dimple of a thimble", "thimble", "cork", "sprinkle on a small doughnut", "small doughnut", "ledge of the cave", "rock of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Carousel", "membrane": "Bunting", "cytoplasm": ("Confetti", "clumps"), "sky": "Sundown"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
