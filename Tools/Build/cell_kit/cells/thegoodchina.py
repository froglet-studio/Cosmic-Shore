"""The inside of a tea chest, in the hall, on the day of the move."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, picture, line

KEY = "thegoodchina"
SEED = 5483
NAME = "That Is the Good China"
DESCRIPTION = "Everything in here is wrapped up in the news. It was all in the papers. The core is the soup tureen. It is made like a cabbage, and it has got a caterpillar for a handle, and it came from Aunt Winifred, and nobody has ever liked it. It has been moved nine times. Every time they get out all the plates, and there is one gone, and then a cup, and once it was a whole gravy boat, and then they get to the bottom, and there it is, and it is perfect. They have written on the outside that it is the good china. They have written on the outside which way is up. The man has come to carry it. He is reading the side of the box, and it is upside down, so he has got his head upside down as well. The spider has read it all since 1958. She does not think that it will end well for Egypt."
ORIGIN = {
    "maker": "the spider",
    "today": "who has read all the news since 1958",
    "needs": "a soup tureen made like a cabbage with big curled leaves with veins and a caterpillar on the lid, a box of thin wood with tin edges and rivets that goes away from you, plates standing in a row on edge with patterns round them, cups in cups, things wrapped up in newspaper with print on it, sheets of the news with a big headline and a picture, a tea pot with its spout out, a china dog, a jug made like a man in a hat, straw, a man's face upside down over the edge with a cap falling off, a broken saucer, and a spider with spectacles on",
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
def cabbage(w):
    w.part = "caterpillar on the lid"; P = [np.array([-230.0, 560.0, 90.0]), np.array([-150.0, 600.0, 110.0]), np.array([-60.0, 690.0, 110.0]), np.array([40.0, 700.0, 110.0]), np.array([120.0, 610.0, 110.0]), np.array([220.0, 570.0, 100.0])]
    Q = W.resample(np.array(P), 58.0)
    for i, p in enumerate(Q):
        orb(w, p, 44, 20, JADE if i % 2 else GOLD, 12)
    h = P[0] + np.array([-50.0, 26, 10]); orb(w, h, 54, 24, RUBY, 12)
    for e in (-1, 1):
        w.ring(h + np.array([20.0 * e - 8, 8, 52]), Z, 8, 10, 12, 8, W.BLUE); w.rod([h + np.array([18.0 * e, 48, 0]), h + np.array([34.0 * e, 96, 0])], 8, 8, 26, RUBY, normal=Z)
    r = np.random.default_rng(5); w.part = "vein of a leaf"; L_ = []
    for j, (a0, b0, S) in enumerate(((0.10, -0.12, 1.0), (1.10, 0.0, 0.95), (-1.0, 0.05, 0.95), (2.1, -0.1, 1.0), (-2.05, -0.05, 1.0), (3.1, 0.05, 1.0), (0.62, -0.62, 0.9), (-0.55, -0.66, 0.9), (1.7, -0.6, 0.9), (-1.6, -0.6, 0.9), (2.8, -0.6, 0.9))):
        d0 = np.array([math.cos(b0) * math.sin(a0), math.sin(b0), math.cos(b0) * math.cos(a0)]); u = W.unit(UP - d0 * d0[1]); s = np.cross(u, d0); R = 522 + 16 * (j % 3); L_.append((d0, u, s, R, S))
    def at_(L, x, y, h):
        d0, u, s, R, S = L; d = W.unit(d0 + s * x * S + u * y * S); return d * (R + h), d
    for L in L_:
        for q in range(9):
            y = -0.50 + 0.125 * q; p, d = at_(L, 0, y, 26); p2, _ = at_(L, 0, y + 0.05, 26); w.plate(p, d, W.unit(p2 - p), (30 - 2.2 * q, 20, 60), W.BLUE)
        for q in range(5):
            for e in (-1, 1):
                for m in range(3):
                    t = 0.09 + 0.115 * m; y = -0.36 + 0.17 * q + t * 0.55; k = 0.44 * math.sqrt(max(0.02, 1 - ((y - 0.02) / 0.62) ** 2))
                    if t < k:
                        p, d = at_(L, t * e, y, 24); p2, _ = at_(L, (t + 0.05) * e, y + 0.028, 24); w.plate(p, d, W.unit(p2 - p), (13, 14, 52), W.BLUE)
    w.part = "curled edge of a leaf"
    for j, L in enumerate(L_):
        n = 30
        for q in range(n):
            a = 2 * math.pi * q / n; x = 0.47 * math.sin(a); y = 0.60 * math.cos(a) + 0.02; p, d = at_(L, x, y, 34 + 14 * (-1) ** q); p2, _ = at_(L, 0.47 * math.sin(a + 0.1), 0.60 * math.cos(a + 0.1) + 0.02, 34); g = W.unit(p2 - p - d * np.dot(p2 - p, d)); w.plate(p, W.unit(d + np.cross(d, g) * 0.6 * (-1) ** q), g, (44, 15, 58), GOLD if j % 2 else RUBY)
    w.part = "leaf of the cabbage"
    for i in range(470):
        v = 1 - 2 * (i + 0.5) / 470; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 492, d, W.unit(np.cross(d, UP) + 0.01 * X), (58, 18, 60), JADE)


def chest(w):
    for k in range(9):
        z = 550.0 - 126 * k
        for e in (-1, 1):
            for q in range(3):
                p = np.array([905.0 * e, -400.0 + 400 * q, z]); 
                if 640 < np.linalg.norm(p) < 1092:
                    w.part = "thin wood"; w.plate(p, X, UP, (118, 11, 386), GOLD if q % 2 else RUBY)
            w.part = "tin edge"; p = np.array([840.0 * e, -648.0, z])
            if np.linalg.norm(p) < 1094:
                w.plate(p, W.unit(X * e - UP), Z, (92, 18, 120), W.BLUE); w.part = "rivet"; w.ring(p + W.unit(-X * e + UP) * 17, W.unit(X * e - UP), 7, 11, 10, 7, RUBY)
        for q in range(4):
            p = np.array([-570.0 + 380 * q, -742.0, z])
            if 640 < np.linalg.norm(p) < 1090:
                w.part = "thin wood"; w.plate(p, UP, X, (118, 11, 366), GOLD if q % 2 else RUBY)


def china(w):
    w.part = "plate on its edge"
    for q in range(7):
        c = np.array([690.0 - 6 * q, -250.0, 470.0 - 130 * q]); g = W.unit(np.array([-0.35, 0.1, 1.0]))
        if np.linalg.norm(c) < 690:
            c = c * 700 / np.linalg.norm(c)
        w.ring(c, g, 138, 13, 34, 26, RUBY if q % 2 else JADE); w.ring(c - g * 7, g, 96, 11, 46, 20, W.BLUE); w.ring(c - g * 12, g, 40, 11, 60, 11, W.BLUE); w.part = "pattern on a plate"
        for m in range(12):
            a = 2 * math.pi * m / 12; s = W.unit(np.cross(UP, g)); o = s * math.cos(a) + np.cross(g, s) * math.sin(a); w.plate(c + o * 138 + g * 12, g, W.unit(o + np.cross(g, o)), (15, 8, 24), GOLD)
        w.part = "plate on its edge"
    w.part = "cup in a cup"
    for q in range(6):
        c = np.array([-690.0 + 4 * q, -130.0, 560.0 - 60 * q]); g = W.unit(np.array([0.5, 0.25, 1.0]))
        w.ring(c, g, 82 - 2 * q, 48, 12, 18, (W.BLUE, JADE, RUBY)[q % 3])
    c = np.array([-690.0, -130.0, 560.0]); w.ring(c - UP * 110, X, 32, 15, 14, 12, W.BLUE); w.part = "tea pot with its spout out"; c = np.array([-560.0, -470.0, 660.0])
    for m in range(5):
        w.ring(c + UP * (34 * m - 70), UP, (66, 88, 94, 84, 56)[m], 32, 14, 17, RUBY if m % 2 else W.BLUE)
    orb(w, c + UP * 100, 20, 9, GOLD, 10); w.rod([c + np.array([90.0, -30, 10]), c + np.array([150.0, 10, 20]), c + np.array([176.0, 70, 24])], 36, 34, 32, GOLD, normal=Z); w.ring(c + np.array([-126.0, 0, 0]), Z, 48, 20, 16, 14, GOLD); w.part = "china dog"; c = np.array([600.0, 330.0, 600.0]); orb(w, c, np.array([62, 80, 50]), 34, W.BLUE, 12); h = c + np.array([-10.0, 122, 20]); orb(w, h, np.array([52, 48, 46]), 26, W.BLUE, 12); w.plate(h + np.array([0, -14.0, 54]), Z, X, (36, 34, 44), GOLD); w.plate(h + np.array([0, -4.0, 76]), Z, X, (14, 11, 20), RUBY)
    for e in (-1, 1):
        w.plate(h + np.array([58.0 * e, -12, 4]), W.unit(X * e + Z * 0.4), W.unit(UP - X * 0.2 * e), (36, 15, 88), RUBY); w.ring(h + np.array([20.0 * e, 12, 46]), Z, 7, 9, 10, 7, RUBY); w.rod([c + np.array([34.0 * e, -30, 40]), c + np.array([36.0 * e, -100, 50])], 26, 26, 34, W.BLUE, normal=Z)
    w.part = "jug made like a man in a hat"; c = np.array([-640.0, 210.0, 600.0]); orb(w, c, np.array([70, 72, 60]), 36, GOLD, 12)
    for m in range(3):
        w.ring(c + UP * (76 + 24 * m), UP, (104, 60, 56)[m], 22, 42 if m == 0 else 13, 16, JADE)
    for e in (-1, 1):
        w.ring(c + np.array([24.0 * e, 14, 62]), Z, 9, 11, 12, 8, W.BLUE); w.plate(c + np.array([22.0 * e, -30, 66]), Z, W.unit(X - UP * 0.4 * e), (17, 13, 44), RUBY)
    orb(w, c + np.array([0, -6.0, 74]), 14, 8, RUBY, 9); w.ring(c + np.array([112.0, 6, 0]), Z, 42, 20, 15, 13, GOLD); w.part = "broken saucer"; c = np.array([220.0, -610.0, 750.0]); g = W.unit(UP + Z * 0.8)
    for q in range(13):
        a = 2 * math.pi * q / 16; o = X * math.cos(a) + np.cross(g, X) * math.sin(a); w.plate(c + o * 66, W.unit(g - o * 0.25), np.cross(g, o), (34, 9, 25), RUBY); w.plate(c + o * 34, g, np.cross(g, o), (28, 9, 12), W.BLUE)
    w.plate(c + np.array([96.0, 10, 20]), g, W.unit(X + UP * 0.3), (30, 9, 44), RUBY)


def news(w):
    r = np.random.default_rng(1958); w.part = "headline"
    for c, f, u, T in ((np.array([400.0, -470.0, 720.0]), W.unit(np.array([-0.3, 0.5, 1.0])), W.unit(np.array([0.2, 1.0, -0.5])), "WAIT"), (np.array([-300.0, -540.0, 740.0]), W.unit(np.array([0.15, 0.55, 1.0])), W.unit(np.array([-0.25, 1.0, -0.5])), "NEWS")):
        u = W.unit(u - f * np.dot(f, u)); s = np.cross(u, f); w.part = "headline"; write_(w, T, c + f * 12 + u * 66, f, u, 7.4, 8, RUBY); w.part = "print"
        for q in range(7):
            for e in (-1, 1):
                if e > 0 and q < 4:
                    continue
                w.plate(c + f * 11 + s * 48 * e + u * (26 - 18 * q), f, s, (5, 5, 74 - 18 * (q == 6)), JADE)
        w.part = "picture in the paper"; w.plate(c + f * 12 + s * 48 + u * 2, f, s, (62, 7, 74), GOLD); w.part = "sheet of the news"
        for m in (-1, 1):
            w.plate(c + s * 52 * m, W.unit(f + s * 0.12 * m), u, (102, 7, 240), W.BLUE)
    w.part = "thing wrapped up in the news"
    for x, y, z, k in ((-330.0, 640.0, 330.0, 1.0), (-790.0, 430.0, 200.0, 0.9), (780.0, 30.0, 330.0, 0.9), (-790.0, -420.0, 200.0, 1.0), (790.0, -500.0, 160.0, 1.0)):
        c = np.array([x, y, z])
        for i in range(44):
            v = 1 - 2 * (i + 0.5) / 44; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); n = W.unit(d + r.normal(size=3) * 0.35); t = W.unit(np.cross(n, r.normal(size=3))); p = c + d * 84 * k * r.uniform(0.9, 1.1)
            if 600 < np.linalg.norm(p) < 1080:
                w.plate(p, n, t, (44 * k, 7, 50 * k), W.BLUE); w.part = "print"; w.plate(p + n * 9, n, t, (5, 5, 36 * k), RUBY if i % 5 == 0 else JADE); w.part = "thing wrapped up in the news"
    w.part = "straw"
    for q in range(110):
        a = r.uniform(3.3, 6.1); R = r.uniform(640, 800); p = np.array([math.cos(a) * R, math.sin(a) * R * 0.88, r.uniform(-300, 640)])
        if 680 < np.linalg.norm(p) < 1050:
            w.plate(p, UP, W.unit(np.array([r.uniform(-1, 1), r.uniform(-0.25, 0.25), r.uniform(-1, 1)])), (6, 6, r.uniform(60, 110)), GOLD)


def man_(w):
    c = np.array([150.0, 690.0, 440.0]); f = W.unit(np.array([-0.1, -0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = -np.cross(f, s); w.part = "eye of an upside down man"
    for e in (-1, 1):
        p = c + (s * 0.40 * e + u * 0.14 + f) * 108; w.ring(p + f * 9, f, 11, 12, 20, 8, JADE); w.ring(p, f, 30, 11, 18, 12, W.BLUE); w.plate(p + u * 52, f, s, (17, 15, 58), RUBY)
    w.part = "moustache"
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + (f * 1.06 - u * 0.36) * 108 + s * (18 + 26 * q) * e - u * 7 * q, f, W.unit(s * e - u * 0.3), (30 - 6 * q, 17, 27), RUBY)
    orb(w, c + (f * 1.05 - u * 0.10) * 108, 21, 10, RUBY, 10); w.part = "head of an upside down man"; orb(w, c, np.array([108, 112, 98]), 54, GOLD, 14); w.part = "cap falling off"; k = c + u * 180 + f * 40; g = W.unit(u + s * 0.4)
    w.ring(k, g, 74, 34, 14, 17, JADE); w.ring(k + g * 26, g, 40, 14, 60, 12, JADE); w.plate(k - g * 10 + f * 104, W.unit(g + f * 0.3), s, (56, 13, 118), JADE); w.part = "spider with spectacles on"; c = np.array([-420.0, 440.0, 690.0]); orb(w, c, np.array([44, 46, 38]), 22, RUBY, 12); h = c + np.array([0, -58.0, 14]); orb(w, h, 28, 14, RUBY, 10)
    for e in (-1, 1):
        w.ring(h + np.array([15.0 * e, 0, 30]), Z, 13, 8, 6, 9, W.BLUE)
        for q in range(4):
            w.rod([c + np.array([30.0 * e, -14 + 13 * q, 0]), c + np.array([(86.0 + 6 * q) * e, 34 + 22 * q - 40, 10]), c + np.array([(128.0 - 4 * q) * e, -80 + 44 * q - 10, 0])], 9, 9, 30, RUBY if q % 2 else GOLD, normal=Z)
    w.rod([c + UP * 46, c + np.array([10.0, 200, -40])], 5, 5, 50, W.BLUE, normal=Z)


def build(w):
    cabbage(w)
    man_(w)
    china(w)
    news(w)
    chest(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "caterpillar on the lid", "vein of a leaf", "curled edge of a leaf", "leaf of the cabbage", "thin wood", "tin edge", "rivet", "plate on its edge", "pattern on a plate", "cup in a cup", "tea pot with its spout out", "china dog", "jug made like a man in a hat", "broken saucer", "headline", "print", "picture in the paper", "sheet of the news", "thing wrapped up in the news", "straw", "eye of an upside down man", "moustache", "head of an upside down man", "cap falling off", "spider with spectacles on")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Teacupstorm", "cytoplasm": ("Teacup", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Dahlia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.59},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Lycosa", "element": "Time", "count": 3},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
