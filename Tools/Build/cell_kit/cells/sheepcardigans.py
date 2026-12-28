"""A dry cave high up on a fell, with the lamp lit and the door on the latch."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "sheepcardigans"
SEED = 6307
NAME = "She Did Not Want Finding"
DESCRIPTION = "The core is the wool. He has got a hundred sheep and he counts them, and in the back end he got to ninety nine. So he went out. It is what you do. He went out with a lamp in all weathers, and he shouted, and he looked in every hole there is, and it was the next September before he got to that one. There was a light on. There was a bell on the door. And she was sitting behind a counter with her spectacles on. She said, I shall not keep you a moment. Well, he took his hat off. Every June they had it all off her, and it went away in a sack, and then it would come on to rain. She had thought about it for six years, in the rain. And she thought, I could do something with that. She has got them in all sizes. He had a look round, and he had a feel of one, and he has never been any good at saying things. She put her tape measure round him. It fitted him like anything. He got to the door in it, and he turned round, and he said, there are ninety nine down there as well that are perished. So she has had to take somebody on. It is him, he does the buttons, he comes up on a Tuesday and a Friday. And there are still only ninety nine when he counts them, and he puts down a hundred."
ORIGIN = {
    "maker": "a ball of wool",
    "today": "a cave where a lost sheep has opened a shop, and it is all cardigans",
    "needs": "a very large round ball of wool with two needles in it, cardigans on hangers all the way round a cave with stripes and buttons, a shepherd from behind with a crook and a lamp, a sheep in spectacles behind a counter with her knitting, a basket of wool",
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


def ball(w):
    w.part = "strand of wool"
    for b, (h, t) in enumerate(((0.5, RUBY), (-0.7, GOLD), (1.62, RUBY))):
        u, v = (math.cos(h), math.sin(h)), (-math.sin(h), math.cos(h))
        for j in range(-2, 3):
            off = (0.30, -0.30, 0.0)[b] + 0.062 * j
            for i in range(-8, 9):
                p = i * 0.074; q = off + 0.10 * (1 - (p / 0.6) ** 2) * (1 if off >= 0 else -1); x, y = u[0] * p + v[0] * q, u[1] * p + v[1] * q
                if math.hypot(x, y) < 0.66: on(w, x, y, h - 0.33 * p * (1 if off >= 0 else -1), (22, 22, 34), t if j % 2 == 0 else W.BLUE, 497 + 9 * b)
    w.part = "needle in the wool"; [w.rod([UP * 440 + X * 200 * v + Z * 190, UP * 660 + X * 420 * v + Z * 230], 30, 30, 50, JADE) for v in (-1, 1)]; [w.ring(UP * 676 + X * 436 * v + Z * 233, W.unit(UP + X * v), 24, 34, 24, 7, RUBY) for v in (-1, 1)]
    w.part = "side of the wool"; shell(w, lambda d: JADE, 27, 474.0, 56)


def cardigan(w, c, d, g, u, k):
    a, b = ((RUBY, GOLD), (JADE, GOLD), (GOLD, RUBY), (W.BLUE, RUBY), (RUBY, W.BLUE), (JADE, W.BLUE))[k % 6]; w.part = "cardigan on a hanger"; st = k % 3
    for j in range(5):
        t = b if (st == 0 and j % 2) or (st == 1 and j == 2) else a; [w.plate(c + g * 27 * v + u * (34 - 24 * j), d, g, (22, 14, 48), t) for v in (-1, 1)]
    [w.plate(c + g * 68 * v + u * (31 - 24 * j) + g * 4 * j * v, d, W.unit(u - g * 0.16 * v), (24, 14, 23), a if j < 3 else b) for v in (-1, 1) for j in range(4)]
    w.part = "button on a cardigan"; [w.plate(c - d * 11 + u * (22 - 26 * j), d, u, (8, 7, 8), W.BLUE if a != W.BLUE else GOLD) for j in range(3)]; w.part = "hanger"; [w.plate(c + g * 25 * v + u * 58, d, W.unit(g * v - u * 0.35), (8, 9, 48), W.BLUE) for v in (-1, 1)]; w.plate(c + u * 78, d, u, (7, 8, 24), W.BLUE)


def cave(w):
    M, R = 27, 1062.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 10 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the shop cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), W.BLUE)
    R = 1000.0; k = 0
    for q, th in enumerate((-0.40, -0.18, 0.04, 0.26, 0.48, 0.70, 0.92)):
        n = int(2 * math.pi * R * math.cos(th) / 196); w.part = "rail in the shop"; e = int(2 * math.pi * R * math.cos(th) / 80)
        for i in range(e):
            a = 2 * math.pi * i / e; h = np.array([math.sin(a), 0, math.cos(a)]); d = h * math.cos(th + 0.094) + UP * math.sin(th + 0.094)
            if d[2] < 0.53: w.plate(d * (R + 4), d, np.cross(UP, h), (10, 10, 74), GOLD)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / n; h = np.array([math.sin(a), 0, math.cos(a)]); d = h * math.cos(th) + UP * math.sin(th); k += 1
            if d[2] > 0.51: continue
            g = np.cross(UP, h); cardigan(w, d * R, d, g, np.cross(d, g), 5 * i + 2 * q)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "boot of the shepherd"; [w.ring(c + s * 28 * v + UP * (18 + 34 * j), UP, 24, 33, 24, 8, GOLD) for v in (-1, 1) for j in range(2)]; w.part = "coat of the shepherd"; [w.ring(c + UP * (86 + 34 * j), UP, (76, 70, 64, 58, 47)[j], 33, 28, (16, 15, 14, 13, 11)[j], W.BLUE) for j in range(5)]; w.plate(c - f * 80 + UP * 136, f, s, (15, 12, 66), GOLD); w.part = "head of the shepherd"; w.ring(c + UP * 252, UP, 32, 30, 26, 8, W.BLUE); w.part = "hat of the shepherd"; w.ring(c + UP * 272, UP, 58, 10, 30, 14, RUBY); [w.ring(c + UP * (288 + 22 * j), UP, (37, 30)[j], 21, 26, (9, 7)[j], RUBY) for j in range(2)]
    w.part = "arm of the shepherd"; w.rod([c + s * 58 + UP * 218, c + s * 104 + UP * 196, c + s * 118 + UP * 226 + f * 14], 21, 21, 36, W.BLUE); w.rod([c - s * 58 + UP * 218, c - s * 102 + UP * 178, c - s * 110 + UP * 138 + f * 12], 21, 21, 36, W.BLUE); w.part = "crook"; e = c + s * 124 + f * 18; w.rod([e + UP * 8, e + UP * 330], 13, 13, 40, GOLD); w.rod([e + UP * 330, e + UP * 366 + s * 16, e + UP * 378 + s * 46, e + UP * 360 + s * 72, e + UP * 332 + s * 74], 13, 13, 28, GOLD); w.part = "lamp of the shepherd"; e = c - s * 112 + f * 14 + UP * 92; w.ring(e + UP * 24, UP, 20, 10, 16, 7, GOLD); w.plate(e, f, UP, (17, 17, 32), RUBY); w.ring(e - UP * 24, UP, 24, 12, 16, 8, GOLD)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "counter"; [w.plate(p + X * (-96 + 48 * i) + Z * 74 + UP * (22 + 40 * j), Z, UP, (46, 14, 38), GOLD if (i + j) % 2 else JADE) for i in range(5) for j in range(3)]; [w.plate(p + X * (-108 + 54 * i) + Z * 60 + UP * 130, UP, X, (62, 13, 52), RUBY) for i in range(5)]
    w.part = "fleece of the shopkeeper"; b = p - Z * 34
    for j in range(6):
        r = (66, 72, 72, 64, 54, 40)[j]; n = (12, 13, 13, 12, 10, 8)[j]
        for i in range(n): a = math.tau * (i + 0.5 * (j % 2)) / n; o = X * math.cos(a) + Z * math.sin(a); w.plate(b + o * r + UP * (22 + 37 * j), W.unit(o + UP * 0.2), UP, (math.tau * r / n * 0.88, 26 + 8 * (i % 2), 34), W.BLUE)
    h = b + UP * 254 + Z * 16; w.part = "head of the shopkeeper"; [w.ring(h + UP * (-6 + 29 * j) + Z * 6, UP, (30, 31)[j], 28, 26, 8, RUBY) for j in range(2)]; w.part = "wool on her head"; [w.plate(h + X * 22 * i + UP * (50 - 5 * i * i) + Z * 8, UP, X, (38, 26, 21), W.BLUE) for i in (-1, 0, 1)]; w.part = "ear of the shopkeeper"; [w.rod([h + X * 40 * v + UP * 24, h + X * 82 * v + UP * 10], 20, 12, 36, RUBY) for v in (-1, 1)]; w.part = "spectacles of the shopkeeper"; [w.ring(h + X * 17 * v + UP * 22 + Z * 54, Z, 13, 9, 6, 8, GOLD) for v in (-1, 1)]; [w.plate(h + X * 17 * v + UP * 22 + Z * 54, Z, UP, (9, 7, 11), W.BLUE) for v in (-1, 1)]
    w.part = "knitting of the shopkeeper"; m = p + Z * 46 + UP * 176; [w.plate(m + X * (-26 + 26 * i) + UP * (12 - 24 * j), Z, UP, (24, 10, 22), JADE if j % 2 == 0 else GOLD) for i in range(3) for j in range(2)]; w.part = "needle of the shopkeeper"; [w.rod([m + X * 6 * v + UP * 26, m + X * 78 * v + UP * 58], 8, 8, 34, GOLD) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "basket"; [w.ring(q + UP * (12 + 21 * j), UP, (42, 48, 52)[j], 20, 12, (11, 12, 13)[j], GOLD if j % 2 == 0 else W.BLUE) for j in range(3)]; w.part = "small ball of wool"; [(w.ring(q + X * x + Z * z + UP * 76, UP, 13, 26, 16, 6, t), w.plate(q + X * x + Z * z + UP * 94, UP, X, (18, 8, 18), t)) for x, z, t in ((-26, 8, RUBY), (26, 10, JADE), (0, -22, RUBY))]
    w.part = "floor of the shop cave"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 7 == 0 else GOLD if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    ball(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "needle in the wool", "strand of wool", "side of the wool", "crook", "lamp of the shepherd", "hat of the shepherd", "head of the shepherd", "arm of the shepherd", "coat of the shepherd", "boot of the shepherd", "spectacles of the shopkeeper", "needle of the shopkeeper", "knitting of the shopkeeper", "ear of the shopkeeper", "wool on her head", "head of the shopkeeper", "fleece of the shopkeeper", "counter", "small ball of wool", "basket", "button on a cardigan", "hanger", "cardigan on a hanger", "rail in the shop", "rock of the shop cave", "floor of the shop cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Stitches", "cytoplasm": ("Mitten", "clumps"), "sky": "Foothills"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
