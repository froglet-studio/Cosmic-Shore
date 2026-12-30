"""The bottom of a bath, at a quarter to eight, with a queue outside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "spiderbath"
SEED = 5423
NAME = "They Have Put a Towel Down for Him"
DESCRIPTION = "He did not come up the plug hole. Everybody says that. He came in at the window like anybody else, and he only stopped to look over the edge. The core is him. It is the sides. They look all right from the top, and then you get four of your feet on them, and it is like a hill made out of plates. He has tried it nineteen times. He has got a run up now. There is a family of five on the landing, and one of them has got a train. The mother is not frightened of him. She just does not want to be in there with him while she thinks about how she is not. So somebody has hung a towel over the edge. It is the good one with the stripes. It comes right down to the bottom like a road. They have all gone out and shut the door, and they are being very quiet, so that he can do it by himself. He has seen it. He is wondering what it is that they want."
ORIGIN = {
    "maker": "somebody on the landing",
    "today": "who has got a train",
    "needs": "a white bath from the bottom with its sides going up and curling over at the edge, a row of tiles above it, a spider as big as a car with eight long legs and eight eyes and hair on him, a striped towel like a road with a fringe, a plug on a chain, a plug hole with a cross in it, two taps with a drip, a slope of water with rings, soap with a mark in it, a duck, a sponge, a tooth brush, a flannel, an eye at the key hole, foam that is left, and a hair",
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
def spider(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "eye of the spider"
    for a, b, R in ((-0.20, 0.16, 74), (0.20, 0.16, 74), (-0.50, 0.24, 48), (0.50, 0.24, 48), (-0.17, 0.48, 40), (0.17, 0.48, 40), (-0.52, 0.56, 34), (0.52, 0.56, 34)):
        d = f(a, b); c = d * 520; w.ring(c, d, R * 0.80, 34, R * 0.38, max(8, int(R / 4)), GOLD); w.ring(c + d * 10, d, R * 0.42, 34, R * 0.40, 8, RUBY); w.plate(c + d * 30 + W.unit(UP + X * 0.5) * R * 0.3, d, UP, (R * 0.26, 10, R * 0.26), W.BLUE)
    w.part = "fang of the spider"
    for e in (-1, 1):
        w.rod([np.array([95.0 * e, -130.0, 490.0]), np.array([110.0 * e, -240.0, 560.0]), np.array([80.0 * e, -330.0, 590.0]), np.array([34.0 * e, -390.0, 590.0])], 84, 74, 52, lambda k, n: GOLD if k > n * 0.6 else RUBY, normal=Z, taper=lambda t: 1 - 0.7 * t)
    w.part = "feeler of the spider"
    for e in (-1, 1):
        w.rod([np.array([230.0 * e, -130.0, 470.0]), np.array([350.0 * e, -60.0, 620.0]), np.array([330.0 * e, -260.0, 730.0]), np.array([290.0 * e, -330.0, 750.0])], 46, 42, 50, RUBY, normal=Z, taper=lambda t: 1 - 0.35 * t)
    w.part = "leg of the spider"
    for e in (-1, 1):
        for q in range(4):
            a = (0.62, 0.20, -0.25, -0.72)[q]; g = np.array([math.cos(a) * e, 0, math.sin(a)]); P = [g * 470 + UP * -60, g * 690 + UP * (330 + 40 * (q % 2)), g * 860 + UP * (180 + 30 * q), g * 930 + UP * -150, g * 900 + UP * -430]
            P = [p if np.linalg.norm(p) < 1080 else p * 1080 / np.linalg.norm(p) for p in P]; w.rod(P, 62, 56, 60, lambda k, n: GOLD if k % 5 == 4 else RUBY, normal=W.unit(np.cross(g, UP)), taper=lambda t: 1 - 0.6 * t)
    w.part = "hair of the spider"; r = np.random.default_rng(2)
    for q in range(90):
        d = W.unit(r.normal(size=3)); 
        if d[2] > 0.72 and abs(d[1]) < 0.65:
            continue
        w.plate(d * 548, W.unit(np.cross(d, r.normal(size=3))), W.unit(d + UP * 0.4), (8, 8, 74), GOLD)
    w.part = "spider"; N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 490, d, W.unit(np.cross(d, UP) + 0.01 * X), (54, 17, 54), RUBY if abs(math.sin(5 * d[1] + 2.4 * abs(d[0]))) > 0.22 else GOLD)


def side(b, k):
    """The bath across: a flat floor, a round corner and a side that leans out."""
    x = abs(b)
    if x < 0.42:
        p = np.array([x / 0.42 * 430, -640.0]); n = np.array([0.0, -1.0])
    elif x < 0.72:
        t = (x - 0.42) / 0.30 * 1.32; p = np.array([430 + 300 * math.sin(t), -340 - 300 * math.cos(t)]); n = np.array([math.sin(t), -math.cos(t)])
    else:
        t = 1.32; q = (x - 0.72) / 0.28; g = np.array([math.cos(t), math.sin(t)]); p = np.array([430 + 300 * math.sin(t), -340 - 300 * math.cos(t)]) + g * 640 * q; n = np.array([math.sin(t), -math.cos(t)])
    e = 1 if b >= 0 else -1; return np.array([p[0] * e, p[1], 0]), np.array([n[0] * e, n[1], 0])


def bath(w):
    w.part = "bath"
    for k in range(11):
        z = 780.0 - 104 * k
        for q in range(27):
            b = -1 + 2 * (q + 0.5) / 27; p, n = side(b, k); p = p + Z * z
            if np.linalg.norm(p) > 1118 or b < 0 and False:
                continue
            w.plate(p, n, Z, (84 if abs(b) < 0.72 else 162, 22, 100), W.BLUE if (k + abs(q - 13) // 3) % 4 else JADE)
    w.part = "edge of the bath"
    for e in (-1, 1):
        for k in range(10):
            z = 640.0 - 104 * k; c = np.array([905.0 * e, 380.0, z])
            for m in range(4):
                t = 0.2 + 0.8 * m; o = np.array([math.cos(t) * e, math.sin(t), 0]); p = c + o * 46
                if np.linalg.norm(p) < 1125:
                    w.plate(p, o, Z, (40, 18, 99), JADE)
    w.part = "tile"
    for x in range(-5, 6):
        for y in range(3):
            p = np.array([130.0 * x, 560.0 + 128 * y, -420.0 + 0 * y])
            if np.linalg.norm(p) < 1120:
                w.plate(p, Z, UP, (123, 20, 121), JADE if (x + y) % 2 else W.BLUE)


def towel(w):
    w.part = "towel like a road"; P = [np.array([-880.0, 470.0, 330.0]), np.array([-820.0, 380.0, 345.0]), np.array([-770.0, 60.0, 370.0]), np.array([-700.0, -240.0, 400.0]), np.array([-590.0, -470.0, 450.0]), np.array([-420.0, -570.0, 540.0]), np.array([-250.0, -590.0, 640.0]), np.array([-120.0, -585.0, 740.0])]
    P = W.resample(np.array(P), 64.0) if True else P
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i]); s = W.unit(np.cross(g, np.array([0.9, 0.6, 0.2]) if P[i][1] > -430 else UP)); n = np.cross(s, g); s = W.unit(Z * 0.9 + X * 0.45 - g * ((Z * 0.9 + X * 0.45) @ g)); n = np.cross(s, g); n = n if n @ np.array([1.0, 1.0, 0.4]) > 0 else -n
        for x in range(-2, 3):
            w.plate((P[i] + P[i + 1]) / 2 + s * 58 * x + n * (36 + 4 * (x % 2)), n, g, (55, 14, 61), GOLD if i % 3 else RUBY)
    w.part = "fringe of the towel"; g = W.unit(P[-1] - P[-2]); s = W.unit(Z * 0.9 + X * 0.45 - g * ((Z * 0.9 + X * 0.45) @ g))
    for q in range(12):
        w.plate(P[-1] + g * 34 + s * 26 * (q - 5.5) + UP * 34, UP, g, (9, 9, 48), W.BLUE)


def things_(w):
    w.part = "tap"
    for e in (-1, 1):
        c = np.array([330.0 * e, 520.0, 30.0]); w.rod([c - Z * 260, c, c + np.array([0, -20.0, 80]), c + np.array([0, -110.0, 100])], 74, 70, 56, GOLD, normal=X); w.ring(c + np.array([0, 60.0, -30]), UP, 30, 60, 20, 10, GOLD)
        for q in range(4):
            a = math.pi * q / 2 + 0.4; w.plate(c + np.array([62 * math.cos(a), 104, -30 + 62 * math.sin(a)]), UP, np.array([math.cos(a), 0, math.sin(a)]), (30, 28, 84), GOLD)
        w.plate(c + np.array([0, 128.0, -30]), UP, X, (44, 14, 44), JADE if e > 0 else RUBY)
    w.part = "drip"; w.plate(np.array([330.0, 330.0, 130.0]), Z, UP, (22, 22, 46), W.BLUE); w.plate(np.array([330.0, 230.0, 300.0]), Z, UP, (18, 18, 34), W.BLUE); w.part = "plug hole"; c = np.array([150.0, -590.0, 700.0]); A = W.unit(UP + Z * 0.35); w.ring(c, A, 92, 20, 26, 20, GOLD); w.ring(c - A * 4, A, 56, 14, 22, 14, RUBY)
    for a in (0.0, 1.5708):
        g = X * math.cos(a) + W.unit(Z - A * A[2]) * math.sin(a); w.plate(c + A * 6, A, g, (15, 13, 170 if a == 0 else 76), GOLD)
    w.part = "plug on a chain"; c = np.array([430.0, -520.0, 690.0]); g = W.unit(np.array([-0.3, 0.8, 0.6])); w.ring(c, g, 30, 46, 58, 9, RUBY); w.ring(c + g * 32, g, 40, 18, 40, 10, RUBY); P = np.array([c + g * 50, c + np.array([90.0, 60, -20]), np.array([640.0, -330.0, 560.0]), np.array([760.0, 0.0, 440.0]), np.array([800.0, 330.0, 330.0])]); P = W.resample(P, 27.0)
    for i, p in enumerate(P):
        w.plate(p, Z, W.unit(X + UP * (-1) ** i), (13, 13, 20), GOLD)
    w.part = "duck"; c = np.array([560.0, -440.0, 560.0]); orb(w, c, np.array([100, 66, 72]), 50, GOLD, 13); h = c + np.array([-62.0, 94, 20]); orb(w, h, 52, 28, GOLD, 12); w.plate(h + np.array([-54.0, -8, 22]), UP, W.unit(X - Z * 0.5), (44, 16, 54), RUBY); w.plate(h + np.array([-24.0, 14, 46]), Z, UP, (15, 10, 17), RUBY); w.plate(c + np.array([96.0, 48, 0]), W.unit(UP - X * 0.6), X, (54, 15, 54), GOLD); w.part = "soap with a mark in it"; c = np.array([-90.0, -570.0, 850.0]); w.plate(c, W.unit(UP + Z * 0.3), W.unit(X + Z * 0.2), (100, 42, 170), JADE); w.plate(c + W.unit(UP + Z * 0.3) * 26, W.unit(UP + Z * 0.3), W.unit(X + Z * 0.2), (34, 9, 110), W.BLUE); w.part = "tooth brush"; a = np.array([650.0, -470.0, 760.0]); b = np.array([700.0, -120.0, 660.0]); w.rod([a, b], 26, 15, 60, JADE, normal=Z); g = W.unit(b - a)
    for q in range(7):
        w.plate(b - g * (10 + 15 * q) + Z * 36, W.unit(g), Z, (30, 10, 50), W.BLUE)
    w.part = "foam that is left"; r = np.random.default_rng(10)
    for q in range(26):
        R = r.uniform(14, 34); x = r.uniform(-330, 330); w.ring(np.array([x, -596.0, r.uniform(560, 830)]), W.unit(UP + Z * 0.5), R, 9, 8, max(7, int(R / 2.6)), W.BLUE)
    w.part = "eye at the key hole"; c = np.array([-560.0, 700.0, 330.0]); f = W.unit(np.array([0.4, -0.5, 1.0])); w.ring(c, f, 96, 24, 34, 20, GOLD); w.ring(c + f * 4, f, 60, 20, 24, 15, W.BLUE); w.ring(c + f * 8, f, 36, 20, 20, 11, JADE); w.plate(c + f * 10, f, UP, (38, 18, 38), RUBY); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for m in range(3):
        w.plate(c - u * (118 + 34 * m), f, s, (30, 24, 56 + 30 * m), GOLD)


def build(w):
    spider(w)
    towel(w)
    things_(w)
    bath(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the spider", "fang of the spider", "feeler of the spider", "leg of the spider", "hair of the spider", "spider", "bath", "edge of the bath", "tile", "towel like a road", "fringe of the towel", "tap", "drip", "plug hole", "plug on a chain", "duck", "soap with a mark in it", "tooth brush", "foam that is left", "eye at the key hole")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fairwheel", "membrane": "Swimmingbaths", "cytoplasm": ("Bathnight", "rings"), "sky": "Itwasthisbig"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Liverwort", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
