"""Underneath two apple trees and a hammock, at twenty past four on a Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "wayofgettingout"
SEED = 5451
NAME = "There Is a Way of Getting Out"
DESCRIPTION = "There is a way of getting out of a hammock, and it is on the label, and the label is underneath. The core is Uncle Neville. He got in after lunch. He got in very well, and everybody clapped. Then he tried to turn over. The net has gone round him one and a half times. He is looking down at you through the holes with his hat still on. He has told them that he is having a rest. They have all sat down to tea. He can hear the spoons. The dog has had his sandwich, very slowly, and looked at him all the way through it. The children have found out that if you give it a push it goes round. He has told them that he likes it. It will be dark at nine. The apples have started to come down, one at a time."
ORIGIN = {
    "maker": "the dog",
    "today": "who looked at him all the way through it",
    "needs": "a face in a net with a straw hat on, spectacles that have slipped and a moustache, a net of knotted diamonds that goes all round him and gathers to a ring at both ends, ropes to two apple trees with rough bark, branches that meet over the top with leaves and apples, apples on their way down, a tea table with a pot, cups, and a cake with a slice out, four people round it with their backs to him, a dog with a sandwich, a small boy with his arms out for a push, a label with writing on it, a slipper that fell off, a newspaper, and a wheelbarrow",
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
def face_(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); tip = 0.16
    w.part = "spectacles"
    for e in (-1, 1):
        d = f(0.36 * e, 0.10 + 0.07 * e); w.ring(d * 532, d, 96, 16, 22, 24, RUBY); w.part = "his eye"; w.ring(d * 522, d, 40, 14, 26, 14, W.BLUE); w.ring(d * 526, d, 12, 18, 18, 7, RUBY); w.part = "spectacles"
        for q in range(6):
            d2 = f(e * (0.60 + 0.15 * q), 0.12 + 0.07 * e); w.plate(d2 * 516, d2, W.unit(np.cross(UP, d2)), (15, 14, 66), RUBY)
    w.plate(f(0, 0.12) * 540, Z, W.unit(X + UP * tip), (15, 14, 100), RUBY); w.part = "his nose"; orb(w, f(0.0, -0.06) * 545, np.array([46, 58, 44]), 30, GOLD, 14); w.part = "his moustache"
    for e in (-1, 1):
        for q in range(7):
            t = q / 6.0; d = f(e * (0.05 + 0.40 * t), -0.27 - 0.10 * t); w.plate(d * 524, d, W.unit(-UP + X * e * (0.3 + 0.7 * t) - d * np.dot(-UP + X * e * (0.3 + 0.7 * t), d)), (26, 24, 78 - 34 * t), W.BLUE)
    w.part = "his mouth"
    for q in range(7):
        d = f(-0.15 + 0.05 * q, -0.55 + 0.012 * (q - 3) ** 2 * 0.6); w.plate(d * 505, d, W.unit(np.cross(UP, d)), (18, 16, 24), RUBY)
    w.part = "straw hat"
    for m in range(5):
        b = 0.62 + 0.17 * m; n = max(8, int(2 * math.pi * 520 * math.cos(b) / 66))
        for q in range(n):
            a = 2 * math.pi * q / n; d = f(a, b); w.plate(d * 520, d, W.unit(W.unit(np.cross(UP, d) + 1e-6 * X) + UP * 0.5 * (-1) ** (q + m)), (22, 17, 74), GOLD if m else RUBY)
    n = 46
    for m in range(3):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; o = np.array([math.sin(a), 0, math.cos(a)]); R = 500 + 48 * m; w.plate(o * R + UP * (300 - 9 * m), W.unit(UP + o * 0.2), np.array([math.cos(a), 0, -math.sin(a)]), (42, 14, 2 * math.pi * R / n - 6), GOLD)
    w.part = "his head"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v < 0.55:
            w.plate(d * 480, d, W.unit(np.cross(d, UP) + 0.01 * X), (62, 16, 64), GOLD if v > -0.62 else JADE)


def hammock(w):
    """The net: a long lemon from tree to tree, all of it knotted diamonds."""
    A = np.array([-1.0, 0.0, 0.0]); B = W.unit(np.cross(A, UP)); C = np.cross(B, A); n = 16; K = 17
    def P(k, q):
        t = -1 + 2 * k / K; a = 2 * math.pi * (q + 0.5 * (k % 2)) / n; R = 610 * (1 - abs(t) ** 1.7) ** 1.15 + 30; return A * t * 800 + (B * math.cos(a) + C * math.sin(a)) * R + (Z * 470 + UP * 150) * abs(t) ** 2.2
    for k in range(K):
        for q in range(n):
            a = P(k, q)
            for s in ((0, 1) if k % 2 else (-1, 0)):
                b = P(k + 1, q + s); m = (a + b) / 2
                if m[2] > 420 and abs(m[0]) < 330 and -260 < m[1] < 260 and (k + q) % 1 == 0 and abs(m[0]) + abs(m[1]) < 330:
                    continue
                if 520 < np.linalg.norm(m) < 1080:
                    w.part = "string of the hammock"; w.plate(m, W.unit(m - A * np.dot(m, A) + 1e-6 * X), b - a, (13, 13, np.linalg.norm(b - a) - 26), JADE)
            if 540 < np.linalg.norm(a) < 1080:
                w.part = "knot"; w.plate(a, W.unit(a), A, (24, 24, 24), W.BLUE)
    w.part = "ring at the end"
    for e in (-1, 1):
        E = A * 826 * e + Z * 490 + UP * 158; w.ring(E, Z, 40, 16, 14, 12, RUBY); w.part = "rope to a tree"; w.rod([E + A * 44 * e, E + A * 90 * e + UP * 40 - Z * 20], 24, 24, 34, GOLD, normal=Z); w.part = "ring at the end"
    w.part = "label"; c = np.array([200.0, -640.0, 330.0]); f = W.unit(np.array([0.1, -0.35, 1.0])); w.plate(c, f, W.unit(UP + X * 0.1), (150, 10, 96), W.BLUE)
    for m in range(4):
        w.plate(c + f * 9 + UP * (30 - 20 * m), f, X, (7, 6, 118 - 22 * (m == 3)), RUBY)


def trees(w):
    r = np.random.default_rng(16)
    for e in (-1, 1):
        w.part = "bark"
        for m in range(17):
            y = -640.0 + 74 * m; x = (965 - 0.00030 * (y - 100) ** 2) * e; z = 380.0
            R = 74 + 26 * math.exp(-(y + 640) / 160)
            for q in range(9):
                a = 2 * math.pi * (q + 0.5 * (m % 2)) / 9; o = np.array([math.cos(a), 0, math.sin(a)]); p = np.array([x, y, z]) + o * R
                if np.linalg.norm(p) < 1110:
                    w.plate(p, W.unit(o + UP * 0.15), UP, (44, 22, 66), RUBY if (q + m) % 3 else GOLD)
        w.part = "branch"; T0 = np.array([850.0 * e, 500.0, 370.0])
        for q, (p1, p2) in enumerate((([590.0, 720.0, 330.0], [130.0, 810.0, 380.0]), ([660.0, 600.0, 520.0], [380.0, 640.0, 640.0]), ([640.0, 720.0, 80.0], [260.0, 800.0, -300.0]))):
            p1 = np.array(p1) * np.array([e, 1, 1]); p2 = np.array(p2) * np.array([e, 1, 1]); w.rod([T0, p1, p2], 50 - 6 * q, 46 - 6 * q, 54, RUBY, normal=Z, taper=lambda t: 1 - 0.55 * t); P = W.resample(np.array([T0, p1, p2]), 74.0)
            for i, c in enumerate(P):
                for m in range(4):
                    d = W.unit(np.array([r.uniform(-1, 1), r.uniform(-0.6, 1.1), r.uniform(-0.8, 1)])); w.part = "apple leaf"; k = c + d * r.uniform(66, 104)
                    if 600 < np.linalg.norm(k) < 1090:
                        w.plate(k, W.unit(np.cross(d, X) + 0.2 * Z), d, (36, 8, 72), JADE)
                if i % 3 == 1:
                    w.part = "apple"; k = c - UP * 88
                    if np.linalg.norm(k) < 1060:
                        orb(w, k, 38, 20, RUBY if i % 2 else GOLD, 11); w.plate(k + UP * 48, Z, UP, (7, 7, 24), GOLD)
    w.part = "apple coming down"
    for c in ([-420.0, 330.0, 700.0], [470.0, 120.0, 690.0]):
        c = np.array(c); orb(w, c, 40, 22, RUBY, 11)
        for q in (-1, 0, 1):
            w.plate(c + np.array([24.0 * q, 88 + 12 * (q == 0), 0]), Z, UP, (6, 6, 56), W.BLUE)


def tea(w):
    w.part = "tea table"; c = np.array([-530.0, -450.0, 560.0]); w.ring(c, UP, 150, 14, 60, 26, W.BLUE); w.ring(c, UP, 84, 14, 62, 16, W.BLUE); w.ring(c, UP, 30, 14, 40, 7, W.BLUE); w.rod([c - UP * 14, c - UP * 150], 34, 34, 44, GOLD, normal=Z); w.part = "teapot"; t = c + np.array([-20.0, 58, 20]); orb(w, t, np.array([44, 36, 40]), 24, JADE, 11); w.rod([t + X * 40, t + np.array([78.0, 30, 0])], 14, 14, 24, JADE, normal=Z); w.ring(t - X * 54, Z, 22, 8, 9, 9, JADE); w.part = "cake with a slice out"
    for q in range(9):
        a = 0.5 + 0.70 * q; o = np.array([math.cos(a), 0, math.sin(a)])
        if q < 8:
            for m in range(2):
                w.plate(c + np.array([90.0, 26 + 26 * m, -10]) + o * 34, UP, o, (22, 22, 44), GOLD if m else RUBY)
    w.part = "somebody at the table"
    for q, (x, z, T, H) in enumerate(((-150, 90, RUBY, GOLD), (-40, 190, JADE, RUBY), (120, 150, GOLD, W.BLUE), (190, 10, RUBY, JADE))):
        folk(w, c + np.array([x, -120.0, z]), W.unit(np.array([-x * 1.0, 0, -z * 1.0])), T, 1.15, H)
    w.part = "dog with a sandwich"; c = np.array([440.0, -470.0, 660.0]); orb(w, c, np.array([44, 60, 46]), 30, GOLD, 12); h = c + np.array([-12.0, 96, 24]); orb(w, h, np.array([44, 38, 42]), 24, GOLD, 12); w.plate(h + np.array([-14.0, -8, 56]), Z, UP, (40, 34, 32), W.BLUE); w.plate(h + np.array([-14.0, 8, 78]), Z, X, (14, 10, 20), RUBY)
    for e in (-1, 1):
        w.plate(h + np.array([50.0 * e, -4, 0]), X, W.unit(UP + X * 0.2 * e), (34, 13, 66), RUBY); w.plate(h + np.array([17.0 * e, 14, 46]), Z, UP, (9, 8, 14), RUBY); w.rod([c + np.array([26.0 * e, -34, 34]), c + np.array([28.0 * e, -84, 48])], 24, 24, 26, GOLD, normal=Z)
    w.part = "sandwich"
    for m in range(3):
        w.plate(h + np.array([-14.0, -44 + 11 * m, 74]), UP, X, (54, 9, 84), JADE if m == 1 else W.BLUE)
    w.part = "small boy with his arms out"; c = np.array([640.0, -300.0, 480.0]); folk(w, c - UP * 90, W.unit(np.array([-1.0, 0, 0.3])), JADE, 1.3, RUBY)
    for e in (-1, 1):
        w.rod([c + np.array([-20.0, 16, 26 * e]), c + np.array([-100.0, 34, 26 * e])], 17, 17, 30, GOLD, normal=UP)
    w.part = "slipper"; c = np.array([110.0, -620.0, 740.0]); w.rod([c - X * 66, c + X * 66], 54, 14, 34, RUBY, normal=UP); w.rod([c + X * 10 + UP * 20, c + X * 62 + UP * 10], 52, 26, 28, JADE, normal=UP); w.part = "newspaper"
    for q in range(3):
        w.plate(np.array([-150.0 + 26 * q, -610.0 + 13 * q, 700.0]), W.unit(UP + Z * 0.6 + X * 0.2 * (q - 1)), X, (110, 7, 140), W.BLUE)
    w.part = "wheelbarrow"; c = np.array([700.0, -520.0, 260.0]); w.ring(c + np.array([-120.0, -40, 0]), Z, 40, 20, 14, 13, RUBY)
    for z in (-1, 1):
        w.rod([c + np.array([-120.0, -40, 24 * z]), c + np.array([0.0, 6, 50 * z]), c + np.array([110.0, 40, 54 * z])], 15, 15, 44, GOLD, normal=Z); w.plate(c + np.array([-10.0, 46, 52 * z]), W.unit(Z * z - UP * 0.3), X, (74, 12, 150), JADE)


def build(w):
    face_(w)
    tea(w)
    hammock(w)
    trees(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spectacles", "his eye", "his nose", "his moustache", "his mouth", "straw hat", "his head", "string of the hammock", "knot", "ring at the end", "rope to a tree", "label", "bark", "branch", "apple leaf", "apple", "apple coming down", "tea table", "teapot", "cake with a slice out", "somebody at the table", "dog with a sandwich", "sandwich", "small boy with his arms out", "slipper", "newspaper", "wheelbarrow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Butterflies", "cytoplasm": ("Teacup", "streams"), "sky": "Swinging"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
