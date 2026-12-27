"""The annual dinner of a climbing club, at the bottom of the deepest hole that they could find."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "cavetie"
SEED = 6052
NAME = "It Said Black Tie"
DESCRIPTION = "The core is the bow tie. It was on the invitation. It is nine hundred feet down, and there are three wet bits. They have all come on ropes, in their good clothes, with their shoes round their necks. Lady Harcourt did the last pitch in a long frock and gloves, and she never put her handbag down. They have got a table that goes nearly all the way round. They have got candles, and a cloth, and a card in front of every place with your name on it. They sent the soup down in a bucket. It took forty minutes, and it is cold, and nobody has said so, because it might be meant to be. There is a waiter. He is on a rope as well, he is a bit worried about the trifle. And after the cheese somebody always stands up and says a few words. And it is always the same words. He taps his glass, and he looks all round, and he says, ladies and gentlemen, that was very nice, and it is now half past ten. And everybody looks up."
ORIGIN = {
    "maker": "a bow tie",
    "today": "on a very clean shirt",
    "needs": "a great round shirt front with a bow tie and buttons and a black coat with a flower in it, a long table that goes round the cave with a cloth and candles and plates, people in tall hats who sit at it, ropes that come down from the roof with people on them, chandeliers, a waiter seen from behind who holds up a tray with a trifle, a bucket of soup with a ladle, a pair of shoes, a handbag",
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


def shirt(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "bow tie"
    for v in (-1, 1):
        for i in range(5):
            x = 0.115 + 0.098 * i; h = 0.10 + 0.045 * i; m = 1 + round(h * 2 / 0.10)
            for j in range(m): y = 0.30 + h * (2 * (j + 0.5) / m - 1); on(v * x, y, math.pi / 2, (47, 40 + 5 * (i % 2), 2 * h * 508 / m * 0.93), GOLD, 520)
    w.part = "knot of the bow tie"; [on(0, 0.30 + 0.09 * (j - 0.5), 0, (43, 56, 66), RUBY, 532) for j in (0, 1)]
    w.part = "button of the shirt"
    for y in (-0.02, -0.24, -0.46, -0.67): on(0, y, 0, (44, 34, 44), GOLD, 514)
    w.part = "edge of the coat"
    for v in (-1, 1):
        for j in range(13): y = 0.74 - 0.125 * j; x = 0.60 - 0.42 * max(0, (0.50 - y)) / 1.3; (x * x + y * y < 0.95) and on(v * x, y, math.pi / 2 - v * 0.30, (64, 48, 62), RUBY, 522)
    w.part = "flower in the coat"; d = W.unit(np.array([-0.62, 0.05, 0.78])); w.ring(d * 560, d, 24, 24, 26, 8, GOLD); w.ring(d * 574, d, 8, 24, 12, 6, W.BLUE)
    w.part = "coat"; shell(w, lambda d: W.BLUE if d[2] > 0.25 and abs(d[0]) < 0.60 - 0.42 * max(0.0, 0.50 - d[1]) / 1.3 else RUBY, 27, 474.0, 56)


def guest(w, c, o, s, i):
    t = (RUBY, JADE, RUBY, GOLD)[i % 4]; w.part = "guest"; [w.ring(c + UP * (22 + 38 * j), UP, 24 - 3 * j, 37, 18, 8, t) for j in range(2)]; w.part = "shirt of a guest"; w.plate(c + UP * 52 - o * 37, o, UP, (18, 9, 46), W.BLUE); w.part = "head of a guest"; w.ring(c + UP * 100, UP, 13, 30, 15, 7, W.BLUE)
    if i % 3 != 1: w.part = "tall hat"; w.ring(c + UP * 122, UP, 20, 11, 21, 9, t); w.ring(c + UP * 148, UP, 14, 38, 15, 8, t)
    else: w.part = "feather of a guest"; w.plate(c + UP * 138 + s * 8, o, W.unit(UP + 0.3 * s), (16, 8, 44), GOLD)


def dinner(w):
    for k, (r, y, n) in enumerate(((668, GROUND + 20, 26), (760, GROUND + 150, 30))):
        q = round(2 * math.pi * r / 88)
        for i in range(q):
            a = 2 * math.pi * (i + 0.5) / q; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o)
            if o[2] > 0.62: continue
            w.part = "table"; w.plate(o * (r - 74) + UP * (y + 76), UP, s, (84, 16, 2 * math.pi * r / q * 0.84), W.BLUE); w.part = "cloth of the table"; w.plate(o * (r - 124) + UP * (y + 48), o, s, (62, 10, 2 * math.pi * r / q * 0.78), GOLD if i % 2 else W.BLUE); w.part = "plate"; w.ring(o * (r - 62) + UP * (y + 90), UP, 15, 8, 12, 8, W.BLUE)
            if i % 3 == 0: w.part = "candle"; w.plate(o * (r - 98) + UP * (y + 106), o, UP, (11, 11, 40), W.BLUE); w.plate(o * (r - 98) + UP * (y + 140), o, UP, (13, 13, 22), GOLD)
            if k: w.part = "ledge"; w.plate(o * (r + 10) + UP * (y - 14), UP, s, (128, 22, 2 * math.pi * r / q * 0.93), JADE if i % 4 == 0 else W.BLUE)
        for i in range(n):
            a = 0.93 + (2 * math.pi - 1.86) * i / (n - 1); o = np.array([math.sin(a), 0, math.cos(a)]); guest(w, o * (r + 24) + UP * y, o, np.cross(UP, o), i * 5 + k)
    for i in range(11):
        a = 0.90 + (2 * math.pi - 1.80) * i / 10; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); y = -60 + 330 * ((i * 0.618) % 1); c = o * 700 + UP * y; w.part = "rope"; w.rod([o * 700 + UP * (-300), o * 700 + UP * 640], 12, 12, 58, GOLD); w.part = "guest on a rope"; [w.ring(c + o * 40 + UP * (24 + 36 * j), UP, 22 - 3 * j, 35, 17, 8, (RUBY, JADE)[i % 2]) for j in range(2)]; [w.plate(c + o * 40 - UP * 24 + s * 15 * v, o, UP, (18, 18, 56), (RUBY, JADE)[i % 2]) for v in (-1, 1)]; w.part = "head of a guest"; w.ring(c + o * 40 + UP * 98, UP, 12, 28, 15, 7, W.BLUE); w.part = "tall hat"; w.ring(c + o * 40 + UP * 119, UP, 19, 11, 20, 9, RUBY); w.ring(c + o * 40 + UP * 144, UP, 13, 36, 14, 8, RUBY)
    for i, d in enumerate(W.fibonacci(560)):
        if d[1] > 0.66 and not (d[2] > 0 and abs(d[0]) < 0.36): stone(w, d * 1085, -UP, 3 + (i * 7) % 4, 34 + 6 * (i % 3), 50, ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, JADE))[i % 2], "stone that hangs")
    for k in range(2):
        y = 30 + 150 * k; R = math.sqrt(1100 ** 2 - (abs(y) + 70) ** 2) - 50; n = 34
        for i in range(n): a = 2 * math.pi * (i + 0.5 * k) / n; o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "band of rock"; o[2] < 0.68 and w.plate(o * R + UP * (y + 40 * math.sin(a * 3)), o, W.unit(np.cross(UP, o) + UP * 0.12 * math.cos(a * 3)), (118, 42, 2 * math.pi * R / n * 0.90), JADE if (i // 4 + k) % 3 == 0 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, W.BLUE, None, (-14, 128), "waiter"); s = np.cross(UP, f); p = c + f * 120 + s * 72 + UP * 342; w.part = "tray"; w.ring(p, UP, 46, 13, 46, 14, GOLD); w.part = "trifle"; [w.ring(p + UP * (26 + 28 * j), UP, 26 + 7 * j, 26, 26, (10, 12, 12)[j], (JADE, W.BLUE, JADE)[j]) for j in range(3)]; w.ring(p + UP * 106, UP, 8, 18, 14, 6, RUBY)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "bucket of soup"; [w.ring(k + UP * (22 + 42 * j), UP, 72 + 9 * j, 40, 16, 17, W.BLUE if j != 1 else JADE) for j in range(3)]; w.part = "handle of the bucket"; [w.plate(k + UP * (128 + 112 * math.sin(q)) + X * 98 * math.cos(q), W.unit(X * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - X * math.sin(q)), (18, 13, 34), GOLD) for q in np.linspace(0.08, math.pi - 0.08, 11)]; w.part = "soup"; [w.plate(k + X * 48 * i + Z * 48 * j + UP * 108, UP, X, (44, 12, 44), GOLD) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "shoe"; [(w.plate(b + X * (46 * v - 22) + UP * 12, UP, Z, (34, 20, 82), RUBY), w.plate(b + X * (46 * v - 22) + UP * 34 - Z * 20, UP, Z, (34, 20, 40), RUBY)) for v in (0, 1)]; w.part = "handbag"; w.plate(b + X * 116 + UP * 30, Z, X, (56, 32, 72), JADE); [w.plate(b + X * (116 + 26 * math.cos(q)) + UP * (62 + 34 * math.sin(q)), W.unit(X * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - X * math.sin(q)), (10, 9, 20), GOLD) for q in np.linspace(0.1, math.pi - 0.1, 5)]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 == 0 else W.BLUE)


def build(w):
    shirt(w)
    front(w)
    dinner(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "knot of the bow tie", "bow tie", "button of the shirt", "flower in the coat", "edge of the coat", "coat", "trifle", "tray", "head of a waiter", "waiter", "leg of a waiter", "arm of a waiter", "soup", "handle of the bucket", "bucket of soup", "shoe", "handbag", "candle", "plate", "table", "cloth of the table", "tall hat", "feather of a guest", "head of a guest", "shirt of a guest", "guest", "guest on a rope", "rope", "ledge", "band of rock", "stone that hangs", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Lampions", "cytoplasm": ("Spoon", "rings"), "sky": "Elder"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
