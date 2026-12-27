"""Saint Wilfred's hall, eleven seconds after they opened the doors."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "ownhat"
SEED = 5575
NAME = "She Has Bought Her Own Hat"
DESCRIPTION = "The jumble sale began at two. It is now eleven seconds past. The core is the woollens. Nobody has got near the woollens yet, except for Mrs Ambrose, who is somewhere inside. Miss Tippet and Mrs Hoare have both got hold of a cardigan. It is not a very nice one. It was a medium when they started, and it now goes most of the way across the hall, and neither of them has said a word, and they are both smiling. There is a lamp, a tuba case, one skate, and a jigsaw of the Alps that has got a note on it to say that there is a bit of Alp missing. In the corner, by the hats, Mrs Peel has found exactly what she has been looking for since Friday. It has got a cherry on it. It was four pence. It fits as if it had been made for her. She gave it to them on Friday."
ORIGIN = {
    "maker": "Miss Tippet and Mrs Hoare",
    "today": "who have both got hold of the same cardigan",
    "needs": "a heap of woollens in patches and stripes with sleeves that hang out, two ladies in hats who pull a very long cardigan with buttons, tables with cloths, lamps, books, teapots, picture frames, a skate, hats on stands with cherries and flowers, a lady with a new hat, ladies with handbags, a hall with roof beams, tall windows, strings of flags and a floor of boards",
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


def woollens(w):
    r = np.random.default_rng(12); w.part = "sleeve that hangs out"
    for a, b, t in ((0.4, 1.35, RUBY), (0.85, 1.75, JADE), (-0.1, 2.0, GOLD), (0.6, 2.55, W.BLUE), (0.15, 0.7, GOLD), (-0.35, 1.2, JADE)):
        d = np.array([math.cos(b) * math.cos(a), math.sin(a), math.sin(b) * math.cos(a)]); P = [d * 500, d * 540 - UP * 30, d * 545 - UP * 100, d * 535 - UP * 170]; w.rod(P, 74, 30, 42, t, normal=d, taper=lambda v: 1.1 - 0.25 * v); w.plate(P[-1] - UP * 24, d, UP, (62, 32, 26), W.BLUE if t != W.BLUE else RUBY)
    w.part = "heap of woollens"; C = []
    for i in range(26):
        y = 1 - 2 * (i + 0.5) / 26; a = 2.39996 * i + 0.4; C.append((np.array([math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)]), (RUBY, GOLD, JADE, W.BLUE, GOLD, JADE, RUBY)[i % 7], (W.BLUE, W.BLUE, GOLD, RUBY, JADE, W.BLUE, GOLD)[i % 7], W.unit(r.normal(size=3)), i % 3))
    for i in range(300):
        y = 1 - 2 * (i + 0.5) / 300; a = 2.39996 * i; d = np.array([math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)]); c = max(C, key=lambda q: float(q[0] @ d)); v = float((d - c[0]) @ c[3]); t = c[2] if c[4] < 2 and int(math.floor(v * 7.0)) % 2 else c[1]; w.plate(d * (478 + 12 * float(c[0] @ d)), W.unit(d * 0.8 + c[0] * 0.2), W.unit(np.cross(d, c[3]) + X * 0.001), (74, 16, 74), t)


def lady(w, h, f, k, coat, hat, sort, long=8):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "lady at the sale"
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 8) * k, f, 13 * k, 11, 9, 9, W.BLUE); w.plate(h + (f * 50 + s * 18 * e + u * 8) * k, f, u, (8, 8, 9), RUBY)
    w.plate(h + (f * 50 - u * 20) * k, f, s, (9, 8, 28 * k), RUBY); orb(w, h, 45 * k, 18, GOLD, 10)
    for m in range(long):
        w.ring(h - UP * (66 + 38 * m) * k, UP, (44, 56, 58, 62, 68, 74, 80, 84)[m] * k, 35 * k, 16, 13, coat if m % 4 != 3 else W.BLUE if coat != W.BLUE else GOLD)
    w.part = "hat of a lady"; w.ring(h + UP * 42 * k, UP, 80 * k, 11, 40 * k, 14, hat)
    for m in range(2):
        w.ring(h + UP * (62 + 26 * m) * k, UP, (42 - 9 * m) * k, 25 * k, 16, 10, hat)
    if sort == 1:
        for q in range(3):
            orb(w, h + (UP * 72 + f * (54 - 8 * q) + s * (26 * q - 26)) * k, 15 * k, 6, RUBY if hat != RUBY else GOLD, 8)
    elif sort == 2:
        w.rod([h + (UP * 66 + s * 46) * k, h + (UP * 116 + s * 60) * k, h + (UP * 156 + s * 36) * k], 24 * k, 11, 44 * k, W.BLUE if hat != W.BLUE else JADE, normal=f)
    else:
        for q in range(6):
            a = 1.047 * q; w.plate(h + (UP * 70 + f * 52 + s * 17 * math.cos(a)) * k + UP * 17 * math.sin(a) * k, f, s * math.cos(a) + UP * math.sin(a), (14 * k, 10, 17 * k), W.BLUE if hat != W.BLUE else GOLD)
    return f, s


def hall(w):
    A, B = np.array([470.0, -150.0, 560.0]), np.array([-470.0, -170.0, 560.0]); w.part = "cardigan"; n = W.unit(np.array([0, 0.35, 0.95])); L = [np.array([x, -262.0 - 34 * math.cos(x * 0.0044) , 640.0]) for x in np.linspace(-250, 250, 13)]
    for m, p in enumerate(L):
        for v in (-1, 0, 1):
            w.plate(p + W.unit(UP - Z * 0.35) * 47 * v, n, X, (43, 13, 38), (GOLD, RUBY, W.BLUE)[(m + v) % 3] if v else (RUBY if m % 2 else W.BLUE))
        if m % 3 == 1:
            w.ring(p + n * 16, n, 9, 8, 8, 6, W.BLUE)
    for e, h in ((1, A), (-1, B)):
        E = L[-1] if e > 0 else L[0]; w.rod([E + X * 22 * e + UP * 16, E + X * 72 * e + UP * 40, E + X * 116 * e + UP * 56], 62, 14, 46, GOLD, normal=n); f, s = lady(w, h, (-0.75 * e, 0.12, 0.62), 1.12, JADE if e > 0 else RUBY, RUBY if e > 0 else JADE, 2 if e > 0 else 0); w.part = "arm of a lady"
        for v in (0, 1):
            w.rod([h - UP * 82 - X * 52 * e + Z * (30 - 40 * v), h - UP * (96 - 10 * v) - X * 100 * e + Z * 44, E + X * 140 * e + UP * (52 + 18 * v)], 26, 24, 50, JADE if e > 0 else RUBY, normal=UP)
    lady(w, np.array([-840.0, -130.0, 300.0]), (0.7, 0.05, 0.7), 1.2, W.BLUE, RUBY, 1); lady(w, np.array([850.0, -130.0, 280.0]), (-0.7, 0.05, 0.7), 1.2, GOLD, W.BLUE, 0); lady(w, np.array([-560.0, -160.0, 60.0]), (0.2, 0.05, 0.9), 1.15, JADE, GOLD, 2); lady(w, np.array([600.0, -150.0, -30.0]), (-0.2, 0.05, 0.9), 1.15, RUBY, JADE, 1); w.part = "handbag"
    for c in (np.array([-720.0, -330.0, 380.0]), np.array([730.0, -330.0, 370.0])):
        w.plate(c, Z, UP, (74, 40, 58), RUBY); w.plate(c + UP * 24 + Z * 24, Z, X, (12, 9, 70), GOLD); w.rod([c + np.array([-26.0, 34, 0]), c + np.array([-20.0, 78, 0]), c + np.array([20.0, 78, 0]), c + np.array([26.0, 34, 0])], 9, 9, 40, GOLD, normal=Z)
    w.part = "table with a cloth"
    for e in (-1, 1):
        for j in range(6):
            z = 120.0 - 130 * j
            for i in (0, 1):
                w.plate(np.array([(760.0 + 104 * i) * e, -330.0, z]), UP, Z, (99, 14, 125), W.BLUE)
            w.plate(np.array([700.0 * e, -404.0, z]), X, Z, (128, 12, 125), (GOLD if j % 2 else RUBY) if e > 0 else (JADE if j % 2 else W.BLUE))
    w.part = "thing for sale"
    for e in (-1, 1):
        for j in range(6):
            c = np.array([770.0 * e, -318.0, 120.0 - 130 * j]); q = (j + (3 if e > 0 else 0)) % 6
            if q == 0:
                w.rod([c + UP * y for y in (10, 60, 110)], 14, 14, 50, GOLD, normal=Z)
                for m in range(3):
                    w.ring(c + UP * (168 - 22 * m), UP, 20 + 15 * m, 21, 10, 9, RUBY)
            elif q == 1:
                for m in range(4):
                    w.plate(c + UP * (16 + 24 * m) + X * (8 * (m % 2)), UP, X, (78, 20, 96), (GOLD, JADE, RUBY, W.BLUE)[m])
            elif q == 2:
                orb(w, c + UP * 54, 42, 15, JADE, 10); w.rod([c + UP * 46 + Z * 44, c + UP * 58 + Z * 72, c + UP * 90 + Z * 90], 16, 14, 32, JADE, normal=X); w.ring(c + UP * 56 - Z * 56, X, 24, 10, 10, 9, JADE); w.ring(c + UP * 104, UP, 9, 16, 9, 6, GOLD)
            elif q == 3:
                w.plate(c + UP * 90, W.unit(np.array([-0.9 * e, 0.2, 0.4])), UP, (110, 12, 140), W.BLUE); w.plate(c + UP * 90 + W.unit(np.array([-0.9 * e, 0.2, 0.4])) * 14, W.unit(np.array([-0.9 * e, 0.2, 0.4])), UP, (74, 9, 100), GOLD if e > 0 else RUBY)
            elif q == 4:
                w.rod([c + UP * y for y in (10, 70)], 16, 16, 60, W.BLUE, normal=Z); w.ring(c + UP * 104, UP, 58, 10, 26, 13, GOLD); w.ring(c + UP * 124, UP, 32, 28, 14, 10, GOLD); orb(w, c + UP * 124 + Z * 44, 14, 6, RUBY, 8)
            else:
                w.rod([c + UP * 60 + Z * v for v in (-50, 0, 50)], 52, 44, 48, RUBY, normal=UP); w.rod([c + UP * 100 - Z * 44, c + UP * 140 - Z * 44], 44, 44, 40, RUBY, normal=Z)
                for v in (-40, 40):
                    w.ring(c + UP * 22 + Z * v, X, 14, 16, 11, 8, GOLD)
    w.part = "roof beam"
    for z in (440.0, 180.0, -80.0, -340.0):
        for e in (-1, 1):
            w.rod([np.array([850.0 * e, 330.0, z]) * 1.0, np.array([560.0 * e, 520.0, z]), np.array([280.0 * e, 680.0, z]), np.array([0.0, 800.0, z])], 36, 36, 104, GOLD, normal=Z)
        w.rod([np.array([x, 560.0, z]) for x in np.linspace(-480, 480, 11)], 28, 28, 92, RUBY, normal=Z)
    w.part = "wall of the hall"
    for e in (-1, 1):
        for j in range(8):
            for m in range(6):
                p = np.array([890.0 * e, -500 + 142.0 * m, 420.0 - 140 * j])
                if np.linalg.norm(p) < 1050 and not (j % 2 and m in (3, 4)):
                    w.plate(p, X, UP, (134, 13, 136), JADE if m == 1 else W.BLUE)
    w.part = "tall window"
    for e in (-1, 1):
        for j in (1, 3, 5):
            z = 420.0 - 140 * j
            for m in range(4):
                for i in (-1, 1):
                    w.plate(np.array([890.0 * e, -110 + 70.0 * m, z + 31 * i]), X, UP, (54, 9, 62), (GOLD, JADE, RUBY, GOLD)[(m + (i > 0) + j) % 4])
    w.part = "string of flags"
    for q in range(13):
        x = -600.0 + 100 * q; p = np.array([x, 600.0 - 130 * math.sin(math.pi * q / 12), 560.0]); w.plate(p, UP, X, (8, 8, 94), W.BLUE); w.plate(p - UP * 34, Z, UP, (62, 9, 40), (RUBY, JADE, GOLD)[q % 3]); w.plate(p - UP * 72, Z, UP, (30, 9, 28), (RUBY, JADE, GOLD)[q % 3])
    w.part = "board of the hall"
    for i in range(-9, 10):
        for j in range(9):
            p = np.array([i * 104.0, GROUND, 790.0 - 180 * j - (90 if i % 2 else 0)])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, Z, (97, 14, 173), (W.BLUE, JADE, RUBY)[(i + 2 * j) % 3])


def build(w):
    woollens(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sleeve that hangs out", "heap of woollens", "cardigan", "lady at the sale", "hat of a lady", "arm of a lady", "handbag", "table with a cloth", "thing for sale", "roof beam", "wall of the hall", "tall window", "string of flags", "board of the hall")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Parasols", "membrane": "Stitches", "cytoplasm": ("Note", "braid"), "sky": "Leadlight"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
