"""A valley with a very young giant sitting in it, holding still."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "firstdayasamountain"
SEED = 5623
NAME = "It Is His First Day as a Mountain"
DESCRIPTION = "The core is his head. His father is the one on the left with the snow on, and his grandmother is the pass. They have told him that it is mostly about not fidgeting. He has got trees already, and a railway wants to go round by his elbow, and there is a goat standing on his nose. It tickles. He has been up since the ice went. A party of six is coming up him on a rope, singing, with a flag, and the man at the front has just said that this rock is quite warm. His father has not moved for nine thousand years, but he has just now, very slightly, with one eyebrow, and it was taken for thunder. It meant well done. He will be all right in a thousand years or so. Everybody finds the first afternoon the longest, and nobody has ever told him that his grandmother still talks in her sleep."
ORIGIN = {
    "maker": "the young giant",
    "today": "who has been told not to fidget",
    "needs": "the head of a young giant made of rock with his cheeks puffed out and his eyes crossed, a goat on his nose, fir trees for hair, a father who is a mountain with a snow cap and a beard, a grandmother who is a pass with a road over her, six climbers on a rope with a flag, a small train on a viaduct, clouds and meadows",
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


def fir(w, c, k, t=JADE):
    w.part = "fir tree"; w.rod([c, c + UP * 30 * k], 11 * k, 11 * k, 28 * k, GOLD, normal=X)
    for m in range(4): w.ring(c + UP * (34 + 22 * m) * k, UP, (28 - 6.5 * m) * k, 20 * k, 13 * k, 7 - m, t)


def goat(w, c, f, k):
    f = W.unit(np.array(f, float)); s = np.cross(UP, f); w.part = "goat on his nose"
    for a in (-1, 1):
        for b in (-1, 1): w.rod([c + (f * 30 * a + s * 14 * b) * k, c + (f * 30 * a + s * 14 * b + UP * 46) * k], 9 * k, 9 * k, 22 * k, JADE, normal=f)
    for m in range(4): w.ring(c + (f * (30 - 20 * m) + UP * 66) * k, f, 24 * k, 19 * k, 14, 9, JADE)
    w.rod([c + (f * 38 + UP * 78) * k, c + (f * 56 + UP * 108) * k], 20 * k, 18 * k, 34 * k, JADE, normal=s); w.ring(c + (f * 68 + UP * 116) * k, f, 15 * k, 32 * k, 12, 8, JADE); w.plate(c + (f * 78 + UP * 94) * k, f, UP, (8 * k, 9, 22 * k), W.BLUE)
    for b in (-1, 1): w.rod([c + (f * 56 + s * 8 * b + UP * 130) * k, c + (f * 40 + s * 14 * b + UP * 156) * k, c + (f * 16 + s * 18 * b + UP * 160) * k], 8 * k, 8, 20 * k, W.BLUE, normal=s)


def giant(w):
    w.part = "eye of the giant"
    for e in (-1, 1):
        disc(w, 0.33 * e - 0.055 * e, 0.17, ((30, 26, JADE), (10, 26, RUBY)), 526); disc(w, 0.33 * e, 0.20, ((84, 28, W.BLUE), (56, 28, W.BLUE)), 508); w.part = "eyebrow of the giant"
        for q in range(9): d = F(0.33 * e + 0.055 * (q - 4), 0.46 - 0.10 * ((q - 4) / 4) ** 2 - 0.02 * (q - 4) * e); w.plate(d * 522, d, W.unit(UP + X * 0.3 * (q - 4) / 4), (24, 26, 50), RUBY)
        w.part = "eye of the giant"
    w.part = "nose of the giant"
    for m in range(5): c = np.array([0, 30.0 - 26 * m, 520 + 23 * m]); w.ring(c, W.unit(Z * 0.8 + UP * 0.5), 40 + 7 * m, 28, 24, 11 + m, GOLD)
    for e in (-1, 1): w.ring(np.array([44.0 * e, -92, 600.0]), W.unit(Z + X * 0.4 * e), 26, 30, 20, 9, GOLD)
    goat(w, np.array([0.0, -20.0, 640.0]), (-0.9, 0, 0.45), 1.05)
    w.part = "cheek of the giant"
    for e in (-1, 1):
        for r, l in ((104, 508), (76, 520), (46, 530), (16, 536)): d = F(0.56 * e, -0.27); w.ring(d * l, d, r, 24, 29, max(6, r // 6), GOLD if r > 80 else RUBY)
    w.part = "mouth of the giant"; lay(w, [(0.15 * t, -0.41 + 0.03 * math.cos(9 * t)) for t in np.linspace(-1, 1, 9)], 32, RUBY, 512)
    w.part = "ear of the giant"
    for e in (-1, 1):
        for m in range(3): c = np.array([(512.0 + 8 * m) * e, 40, 40.0]); w.ring(c, W.unit(X * e + Z * 0.7), 82 - 27 * m, 30, 26, 14 - 3 * m, GOLD if m < 2 else RUBY)
    r = np.random.default_rng(5)
    for q, d in enumerate(W.fibonacci(260)):
        if d[1] > 0.74: fir(w, d * 500, 1.15 + 0.5 * r.uniform(0, 1), JADE if q % 4 else GOLD)
    w.part = "rock of the giant"; shell(w, lambda d: JADE if d[1] > 0.72 else W.BLUE if (int(math.degrees(math.atan2(d[0], d[2])) // 14) + int(d[1] * 9)) % 7 else GOLD, 22, 486, 76)
    w.part = "shoulder of the giant"
    for m in range(8):
        R = 470 + 66 * m; y = -432 - 20 * m; n = int(2 * math.pi * R / 96)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a), 0, math.sin(a)]); c = d * R + UP * (y + 14 * math.sin(4 * a + m))
            if np.linalg.norm(c) < 1040: w.plate(c, W.unit(UP + d * 0.35 + r.normal(0, 0.05, 3)), d, (68, 16, 92), JADE if (q + m) % 4 else W.BLUE)


def family(w):
    for x, z, name, cap in ((735.0, 10.0, "father", 5), (-735.0, -20.0, "grandmother", 0)):
        o = np.array([x, 0, z]); f = W.unit(np.array([-x * 0.62, 0, 760.0])); s = np.cross(UP, f); H = 9 if cap else 7; h = o + UP * (70 if cap else -90) + f * 176; w.part = "face of the " + name
        for e in (-1, 1):
            w.ring(h + s * 58 * e + UP * 30, f, 34, 22, 20, 11, W.BLUE); w.plate(h + s * 58 * e + UP * 30 + f * 6, f, UP, (24, 18, 24 if cap else 9), RUBY); w.plate(h + s * 62 * e + UP * (92 if e == 1 or not cap else 72) + f * 14, f, W.unit(s - UP * 0.25 * e), (26, 24, 84), W.BLUE if cap else GOLD)
        for m in range(3): w.ring(h - UP * (6 + 22 * m) + f * (12 + 10 * m), f, 18 + 6 * m, 24, 16, 8, GOLD)
        for q in range(-2, 3): w.plate(h - UP * (92 + 4 * abs(q) * (-1 if not cap else 1)) + s * 26 * q + f * 12, f, s, (17, 18, 24), RUBY)
        if cap:
            w.part = "beard of the father"
            for q in range(-4, 5): w.rod([h - UP * 118 + s * 27 * q + f * 22, h - UP * (190 + 6 * (4 - abs(q))) + s * 27 * q + f * 34, h - UP * (250 + 24 * (4 - abs(q))) + s * 22 * q + f * 26], 24, 18, 58, W.BLUE, normal=f)
        w.part = name
        for m in range(H):
            y = -560 + 104 * m; R = (212 - 15 * m) if cap else (205 - 13 * m); n = max(6, int(2 * math.pi * R / 84))
            for q in range(n):
                a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a), 0, math.sin(a)]); c = o + d * R + UP * y
                if np.linalg.norm(c) < 1035: w.plate(c, W.unit(d + UP * 0.28), UP, (2 * math.pi * R / n - 4, 18, 104), W.BLUE if m >= H - 3 and cap else (JADE if m < 2 else GOLD if (q + m) % 3 else RUBY))
        if not cap:
            w.part = "road over the grandmother"
            for q in range(46):
                t = q / 45; a = 2.6 * 2 * math.pi * t; m2 = 6.4 * t; R = 205 - 13 * m2 + 26; c = o + np.array([math.cos(a), 0, math.sin(a)]) * R + UP * (-540 + 104 * m2); w.plate(c, UP, np.array([-math.sin(a), 0.1, math.cos(a)]), (34, 11, 46), W.BLUE)
    w.part = "cloud"; r = np.random.default_rng(2)
    for x, y, z, k in ((560.0, 420.0, 280.0, 1.0), (-600.0, 390.0, 240.0, 1.1), (-250.0, 700.0, -480.0, 1.2), (330.0, 760.0, -300.0, 1.0)):
        for q in range(5): orb(w, np.array([x + 58 * (q - 2) * k, y + 12 * (q % 2), z]), (46 - 9 * abs(q - 2)) * k, 15, W.BLUE, 10)


def party(w):
    w.part = "flag of the climbers"; A = np.array([-520.0, -480.0, 640.0]); B = np.array([-250.0, -170.0, 640.0]); r = np.random.default_rng(1); T = []
    P = [np.array([-700.0, -480, 380]), np.array([-620.0, -465, 500]), np.array([-510.0, -450, 610]), np.array([-385.0, -420, 690]), np.array([-250.0, -375, 730]), np.array([-120.0, -335, 745])]
    for q, p in enumerate(P):
        d = W.unit((P[min(q + 1, 5)] - P[max(0, q - 1)]) * np.array([1, 0, 1])); k = 0.62; h = p + UP * 96; f, s, u = look(w, h, d * 0.45 + Z * 0.8, k, (GOLD, W.BLUE)[q % 2], JADE, "o"); w.part = "hat of a climber"; w.ring(h + u * 24, u, 34, 9, 17, 11, (RUBY, JADE)[q % 2]); w.ring(h + u * 38, u, 18, 20, 13, 8, (RUBY, JADE)[q % 2])
        w.part = "climber"; coat(w, h, k, 3, (JADE, RUBY)[q % 2], (34, 44, 46), W.BLUE); g = arm(w, h, s, 1 if s @ d > 0 else -1, f, k, (90, -60, 20), (110, 10 if q == 0 else -80, 40), (JADE, RUBY)[q % 2]); arm(w, h, s, -1 if s @ d > 0 else 1, f, k, (90, -90, 10), (90, -140, 30), (JADE, RUBY)[q % 2]); T.append(p + UP * 50 + f * 46)
        if q == 0:
            w.part = "flag of the climbers"; w.rod([g - UP * 60, g + UP * 130], 9, 9, 44, GOLD, normal=f)
            for m in range(4): w.plate(g + UP * (104 + 6 * math.sin(m * 1.4)) - s * (22 + 28 * m) * (1 if s @ d > 0 else -1), f, UP, (27, 9, 50), RUBY if m % 2 else W.BLUE)
        w.part = "ledge for the climbers"; w.plate(p - UP * 12, UP, d, (90, 20, 128), GOLD); w.plate(p - UP * 40, UP, d, (64, 32, 96), JADE)
    w.part = "rope of the climbers"
    for x, y in zip(T, T[1:]): w.rod([x + (y - x) * t - UP * 34 * math.sin(math.pi * t) for t in np.linspace(0.12, 0.88, 6)], 8, 8, 24, W.BLUE, normal=Z)
    w.part = "arch of the viaduct"; V = [np.array([math.cos(a) * 850, -120, math.sin(a) * 850]) for a in np.linspace(0.36, 1.16, 7)]
    for q, (x, y) in enumerate(zip(V, V[1:])):
        d = W.unit(y - x); n = np.cross(d, UP); c = (x + y) / 2; L = np.linalg.norm(y - x)
        for m in range(2, 4): w.plate(x + UP * (-555 + 66 * m), d, UP, (52, 26, 63), W.BLUE)
        for m in range(5): a = math.pi * (m + 0.5) / 5; w.plate(c + d * math.cos(a) * L * 0.40 + UP * (-300 + math.sin(a) * L * 0.34), W.unit(d * math.cos(a) + UP * math.sin(a)), n, (30, 16, 52), GOLD)
        w.plate(c - UP * 238, UP, d, (62, 18, L - 4), W.BLUE)
    w.part = "small train"
    for q in range(5):
        a = 0.42 + 0.127 * q; o = np.array([math.cos(a) * 850, -326, math.sin(a) * 850]); d = np.array([-math.sin(a), 0, math.cos(a)]); n = np.array([math.cos(a), 0, math.sin(a)]); t = RUBY if q == 4 else JADE
        for e in (-1, 1): w.plate(o + UP * 26 + n * 23 * e, n * e, d, (46, 9, 92), t); [w.ring(o - UP * 6 + n * 25 * e + d * 26 * i, n, 9, 9, 9, 7, GOLD) for i in (-1, 1)]; [w.plate(o + UP * 32 + n * 29 * e + d * 26 * i, n * e, UP, (18, 8, 20), W.BLUE) for i in (-1, 0, 1)]
        w.plate(o + UP * 55, UP, d, (54, 9, 96), GOLD); w.plate(o + UP * 26 + d * 46, d, UP, (36, 9, 46), t)
        if q == 4:
            w.ring(o + UP * 80 + d * 24, UP, 10, 40, 9, 7, GOLD); w.part = "smoke of the train"; [orb(w, o + UP * (128 + 38 * m) - d * (10 + 34 * m), 17 + 6 * m, 9, W.BLUE, 8) for m in range(4)]; w.part = "small train"
    w.part = "meadow"; ground(w, lambda m, q: (JADE, JADE, GOLD, RUBY)[(q * 5 + m * 3) % 4], 104.0, GROUND - 30)


def build(w):
    giant(w)
    party(w)
    family(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the giant", "eyebrow of the giant", "goat on his nose", "nose of the giant", "cheek of the giant", "mouth of the giant", "ear of the giant", "fir tree", "rock of the giant", "hat of a climber", "climber", "flag of the climbers", "rope of the climbers", "ledge for the climbers", "small train", "smoke of the train", "arch of the viaduct", "face of the father", "beard of the father", "father", "face of the grandmother", "road over the grandmother", "grandmother", "cloud", "shoulder of the giant", "meadow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Sittinggiant", "cytoplasm": ("Pip", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
