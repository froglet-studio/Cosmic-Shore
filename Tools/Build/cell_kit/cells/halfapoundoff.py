"""A shop where you can buy lightness, by weight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "halfapoundoff"
SEED = 5688
NAME = "He Has Come In for Half a Pound Off"
DESCRIPTION = "The core is the shopkeeper, and he is tied down. He has four strings and a good knot in each of them. It is a very old family business. They sell it in quarters and halves and in a bag of assorted, and it has to go on the scales upside down. The floor is quite bare. The stock is on the ceiling, and so are the chairs, and so is the cat, who has stopped minding. An elephant has come in. He has thought about it for a long time and he would like half a pound off, please, nothing showy. It is for a pond with ice on it. The snail wanted enough to do the garden path in one go, and she would not be told, and now she is holding on to the edge of the counter with her whole foot. Her hat went at ten past nine."
ORIGIN = {
    "maker": "the shopkeeper",
    "today": "who is tied down at all four corners",
    "needs": "a round shopkeeper with a moustache and a bow tie and strings tied to him, his hat floating off, an elephant holding his purse in his trunk, a snail floating upside down by the counter, scales that hang the wrong way up, a cat with his legs out on the ceiling, floating chairs and jars and parcels, shelves of jars with lids held on by string, a counter and the floorboards with nothing on them",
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


def keeper(w):
    for e in (-1, 1): w.part = "eye of the shopkeeper"; disc(w, 0.27 * e, 0.16, ((66, 25, W.BLUE), (42, 23, W.BLUE), (16, 23, JADE)), 516); w.part = "brow of the shopkeeper"; lay(w, [(0.12 * e, 0.42), (0.28 * e, 0.52), (0.45 * e, 0.42)], 34, RUBY, 518)
    w.part = "nose of the shopkeeper"; d = F(0, 0.0); [w.ring(d * (514 + 25 * m), d, 54 - 12 * m, 26, 24, 16 - 3 * m, RUBY) for m in range(3)]; w.part = "moustache"; [(lay(w, [(0.05 * e, -0.17), (0.22 * e, -0.22), (0.40 * e, -0.17), (0.53 * e, -0.02)], 48, JADE, 522), lay(w, [(0.05 * e, -0.27), (0.20 * e, -0.31), (0.34 * e, -0.28)], 34, JADE, 520)) for e in (-1, 1)]; w.part = "mouth of the shopkeeper"; lay(w, [(-0.14, -0.42), (0.0, -0.46), (0.14, -0.42)], 24, RUBY, 512)
    w.part = "bow tie"; d = F(0, -0.66); s = X; u = np.cross(d, s); [[w.plate(d * 526 + s * e * (38 + 36 * m) + u * v * (9 + 12 * m), d, s, (22 + 16 * m, 18, 33), RUBY if m % 2 else W.BLUE) for m in range(3) for v in (-1, 1)] for e in (-1, 1)]; w.ring(d * 534, d, 20, 24, 24, 9, GOLD)
    w.part = "ear of the shopkeeper"; [[w.ring(np.array([e * (492 + 22 * m), 30.0, 60.0]), X * e, 62 - 13 * m, 21, 24, 16 - 3 * m, GOLD if m else RUBY) for m in range(2)] for e in (-1, 1)]; w.part = "shopkeeper"; shell(w, lambda d: RUBY if d[1] < -0.70 else GOLD, 25, 482.0, 60)
    w.part = "string tied to him"
    for a in (0.80, -0.80, 2.3, -2.3): d = np.array([math.sin(a), 0, math.cos(a)]); w.rod([d * 470 - UP * 232, d * 580 - UP * 390, d * 640 - UP * 560], 17, 17, 34, W.BLUE, normal=np.cross(UP, d)); w.ring(d * 640 - UP * 572, UP, 30, 16, 13, 10, JADE)
    w.part = "hat floating off"; o = np.array([30.0, 700.0, 160.0]); up = W.unit(np.array([0.22, 0.95, 0.1])); [w.ring(o + up * 34 * m, up, 104 if m else 150, 33 if m else 20, 20 if m else 66, 22 if m else 28, RUBY if m == 1 else JADE) for m in range(5)]


def elephant(w):
    h = np.array([350.0, -165.0, 650.0]); f = W.unit(np.array([-0.38, 0.16, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "trunk"; w.rod([h + f * 84 - u * 16, h + f * 116 - u * 46, h + f * 124 - u * 96 + s * 8, h + f * 150 - u * 128 + s * 26], 36, 32, 24, W.BLUE, normal=s); w.part = "purse"; c = h + f * 172 - u * 160 + s * 30; [w.ring(c - UP * (20 - 24 * m), UP, (34, 44, 26)[m], 23, 17, (11, 13, 9)[m], RUBY if m < 2 else GOLD) for m in range(3)]
    w.part = "tusk"; [w.rod([h + f * 74 - u * 44 + s * 42 * e, h + f * 112 - u * 74 + s * 54 * e, h + f * 146 - u * 74 + s * 58 * e], 19, 19, 26, GOLD, normal=u) for e in (-1, 1)]; w.part = "eye of the elephant"; [(w.ring(h + f * 76 + s * 46 * e + u * 30, W.unit(f + s * 0.4 * e), 19, 15, 16, 10, GOLD), w.plate(h + f * 84 + s * 47 * e + u * 28, W.unit(f + s * 0.4 * e), u, (15, 15, 15), RUBY)) for e in (-1, 1)]; w.part = "ear of the elephant"
    for e in (-1, 1):
        n = W.unit(f * 0.9 - s * e * 0.35)
        for q in range(-3, 4):
            a = q * 0.40; d = W.unit(s * e * math.cos(a) + u * math.sin(a) * 1.0); [w.plate(h + s * e * 64 - f * 14 + d * (34 + 37 * m), n, d, ((26, 42, 54)[m], 15, 35), RUBY if m == 1 else JADE) for m in range(3)]
    w.part = "elephant"; orb(w, h, 86, 40, JADE, 16); [w.ring(h - UP * (102 + 33 * m) - g0 * 12 * m, UP, (102, 122, 132, 134, 128)[m], 31, 24, (22, 26, 28, 28, 26)[m], JADE) for m in range(5)]


def snail(w):
    c = np.array([-385.0, -150.0, 640.0]); f = W.unit(np.array([0.35, 0.1, 0.93])); s = W.unit(np.cross(UP, f)); w.part = "shell of the snail"; a = 0.0; R = 118.0
    while R > 14: w.plate(c + UP * 40 + (s * math.cos(a) + UP * math.sin(a)) * R, f, -s * math.sin(a) + UP * math.cos(a), (30, 62 * R / 118 + 16, 30), RUBY if int(a / 0.9) % 2 else GOLD); a += 31 / R; R -= 31 / R * 5.4
    w.part = "snail"; P = [c + UP * 175 + s * 92, c + UP * 186 + s * 10, c + UP * 170 - s * 80, c + UP * 110 - s * 146, c + UP * 20 - s * 164, c - UP * 60 - s * 150]; w.rod(P, 58, 40, 34, JADE, normal=f); h = c - UP * 112 - s * 138 + f * 6; w.part = "eye of the snail"; [(w.rod([h + s * 20 * e - UP * 34, h + s * 34 * e - UP * 70 + f * 20], 14, 14, 24, JADE, normal=f), w.ring(h + s * 38 * e - UP * 96 + f * 26, f, 23, 15, 15, 12, W.BLUE), w.ring(h + s * 38 * e - UP * 96 + f * 34, f, 8, 14, 11, 7, RUBY)) for e in (-1, 1)]; w.part = "mouth of the snail"; w.ring(h + f * 48 + UP * 4, f, 13, 14, 11, 8, RUBY); w.part = "snail"; orb(w, h, 45, 21, JADE, 14)


def shop(w):
    w.part = "word on the counter"; n = W.unit(np.array([0, 0.36, 0.93])); c = np.array([0.0, -400.0, 640.0]); u = np.cross(n, X); write_(w, "LIGHTNESS", c + n * 17 + u * 16 - X * 34, n, u, 8.2, 12, GOLD); w.part = "counter"; [w.plate(c + X * 86 * i, n, u, (83, 16, 120), RUBY if i % 2 else JADE) for i in range(-3, 4)]; [w.plate(c + X * 86 * i + UP * 70 - Z * 6, UP, X, (70, 15, 83), W.BLUE) for i in range(-3, 4)]
    w.part = "scales the wrong way up"; o = np.array([-640.0, 40.0, 300.0]); w.rod([o - UP * 470, o - UP * 90], 28, 28, 48, GOLD, normal=Z); w.ring(o - UP * 70, Z, 32, 22, 20, 11, RUBY); [w.rod([o - UP * 70 + X * 36 * e, o - UP * (70 - 18 * e) + X * 120 * e], 18, 18, 40, GOLD, normal=Z) for e in (-1, 1)]; [(w.rod([o - UP * (70 - 18 * e) + X * 122 * e, o + UP * (30 + 18 * e) + X * 122 * e], 9, 9, 40, W.BLUE, normal=Z), [w.ring(o + UP * (40 + 18 * e - 0 * m) + X * 122 * e, UP, 24 + 26 * m, 13, 24, 9 + 7 * m, RUBY) for m in range(2)]) for e in (-1, 1)]
    w.part = "cat on the ceiling"; c = np.array([610.0, 545.0, 250.0]); f = W.unit(np.array([-0.55, -0.62, 0.56])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); [w.ring(c + s * (26 * m - 60), s, (30, 42, 45, 44, 34)[m], 25, 16, (9, 13, 14, 13, 10)[m], RUBY if m % 2 else GOLD) for m in range(5)]; [w.rod([c + s * x + u * v * 34 + f * 24, c + s * x * 1.5 + u * v * 84 + f * 62], 19, 19, 34, GOLD, normal=s) for x in (-52, 40) for v in (-1, 1)]; h = c + s * 98 + f * 12; [w.ring(h + f * 38 + s * 0 + u * 16 * v, f, 11, 13, 12, 7, W.BLUE) for v in (-1, 1)]; orb(w, h, 40, 20, GOLD, 13); [w.plate(h + s * 40 + u * 26 * v, f, W.unit(s + u * 0.4 * v), (24, 13, 30), RUBY) for v in (-1, 1)]; w.rod([c - s * 78, c - s * 130 + u * 20, c - s * 160 + u * 70], 17, 17, 32, RUBY, normal=f)
    w.part = "floating chair"
    for i, (x, y, z) in enumerate(((-560.0, 570.0, 270.0), (-330.0, 720.0, -330.0), (380.0, 740.0, -300.0), (-120.0, 880.0, -100.0), (330.0, 800.0, 170.0))):
        o = np.array([x, y, z]); A = W.unit(np.array([math.sin(i * 2.1), -0.75, math.cos(i * 1.7)])); B = W.unit(np.cross(A, UP)); C = np.cross(A, B); t = (GOLD, JADE, RUBY)[i % 3]; w.plate(o, A, B, (84, 18, 84), t); [w.rod([o + B * 32 * p + C * 32 * q - A * 14, o + B * 36 * p + C * 36 * q - A * 84], 15, 15, 36, W.BLUE, normal=B) for p in (-1, 1) for q in (-1, 1)]; [w.plate(o + C * 38 + A * (30 + 34 * m), C, B, (20, 13, 84), t) for m in range(3)]
    w.part = "floating parcel"; r = np.random.default_rng(8)
    for i, p in enumerate(W.fibonacci(90)):
        if p[1] < 0.30 or abs(p[1]) > 0.97: continue
        c = p * r.uniform(770, 960); a = W.unit(r.normal(size=3)); b = W.unit(np.cross(a, UP)); t = (JADE, RUBY, GOLD)[i % 3]
        if i % 2: w.plate(c, a, b, (44, 34, 58), t); w.plate(c + a * 24, a, b, (10, 9, 60), W.BLUE); w.plate(c + a * 24 + b * 0, a, np.cross(a, b), (10, 9, 16), W.BLUE)
        else: [w.ring(c + a * 20 * m, a, 20, 19, 13, 8, t) for m in range(2)]; w.ring(c + a * 41, a, 13, 14, 20, 7, W.BLUE)
    w.part = "jar on a shelf"
    for q, p, n in back(900.0, 26, 0.92, 2.08):
        s = np.cross(UP, n)
        for j in range(4):
            b = p + UP * (-430 + 190 * j)
            if np.linalg.norm(b + UP * 130) > 1010: continue
            w.part = "jar on a shelf"; t = (JADE, GOLD, RUBY)[(q + 2 * j) % 3]; [w.ring(b + n * 40 + UP * (32 + 32 * m) + s * 0, UP, 38, 30, 14, 11, t) for m in range(3)]; w.part = "lid held on with string"; w.ring(b + n * 40 + UP * 128, UP, 24, 15, 38, 9, W.BLUE); w.part = "shelf"; w.plate(b + n * 34, UP, s, (88, 14, 118), W.BLUE); w.part = "wall behind the jars"; w.plate(b - n * 34 + UP * 92, n, UP, (118, 11, 178), RUBY if (q + j) % 2 else JADE)
    w.part = "bare floorboard"; ground(w, lambda m, q: GOLD if q % 3 == 0 else JADE if (q + m) % 2 else W.BLUE)


def build(w):
    keeper(w)
    elephant(w)
    snail(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the shopkeeper", "brow of the shopkeeper", "nose of the shopkeeper", "moustache", "mouth of the shopkeeper", "bow tie", "ear of the shopkeeper", "shopkeeper", "string tied to him", "hat floating off", "trunk", "purse", "tusk", "eye of the elephant", "ear of the elephant", "elephant", "eye of the snail", "mouth of the snail", "snail", "shell of the snail", "word on the counter", "counter", "scales the wrong way up", "cat on the ceiling", "floating chair", "floating parcel", "jar on a shelf", "lid held on with string", "shelf", "wall behind the jars", "bare floorboard")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Exactchange", "cytoplasm": ("Cleanandjerk", "whorl"), "sky": "Dontreaditout"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
