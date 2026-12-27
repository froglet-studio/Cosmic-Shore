"""A sitting of the roots, three feet down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "tophalf"
SEED = 5694
NAME = "There Is Nothing Up There"
DESCRIPTION = "The core is the oldest root, and he is in the chair. They have been looking into it for two hundred years. It is said that there is something above. It is said that it is green, and that it moves about, and that it is a good deal bigger than they are, and that they are only holding on to the end of it. They have had a vote, and there is not. The worm has been up. He went on Thursday, and it was wet, and it was very bright, and something with a beak tried to talk to him. He has brought back a leaf. They have passed it round. It has been found to be a root of an unusual kind. The carrot has not said a word all afternoon. He has got his hat on, and he will not take it off. He has always had a feeling at the top of his head as if there was a draught."
ORIGIN = {
    "maker": "the oldest root",
    "today": "who is in the chair",
    "needs": "a great gnarled root with a face and a wig of fine roots, long roots running out from him to every side, a carrot with his hat pulled down and green leaves going up through the roof, a worm in a scarf holding up a leaf, rows of radishes and turnips and a potato on benches, a crack of daylight in the roof, stones in the earth, a mole's lamp and a little bell",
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


def elder(w):
    for e in (-1, 1): w.part = "eye of the oldest root"; disc(w, 0.29 * e, 0.10, ((58, 26, W.BLUE), (36, 24, W.BLUE), (15, 24, JADE)), 516); w.part = "heavy lid"; lay(w, [(0.14 * e, 0.19), (0.29 * e, 0.24), (0.44 * e, 0.18)], 40, RUBY, 534); w.part = "bushy brow"; [w.plate(F(x * e, 0.36 + 0.03 * math.sin(i * 2)) * 524, F(x * e, 0.36), W.unit(UP * 0.9 + X * e * (0.5 - 0.1 * i)), (30, 20, 62), W.BLUE) for i, x in enumerate((0.12, 0.20, 0.28, 0.36, 0.44, 0.52))]
    w.part = "nose of the oldest root"; d = F(0, -0.06); w.rod([d * 500 + UP * 30, d * 575 - UP * 14, d * 640 - UP * 40, d * 668 - UP * 90], 58, 54, 34, RUBY, normal=X); w.part = "mouth of the oldest root"; lay(w, [(-0.28, -0.45), (-0.12, -0.39), (0.06, -0.41), (0.26, -0.39)], 28, JADE, 516); w.part = "wrinkle"; [lay(w, [(0.50 * e, -0.06), (0.60 * e, -0.16), (0.56 * e, -0.30)], 16, RUBY, 506) for e in (-1, 1)]
    w.part = "wig of fine roots"
    for e in (-1, 1):
        for i in range(5):
            a = 0.50 + 0.30 * i; p = np.array([e * math.sin(a) * 505, 470 * math.cos(a), 150.0]); w.rod([p, p * 1.09 - UP * (60 + 10 * i) + Z * 34, p * 1.12 - UP * (150 + 10 * i) + X * e * 20 + Z * 30], 34, 26, 40, W.BLUE, normal=Z)
    w.part = "oldest root"; shell(w, lambda d: GOLD if math.sin(15 * math.atan2(d[0], d[2] + 0.3) + 3 * d[1]) > -0.55 else RUBY, 25, 482.0, 60); w.part = "long root"
    for i, (a, el) in enumerate(((1.25, 0.10), (-1.25, 0.15), (1.70, 0.45), (-1.75, 0.40), (2.3, 0.05), (-2.3, 0.10), (2.8, 0.45), (-2.7, 0.5), (1.45, -0.42), (-1.45, -0.42))):
        d = np.array([math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)]); q = W.unit(np.cross(d, UP)); L = [d * R + q * 46 * math.sin(k * 1.4 + i) + UP * 34 * math.cos(k * 1.7 + i) for k, R in enumerate((505, 610, 720, 830, 950))]
        for k in range(4): w.rod([L[k], L[k + 1]], 92 - 20 * k, 92 - 20 * k, 52, GOLD if (k + i) % 3 else RUBY, normal=UP)
        for k in (2, 3): [w.rod([L[k], L[k] + d * 46 + q * 62 * v - UP * 16, L[k] + d * 70 + q * 104 * v - UP * 60], 22, 22, 36, W.BLUE, normal=UP) for v in (-1, 1)]


def members(w):
    h = np.array([352.0, -180.0, 655.0]); f = W.unit(np.array([-0.40, 0.12, 0.91])); s = W.unit(np.cross(UP, f)); w.part = "eye of the carrot"; [(w.ring(h + f * 88 + s * 38 * e + UP * 2, W.unit(f + s * 0.3 * e), 27, 16, 18, 12, W.BLUE), w.ring(h + f * 96 + s * 42 * e + UP * 8, W.unit(f + s * 0.3 * e), 9, 14, 12, 7, JADE)) for e in (-1, 1)]; w.part = "mouth of the carrot"; [w.plate(h + f * 88 - UP * 58 + s * 17 * v, f, s, (12, 15, 18), RUBY) for v in (-1, 0, 1)]
    w.part = "carrot"; [w.ring(h - UP * (-40 + 32 * m), UP, (92, 96, 95, 91, 85, 77, 68, 58, 47, 36)[m], 29, 24, (20, 21, 20, 20, 18, 17, 15, 13, 11, 8)[m], W.BLUE if m in (5, 8) else GOLD) for m in range(10)]; w.part = "hat pulled down"; [w.ring(h + UP * (66 + 25 * m), UP, (126, 92, 88, 72)[m], 23, 44 if m == 0 else 24, (26, 20, 19, 16)[m], RUBY if m != 1 else W.BLUE) for m in range(4)]
    w.part = "leaves through the roof"
    for i in range(5):
        a = -0.8 + 0.4 * i; b = h + UP * 152 + X * 26 * (i - 2); P = [b, b + UP * 110 + X * 40 * a, b + UP * 230 + X * 120 * a, b + UP * 330 + X * 230 * a]; w.rod(P, 17, 17, 42, JADE, normal=Z); [w.plate(p + X * 26 * v + UP * 16, Z, W.unit(X * v + UP), (22, 10, 46), JADE) for p in [P[1], (P[1] + P[2]) / 2, P[2], (P[2] + P[3]) / 2, P[3]] for v in (-1, 1)]
    h = np.array([-340.0, -160.0, 655.0]); f = W.unit(np.array([0.38, 0.12, 0.92])); s = W.unit(np.cross(UP, f)); w.part = "eye of the worm"; [(w.ring(h + f * 58 + s * 27 * e + UP * 16, f, 21, 16, 16, 11, W.BLUE), w.ring(h + f * 66 + s * 27 * e + UP * 20, f, 8, 13, 10, 7, JADE)) for e in (-1, 1)]; w.part = "mouth of the worm"; [w.plate(h + f * 60 - UP * (28 - 5 * abs(v)) + s * 15 * v, f, s, (11, 13, 16), JADE) for v in (-1, 0, 1)]; w.part = "worm"; orb(w, h, 60, 29, RUBY, 14); w.part = "scarf of the worm"; [w.ring(h - UP * (72 + 25 * m), UP, 62 + 5 * m, 24, 26, 16, JADE if m else W.BLUE) for m in range(2)]; w.part = "worm"; P = [h - UP * (128 + 30 * m) + X * 26 * math.sin(m * 0.8) for m in range(9)]; [w.ring(p, UP, 58, 27, 22, 14, GOLD if m == 2 else RUBY) for m, p in enumerate(P)]; T = [np.array([-420.0 - 46 * m, GROUND + 52, 610.0 - 62 * m]) for m in range(6)]; [w.ring(p, W.unit(np.array([-46.0, 0, -62.0])), 50 - 5 * m, 60, 22, 13 - m, RUBY if m % 2 else GOLD) for m, p in enumerate(T)]
    c = np.array([-150.0, -262.0, 715.0]); n = W.unit(np.array([0.05, 0.2, 0.97])); u = W.unit(np.array([0.30, 0.92, -0.2])); q = np.cross(n, u); w.part = "vein of the leaf"; w.rod([c - u * 120, c + u * 84], 11, 14, 34, GOLD, normal=n); w.part = "leaf that he brought back"; [w.plate(c + u * (32 * j - 62) + q * v * (8 + W_ / 2), n, W.unit(q * v + u * 0.45), (30, 10, W_), JADE) for j, W_ in enumerate((44, 68, 74, 62, 36)) for v in (-1, 1)]; w.part = "arm of the scarf"; w.rod([h - UP * 86 + X * 58 + f * 20, h - UP * 118 + X * 120 + f * 50, c - u * 118], 26, 14, 34, W.BLUE, normal=f)


def house(w):
    w.part = "bell"; c = np.array([10.0, -480.0, 730.0]); [w.ring(c + UP * 24 * m, UP, (50, 42, 34, 15)[m], 22, 15, (12, 10, 9, 5)[m], GOLD if m < 3 else RUBY) for m in range(4)]
    for i, (a, R, up) in enumerate([(e * x, R, u_) for e in (-1, 1) for x, R, u_ in ((1.08, 690.0, 0), (1.42, 690.0, 0), (1.78, 690.0, 0), (1.15, 880.0, 120), (1.42, 880.0, 120), (1.70, 880.0, 120), (1.98, 880.0, 120))]):
        b = np.array([math.sin(a) * R, GROUND + 44 + up, math.cos(a) * R]); g = W.unit(-b * np.array([1, 0, 1])); q = np.cross(UP, g); k = i % 3; w.part = "bench"; w.plate(b - UP * 8, UP, q, (84, 24, 190 if R < 800 else 206), JADE); w.part = "eye of a member"; [w.ring(b + UP * 78 + g * (58 if k != 2 else 62) + q * 20 * e, g, 12, 14, 12, 7, W.BLUE) for e in (-1, 1)]; w.part = "member"; t = (RUBY, W.BLUE, GOLD)[k]
        [w.ring(b + UP * (24 + 27 * m), UP, ((40, 58, 60, 44, 24), (24, 52, 66, 60, 36), (52, 62, 62, 56, 40))[k][m], 25, 20, 13 if m in (1, 2, 3) else 9, RUBY if k == 1 and m > 2 else t) for m in range(5)]; w.part = "sprout"
        if k != 2: [w.plate(b + UP * 178 + q * 22 * v, g, W.unit(UP + q * 0.5 * v), (18, 9, 56), JADE) for v in (-1, 0, 1)]
    w.part = "daylight"; [w.plate(np.array([-240.0 + 62 * i, 860.0 + 26 * math.sin(i * 1.9), -60.0 + 34 * math.sin(i)]), -UP, X, (44, 14, 60), W.BLUE) for i in range(9)]; w.part = "earth"
    for i, p in enumerate(W.fibonacci(520)):
        if p[2] > 0.52 and p[1] < 0.55 or p[1] < -0.40: continue
        if p[1] > 0.62 and abs(p[2] + 0.05) < 0.16 and abs(p[0]) < 0.45: continue
        r_ = 1035.0; w.plate(p * r_, p, W.unit(np.cross(p, X + 0.01 * UP)), (104, 26, 104), RUBY if i % 4 else (JADE if i % 8 else GOLD)); 
        if i % 11 == 0: w.part = "stone in the earth"; w.plate(p * (r_ - 40), p, W.unit(np.cross(p, UP + 0.02 * X)), (66, 44, 84), W.BLUE); w.part = "earth"
    w.part = "floor of earth"; ground(w, lambda m, q: GOLD if (q + m) % 3 == 0 else W.BLUE if (q + m) % 3 == 1 else JADE if q % 2 else RUBY)


def build(w):
    elder(w)
    members(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the oldest root", "heavy lid", "bushy brow", "nose of the oldest root", "mouth of the oldest root", "wrinkle", "wig of fine roots", "oldest root", "eye of the carrot", "mouth of the carrot", "carrot", "hat pulled down", "leaves through the roof", "eye of the worm", "mouth of the worm", "worm", "scarf of the worm", "vein of the leaf", "leaf that he brought back", "arm of the scarf", "bell", "eye of a member", "member", "sprout", "bench", "long root", "daylight", "stone in the earth", "earth", "floor of earth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Sewers", "cytoplasm": ("Leaf", "braid"), "sky": "Shafts"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
