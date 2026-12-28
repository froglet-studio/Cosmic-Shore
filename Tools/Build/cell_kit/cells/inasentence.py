"""The final, under the big cabbage leaf, with everybody's mother there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "inasentence"
SEED = 5668
NAME = "Would You Use It in a Sentence"
DESCRIPTION = "The core is the head of the smallest one in the final. There were forty of them on Tuesday. He has got past marrow, and he has got past parallel, and he had a bad moment with rhubarb. The owl has turned over the card and it says chrysalis. He has asked if it could be used in a sentence. The owl has thought about it, and has said that everybody here is going to be in one before very long. He has begun with C R I S, and then he looked at his mother. She is looking at her feet, which takes her some time. The beetle has his hand over the bell. The two who got this one right last year are up at the back, and they have gone very quiet, and nobody likes to ask them how they feel about it."
ORIGIN = {
    "maker": "the smallest caterpillar in the final",
    "today": "who has just said a letter that he would like back",
    "needs": "a caterpillar with worried eyes, feelers and a round body going off behind him, the letters he has said, an owl with spectacles and a card, a beetle with a bow tie and a brass bell, a row of caterpillars on a twig, two of them hung up in their cases, a silver cup, a great cabbage leaf with holes eaten in it, and the soil",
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


def speller(w):
    w.part = "eye of the speller"; [disc(w, 0.27 * e, 0.12, ((92, 30, W.BLUE), (62, 30, W.BLUE), (32, 26, RUBY)), 514) for e in (-1, 1)]; [w.plate(F(0.27 * e - 0.02, 0.08) * 522, F(0.27 * e, 0.10), UP, (22, 14, 26), GOLD) for e in (-1, 1)]; w.part = "eyebrow of the speller"; [lay(w, [(0.13 * e, 0.44), (0.27 * e, 0.42), (0.42 * e, 0.32)], 24, RUBY, 514) for e in (-1, 1)]
    w.part = "mouth of the speller"; lay(w, [(-0.26, -0.32), (-0.17, -0.27), (-0.08, -0.33), (0.0, -0.27), (0.08, -0.33), (0.17, -0.27), (0.26, -0.32)], 22, RUBY, 514); w.part = "cheek of the speller"; [disc(w, 0.55 * e, -0.16, ((44, 14, GOLD), (28, 14, GOLD)), 512) for e in (-1, 1)]
    w.part = "feeler of the speller"
    for e in (-1, 1): P = [np.array([e * (150 + 34 * i + 5 * i * i), 465.0 + 52 * i - 7 * i * i, 200.0 + 10 * i]) for i in range(6)]; w.rod(P, 26, 26, 36, RUBY, normal=Z); orb(w, P[-1] + X * e * 34, 46, 22, GOLD, 13)
    w.part = "body of the speller"
    for i in range(7): a = 0.75 + 0.23 * i; c = np.array([(740 - 8 * i) * math.sin(a), -330.0 + 150 * abs(math.sin(i * 0.9)), -(740 - 8 * i) * math.cos(a) * 0.9]) if False else np.array([-560.0 + 60 * i * 0, 0, 0])
    for i in range(9): x = 560 - 140 * i; c = np.array([x * 1.0, -250.0 + 330 * math.sin(math.pi * i / 8), -math.sqrt(max(0, 790 ** 2 - x * x)) * 0.86]); ax = W.unit(np.array([1.0, -0.9 * math.cos(math.pi * i / 8), 0.6 * x / 790])); [w.ring(c + ax * 40 * v, ax, 122 - 22 * abs(v), 38, 26, 20, (JADE, GOLD, JADE)[v + 1]) for v in (-1, 0, 1)]
    w.part = "speller"; shell(w, lambda d: GOLD if d[1] < -0.62 else JADE, 25, 482.0, 60)
    w.part = "letter he has said"; c = np.array([0.0, -455.0, 640.0]); n = W.unit(np.array([0, 0.55, 0.84])); u = W.unit(np.cross(n, X)); u = u if u[1] > 0 else -u; write_(w, "CRIS", c + n * 20, n, u, 17, 15, GOLD); w.part = "slate"; [w.plate(c + X * 62 * i + u * 62 * j, n, X, (58, 12, 58), W.BLUE if abs(i) == 4 or abs(j) == 1 and False else RUBY) for i in range(-3, 4) for j in (-1, 0, 1)]


def judges(w):
    h = np.array([355.0, -170.0, 660.0]); f = W.unit(np.array([-0.36, 0.17, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "spectacles of the owl"; [(w.ring(h + f * 88 + s * 48 * e + u * 14, f, 45, 13, 12, 18, GOLD), w.ring(h + f * 84 + s * 48 * e + u * 14, f, 27, 13, 19, 12, W.BLUE), w.ring(h + f * 90 + s * 46 * e + u * 10, f, 11, 11, 13, 7, RUBY)) for e in (-1, 1)]; w.part = "beak of the owl"; [w.ring(h + f * (92 + 18 * m) - u * (26 + 15 * m), W.unit(f - u * 0.8), 20 - 6 * m, 22, 14, 8 - m, GOLD) for m in range(3)]
    w.part = "tuft of the owl"; [[w.plate(h + u * (74 + 24 * m) + s * e * (56 + 12 * m) + f * 10, W.unit(f), W.unit(u + s * e * 0.45), (34 - 9 * m, 24, 28), RUBY) for m in range(3)] for e in (-1, 1)]; w.part = "owl"; orb(w, h, 84, 40, RUBY, 15); [w.ring(h - UP * (94 + 34 * m) - g0 * 8 * m, UP, (92, 110, 122, 126, 122, 108, 82)[m], 31, 22, (20, 23, 25, 26, 25, 22, 17)[m], W.BLUE if m % 2 else RUBY) for m in range(7)]
    w.part = "wing of the owl"; [[w.rod([h - UP * (110 + 34 * i) + s * e * (134 + 6 * i) + g0 * 30, h - UP * (150 + 38 * i) + s * e * (142 + 4 * i) - g0 * 50, h - UP * (210 + 36 * i) + s * e * 122 - g0 * 126], 30, 14, 48, GOLD if i % 2 else RUBY, normal=s) for i in range(4)] for e in (-1, 1)]; w.part = "card of the owl"; c = h - UP * 150 + g0 * 164 + s * 34; [w.plate(c + s * 42 * i + UP * 40 * j, g0, s, (37, 10, 39), W.BLUE) for i in (-1, 0, 1) for j in (0, 1)]; [w.plate(c + g0 * 10 + s * (16 * i) + UP * (20 + 9 * (i % 2)), g0, UP, (7, 8, 18), RUBY) for i in range(-3, 4)]
    h = np.array([-355.0, -205.0, 660.0]); f = W.unit(np.array([0.36, 0.2, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the beetle"; [(w.ring(h + f * 64 + s * 40 * e + u * 20, f, 25, 16, 17, 12, W.BLUE), w.plate(h + f * 74 + s * 38 * e + u * 20, f, u, (14, 13, 18), RUBY)) for e in (-1, 1)]; w.part = "jaw of the beetle"; [[w.plate(h + f * (74 + 17 * m) - u * (22 + 5 * m) + s * e * (30 - 6 * m * m), W.unit(u), W.unit(f - s * e * 0.35 * m), (14, 15, 22), GOLD) for m in range(3)] for e in (-1, 1)]
    w.part = "horn of the beetle"; w.rod([h + u * 60 + f * 20, h + u * 118 + f * 44, h + u * 162 + f * 92], 27, 27, 36, GOLD, normal=s); [w.rod([h + u * 162 + f * 92, h + u * 196 + f * 96 + s * e * 38], 21, 21, 28, GOLD, normal=f) for e in (-1, 1)]; w.part = "beetle"; orb(w, h, 68, 32, JADE, 15); w.part = "bow tie"; c = h - UP * 82 + g0 * 66; [w.plate(c + s * e * (17 + 20 * m), g0, UP, (19, 15, 24 + 20 * m), RUBY) for e in (-1, 1) for m in range(2)]; w.ring(c + g0 * 6, g0, 9, 13, 9, 6, GOLD)
    w.part = "back of the beetle"; [w.ring(h - UP * (96 + 34 * m) - g0 * 20, UP, (92, 118, 132, 134, 124, 96)[m], 31, 24, (19, 24, 26, 26, 24, 19)[m], W.BLUE if m == 2 else JADE) for m in range(6)]; w.part = "arm of the beetle"; hand = h - UP * 118 + g0 * 176 - s * 18; w.rod([h - UP * 122 - s * 116 + g0 * 50, h - UP * 134 - s * 100 + g0 * 126, hand], 22, 22, 36, JADE, normal=UP); w.rod([h - UP * 190 + s * 126 + g0 * 50, h - UP * 210 + s * 110 + g0 * 116], 22, 22, 36, JADE, normal=UP)
    w.part = "brass bell"; c = hand - UP * 74 + g0 * 8; [w.ring(c + UP * (-14 + 21 * m), UP, (54, 42, 24)[m], 20, 14 if m < 2 else 30, (16, 13, 8)[m], GOLD) for m in range(3)]; w.ring(c + UP * 52, UP, 9, 14, 9, 6, RUBY)


def patch(w):
    w.part = "twig"; [w.rod([np.array([e * 480.0, 505.0, -110.0]), np.array([e * 700.0, 452.0, -60.0]), np.array([e * 900.0, 330.0, 30.0])], 26, 26, 52, GOLD, normal=Z) for e in (-1, 1)]
    w.part = "case of the ones who got it right"
    for e, x in ((-1, 640.0), (1, 640.0)): c = np.array([e * x, 432.0, -76.0]); w.rod([c + UP * 36, c + UP * 4], 9, 9, 28, W.BLUE, normal=Z); [w.ring(c - UP * (14 + 32 * m), W.unit(UP + X * 0.12 * math.sin(m)), (18, 40, 56, 62, 60, 54, 46, 34, 18)[m], 30, 17, (7, 12, 15, 17, 16, 15, 13, 11, 7)[m], GOLD if m in (3, 5) else W.BLUE) for m in range(9)]; [w.plate(c - UP * 124 + X * 20 * v + Z * 66, Z, W.unit(X + UP * 0.35 * v), (7, 9, 22), RUBY) for v in (-1, 1)]
    w.part = "caterpillar who is out"
    for q, (x, z) in enumerate(((-810.0, 60.0), (-690.0, 210.0), (690.0, 210.0), (810.0, 60.0))):
        t = (RUBY, JADE, GOLD, JADE)[q]; b = np.array([x, -540.0, z]); g = W.unit(np.array([-x * 0.5, 0, 700.0])); r = np.cross(UP, g)
        for m in range(6): p = b + UP * (30 + 48 * m) + r * 16 * math.sin(m * 1.3 + q); w.ring(p, W.unit(UP + r * 0.2 * math.cos(m * 1.3 + q)), 50 - 3 * abs(m - 2), 38, 17, 14, t if m % 2 else W.BLUE)
        c = b + UP * 345; orb(w, c, 50, 24, t, 13); w.part = "eye of a caterpillar who is out"; [w.ring(c + g * 53 + r * 21 * e + UP * 12, g, 13, 12, 12, 8, W.BLUE if t != W.BLUE else RUBY) for e in (-1, 1)]; [w.rod([c + UP * 48 + r * 16 * e, c + UP * 92 + r * 34 * e], 8, 8, 25, RUBY, normal=g) for e in (-1, 1)]; w.part = "caterpillar who is out"
    c = np.array([0.0, -540.0, 860.0]); w.part = "silver cup"; [w.ring(c + UP * y, UP, R, 20, 12, n_, W.BLUE) for y, R, n_ in ((-20, 38, 12), (4, 12, 6), (26, 18, 7), (48, 36, 11), (70, 44, 13))]; [w.plate(c + X * e * (58 + 0) + UP * 58, Z, UP, (12, 11, 34), W.BLUE) for e in (-1, 1)]
    w.part = "leaf with holes in it"
    for q, p, n in back(930.0, 34, 0.90, 2.10):
        for j in range(12):
            P = W.unit(p) * (930 * math.cos(0.5 * (j / 11.0) ** 2)) + UP * (-460 + 92 * j); hole = min(math.hypot((q - a) * 1.0, (j - b) * 1.1) for a, b in ((4, 8), (29, 7), (9, 4), (25, 3), (17, 10)))
            if np.linalg.norm(P) < 1020 and hole > 1.7: w.part = "leaf with holes in it"; w.plate(P, n, UP, (86, 12, 84), W.BLUE if q in (16, 17) or (q + j) % 8 == 0 or (q - j) % 8 == 1 else JADE if (q + 2 * j) % 5 not in (0, 2) else GOLD if (q + 2 * j) % 5 == 0 else W.BLUE)
    w.part = "soil"; ground(w, lambda m, q: RUBY if (q + m) % 2 else GOLD if q % 3 else W.BLUE)


def build(w):
    speller(w)
    judges(w)
    patch(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the speller", "eyebrow of the speller", "mouth of the speller", "cheek of the speller", "feeler of the speller", "speller", "letter he has said", "slate", "spectacles of the owl", "beak of the owl", "tuft of the owl", "card of the owl", "owl", "wing of the owl", "eye of the beetle", "jaw of the beetle", "horn of the beetle", "bow tie", "beetle", "back of the beetle", "brass bell", "arm of the beetle", "case of the ones who got it right", "twig", "body of the speller", "eye of a caterpillar who is out", "caterpillar who is out", "silver cup", "leaf with holes in it", "soil")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Ivy", "cytoplasm": ("Leaf", "rings"), "sky": "Leafcarriers"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
