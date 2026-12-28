"""The room at the back of a bathroom mirror, at twenty five past seven."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "halfpastsevenshave"
SEED = 5664
NAME = "He Is Early and Nobody Is Ready"
DESCRIPTION = "The core is him. He comes at half past seven for a shave, and this is the back of the mirror. There is a man in here who does him. He has done him for forty years. He does the chin, and he does the yawn, and he does it all the other way round, and he has never been thanked, because nobody has ever noticed. This morning he had just sat down. He has got a cup of tea in the wrong hand. The dog in here does the dog. He gets barked at, and he has to bark back at exactly the same time, and he does not mean any of it. They get the evenings off. And if you come down for a glass of water when it is quite dark, and you go by without looking, there is only a chair there, and somebody's slippers."
ORIGIN = {
    "maker": "the man in the bathroom",
    "today": "who is five minutes early",
    "needs": "a man's face with soap on one half, a razor, tufts of hair and a striped collar inside a great oval mirror frame with carving, another man with the same face in a dressing gown with a cup of tea and a towel, a dog, shelves of bottles, hats on pegs, a sign that says TIXE, small mirrors with dressing gowns waiting beside them, a clock, slippers, a chair and a floor of tiles",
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


def him(w):
    w.part = "eye of him"; [disc(w, 0.32 * e, 0.17, ((62, 26, W.BLUE), (37, 25, JADE), (14, 25, RUBY)), 512) for e in (-1, 1)]; w.part = "eyelid of him"; [w.plate(F(0.32 * e + 0.056 * i, 0.315 - 0.007 * i * i) * 524, F(0.32 * e, 0.31), W.unit(X - UP * 0.13 * i), (23, 22, 28), GOLD) for i in range(-3, 4) for e in (-1, 1)]; w.part = "eyebrow of him"; [w.plate(F(e * (0.17 + 0.07 * t), 0.44 + 0.022 * math.sin(t * 0.85) + (0.05 if e > 0 else 0)) * 522, F(0.32 * e, 0.44), W.unit(X * e + UP * (0.3 - 0.16 * t)), (24, 19, 35), RUBY) for t in range(5) for e in (-1, 1)]
    w.part = "nose of him"; [w.plate(F(0, 0.08 - 0.10 * j) * (530 + 9 * j), F(0, 0), UP, (46 + 9 * j, 30 + 5 * j, 47), GOLD) for j in range(3)]; [w.ring(F(0.085 * e, -0.15) * 540, F(0.085 * e, -0.15), 20, 24, 18, 9, GOLD) for e in (-1, 1)]; w.part = "mouth of him"; [w.plate(F(0.05 * q, -0.345 + (0.012 if q > 0 else -0.004) * abs(q)) * 524, F(0.05 * q, -0.34), W.unit(X + UP * 0.1 * (q > 0)), (19, 20, 24), RUBY) for q in range(-4, 5)]
    w.part = "soap"; r = np.random.default_rng(3)
    for x, y in [(i * 0.105 + 0.05 * (j % 2), -0.22 - j * 0.105) for i in range(-1, 8) for j in range(6)]:
        if x < 0.0 or abs(y + 0.34) < 0.075 and x < 0.26 or (x - 0.05) ** 2 + (y + 0.25) ** 2 > 0.66 or y > -0.30 and x < 0.30: continue
        d = F(x, y); w.ring(d * 522, W.unit(d + r.normal(size=3) * 0.12), 24, 25, 25, 9, W.BLUE)
    w.part = "bristle"; [w.plate(F(x, y) * 508, F(x, y), W.unit(UP + X * 0.4 * math.sin(i * 2)), (6, 12, 20), RUBY) for i, (x, y) in enumerate((-0.09 - 0.115 * (q % 6), -0.47 - 0.085 * (q // 6) + 0.02 * math.sin(q)) for q in range(24)) if x * x + (y + 0.2) ** 2 < 0.5]
    w.part = "ear of him"; [w.ring(np.array([e * (522 + 8 * m), 10.0, 40.0 + 12 * m]), W.unit(np.array([e * 0.7, 0, 0.7])), 66 - 25 * m, 24, 25, 16 - 5 * m, GOLD) for e in (-1, 1) for m in range(2)]
    w.part = "tuft of hair"; [[w.rod([v * 505, v * 575 + X * 16 * math.sin(q * 2.0 + j), v * 625 + X * 46 * math.sin(q * 2.0 + j)], 30, 19, 44, RUBY, normal=Z) for j in range(3) for v in (W.unit(np.array([0.115 * q, 1.0, -0.22 + 0.22 * j])),)] for q in range(-5, 6)]
    w.part = "striped collar"; [w.ring(UP * (-452 - 34 * m), UP, 340 + 62 * m, 31, 26, 42 + 6 * m, RUBY if m % 2 else W.BLUE) for m in range(4)]; w.part = "face of him"; shell(w, lambda d: RUBY if d[1] > 0.72 else GOLD, 25, 482.0, 60)
    w.part = "razor"; o = np.array([-405.0, -178.0, 500.0]); d = W.unit(np.array([-0.62, -0.46, 0.42])); s = W.unit(np.cross(d, Z)); w.rod([o, o + d * 210], 24, 20, 44, JADE, normal=Z); [w.plate(o - d * 14 + s * 30 * i, Z, s, (24, 26, 28), W.BLUE) for i in (-1.5, -0.5, 0.5, 1.5)]


def frame(w):
    w.part = "frame of the mirror"
    for q in range(66): a = 2 * math.pi * q / 66; d = np.array([math.cos(a) * 655, math.sin(a) * 740 + 60, -40.0]); t = W.unit(np.array([-math.sin(a) * 655, math.cos(a) * 740, 0])); o = np.array([t[1], -t[0], 0]); (w.plate(d, Z, t, (52, 44, 63), GOLD if q % 2 else RUBY) if d[1] > -520 else None); w.part = "carving on the frame"; (w.ring(d + o * 47 + Z * 10, Z, 22, 20, 17, 9, W.BLUE if q % 4 else GOLD) if q % 2 == 0 and d[1] > -400 else None); w.part = "frame of the mirror"


def folk(w):
    k = 1.42; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.36, 0.20, 0.91), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "hair of the other man"; [w.plate(h + (u * (62 + 5 * (q % 2)) + s * 17 * q + f * (14 - 26 * j)) * k, W.unit(f * 0.3 + s * 0.2 * q + u * 0.3), W.unit(u + s * 0.25 * q), (22, 14, 38), RUBY) for q in range(-3, 4) for j in (0, 1)]; w.part = "collar of the dressing gown"; [w.plate(h - UP * (106 + 40 * m) + g0 * (84 + 11 * m) + s * e * (58 - 13 * m), g0, W.unit(UP - s * 0.35 * e), (32, 13, 40), GOLD) for e in (-1, 1) for m in range(4)]
    w.part = "other man"; coat(w, h, k, 7, RUBY, (42, 62, 70, 74, 78, 82, 88), W.BLUE); g = arm(w, h, s, 1, f, k, (112, -120, 26), (66, -112, 112), RUBY); q_ = arm(w, h, s, -1, f, k, (112, -126, 20), (102, -196, 60), RUBY); w.part = "cup of tea"; c = g + UP * 30; w.ring(c - UP * 14, UP, 30, 8, 34, 11, W.BLUE); [w.ring(c + UP * (8 + 20 * m), UP, 21 + 4 * m, 19, 9, 9, W.BLUE if m else JADE) for m in range(2)]; w.part = "towel"; [w.plate(q_ + f * 16 - UP * (6 + 36 * j) + s * 24 * (i - 0.5), f, UP, (23, 13, 34), W.BLUE if j % 3 else JADE) for i in (0, 1) for j in range(5)]
    h = np.array([356.0, -225.0, 655.0]); f = W.unit(np.array([-0.36, 0.28, 0.89])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the dog"; [(w.ring(h + f * 78 + s * 35 * e + u * 22, f, 21, 15, 17, 11, W.BLUE), w.plate(h + f * 87 + s * (35 * e - 4) + u * 26, f, u, (14, 12, 16), RUBY)) for e in (-1, 1)]; [w.plate(h + f * 84 + s * 36 * e + u * 52, f, W.unit(s * e - u * 0.45), (11, 13, 38), RUBY) for e in (-1, 1)]; w.part = "nose of the dog"; [w.ring(h + f * (76 + 20 * m) - u * 24, f, (46, 42, 32)[m], 20, 25, (15, 14, 11)[m], W.BLUE) for m in range(3)]; [w.plate(h + f * 132 + s * 14 * e - u * 6, f, s, (26, 20, 26), RUBY) for e in (-1, 1)]; [w.plate(h + f * (122 - 1.2 * q * q) + s * 11 * q - u * (46 + 1.0 * q * q), f, W.unit(s - u * 0.2 * q), (8, 11, 13), RUBY) for q in range(-3, 4)]
    w.part = "ear of the dog"; [[w.plate(h + s * e * (84 + 9 * m) + u * (40 - 33 * m) + f * 14, W.unit(s * e + f * 0.5), W.unit(-u + s * 0.2 * e), (46 - 4 * m, 15, 32), RUBY) for m in range(4)] for e in (-1, 1)]; w.part = "dog"; orb(w, h, 74, 36, JADE, 15); w.part = "collar of the dog"; w.ring(h - UP * 84, UP, 64, 20, 18, 14, GOLD); w.ring(h - UP * 108 + g0 * 74, g0, 13, 12, 13, 8, W.BLUE); w.part = "dog"; [w.ring(h - UP * (112 + 31 * m) - g0 * 14 * m, UP, (72, 82, 90, 98, 106, 108, 100)[m], 28, 19, (16, 18, 20, 21, 23, 23, 21)[m], W.BLUE if m in (2, 3) else JADE) for m in range(7)]; [w.rod([h - UP * 200 + s * 38 * e + g0 * 58, h - UP * 340 + s * 42 * e + g0 * 74], 32, 32, 40, JADE, normal=g0) for e in (-1, 1)]


def backroom(w):
    for q, p, n in back(905.0, 11, 0.88, 2.12):
        s = np.cross(UP, n); g = q % 3
        if g == 0:
            for r in range(4):
                y = -440 + 165 * r; w.part = "shelf of bottles"; w.plate(p + UP * y, UP, s, (70, 14, 190), GOLD); w.part = "bottle"
                for i in range(-2, 3): t = (JADE, RUBY, W.BLUE)[(i + r + q) % 3]; [w.ring(p + UP * (y + 21 + 27 * m) + s * 37 * i, UP, 15 if m < 2 else 8, 25, 8, 7 if m < 2 else 5, t if m < 2 else W.BLUE if t != W.BLUE else GOLD) for m in range(2 + (i + r) % 2)]
        else:
            w.part = "small mirror"; o = p + UP * (60 if g == 1 else 20); [w.plate(o + s * 82 * math.cos(a) + UP * 128 * math.sin(a), n, W.unit(-s * 82 * math.sin(a) + UP * 128 * math.cos(a)), (24, 26, 36), GOLD if g == 1 else RUBY) for a in 2 * math.pi * np.arange(17) / 17]; [w.plate(o + s * 38 * i + UP * 44 * j, n, UP, (34, 9, 40), W.BLUE if (i + j) % 2 else JADE) for i in (-1, 0, 1) for j in (-2, -1, 0, 1, 2) if abs(i) * 1.0 + abs(j) < 3]
            w.part = "dressing gown on a peg"; c = p + s * 118 + UP * -160; [w.plate(c + UP * (40 - 58 * j) + s * (20 + 4 * j) * i + n * 12, n, UP, (19 + 4 * j, 24, 55), (JADE, W.BLUE)[(i + 1) % 2] if g == 1 else (RUBY, GOLD)[(i + 1) % 2]) for i in (-1, 0, 1) for j in range(5)]; w.part = "hat on a peg"; [w.ring(c + UP * (112 + 17 * m) + n * 16, UP, (44, 27, 24)[m], 15, (22, 15, 14)[m], (13, 9, 8)[m], RUBY if g == 1 else JADE) for m in range(3)]
    b = np.array([745.0, 345.0, 210.0]); n = W.unit(np.array([-0.5, -0.05, 0.86])); s = np.cross(UP, n); w.part = "letter on the sign"; write_(w, "TIXE", b + n * 16, n, UP, 11, 9, W.BLUE); w.part = "sign"; [w.plate(b + s * 58 * i + UP * 52 * j, n, UP, (54, 12, 49), RUBY) for i in range(-2, 3) for j in (-1, 0, 1)]
    c = np.array([-760.0, 330.0, 200.0]); n = W.unit(np.array([0.5, -0.05, 0.86])); s = W.unit(np.cross(UP, n)); w.part = "clock"; w.ring(c, n, 88, 24, 22, 25, JADE); [w.plate(c + (UP * math.cos(a) + s * math.sin(a)) * 64, n, UP * math.cos(a) + s * math.sin(a), (8, 10, 17), W.BLUE) for a in 2 * math.pi * np.arange(12) / 12]; [w.plate(c + n * 8 + (UP * math.cos(a) + s * math.sin(a)) * L * 0.55, n, UP * math.cos(a) + s * math.sin(a), (10, 9, L), GOLD) for a, L in ((math.radians(222), 34), (math.radians(150), 48))]
    c = np.array([0.0, -500.0, 740.0]); w.part = "empty chair"; [w.plate(c + X * 40 * i + Z * 40 * j, UP, X, (37, 17, 37), RUBY) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [w.rod([c + np.array([52.0 * a, -10.0, 50.0 * b]), c + np.array([52.0 * a, -84.0, 50.0 * b])], 15, 15, 32, GOLD, normal=Z) for a in (-1, 1) for b in (-1, 1)]; w.part = "slipper"; [(w.plate(np.array([x, GROUND + 20, 860.0]), UP, Z, (36, 13, 74), JADE), w.ring(np.array([x, GROUND + 36, 880.0]), Z, 13, 34, 11, 7, JADE)) for x in (-32.0, 32.0)]
    w.part = "tile"; [w.plate(np.array([86.0 * i, GROUND, 86.0 * j]), UP, X, (81, 14, 81), W.BLUE if (i + j) % 2 else JADE if i % 2 else RUBY) for i in range(-11, 12) for j in range(-11, 12) if math.hypot(86 * i, 86 * j) < 830]


def build(w):
    him(w)
    folk(w)
    frame(w)
    backroom(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of him", "eyelid of him", "eyebrow of him", "nose of him", "mouth of him", "soap", "bristle", "ear of him", "tuft of hair", "razor", "striped collar", "face of him", "carving on the frame", "frame of the mirror", "hair of the other man", "collar of the dressing gown", "cup of tea", "towel", "other man", "eye of the dog", "nose of the dog", "ear of the dog", "collar of the dog", "dog", "letter on the sign", "sign", "clock", "bottle", "shelf of bottles", "small mirror", "dressing gown on a peg", "hat on a peg", "slipper", "empty chair", "tile")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Crazing", "cytoplasm": ("Teacup", "streams"), "sky": "Allatsea"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
