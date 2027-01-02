"""A tailor's shop at the end of an ice age."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "coatletout"
SEED = 5654
NAME = "They Have Got a Village in It"
DESCRIPTION = "The core is her head. She is having her coat let out. She has had it since before the ice, and it was her grandmother's, and it has never been to a tailor. He has got pins, and he has got a good long tape, and he thought that he would start with the lining. That was when the mayor came out. There are moths in it. They have been there for so long that they have got a village, and a school, and a clock, and a street that they are proud of, and the mayor has brought a paper with nine hundred names on it. She had no idea. She has gone quite pink. She has said that she will just hold everything in, and it is a very nice coat as it is, and is there a pub."
ORIGIN = {
    "maker": "her head",
    "today": "which has had no idea at all",
    "needs": "a mammoth with a high domed head, two long curling tusks, a trunk, small ears and rows of shaggy hair with lit windows in it, a small tailor with a tape measure and pins, a moth mayor with a chain and a rolled paper, moth houses with chimneys, a sewing machine, a tailor's dummy, rolls of cloth on shelves, reels of cotton, buttons and a rug",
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


def mammoth(w):
    w.part = "eye of the mammoth"; [disc(w, 0.42 * e, 0.10, ((50, 24, W.BLUE), (28, 23, JADE), (10, 21, RUBY)), 514) for e in (-1, 1)]; [w.plate(F(0.42 * e + 0.05 * i, 0.235 - 0.008 * i * i) * 524, F(0.42 * e, 0.23), W.unit(X - UP * 0.12 * i), (18, 20, 25), RUBY) for i in range(-3, 4) for e in (-1, 1)]; w.part = "cheek of the mammoth"; [disc(w, 0.60 * e, -0.12, ((34, 18, RUBY), (15, 17, RUBY)), 512) for e in (-1, 1)]
    w.part = "trunk"; P = [F(0, -0.06) * 520, F(0, -0.30) * 566, F(0.02, -0.55) * 610, np.array([20.0, -440.0, 560.0]), np.array([60.0, -480.0, 660.0]), np.array([130.0, -440.0, 730.0]), np.array([168.0, -350.0, 745.0])]
    k_ = 0
    for a, b in zip(P, P[1:]):
        n = max(2, int(np.linalg.norm(b - a) / 38)); d = W.unit(b - a)
        for i in range(n): w.ring(a + (b - a) * (i + 0.5) / n, d, max(34, 96 - 4.4 * k_), np.linalg.norm(b - a) / n - 4, 22, max(10, 22 - k_), RUBY if k_ % 3 == 0 else GOLD); k_ += 1
    w.part = "tusk"
    for e in (-1, 1):
        Q_ = [np.array([e * 215.0, -330.0, 400.0]), np.array([e * 330.0, -470.0, 520.0]), np.array([e * 560.0, -470.0, 480.0]), np.array([e * 735.0, -290.0, 380.0]), np.array([e * 770.0, -40.0, 310.0]), np.array([e * 680.0, 150.0, 290.0]), np.array([e * 560.0, 230.0, 300.0])]; T = []
        for i in range(6):
            p0, p1, p2, p3 = Q_[max(0, i - 1)], Q_[i], Q_[i + 1], Q_[min(6, i + 2)]
            for t in np.arange(0, 1, 0.2): T.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        T.append(Q_[6]); [w.ring((a + b) / 2, W.unit(b - a), 45 - 1.25 * i, np.linalg.norm(b - a) - 3, 18, max(6, 12 - i // 5), W.BLUE if i % 6 else GOLD) for i, (a, b) in enumerate(zip(T, T[1:]))]
    w.part = "window in the coat"; r = np.random.default_rng(4)
    for q in range(26): a = r.uniform(0.35, 2.8) if q % 2 else r.uniform(3.5, 5.9); y = r.uniform(-0.5, 0.62); d = np.array([math.sin(a) * math.sqrt(1 - y * y), y, math.cos(a) * math.sqrt(1 - y * y)]); (w.plate(d * 556, d, UP, (30, 26, 36), GOLD) if abs(d[0]) > 0.45 or d[2] < 0 else None)
    w.part = "ear of the mammoth"; [[w.ring(np.array([e * (540 + 8 * m), 40.0 - 4 * m, 150.0 + 12 * m]), W.unit(np.array([e * 0.6, 0, 0.8])), 66 - 27 * m, 18, 27, 16 - 6 * m, RUBY if m else GOLD) for m in range(2)] for e in (-1, 1)]
    w.part = "dome of the mammoth"; [w.ring(np.array([0.0, 408 + 46 * m, 10.0 - 12 * m]), W.unit(UP - Z * 0.06), (322, 290, 244, 184, 112, 42)[m], 43, 28, (36, 33, 28, 22, 14, 6)[m], GOLD if m % 2 else RUBY) for m in range(6)]; w.part = "tuft on the dome"; [w.plate(np.array([26.0 * i, 716 - 3 * i * i, 10.0 * (i % 2)]), Z, W.unit(UP + X * 0.16 * i), (24, 14, 84), GOLD) for i in range(-4, 5)]
    w.part = "hair of the mammoth"
    for q, d in enumerate(W.fibonacci(620)):
        if d[1] > 0.76 or (d[2] > 0 and abs(d[0]) < 0.60 and -0.60 < d[1] < 0.42): continue
        g = W.unit(np.cross(np.cross(d, -UP), d) + 0.12 * math.sin(q * 1.9) * np.cross(d, UP)); L = 76 + 24 * math.sin(q * 2.4); w.plate(d * 506 + g * 6, W.unit(d + g * 0.12), g, (32, 15, L), RUBY if q % 4 == 0 else GOLD)
    w.part = "face of the mammoth"; shell(w, lambda d: GOLD if d[2] > 0 and abs(d[0]) < 0.66 and -0.7 < d[1] < 0.5 else None, 24, 482.0, 60)


def people(w):
    k = 1.36; h = np.array([-356.0, -200.0, 655.0]); f, s, u = look(w, h, (0.38, 0.30, 0.87), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "pin in his mouth"; [w.plate(h + (f * 80 - u * 32 + s * 11 * q) * k, u, W.unit(f + s * 0.35 * q), (6, 6, 42), W.BLUE) for q in (-1, 0, 1)]; w.part = "hair of the tailor"; [w.plate(h + (s * e * 58 + u * (22 - 21 * m) - f * 8) * k, W.unit(s * e + f * 0.2), u, (34, 16, 27), W.BLUE) for e in (-1, 1) for m in range(3)]
    w.part = "tape of the tailor"; [w.plate(h - UP * (100 + 34 * m) + g0 * (90 + 9 * min(m, 4)) + s * e * (50 + 2 * m), g0, UP, (22, 10, 31), GOLD if m % 2 else RUBY) for e in (-1, 1) for m in range(7)]; w.part = "tailor"; coat(w, h, k, 6, JADE, (44, 62, 70, 74, 78, 82), W.BLUE); arm(w, h, s, 1, f, k, (110, -118, 26), (72, -128, 106), JADE); g = arm(w, h, s, -1, f, k, (116, -86, 26), (110, -8, 84), JADE); w.part = "pair of scissors"; [w.rod([g + UP * 8 + s * 16 * e, g + UP * 60, g + UP * 160 - s * 14 * e], 15, 9, 40, W.BLUE, normal=f) for e in (-1, 1)]
    h = np.array([354.0, -200.0, 655.0]); f = W.unit(np.array([-0.38, 0.22, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the mayor"; [w.ring(h + f * 58 + s * 36 * e + u * 8, W.unit(f + s * 0.35 * e), 32, 17, 14, 13, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 66 + s * 35 * e + u * 9, W.unit(f + s * 0.35 * e), u, (23, 14, 25), RUBY) for e in (-1, 1)]; w.part = "mouth of the mayor"; [w.plate(h + f * 70 + s * 10 * q - u * (40 + 1.4 * q * q), f, W.unit(s - u * 0.22 * q), (9, 12, 13), RUBY) for q in range(-2, 3)]
    w.part = "hat of the mayor"; [w.ring(h + u * (56 + 12 * m) - f * 6, u, (76, 48)[m], 13, 30, (18, 12)[m], RUBY) for m in range(2)]; [w.ring(h + u * (84 + 27 * m) - f * 6, u, 45, 25, 16, 12, W.BLUE if m == 0 else RUBY) for m in range(3)]; w.part = "feeler of the mayor"
    for e in (-1, 1): P = [h + u * (50 + 26 * m) + s * e * (62 + 15 * m + 3 * m * m) + f * 22 for m in range(5)]; w.rod(P, 10, 10, 30, GOLD, normal=f); [w.plate(p + d * 18, f, d, (8, 8, 27), GOLD) for p in P[1:] for d in (W.unit(s * e * 0.7 - u * 0.7), W.unit(u * 0.8 - s * e * 0.5))]
    w.part = "chain of the mayor"; [w.ring(h - UP * (104 + 78 * math.cos(a)) + s * 66 * math.sin(a) + g0 * (86 + 10 * math.cos(a)), g0, 12, 12, 11, 7, GOLD) for a in np.linspace(-1.35, 1.35, 9)]; w.ring(h - UP * 206 + g0 * 104, g0, 22, 14, 19, 10, GOLD); w.part = "mayor"; orb(w, h, 58, 28, JADE, 13); [w.ring(h - UP * (76 + 30 * m) - g0 * 5 * m, UP, (48, 64, 74, 80, 82, 80, 74, 66, 56)[m], 26, 18, (12, 14, 16, 17, 18, 17, 16, 14, 12)[m], W.BLUE if m % 2 else RUBY) for m in range(9)]
    w.part = "paper with nine hundred names"; c = h - UP * 190 + g0 * 158 - s * 6; [w.plate(c + s * 32 * i - UP * 31 * j + g0 * 7 * math.sin(j * 0.9), g0, UP, (30, 8, 28), W.BLUE) for i in (-1, 0, 1) for j in range(-1, 6)]; w.part = "name on the paper"; [w.plate(c + s * 10 * (-1) ** j - UP * (15.5 * j - 24) + g0 * (13 + 7 * math.sin(j * 0.45)), g0, s, (6, 7, 54), RUBY) for j in range(11)]
    w.part = "wing of the mayor"
    for e in (-1, 1):
        O = h - UP * 118 - g0 * 78; d1 = W.unit(s * e + UP * 0.50 - g0 * 0.25); d2 = W.unit(s * e * 0.8 - UP * 0.70 - g0 * 0.2); nn = W.unit(np.cross(d1, d2))
        for i in range(6):
            v = W.unit(d1 * (1 - i / 5.0) + d2 * (i / 5.0) + s * e * 0.15); L = (240, 236, 210, 180, 196, 190)[i]; [w.plate(O + v * (62 + L * (j + 0.5) / 6), nn, v, (15 + 6.2 * j, 11, L / 6 - 3), (JADE, W.BLUE, JADE, GOLD, W.BLUE, JADE)[j]) for j in range(6)]


def shop(w):
    for q, (x, z, t) in enumerate(((-560, 440, RUBY), (-650, 260, JADE), (580, 440, JADE), (665, 250, W.BLUE), (-770, 60, W.BLUE), (790, 40, RUBY))):
        o = np.array([float(x), GROUND + 26, float(z)]); w.part = "moth house"; [w.plate(o + UP * (24 + 42 * m) + d * 42, d, UP, (80, 13, 39), t) for m in range(2 + q % 2) for d in (X, -X, Z, -Z)]; H = 48 + 42 * (1 + q % 2) + 20; w.part = "roof of the moth house"; [w.plate(o + UP * (H + 12 + 25 * m) + X * e * (38 - 25 * m), W.unit(UP + X * e), W.unit(UP - X * e), (104, 12, 34), GOLD if t != GOLD else RUBY) for m in range(2) for e in (-1, 1)]; w.part = "chimney"; w.rod([o + UP * (H + 20) + X * 30, o + UP * (H + 88) + X * 30], 17, 17, 32, RUBY if t != RUBY else W.BLUE, normal=Z); w.part = "lit window"; [w.plate(o + UP * 46 + Z * 53 + X * 22 * i, Z, UP, (18, 9, 24), GOLD) for i in (-1, 1)]
    c = np.array([-745.0, -330.0, -150.0]); w.part = "sewing machine"; w.plate(c, UP, X, (110, 20, 290), GOLD); [w.ring(c + X * 100 + UP * (30 + 44 * m), UP, 34, 41, 22, 9, RUBY) for m in range(4)]; [w.ring(c + X * (72 - 46 * i) + UP * 178, X, 34, 43, 20, 9, RUBY) for i in range(4)]; w.ring(c + X * 146 + UP * 178, X, 62, 18, 20, 15, W.BLUE); w.rod([c - X * 80 + UP * 146, c - X * 80 + UP * 26], 10, 10, 42, W.BLUE, normal=Z); [w.rod([c + X * 120 * a + Z * 40 * b, c + X * 130 * a + Z * 50 * b - UP * 240], 15, 15, 50, W.BLUE, normal=Z) for a in (-1, 1) for b in (-1, 1)]
    c = np.array([735.0, -560.0, -200.0]); w.part = "tailor's dummy"; w.rod([c, c + UP * 190], 21, 21, 52, GOLD, normal=Z); [w.ring(c + UP * (208 + 38 * m), UP, (66, 72, 62, 56, 72, 86, 82, 46, 24)[m], 35, 19, (16, 17, 15, 14, 17, 20, 19, 12, 7)[m], JADE if m % 3 else W.BLUE) for m in range(9)]
    for q, p, n in back(895.0, 17, 0.92, 2.08):
        s = np.cross(UP, n)
        for r in range(3):
            y = -450 + 150 * r
            if np.linalg.norm(p + UP * (y + 90)) > 1012: continue
            w.part = "shelf"; w.plate(p + UP * y, UP, s, (84, 14, 156), GOLD)
            if (q + r) % 3 < 2: w.part = "roll of cloth"; [w.ring(p + UP * (y + 40 + 0) + s * (46 * i - 46), n, 20, 84, 18, 8, (JADE, RUBY, W.BLUE)[(q + 2 * r + i) % 3]) for i in range(3)]; w.ring(p + UP * (y + 86) - s * 23, n, 20, 84, 18, 8, W.BLUE if r % 2 else JADE)
            else: w.part = "reel of cotton"; [([w.ring(p + UP * (y + 14 + 52 * j) + s * (40 * i - 40), UP, 19, 10, 17, 8, GOLD) for j in (0, 1)], w.ring(p + UP * (y + 40) + s * (40 * i - 40), UP, 13, 38, 12, 6, (RUBY, JADE, W.BLUE)[(i + q) % 3])) for i in range(3)]
    w.part = "button"
    for q, (x, z, R) in enumerate(((-300, 830, 52), (0, 850, 62), (290, 830, 50), (-480, 640, 44), (490, 640, 44))): c = np.array([float(x), GROUND + 30, float(z)]); w.ring(c, UP, R, 17, 22, int(R / 3.4), (JADE, RUBY, W.BLUE)[q % 3]); [w.ring(c + np.array([15 * a, -2.0, 15 * b]), UP, 9, 12, 8, 6, GOLD) for a in (-1, 1) for b in (-1, 1)]
    w.part = "rug"; ground(w, lambda m, q: (JADE, W.BLUE, JADE, RUBY)[m % 4] if q % 5 else W.BLUE)


def build(w):
    mammoth(w)
    people(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the mammoth", "cheek of the mammoth", "trunk", "tusk", "window in the coat", "ear of the mammoth", "dome of the mammoth", "tuft on the dome", "hair of the mammoth", "face of the mammoth", "pin in his mouth", "hair of the tailor", "tape of the tailor", "pair of scissors", "tailor", "eye of the mayor", "mouth of the mayor", "hat of the mayor", "feeler of the mayor", "name on the paper", "paper with nine hundred names", "chain of the mayor", "mayor", "wing of the mayor", "lit window", "moth house", "roof of the moth house", "chimney", "sewing machine", "tailor's dummy", "roll of cloth", "reel of cotton", "shelf", "button", "rug")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Onetallgentleman", "cytoplasm": ("Needles", "braid"), "sky": "Onetoplease"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
