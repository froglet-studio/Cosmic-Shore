"""The inside of a dog kennel at the scrap yard, on the first day of the kitten."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "afraidofthesmall"
SEED = 5485
NAME = "He Is Afraid of the Small One"
DESCRIPTION = "His name is Brutus. It is over the door, and there is a notice on the gate about him, and the postman has written to the council. The core is Brutus. He has gone right to the back. He has pulled the blanket up. He has got a collar with spikes on it, and it is not helping. There is a kitten in the door. She came on Tuesday, in a hat box. She is as big as his nose, and she has got her tail straight up, and she has eaten his dinner out of his own bowl, looking at him. He did a growl. She did a growl as well. Hers was much worse. He has got a bone, and a slipper, and one half of a postman's trousers, and she can have all of it. The flea has lived on him for eleven years, and she is so ashamed."
ORIGIN = {
    "maker": "the flea",
    "today": "who has lived on him for eleven years",
    "needs": "a very big bulldog's face with folds and two teeth that stick up and worried eyebrows and a collar with spikes, a wooden kennel with a pointed roof whose boards go away from you, nails, a blanket with squares, a small kitten in the door with her tail straight up and whiskers, a bowl with fish bones in it, a big bone, a chewed slipper, half a pair of trousers, a chain with a ring, a board with BRUTUS on it, straw, rain outside in lines, a tyre, a ball with teeth marks, paw prints, a cobweb, and a flea with a suitcase",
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
def dog(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "eye of a very big dog"
    for e in (-1, 1):
        d = f(e * 0.40, 0.24); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.ring(d * 556 - u * 14, d, 21, 34, 34, 10, RUBY); w.ring(d * 550, d, 62, 16, 34, 16, W.BLUE); w.ring(d * 536, d, 90, 16, 18, 20, JADE); w.part = "worried eyebrow"
        for q in range(6):
            t = q / 5; d = f(e * (0.13 + 0.58 * t), 0.66 - 0.24 * t); p = f(e * (0.20 + 0.58 * t), 0.63 - 0.25 * t); w.plate(d * 540, d, W.unit(p - d), (42, 38, 66), RUBY)
        w.part = "eye of a very big dog"
    w.part = "tooth that sticks up"
    for e in (-1, 1):
        for m in range(4):
            w.plate(np.array([134.0 * e, -262.0 + 32 * m, 590.0]), Z, UP, (50 - 11 * m, 34, 31), W.BLUE)
    w.part = "nose as big as a kitten"
    for m in range(4):
        w.plate(np.array([0, 66.0 - 32 * m, 602.0 + 6 * m]), Z, X, (30, 44, (120, 156, 130, 74)[m]), RUBY)
    w.part = "fold of the face"
    for e in (-1, 1):
        for m in range(3):
            P = [np.array([(40.0 + 24 * m + (150 + 30 * m) * math.sin(t * 1.45)) * e, 44 + 34 * m - (290 + 34 * m) * t, 574 - 30 * m - 90 * t * t]) for t in np.linspace(0, 1, 9)]
            w.rod(P, 44, 48, 46, GOLD if m % 2 else JADE, normal=Z)
    w.part = "bottom lip"; w.rod([np.array([math.sin(a) * 270, -300 - 40 * math.cos(a), math.cos(a) * 545]) for a in np.linspace(-0.85, 0.85, 13)], 46, 44, 46, RUBY, normal=Z); w.part = "fold on the forehead"
    for m in range(3):
        for q in range(7):
            a = -0.30 + 0.10 * q; b = 0.80 + 0.15 * m - 1.2 * a * a; d = f(a, b); w.plate(d * 512, d, W.unit(np.cross(UP, d)), (22, 26, 46), JADE)
    w.part = "ear folded down"
    for e in (-1, 1):
        for m in range(5):
            t = m / 4; w.plate(np.array([(400.0 + 104 * t) * e, 430.0 - 210 * t + 60 * math.sin(t * 3), 210.0 + 40 * t]), W.unit(np.array([0.5 * e, 0.5, 1.0])), W.unit(np.array([0.5 * e, -1.0, 0])), (170 - 26 * m, 34, 64), RUBY)
    w.part = "collar"; c = np.array([0, -480.0, 60.0]); g = W.unit(np.array([0, 1.0, -0.25]))
    for m in range(2):
        w.ring(c - g * 44 * m, g, 400 + 14 * m, 41, 40, 30, RUBY)
    w.part = "spike on the collar"
    for q in range(17):
        a = -1.7 + 3.4 * q / 16; o = W.unit(X * math.sin(a) + np.cross(X, g) * math.cos(a)); p = c - g * 22 + o * 428
        for m in range(3):
            w.plate(p + o * (13 + 29 * m), g, o, (38 - 12 * m, 36 - 11 * m, 27), W.BLUE)
    w.part = "short hair"
    for i in range(400):
        v = 1 - 2 * (i + 0.5) / 400; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 486, d, W.unit(np.cross(X, d) + 0.01 * Z), (58, 19, 66), GOLD)


def kennel(w):
    for k in range(9):
        z = 540.0 - 128 * k
        for e in (-1, 1):
            for q in range(4):
                p = np.array([850.0 * e, -500.0 + 190 * q, z])
                if 640 < np.linalg.norm(p) < 1086:
                    w.part = "board of the wall"; w.plate(p, X, Z, (180, 16, 122), JADE if (q + k // 3) % 2 else GOLD)
                    if k % 3 == 1:
                        w.part = "nail"; w.plate(p + np.array([-14.0 * e, 60, 0]), X, Z, (13, 12, 13), W.BLUE)
            for q in range(4):
                p = np.array([(770.0 - 196 * q) * e, 300.0 + 176 * q, z]); n = W.unit(np.array([-0.67 * e, -0.74, 0]))
                if 640 < np.linalg.norm(p) < 1088:
                    w.part = "board of the roof"; w.plate(p, n, Z, (238, 16, 122), RUBY if (q + k // 3) % 2 else JADE)
        for q in range(6):
            p = np.array([-680.0 + 272 * q, -690.0, z])
            if 640 < np.linalg.norm(p) < 1090:
                w.part = "blanket with squares"; w.plate(p + UP * 12 * math.sin(q * 1.3 + k), W.unit(UP + X * 0.16 * math.cos(q * 1.3 + k)), X, (120, 14, 262), (RUBY, W.BLUE, JADE)[(q + 2 * k) % 3])
    w.part = "cobweb"; c = np.array([700.0, 270.0, 590.0]); g = W.unit(np.array([-0.3, 0, 1.0]))
    for q in range(5):
        a = 1.7 + 1.5 * q / 4; o = np.array([math.cos(a), math.sin(a), 0]); w.rod([c, c + o * 170], 5, 5, 54, W.BLUE, normal=g)
        if q < 4:
            for m in range(4):
                b = a + 1.5 / 8; o = np.array([math.cos(b), math.sin(b), 0]); R = 42 + 38 * m; w.plate(c + o * R * 0.93, g, np.array([-math.sin(b), math.cos(b), 0]), (5, 5, R * 0.36), W.BLUE)


def things(w):
    w.part = "bowl with fish bones in it"; c = np.array([-430.0, -520.0, 730.0]); g = W.unit(np.array([0, 1.0, 0.35]))
    for m in range(3):
        w.ring(c + g * (28 * m - 28), g, 84 + 13 * m, 30, 13, 19, RUBY if m % 2 else JADE)
    w.rod([c + g * 44 + X * -84, c + g * 44 + X * 74], 10, 9, 32, W.BLUE, normal=g)
    for q in range(5):
        w.plate(c + g * 48 + X * (34 * q - 60), g, W.unit(np.cross(g, X)), (9, 8, 62 - 9 * q), W.BLUE)
    w.plate(c + g * 48 - X * 100, g, X, (44, 12, 34), W.BLUE); w.part = "big bone"; a, b = np.array([380.0, -640.0, 690.0]), np.array([620.0, -480.0, 640.0]); g = W.unit(b - a); o = W.unit(np.cross(g, Z)); w.rod([a, b], 48, 46, 50, W.BLUE, normal=Z)
    for p, e in ((a, -1), (b, 1)):
        for h in (-1, 1):
            orb(w, p + g * 20 * e + o * 34 * h, 37, 16, W.BLUE, 11)
    w.part = "chewed slipper"; c = np.array([-690.0, -340.0, 600.0]); s = W.unit(np.array([0.7, -0.2, 0.5]))
    for m in range(5):
        w.ring(c + s * (36 * m - 40), s, (50, 52, 48, 42, 28)[m], 33, 13, (13, 13, 12, 11, 8)[m], RUBY if m % 2 else JADE)
    w.plate(c - s * 100 - UP * 40, UP, s, (92, 13, 150), GOLD); w.part = "half a pair of trousers"; c = np.array([-650.0, 420.0, 580.0]); r = np.random.default_rng(8)
    for m in range(6):
        w.ring(c + UP * (130 - 42 * m), UP, 62 - 3 * m, 39, 12, 14, JADE if m % 3 else W.BLUE)
    for q in range(9):
        a = 2 * math.pi * q / 9; w.plate(c + np.array([math.cos(a) * 46, -106 - 20 * (q % 2), math.sin(a) * 46]), np.array([math.cos(a), 0, math.sin(a)]), UP, (16, 10, 40 + 16 * (q % 2)), JADE)
    w.part = "ball with teeth marks"; orb(w, np.array([640.0, 30.0, 650.0]), 56, 34, GOLD, 13)
    for q in range(5):
        a = -0.6 + 0.3 * q; w.plate(np.array([640.0 + 60 * math.sin(a) * 0.9, 30 + 26 * math.cos(a * 2), 650 + 60 * math.cos(a)]), Z, UP, (10, 12, 22), RUBY)
    w.part = "tyre"; c = np.array([690.0, -300.0, 530.0]); g = W.unit(np.array([-0.5, 0.1, 1.0])); w.ring(c, g, 108, 62, 44, 24, RUBY); w.ring(c, g, 62, 40, 16, 16, W.BLUE); w.part = "chain with a ring"
    P = W.resample(np.array([np.array([330.0 + 330 * t, -470 + 560 * t - 190 * math.sin(math.pi * t), 560.0]) for t in np.linspace(0, 1, 15)]), 46.0)
    for i, p in enumerate(P):
        w.ring(p, Z if i % 2 else UP, 21, 11, 11, 9, W.BLUE)
    w.part = "board with a name on it"; c = np.array([0.0, 800.0, 420.0]); g = W.unit(np.array([0, -0.45, 1.0])); u = W.unit(UP - g * g[1]); write_(w, "BRUTUS", c + g * 15, g, u, 14, 13, RUBY)
    for m in range(3):
        w.plate(c + u * (46 * m - 46), g, X, (43, 10, 540), W.BLUE)
    r = np.random.default_rng(31); w.part = "straw"
    for q in range(100):
        p = np.array([r.uniform(-660, 660), r.uniform(-655, -600), r.uniform(-300, 640)])
        if 680 < np.linalg.norm(p) < 1060:
            w.plate(p, UP, W.unit(np.array([r.uniform(-1, 1), 0.1, r.uniform(-1, 1)])), (6, 6, r.uniform(60, 110)), GOLD)
    w.part = "rain outside"
    for q in range(60):
        a = r.uniform(0, 2 * math.pi); p = np.array([math.cos(a) * r.uniform(560, 760), math.sin(a) * r.uniform(540, 700), r.uniform(690, 800)])
        if 900 < np.linalg.norm(p) < 1060:
            w.plate(p, Z, W.unit(np.array([0.25, 1.0, 0])), (4, 4, 64), W.BLUE)


def kitten(w):
    c = np.array([210.0, -430.0, 800.0]); f = W.unit(np.array([0.2, 0.25, 1.0])); w.part = "eye of a small kitten"; h = c + np.array([-58.0, 58, 8])
    for e in (-1, 1):
        w.ring(h + np.array([19.0 * e, 6, 42]), Z, 9, 10, 9, 8, GOLD)
    w.plate(h + np.array([0, -10.0, 46]), Z, X, (9, 10, 13), RUBY); w.part = "whisker"
    for e in (-1, 1):
        for q in range(3):
            w.plate(h + np.array([52.0 * e, -10 - 9 * q, 38]), Z, W.unit(np.array([e, 0.25 - 0.25 * q, 0])), (4, 4, 52), W.BLUE)
    w.part = "small kitten"; orb(w, h, np.array([46, 42, 40]), 26, JADE, 11)
    for e in (-1, 1):
        for m in range(3):
            w.plate(h + np.array([29.0 * e, 44 + 14 * m, 4]), Z, X, (13, 13, 30 - 10 * m), JADE)
    orb(w, c, np.array([66, 40, 36]), 28, JADE, 12)
    for x in (-44.0, -20.0, 28.0, 52.0):
        w.rod([c + np.array([x, -30.0, 14 * (1 if x in (-44.0, 28.0) else -1)]), c + np.array([x, -88.0, 14 * (1 if x in (-44.0, 28.0) else -1)])], 17, 17, 28, JADE, normal=Z)
    w.part = "tail straight up"; w.rod([c + np.array([64.0, 20, 0]), c + np.array([80.0, 80, 0]), c + np.array([76.0, 190, 0])], 24, 24, 28, JADE, normal=Z, taper=lambda t: 1.15 - 0.4 * t); w.part = "paw print"
    for q in range(5):
        p = np.array([330.0 + 70 * q, -640.0 + 26 * (q % 2), 690.0 - 60 * q]); 
        w.ring(p, UP, 9, 8, 15, 8, RUBY)
        for m in range(4):
            a = 0.5 + 0.7 * m; w.plate(p + np.array([math.cos(a) * 27, 0, -math.sin(a) * 27]), UP, X, (11, 8, 11), RUBY)
    w.part = "flea with a suitcase"; c = np.array([-330.0, 560.0, 700.0]); orb(w, c, np.array([44, 34, 26]), 20, RUBY, 11); orb(w, c + np.array([54.0, 6, 0]), 21, 11, RUBY, 9); w.ring(c + np.array([60.0, 12, 21]), Z, 6, 8, 8, 7, W.BLUE)
    for q in range(4):
        w.rod([c + np.array([-30.0 + 20 * q, -26, 10]), c + np.array([-50.0 + 26 * q, -58, 14]), c + np.array([-40.0 + 28 * q, -92, 10])], 9, 9, 28, RUBY, normal=Z)
    k = c + np.array([110.0, -72, 10]); w.plate(k, Z, X, (54, 22, 74), GOLD); w.ring(k + UP * 36, Z, 14, 8, 7, 8, W.BLUE); w.plate(k + Z * 14, Z, UP, (9, 8, 54), JADE)


def build(w):
    dog(w)
    kitten(w)
    things(w)
    kennel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of a very big dog", "worried eyebrow", "tooth that sticks up", "nose as big as a kitten", "fold of the face", "bottom lip", "fold on the forehead", "ear folded down", "collar", "spike on the collar", "short hair", "board of the wall", "nail", "board of the roof", "blanket with squares", "cobweb", "bowl with fish bones in it", "big bone", "chewed slipper", "half a pair of trousers", "ball with teeth marks", "tyre", "chain with a ring", "board with a name on it", "straw", "rain outside", "eye of a small kitten", "whisker", "small kitten", "tail straight up", "paw print", "flea with a suitcase")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Goldfishbowl", "membrane": "Longdog", "cytoplasm": ("Paw", "rings"), "sky": "Itisnotaboutsize"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Bramble", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
