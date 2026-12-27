"""The inside of a picnic hamper, with its lid on, on a hill, in the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "waspgotherefirst"
SEED = 5472
NAME = "The Wasp Got Here First"
DESCRIPTION = "They have come two hours for this. They are sitting on it. It is the only thing that is dry. The core is a pork pie. It has got a crimp all round it that took Auntie Joan a quarter of an hour, and a rose on the top with four leaves. You can hear them up there. Uncle Bernard says that it is brightening up over there. He has said that about every direction. Somebody has said that they could always eat it in the car, and nobody has answered them. In here it is very nice. The plates are in their straps. The cups are in their loops. There is a cloth, in a check. The wasp came in through the handle at half past ten. He has had the jam. He has had a walk round the rose. He is thinking of asking a few friends."
ORIGIN = {
    "maker": "the wasp",
    "today": "who is thinking of asking a few friends",
    "needs": "a great raised pie with a crimped edge and a pastry rose with leaves, a hole with steam coming out, woven willow walls that go away from you, a lid with three plates held on by crossed straps, cups hung in loops, a flask with a cup for a top, knives and forks and spoons in a row, a cloth in a check with folds, a jam jar with the lid off, a cake with a slice out, a pile of sandwiches in triangles, boiled eggs, tomatoes, a bunch of grapes, a bottle of pop with a marble in its neck, a leather strap with a buckle, drops coming in between the canes, a wasp with stripes and a spoon, and ants on their way",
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
def pie(w):
    F = W.unit(np.array([0.06, 0.62, 1.0])); S = W.unit(np.cross(UP, F)); V = np.cross(F, S); P = lambda a, R, h: F * h + (S * math.cos(a) + V * math.sin(a)) * R; w.part = "pastry rose"
    for m, (n, R, L, h) in enumerate(((3, 16, 34, 640), (5, 42, 46, 622), (7, 76, 56, 602), (9, 112, 62, 578))):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; o = S * math.cos(a) + V * math.sin(a); t = -S * math.sin(a) + V * math.cos(a); w.plate(P(a, R, h), W.unit(o + F * (0.35 + 0.35 * m)), t, (52, 13, L), RUBY)
    w.part = "pastry leaf"
    for j in range(4):
        a = math.pi / 4 + math.pi / 2 * j; o = S * math.cos(a) + V * math.sin(a); t = -S * math.sin(a) + V * math.cos(a)
        for m in range(6):
            h = (34, 58, 66, 56, 38, 16)[m]
            for e in (-1, 1):
                w.plate(P(a, 164 + 34 * m, 556 - 5 * m) + t * e * h * 0.42, W.unit(F + t * 0.3 * e), W.unit(o + t * 0.5 * e), (h * 0.7, 13, 33), JADE)
            w.plate(P(a, 164 + 34 * m, 566 - 5 * m), F, o, (9, 16, 32), W.BLUE)
    w.part = "crimp"; n = 34
    for q in range(n):
        a = 2 * math.pi * q / n; o = S * math.cos(a) + V * math.sin(a); t = -S * math.sin(a) + V * math.cos(a); w.plate(P(a, 520, 330), W.unit(o + F * 0.9), W.unit(t + F * 0.55), (56, 44, 74), GOLD); w.plate(P(a + math.pi / n, 548, 306), W.unit(o + F * 0.3), W.unit(t - F * 0.5), (30, 34, 56), RUBY)
    w.part = "lid of the pie"
    for m in range(6):
        R = 210 + 52 * m; n = int(2 * math.pi * R / 74); h = 512 - 24 * m - 2.2 * m * m
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = S * math.cos(a) + V * math.sin(a); w.plate(P(a, R, h), W.unit(F + o * 0.55 * R / 470), -S * math.sin(a) + V * math.cos(a), (48, 16, 68), GOLD)
    w.part = "side of the pie"
    for m in range(6):
        h = 236 - 92 * m; R = (524, 540, 546, 542, 524, 490)[m]; n = 32
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = S * math.cos(a) + V * math.sin(a); w.plate(P(a, R, h), o, -S * math.sin(a) + V * math.cos(a), (84, 22, 2 * math.pi * R / n - 6), GOLD if (m + q) % 5 else RUBY)


def wicker(w):
    """Uprights, and canes that go over one and under the next, running away from you."""
    K = 12
    for e in (-1, 1):
        w.part = "upright of the basket"
        for k in range(9):
            z = 560.0 - 122 * k
            for q in range(5):
                p = np.array([890.0 * e, -470.0 + 190 * q, z])
                if 640 < np.linalg.norm(p) < 1090:
                    w.plate(p, X, UP, (32, 24, 184), JADE)
        w.part = "cane over and under"
        for r in range(9):
            for k in range(9):
                z = 500.0 - 122 * k; p = np.array([(890.0 + 25 * (-1) ** (k + r)) * e, -520.0 + 118 * r, z])
                if 640 < np.linalg.norm(p) < 1092:
                    w.plate(p, X, W.unit(Z), (44, 17, 126), W.BLUE if r % 3 else RUBY)
    w.part = "upright of the basket"
    for q in range(9):
        for k in range(9):
            p = np.array([-760.0 + 190 * q, -716.0, 560.0 - 122 * k])
            if 640 < np.linalg.norm(p) < 1090 and q % 2 == 0:
                w.plate(p, UP, X, (32, 24, 184), JADE)
            elif 640 < np.linalg.norm(p) < 1090:
                w.plate(p, UP, X, (32, 24, 184), JADE)
    w.part = "edge of the basket"
    for e in (-1, 1):
        for q in range(8):
            for m in (-1, 1):
                p = np.array([890.0 * e, -560.0 + 150 * q, 640.0 - 0 * q])
                if np.linalg.norm(p) < 1095:
                    w.plate(p + np.array([14.0 * m * e, 0, 14 * m]), W.unit(X * e + Z), W.unit(UP + X * 0.5 * m), (28, 28, 132), GOLD)


def lid(w):
    w.part = "plate in the lid"
    for x, z in ((0.0, 340.0), (-440.0, 300.0), (440.0, 300.0)):
        c = np.array([x, 780.0 - 0.0003 * x * x, z]); g = W.unit(np.array([-x * 0.0006, -1.0, 0.55]))
        for R, T, t in ((152, RUBY, 28), (118, W.BLUE, 32), (82, W.BLUE, 34)):
            w.ring(c - g * (152 - R) * 0.18, g, R, t, 11, int(R / 6) + 4, T)
        w.ring(c - g * 10, g, 40, 40, 9, 9, GOLD); w.part = "crossed strap"
        for m in (-1, 1):
            s = W.unit(np.cross(g, X)); d = W.unit(X + s * m); w.rod([c + g * 24 - d * 176, c + g * 32, c + g * 24 + d * 176], 26, 9, 58, JADE, normal=g)
        w.part = "plate in the lid"
    w.part = "cane of the lid"
    for k in range(9):
        for q in range(9):
            p = np.array([-760.0 + 190 * q, 850.0 + 22 * (-1) ** (k + q) - 0.00016 * (190.0 * q - 760) ** 2, 420.0 - 110 * k])
            if 640 < np.linalg.norm(p) < 1092:
                w.plate(p, UP, X, (44, 15, 196), W.BLUE if k % 3 else RUBY)


def food(w):
    w.part = "cup in a loop"
    for q in range(4):
        c = np.array([-760.0, 260.0 - 20 * q, 430.0 - 170 * q]); g = W.unit(np.array([1.0, 0.2, 0.3]))
        if np.linalg.norm(c) > 680:
            w.ring(c - g * 34, g, 36, 36, 9, 10, GOLD)
            for m in range(3):
                w.ring(c + g * 26 * m, g, 44 + 9 * m, 23, 10, 13, GOLD if m == 1 else W.BLUE)
            w.ring(c + UP * 70, X, 24, 13, 11, 11, W.BLUE)
    w.part = "knife fork and spoon"
    for q in range(6):
        c = np.array([780.0, 330.0 - 8 * q, 470.0 - 120 * q]); k = q % 3
        if np.linalg.norm(c) < 690:
            continue
        w.rod([c - UP * 120, c + UP * 10], 17, 14, 42, W.BLUE, normal=X)
        if k == 0:
            w.plate(c + UP * 72, X, UP, (30, 9, 118), W.BLUE)
        elif k == 1:
            w.plate(c + UP * 26, X, Z, (18, 10, 46), W.BLUE)
            for m in (-1, 0, 1):
                w.plate(c + UP * 66 + Z * 17 * m, X, UP, (9, 9, 66), W.BLUE)
        else:
            w.ring(c + UP * 52, X, 25, 24, 10, 12, W.BLUE)
    w.part = "flask"; c = np.array([640.0, -330.0, 650.0]); g = W.unit(np.array([-0.35, 1.0, 0])); T = lambda k, m: (RUBY if (k + m) % 2 else GOLD)
    for m in range(6):
        for k in range(18):
            a = 2 * math.pi * k / 18; s = np.cross(g, Z); o = s * math.cos(a) + Z * math.sin(a); w.plate(c + g * (36 * m - 100) + o * 62, o, -s * math.sin(a) + Z * math.cos(a), (32, 12, 20), T(k // 2, m))
    w.ring(c + g * 124, g, 48, 40, 14, 15, W.BLUE); w.ring(c + g * 158, g, 44, 24, 14, 14, W.BLUE); w.part = "cloth in a check"
    for i in range(12):
        for j in range(5):
            x = -330.0 + 60 * i; p = np.array([x, -600.0 + 22 * math.sin(i * 0.9) - 8 * j, 640.0 + 0 * j]) + np.array([0, 24.0, -56.0]) * (j - 2)
            if 640 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(UP + Z * 0.4 - X * 0.3 * math.cos(i * 0.9)), X, (56, 9, 56), (RUBY if i % 2 == 0 and j % 2 == 0 else (W.BLUE if i % 2 and j % 2 else JADE)))
    w.part = "jam jar with the lid off"; c = np.array([-560.0, -440.0, 670.0])
    for m in range(4):
        w.ring(c + UP * (32 * m - 50), UP, 54 - 8 * (m == 3), 29, 12, 14, RUBY if m < 2 else W.BLUE)
    w.ring(c + np.array([96.0, -44, 30]), W.unit(UP + Z), 42, 22, 12, 12, GOLD); w.part = "cake with a slice out"; c = np.array([-620.0, -120.0, 640.0]); g = W.unit(np.array([0.2, 0.75, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for m in range(3):
        for R in (96, 56):
            for q in range(18 if R > 60 else 10):
                n = 18 if R > 60 else 10; a = 2 * math.pi * q / n
                if 0.4 < a < 1.5:
                    continue
                o = s * math.cos(a) + u * math.sin(a); w.plate(c + g * (30 * m - 30) + o * R, g if R < 60 else o, -s * math.sin(a) + u * math.cos(a), (38 if R < 60 else 27, 27 if R < 60 else 30, 2 * math.pi * R / n - 5), RUBY if m == 1 else GOLD)
    w.part = "sandwich in a triangle"
    for q in range(4):
        c = np.array([360.0 - 14 * q, -560.0 + 26 * q, 730.0]); f = W.unit(UP + Z * 0.7)
        for m in range(4):
            w.plate(c + X * (26 * m - 40), f, W.unit(np.cross(f, X)), (25, 19, 104 - 25 * m), W.BLUE if q % 2 else JADE)
    w.part = "boiled egg"
    for q in range(3):
        c = np.array([200.0 - 62 * q, -470.0 - 20 * (q % 2), 780.0]); orb(w, c, np.array([26, 34, 26]), 18, W.BLUE, 11)
    w.part = "tomato"
    for q in range(3):
        c = np.array([560.0 - 56 * q, 40.0 + 40 * (q % 2), 700.0]); orb(w, c, np.array([31, 28, 31]), 18, RUBY, 11); w.plate(c + UP * 31, UP, X, (8, 6, 30), JADE); w.plate(c + UP * 31, UP, Z, (8, 6, 30), JADE)
    w.part = "grape"
    for q in range(17):
        k = int(math.sqrt(2 * q)); c = np.array([-400.0 + 30 * ((q * 7) % 5 - 2) * (1 - 0.13 * k), 470.0 - 26 * k, 700.0 + 14 * (q % 3)]); orb(w, c, 17, 12, JADE, 9)
    w.rod([np.array([-400.0, 500.0, 700.0]), np.array([-390.0, 560.0, 690.0])], 10, 10, 28, GOLD, normal=Z); w.part = "bottle with a marble in its neck"; c = np.array([420.0, 380.0, 710.0]); g = W.unit(np.array([0.5, 1.0, 0]))
    for m in range(7):
        w.ring(c + g * (32 * m - 100), g, (40, 42, 42, 38, 22, 24, 18)[m], 29, 10, (13, 13, 13, 12, 8, 8, 7)[m], JADE if m != 2 else W.BLUE)
    orb(w, c + g * 60 + Z * 28, 13, 8, RUBY, 8); w.part = "strap with a buckle"; w.rod([np.array([-230.0, 700.0, 640.0]), np.array([-240.0, 610.0, 690.0]), np.array([-220.0, 500.0, 730.0])], 56, 13, 48, RUBY, normal=Z); c = np.array([-238.0, 590.0, 716.0])
    for e in (-1, 1):
        w.plate(c + UP * 34 * e, Z, X, (11, 11, 82), GOLD); w.plate(c + X * 38 * e, Z, UP, (11, 11, 76), GOLD)


def guests(w):
    r = np.random.default_rng(17); w.part = "wasp with a spoon"; c = np.array([70.0, 560.0, 700.0])
    for q in range(8):
        w.ring(c + W.unit(np.array([1.0, -0.25, 0])) * (24 * q - 40), W.unit(np.array([1.0, -0.25, 0])), (22, 30, 34, 34, 30, 24, 16, 8)[q], 22, 14, 11, GOLD if q % 2 else RUBY)
    orb(w, c + np.array([-94.0, 22, 0]), 34, 18, GOLD, 11)
    for e in (-1, 1):
        w.ring(c + np.array([-112.0, 34, 24 * e]), W.unit(np.array([-0.6, 0.2, 0.8 * e])), 10, 12, 12, 8, JADE); w.rod([c + np.array([-108.0, 50, 14 * e]), c + np.array([-150.0, 96, 18 * e])], 7, 7, 26, RUBY, normal=Z); w.plate(c + np.array([10.0, 74, 40 * e]), W.unit(UP * 0.4 + Z), W.unit(np.array([0.8, 1.0, 0])), (46, 6, 130), W.BLUE); w.plate(c + np.array([-30.0, 66, 40 * e]), W.unit(UP * 0.4 + Z), W.unit(np.array([0.2, 1.0, 0])), (32, 6, 96), W.BLUE)
    for q in range(3):
        w.rod([c + np.array([-50.0 + 26 * q, -18, 24]), c + np.array([-60.0 + 30 * q, -62, 34])], 7, 7, 26, RUBY, normal=Z)
    w.rod([c + np.array([-62.0, -62, 34]), c + np.array([-150.0, -40, 40])], 9, 9, 36, W.BLUE, normal=Z); w.ring(c + np.array([-176.0, -34, 40]), Z, 15, 16, 8, 9, W.BLUE); w.part = "ant on its way"
    for q in range(12):
        c = np.array([-480.0 + 52 * q, -648.0 - 5 * (q % 2), 720.0 - 0.00045 * (52.0 * q - 300) ** 2 * 0.3])
        if np.linalg.norm(c) < 1085:
            for m in range(3):
                w.plate(c + X * (13 * m - 13), UP, X, (9 + 3 * (m == 0), 10, 11), RUBY)
            for m in range(3):
                w.plate(c + np.array([11.0 * m - 11, -8, 10]), Z, W.unit(UP + X * 0.4 * (m - 1)), (3, 3, 17), RUBY)
    w.part = "drop between the canes"
    for q in range(40):
        p = np.array([r.uniform(-760, 760), r.uniform(330, 740), r.uniform(-300, 560)])
        if 680 < np.linalg.norm(p) < 1060:
            w.plate(p, Z, UP, (8, 8, 34), W.BLUE)


def build(w):
    pie(w)
    guests(w)
    food(w)
    lid(w)
    wicker(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pastry rose", "pastry leaf", "crimp", "lid of the pie", "side of the pie", "upright of the basket", "cane over and under", "edge of the basket", "plate in the lid", "crossed strap", "cane of the lid", "cup in a loop", "knife fork and spoon", "flask", "cloth in a check", "jam jar with the lid off", "cake with a slice out", "sandwich in a triangle", "boiled egg", "tomato", "grape", "bottle with a marble in its neck", "strap with a buckle", "wasp with a spoon", "ant on its way", "drop between the canes")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Netting", "cytoplasm": ("Cherries", "streams"), "sky": "Stillwater"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Earwig", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
