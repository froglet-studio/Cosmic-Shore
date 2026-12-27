"""Half way down what was Barrow Hill, at about a quarter to four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "hillsatup"
SEED = 5579
NAME = "The Hill Has Sat Up"
DESCRIPTION = "It was a very nice place for it. There was a view, and no wasps, and the ground was so warm that Father took his shoes off. They had got as far as the scones. Then the dog began to growl at the grass. There was a sort of a yawn, and everything that was level stopped being level, and they went down all of the front, quite slowly, on the cloth, with the tea still in the pot. They have come to rest on the left knee. The core is the face. It has got some trees in its eyebrows, and it has been asleep since before there were any roads. It does not seem to be cross. It is looking at the scone. Mother has always said that if there is one thing you can do in any situation, it is to offer somebody something. She has asked if it would like jam. Everybody is waiting to find out what it does about jam."
ORIGIN = {
    "maker": "the hill",
    "today": "who has been asleep since before there were any roads",
    "needs": "a round face of grass with two eyes, a nose of rock, a wide mouth, trees for hair and eyebrows and moss on its cheeks, big shoulders and arms in fields of three colours with hedges, two knees like hills, a farm house and a church on the shoulders, sheep, a check cloth that has slid, a family in hats with a tea pot, cups and scones, a dog and a basket",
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
def tree(w, c, u, k, t):
    u = W.unit(np.array(u, float)); w.part = "tree"; w.rod([c, c + u * 34 * k], 14 * k, 14, 34 * k, GOLD, normal=W.unit(np.cross(u, X + Z * 0.1)))
    for m in range(3):
        w.ring(c + u * (50 + 30 * m) * k, u, (30, 38, 22)[m] * k, 27 * k, 20, (8, 9, 6)[m], t)


def face_of_the_hill(w):
    w.part = "eye of the hill"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.17, 0.92])); n = W.unit(d + UP * -0.1); c = d * 508; w.ring(c, n, 74, 26, 22, 18, W.BLUE); w.ring(c + n * 4, n, 40, 20, 24, 11, GOLD); w.plate(c + n * 10 + X * 6 - UP * 6, n, UP, (44, 13, 44), RUBY); w.part = "lid of the eye"
        for q in range(7):
            a = 0.35 + 0.41 * q; r = X * math.cos(a) + UP * math.sin(a); w.plate(c + r * 100 + n * 12, n, np.array([-math.sin(a), math.cos(a), 0]), (24, 28, 44), JADE)
        w.part = "eye of the hill"
    w.part = "eyebrow of trees"
    for e in (-1, 1):
        for q in range(4):
            a = (0.17 + 0.125 * q) * e; v = 0.50 + 0.05 * math.sin(math.pi * q / 3); d = np.array([math.sin(a) * math.cos(v), math.sin(v), math.cos(a) * math.cos(v)]); tree(w, d * 500, d + UP * 0.9, 0.85, JADE if q % 2 else GOLD)
    w.part = "nose of rock"
    for m in range(5):
        w.ring(np.array([0.0, 62 - 38 * m, 494 + 13 * m]), W.unit(Z * 0.4 + UP * 0.92), 24 + 11 * m, 34, 22, 8 + m, GOLD if m % 2 else W.BLUE)
    w.part = "mouth of the hill"
    for q in range(13):
        a = -0.50 + q * 0.0833; v = -0.44 + 0.62 * a * a; d = np.array([math.sin(a) * math.cos(v), math.sin(v), math.cos(a) * math.cos(v)]); w.plate(d * 502, d, UP, (39, 22, 34), RUBY)
    w.part = "cheek with moss"
    for e in (-1, 1):
        for q in range(7):
            b = 1.047 * q; a, v = (0.62 + 0.075 * math.cos(b) * (q > 0)) * e, -0.20 + 0.075 * math.sin(b) * (q > 0); d = np.array([math.sin(a) * math.cos(v), math.sin(v), math.cos(a) * math.cos(v)]); w.plate(d * 498, d, UP, (35, 14, 35), RUBY)
    w.part = "face of the hill"
    for m in range(12):
        v = -1.3 + 0.236 * m; R = 480 * math.cos(v); n = max(8, int(2 * math.pi * R / 112))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 478, d, np.array([-math.sin(a), 0, math.cos(a)]), (106, 16, 2 * math.pi * R / n - 6), W.BLUE if (m * 3 + q) % 4 == 0 else GOLD if (m * 3 + q) % 13 == 0 else JADE)
    r = np.random.default_rng(6)
    for i in range(34):
        y = 0.72 + 0.27 * (i + 0.5) / 34; a = 2.39996 * i; d = np.array([math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)]); tree(w, d * 498, d + UP * 0.5, 1.0 + 0.5 * r.random(), JADE if i % 3 else RUBY)


def field(w, c, R, tall, name, cols, low=-0.35, step=88):
    """A round hill with a patch of colours, seen from outside."""
    w.part = name
    for m in range(9):
        v = low + (1.45 - low) * (m + 0.5) / 9; r = R * math.cos(v); n = max(4, int(2 * math.pi * r / step))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); p = c + d * np.array([R, R * tall, R])
            if 560 < np.linalg.norm(p) < 1060:
                N = W.unit(d / np.array([1, tall, 1])); k = (int(6 * (a / 6.284)) + m // 3) % len(cols); w.plate(p, N, np.array([-math.sin(a), 0, math.cos(a)]), (1.62 * R * tall / 9 + 12, 15, 2 * math.pi * r / n - 6), cols[k])


def person(w, h, f, k, coat, hat, low=4):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "family with the picnic"
    for e in (-1, 1):
        w.plate(h + (f * 47 + s * 17 * e + u * 8) * k, f, u, (13 * k, 10, 15 * k), RUBY)
    orb(w, h, 44 * k, 16, GOLD, 10)
    for m in range(low):
        w.ring(h - UP * (62 + 36 * m) * k, UP, (44, 58, 64, 72, 78)[m] * k, 33 * k, 15, 12, coat if m % 2 == 0 else W.BLUE if coat != W.BLUE else JADE)
    if hat is not None:
        w.ring(h + UP * 40 * k, UP, 74 * k, 10, 36 * k, 13, hat); w.ring(h + UP * 60 * k, UP, 40 * k, 28 * k, 15, 10, hat)
    return s


def picnic(w):
    K = np.array([420.0, -520.0, 560.0]); N = np.array([-0.10, 0.93, 0.36]); N = W.unit(N); s = W.unit(np.cross(N, Z)); s = s if s[0] > 0 else -s; g = np.cross(s, N); g = g if g[2] > 0 else -g; c0 = np.array([330.0, -352.0, 610.0]); w.part = "check cloth"
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.plate(c0 + s * 50 * i + g * 50 * j + N * (-7 * abs(i) * 0.6), N, s, (48, 10, 48), RUBY if (i + j) % 2 else W.BLUE)
    F = (-0.75, 0.62, -0.1); a = person(w, np.array([255.0, -190.0, 560.0]), (-0.6, 0.75, -0.3), 0.92, GOLD, W.BLUE); w.part = "scone"; p = np.array([120.0, -190.0, 590.0]); w.rod([np.array([205.0, -246.0, 580.0]), np.array([165.0, -232.0, 588.0]), np.array([130.0, -212.0, 590.0])], 20, 18, 40, GOLD, normal=UP)
    for m in range(3):
        w.ring(p + UP * (18 * m), UP, (24, 26, 22)[m], 17, 19, 8, (GOLD, RUBY, W.BLUE)[m])
    person(w, np.array([450.0, -170.0, 560.0]), (-0.7, 0.6, -0.1), 1.0, JADE, GOLD); person(w, np.array([555.0, -250.0, 630.0]), (-0.7, 0.6, -0.1), 0.72, RUBY, None, 3); w.part = "tea pot"; p = c0 + N * 40 + g * 58 - s * 20; orb(w, p, 27, 12, W.BLUE, 9); w.rod([p + s * -30, p - s * 52 + N * 12, p - s * 64 + N * 32], 13, 12, 26, W.BLUE, normal=g); w.ring(p + s * 40, g, 16, 9, 9, 8, W.BLUE); w.ring(p + N * 34, N, 9, 12, 8, 6, GOLD); w.part = "basket"; p = c0 + N * 34 + g * 64 + s * 100
    for m in range(2):
        w.ring(p + N * (26 * m - 12), N, 38 + 5 * m, 25, 12, 12, GOLD)
    w.rod([p + s * 42 * math.cos(v) + N * (18 + 52 * math.sin(v)) for v in np.linspace(0, math.pi, 7)], 12, 9, 28, GOLD, normal=g); w.part = "dog"; p = np.array([135.0, -385.0, 690.0]); d = W.unit(np.array([-0.3, 0.62, -0.7])); w.ring(p, UP, 26, 30, 16, 9, W.BLUE); w.ring(p + UP * 32, UP, 24, 30, 15, 9, W.BLUE); orb(w, p + UP * 78, 25, 11, W.BLUE, 9); w.rod([p + UP * 82 + d * 26, p + UP * 82 + d * 56], 19, 17, 28, W.BLUE, normal=X)
    for e in (-1, 1):
        w.plate(p + UP * 104 + X * 24 * e, Z, W.unit(UP + X * 0.4 * e), (18, 10, 32), RUBY)
    w.rod([p - UP * 12 + Z * 30, p + Z * 58 + UP * 12, p + Z * 66 + UP * 42], 11, 11, 32, RUBY, normal=X)


def body(w):
    picnic(w); field(w, np.array([420.0, -590.0, 520.0]), 250.0, 0.92, "knee of the hill", (JADE, GOLD, JADE, W.BLUE)); field(w, np.array([-450.0, -560.0, 500.0]), 260.0, 0.95, "knee of the hill", (JADE, W.BLUE, GOLD, JADE)); w.part = "arm of the hill"
    for e in (-1, 1):
        P = W.resample([np.array(p, float) for p in ((700 * e, -80, -160), (880 * e, -190, 40), (870 * e, -330, 260), (700 * e, -420, 430))], 62); P = P[0] if isinstance(P, tuple) else P
        for m, p in enumerate(P):
            d = W.unit(P[min(m + 1, len(P) - 1)] - P[max(m - 1, 0)]); w.ring(p, d, 118 - 2.4 * m, 57, 18, 13, (JADE, JADE, RUBY, JADE, JADE, GOLD)[m % 6])
        w.part = "finger of the hill"; H = np.array([600.0 * e, -400.0, 520.0])
        for q in range(4):
            a = H + np.array([(46 - 44 * q) * e, 10 - 8 * q, 40.0 + 10 * q]); w.rod([a, a + np.array([-30 * e, 6, 62]), a + np.array([-40 * e, -40, 112])], 40, 38, 58, JADE if q % 2 else W.BLUE, normal=UP)
        w.part = "arm of the hill"
    for e in (-1, 1):
        field(w, np.array([680.0 * e, -120.0, -330.0]), 300.0, 0.85, "shoulder of the hill", (JADE, GOLD, W.BLUE) if e > 0 else (JADE, RUBY, W.BLUE), low=-0.6)
    w.part = "church on the shoulder"; c = np.array([-700.0, 158.0, -250.0])
    for m in range(4):
        w.ring(c + UP * (40 * m), UP, 44, 38, 15, 8, W.BLUE)
    for m in range(4):
        w.ring(c + UP * (160 + 34 * m), UP, 40 - 11 * m, 32, 12, 8 - m, RUBY)
    w.rod([c + X * 100 * 0 + Z * 70 + UP * 24, c + Z * 170 + UP * 14], 86, 70, 52, W.BLUE, normal=UP); w.part = "farm house"; c = np.array([700.0, 158.0, -230.0]); w.rod([c - X * 70, c, c + X * 70], 84, 70, 68, W.BLUE, normal=UP)
    for e in (-1, 1):
        for i in (-1, 0, 1):
            w.plate(c + X * 72 * i + UP * 64 + Z * 26 * e, W.unit(UP + Z * 0.8 * e), X, (62, 13, 68), RUBY)
    for i in (-1, 1):
        w.plate(c + X * 40 * i + Z * 42, Z, UP, (24, 9, 28), GOLD)
    w.ring(c + X * 60 + UP * 112, UP, 14, 40, 11, 6, GOLD); w.part = "sheep"
    for q, (x, y, z) in enumerate(((560, 118, -140), (820, 70, -120), (-560, 122, -150), (-840, 60, -130), (-330, -334, 600), (-470, -300, 560), (-560, -340, 640))):
        p = np.array([float(x), float(y), float(z)]); k = 1.0 if z < 0 else 0.8; w.ring(p + UP * 26 * k, X, 22 * k, 44 * k, 17, 8, W.BLUE); w.ring(p + UP * 30 * k + X * 34 * k, X, 11 * k, 20 * k, 10, 6, RUBY)
        for i in (-1, 1):
            w.plate(p + X * 14 * i * k + UP * -6 * k, Z, UP, (9, 9, 20 * k), RUBY)
    for x, y, z in ((-300, -330, 520), (-600, -330, 480), (560, -420, 660), (900, 40, -300), (-900, 40, -300)):
        tree(w, np.array([float(x), float(y), float(z)]), UP, 1.1, JADE)


def build(w):
    face_of_the_hill(w)
    body(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tree", "eye of the hill", "lid of the eye", "eyebrow of trees", "nose of rock", "mouth of the hill", "cheek with moss", "face of the hill", "check cloth", "family with the picnic", "scone", "tea pot", "basket", "dog", "knee of the hill", "arm of the hill", "finger of the hill", "shoulder of the hill", "church on the shoulder", "farm house", "sheep")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Pines", "cytoplasm": ("Petal", "clumps"), "sky": "Foothills"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
