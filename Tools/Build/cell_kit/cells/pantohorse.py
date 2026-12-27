"""The inside of a pantomime horse, in the wings, one minute before it goes on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "pantohorse"
SEED = 5442
NAME = "He Was Promised the Front This Year"
DESCRIPTION = "They shook hands on it. It was going to be turn and turn about. He has got a card from his mother, and it says good luck with the head. The core is Dennis. It is the part of Dennis that you get. It is in check trousers with a patch on, and it has got braces, and it is going to be there until the twelfth of January. Dennis gets the ears. Dennis has got a string that shuts one eye, and he can wink, and there is a lady in row C who writes to him. From here you do the legs, and you do the tail, with another string, and you have to do the tail when they say who is a clever boy. There is a hole. If you put your eye to it you can see a boy with an ice cream, looking straight at you. He is not laughing at the head. He is watching the back legs. He has nudged his sister."
ORIGIN = {
    "maker": "the back legs",
    "today": "who do the tail as well",
    "needs": "a huge round pair of check trousers with a patch, a pocket and crossed braces, a long body of cloth on hoops that runs away in brown patches, the inside of a horse's head at the far end with two ears and two strings, four legs with stripes down the sides and hooves, a hole with light coming in and an eye at it, a tail on a string, a zip with big teeth, a flask, half a sandwich, a card from his mother, a mouse with a ticket, a lamp on a wire, a pair of slippers, and a carrot",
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
def dennis(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); dip = lambda x, y: 34 * math.exp(-(x / 0.10) ** 2) * (1 if y < 0.35 else 0)
    w.part = "seam down the middle"
    for q in range(17):
        d = f(0, -1.15 + 0.092 * q); w.plate(d * 494, d, W.unit(UP - d * d[1]), (22, 16, 44), RUBY)
    w.part = "patch on the trousers"
    for x in range(5):
        for y in range(5):
            d = f(0.30 + 0.115 * x, -0.48 + 0.105 * y); w.plate(d * 530, d, W.unit(UP - d * d[1]), (52, 14, 50), JADE if (x + y) % 2 else W.BLUE)
    w.part = "stitch on the patch"
    for q in range(20):
        n, t = q // 5, (q % 5) / 4; a, b = ((0.24 + 0.57 * t, -0.55), (0.24 + 0.57 * t, 0.02), (0.22, -0.52 + 0.50 * t), (0.84, -0.52 + 0.50 * t))[n]; d = f(a, b); g = W.unit(UP - d * d[1]) if n < 2 else W.unit(np.cross(UP, d)); w.plate(d * 536, d, W.unit(g + 0.4 * np.cross(d, g)), (9, 12, 38), RUBY)
    w.part = "pocket with a button"
    for q in range(6):
        d = f(-0.72 + 0.085 * q, 0.13 + 0.03 * math.cos(q)); w.plate(d * 530, d, W.unit(np.cross(UP, d)), (24, 16, 42), RUBY)
    d = f(-0.50, 0.04); w.ring(d * 532, d, 22, 14, 16, 9, W.BLUE); w.part = "belt"
    for q in range(34):
        a = 2 * math.pi * q / 34; d = f(a, 0.55); w.plate(d * 524, d, np.cross(UP, d), (54, 24, 2 * math.pi * 524 * math.cos(0.55) / 34 - 4), RUBY)
    w.part = "braces"
    for e in (-1, 1):
        for q in range(8):
            t = q / 7; d = f((0.52 - 1.0 * t) * e, 0.68 + 0.30 * t); g = f((0.52 - 1.0 * t - 0.05) * e, 0.68 + 0.30 * t + 0.015); w.plate(d * (516 + 8 * (e > 0)), d, W.unit(g - d), (42, 9, 48), GOLD)
        d = f(0.55 * e, 0.60); w.ring(d * 546, d, 19, 12, 14, 8, W.BLUE)
    w.part = "check of the trousers"
    for m in range(17):
        b = -1.35 + 0.112 * m; K = max(6, 2 * round(2 * math.pi * 490 * math.cos(b) / 104))
        for q in range(K):
            a = 2 * math.pi * (q + 0.5) / K; d = f(a, b); x = (a + math.pi) % (2 * math.pi) - math.pi; w.plate(d * (488 - (30 if abs(x) < 0.10 and b < 0.35 else 0)), d, W.unit(np.cross(UP, d)), (52, 16, 2 * math.pi * 488 * math.cos(b) / K - 3), GOLD if (q + m) % 2 else W.BLUE if m % 2 else JADE)
    w.part = "shirt that has come out"
    for m in range(4):
        b = 0.68 + 0.19 * m; K = max(5, int(2 * math.pi * 490 * math.cos(b) / 80))
        for q in range(K):
            d = f(2 * math.pi * (q + 0.5 * (m % 2)) / K, b); w.plate(d * 490, d, W.unit(np.cross(UP, d)), (84, 16, 2 * math.pi * 490 * math.cos(b) / K - 4), W.BLUE)


def horse(w):
    w.part = "hoop"
    for k in range(4):
        z = 620.0 - 280 * k
        for q in range(34):
            b = -0.75 + (math.pi + 1.5) * (q + 0.5) / 34; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 790 + Z * z
            if np.linalg.norm(p) < 1080:
                w.plate(p, o, np.array([-o[1], o[0], 0]), (40, 26, 790 * (math.pi + 1.5) / 34 - 3), JADE)
    w.part = "cloth of the horse"
    for k in range(9):
        z = 660.0 - 118 * k; n = 28
        for q in range(n):
            b = -0.75 + (math.pi + 1.5) * (q + 0.5) / n; o = np.array([math.cos(b), math.sin(b), 0]); R = 858 - 26 * abs(math.cos(math.pi * (z - 620) / 280)); p = o * R + Z * z
            if np.linalg.norm(p) > 1108 or math.hypot(p[0] + 760, p[1] - 330, p[2] - 420) < 130 or abs(b - math.pi / 2) < 0.10:
                continue
            spot = math.sin(3.1 * b + 0.4) + math.sin(0.011 * z + 2.2 * b) > 0.75; w.plate(p, o, Z, (R * (math.pi + 1.5) / n - 4, 22, 114), RUBY if spot else GOLD)
    w.part = "zip"
    for k in range(20):
        z = 690.0 - 52 * k; p = np.array([26.0 * (-1) ** k, 850.0, z])
        if np.linalg.norm(p) < 1100:
            w.plate(p, UP, X, (32, 28, 66), W.BLUE)
    w.plate(np.array([0, 800.0, 560.0]), Z, UP, (44, 14, 84), JADE)
    w.part = "hole with light coming in"; c = np.array([-690.0, 290.0, 450.0]); f = W.unit(np.array([0.85, -0.35, 0.35])); w.ring(c, f, 104, 26, 26, 18, W.BLUE); w.part = "eye at the hole"; w.ring(c - f * 10, f, 60, 22, 26, 15, W.BLUE); w.ring(c - f * 6, f, 32, 22, 24, 10, JADE); w.plate(c - f * 4, f, W.unit(UP - f * f[1]), (30, 20, 30), RUBY)


def legs(w):
    for e in (-1, 1):
        for z, k in ((560.0, 1.0), (60.0, 1.0)):
            c = np.array([(560.0 if z > 300 else 700.0) * e, -330.0, z]); w.part = "leg of the horse"
            for m in range(6):
                p = c + UP * (110 - 62 * m) + X * e * 6 * math.sin(m); w.ring(p, UP, 88 - 9 * m, 58, 20, 14, GOLD if m % 2 else RUBY)
            w.part = "stripe down the leg"; w.rod([c + np.array([0, 130.0, 116]), c + np.array([0, -200.0, 74])], 24, 10, 50, W.BLUE, normal=Z); w.part = "hoof"
            for m in range(2):
                w.ring(c - UP * (262 + 34 * m), UP, 62 + 16 * m, 32, 34, 13, JADE)


def others(w):
    w.part = "ear seen from inside"
    for e in (-1, 1):
        c = np.array([330.0 * e, 700.0, -330.0])
        for m in range(5):
            w.ring(c + np.array([12.0 * m * e, 46 * m, 0]), W.unit(UP + X * 0.25 * e), 76 - 14 * m, 43, 16, 14 - 2 * m, RUBY)
    w.part = "string for a wink"; w.rod([np.array([-300.0, 650.0, 100.0]), np.array([-420.0, 500.0, 420.0]), np.array([-400.0, 330.0, 620.0])], 9, 9, 48, W.BLUE, normal=Z); w.ring(np.array([-400.0, 300.0, 630.0]), Z, 26, 10, 12, 10, JADE); w.part = "tail on a string"; P = [np.array([330.0 + 60 * math.sin(3 * t), 560.0 - 420 * t, 720.0]) for t in np.linspace(0, 1, 12)]; w.rod(P[:5], 9, 9, 36, W.BLUE, normal=Z); r = np.random.default_rng(12)
    for q in range(26):
        a = P[5 + q % 5] + np.array([r.uniform(-34, 34), r.uniform(-20, 20), r.uniform(-20, 20)]); w.plate(a, Z, W.unit(-UP + X * r.uniform(-0.3, 0.3)), (12, 10, 104), RUBY if q % 3 else JADE)
    w.part = "lamp on a wire"; c = np.array([-160.0, 690.0, 560.0]); w.rod([c + UP * 100, c + UP * 24], 7, 7, 36, JADE, normal=Z); w.ring(c + UP * 8, UP, 22, 26, 11, 9, RUBY); orb(w, c - UP * 34, 34, 18, W.BLUE, 11); w.part = "card from his mother"; c = np.array([600.0, 180.0, 610.0]); f = W.unit(np.array([-0.45, 0, 1.0])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (170, 9, 220), W.BLUE); write_(w, "GOOD", c + f * 10 + UP * 56, f, UP, 6.0, 7, RUBY); write_(w, "LUCK", c + f * 10 + UP * 2, f, UP, 6.0, 7, RUBY); w.ring(c + f * 10 - UP * 64, f, 26, 8, 9, 14, GOLD)
    for e in (-1, 1):
        w.plate(c + f * 11 - UP * 58 + s * 9 * e, f, UP, (6, 7, 12), JADE)
    w.part = "half a sandwich"; c = np.array([-150.0, -480.0, 660.0])
    for m, T in enumerate((GOLD, JADE, W.BLUE, GOLD)):
        w.plate(c + UP * 17 * m, UP, W.unit(X + Z * 0.3), (84 - 6 * (m % 3 == 1), 14, 116), T)
    w.part = "flask"; c = np.array([70.0, -520.0, 670.0])
    for m in range(6):
        w.ring(c + UP * 29 * m, UP, 38 if m < 4 else 28, 27, 14, 11, W.BLUE if m > 3 else JADE if m % 2 else RUBY)
    w.part = "mouse with a ticket"; c = np.array([250.0, -500.0, 660.0]); orb(w, c, np.array([36, 46, 34]), 24, W.BLUE, 11); orb(w, c + UP * 62, 29, 16, W.BLUE, 10)
    for e in (-1, 1):
        w.ring(c + np.array([26.0 * e, 96, 0]), Z, 18, 10, 12, 8, GOLD); w.plate(c + np.array([11.0 * e, 68, 32]), Z, UP, (9, 8, 9), RUBY)
    w.plate(c + np.array([54.0, 6, 22]), Z, W.unit(UP + X * 0.3), (42, 7, 74), RUBY); w.part = "slipper"
    for e in (0, 1):
        c = np.array([-270.0 - 92 * e, -560.0, 560.0 + 40 * e]); w.rod([c - Z * 60, c + Z * 80], 74, 40, 34, JADE if e else RUBY, normal=UP); orb(w, c + np.array([0, 34, 66.0]), 24, 12, W.BLUE, 9)
    w.part = "carrot"; a = np.array([480.0, -590.0, 700.0]); g = W.unit(np.array([-0.8, 0.3, 0.3]))
    for m in range(6):
        w.ring(a + g * 25 * m, g, 32 - 5 * m, 23, 13 - m, 10 - m, GOLD)
    for q in range(5):
        w.plate(a - g * 40 + UP * 9 * (q - 2), Z, W.unit(-g + UP * 0.35 * (q - 2)), (10, 9, 62), JADE)


def build(w):
    dennis(w)
    others(w)
    legs(w)
    horse(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "seam down the middle", "patch on the trousers", "stitch on the patch", "pocket with a button", "belt", "braces", "check of the trousers", "shirt that has come out", "hoop", "cloth of the horse", "zip", "hole with light coming in", "eye at the hole", "leg of the horse", "stripe down the leg", "hoof", "ear seen from inside", "string for a wink", "tail on a string", "lamp on a wire", "card from his mother", "half a sandwich", "flask", "mouse with a ticket", "slipper", "carrot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rockinghorse", "membrane": "Trojanhorse", "cytoplasm": ("Gallop", "streams"), "sky": "Presentforyou"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
