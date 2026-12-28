"""A cross roads in a desert, with nothing on either road for ninety miles."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "redsince"
SEED = 5584
NAME = "It Has Been Red for Eleven Years"
DESCRIPTION = "He is a careful driver. He has never had so much as a scratch. He came up to it at twenty miles an hour, on a Tuesday, and it was red, and so he stopped. The core is the light. Nobody has ever seen the other two. After the first week he turned the engine off. He has put up a line for the washing and laid a bit of lawn, and he has got geraniums on the roof, which have done better than anyone expected. The post comes on Fridays. Every spring a camel goes past him on the right, without a signal, and he sounds his horn at it. A lady pulled up behind him in the fourth year. They have talked it over, and they do not think that it can be much longer. She has moved her deck chair up next to his. They both keep their seat belts on. If it does change, he is going to turn left, and she is going straight on."
ORIGIN = {
    "maker": "the careful driver",
    "today": "who came up to it at twenty miles an hour",
    "needs": "a round red light in a dark case with a hood and a pole, two small cars seen from behind with drivers in hats, geraniums in pots on a roof, a lawn with a low fence, a line of washing, a post box, two deck chairs, a camel with a saddle, tall cactus plants, dunes in stripes, a road with white lines and signs with arrows",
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
GROUND = -560.0


def red_light(w):
    w.part = "hood of the light"
    for q in range(17):
        a = 0.12 + (math.pi - 0.24) * (q + 0.5) / 17; d = np.array([math.cos(a), math.sin(a), 0])
        for m in range(3):
            w.plate(d * (548 + 5 * m) + Z * (90 + 92 * m) + UP * 0, d, Z, (2 * math.pi * 548 / 36.5, 14, 87), JADE)
    w.part = "rim of the light"; w.ring(Z * 20, Z, 512, 40, 28, 40, GOLD); w.part = "red light"
    for m in range(6):
        r = 46 + 82 * m; n = max(6, int(2 * math.pi * r / 88)); z = math.sqrt(490 ** 2 - r * r) if r < 488 else 40
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * r, math.sin(a) * r, z]); w.plate(d, d / np.linalg.norm(d), np.array([-math.sin(a), math.cos(a), 0]), (min(150, 80 * 490 / max(z, 200)), 14, 2 * math.pi * r / n - 6), RUBY)
    w.part = "case of the light"
    for i in range(-4, 5):
        for j in range(-5, 6):
            p = np.array([i * 126.0, j * 126.0, -520.0])
            if np.linalg.norm(p) < 1040:
                w.plate(p, Z, UP, (121, 15, 121), W.BLUE)
    for e in (-1, 1):
        for j in range(-5, 6):
            for k in range(3):
                p = np.array([590.0 * e, j * 126.0, -440.0 + 130 * k])
                if np.linalg.norm(p) < 1040:
                    w.plate(p, X, UP, (125, 15, 121), GOLD if j % 2 else W.BLUE)


def car(w, c, t, roof):
    """A small car seen from behind; c is on the road under its middle."""
    w.part = "wheel of a car"
    for e in (-1, 1):
        w.ring(c + X * 78 * e + UP * 34 + Z * 60, X, 26, 32, 18, 11, JADE); w.ring(c + X * 78 * e + UP * 34 - Z * 110, X, 26, 32, 18, 11, JADE)
    w.part = "small car"
    for m in range(4):
        w.rod([c + UP * 84 + Z * (90 - 66 * m) + X * v for v in (-70, 0, 70)], 72, 60, 66, t, normal=UP)
    for m in range(3):
        w.plate(c + UP * 212 + Z * (30 - 66 * m), UP, X, (62, 14, 172), t)
    for e in (-1, 1):
        w.rod([c + X * 84 * e + UP * 120 + Z * 72, c + X * 78 * e + UP * 200 + Z * 52], 14, 14, 84, t, normal=Z); w.plate(c + X * 86 * e + UP * 166 - Z * 40, X, UP, (150, 10, 66), W.BLUE)
    w.part = "lamp of a car"
    for e in (-1, 1):
        w.plate(c + X * 78 * e + UP * 92 + Z * 130, Z, UP, (26, 13, 34), GOLD if t != GOLD else RUBY)
    w.plate(c + UP * 76 + Z * 130, Z, X, (30, 11, 84), W.BLUE); w.rod([c + UP * 42 + Z * 134 + X * v for v in (-80, 0, 80)], 15, 15, 76, W.BLUE, normal=UP); w.part = "driver in a hat"; h = c + UP * 164 + X * 32 - Z * 20; orb(w, h, 27, 11, GOLD, 8); w.ring(h + UP * 24, UP, 38, 7, 16, 10, RUBY if t != RUBY else W.BLUE)
    if roof:
        w.part = "geranium in a pot"
        for q in range(4):
            p = c + UP * 222 + X * (48 * q - 72) + Z * (20 - 40 * (q % 2)); w.ring(p + UP * 16, UP, 17, 28, 11, 8, GOLD)
            for v in range(4):
                a = 1.57 * v + q; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(p + UP * 46 + d * 15, W.unit(d + UP), UP, (18, 9, 26), JADE)
            orb(w, p + UP * 76, 16, 7, RUBY, 8)


def camel(w, c):
    f = W.unit(np.array([-0.42, 0.0, -0.9])); f = W.unit(np.array([-0.9, 0, 0.42])); s = W.unit(np.cross(UP, f)); w.part = "camel"
    for m in range(6):
        w.ring(c + UP * (250 + 14 * math.sin(m * 1.1)) + f * (46 * m - 115), f, (50, 66, 72, 72, 64, 46)[m], 44, 18, 12, GOLD)
    for q in range(3):
        w.ring(c + UP * (330 + 26 * q), UP, 52 - 15 * q, 25, 18, 10, GOLD if q % 2 else RUBY)
    w.rod([c + UP * 250 + f * 150, c + UP * 230 + f * 200, c + UP * 290 + f * 244, c + UP * 370 + f * 250], 46, 42, 56, GOLD, normal=s, taper=lambda t: 1.15 - 0.4 * t); w.rod([c + UP * 408 + f * 236, c + UP * 402 + f * 290, c + UP * 388 + f * 332], 48, 40, 46, GOLD, normal=s, taper=lambda t: 1.1 - 0.35 * t)
    for e in (-1, 1):
        w.plate(c + UP * 442 + f * 224 + s * 16 * e, f, UP, (13, 10, 24), GOLD); w.plate(c + UP * 420 + f * 262 + s * 28 * e, s, f, (11, 9, 20), RUBY)
        for b, lean in ((112, 20), (-112, -16)):
            w.rod([c + UP * y + f * (b + lean * e * (y < 120)) + s * 32 * e for y in (190, 130, 70, 16)], 24, 22, 58, GOLD, normal=f, taper=lambda t: 1.15 - 0.4 * t)
    w.part = "saddle"
    for e in (-1, 1):
        w.plate(c + UP * 262 + s * 84 * e, s, UP, (96, 12, 110), RUBY); w.plate(c + UP * 262 + s * 95 * e, s, UP, (50, 9, 60), W.BLUE)


def desert(w):
    car(w, np.array([-150.0, GROUND + 12, 600.0]), GOLD, True); car(w, np.array([150.0, GROUND + 12, 700.0]), RUBY, False) if False else None
    car(w, np.array([-430.0, GROUND + 12, 640.0]), RUBY, False); camel(w, np.array([650.0, GROUND + 10, 330.0])); w.part = "lawn"
    for i in range(4):
        for j in range(3):
            w.plate(np.array([110.0 + 74 * i, GROUND + 18, 740.0 - 74 * j]), UP, X, (70, 13, 70), JADE)
    w.part = "low fence"
    for q in range(9):
        for z in (560.0,):
            w.rod([np.array([80.0 + 34 * q, GROUND + y, z]) for y in (26, 64)], 17, 11, 38, W.BLUE, normal=Z)
    w.rod([np.array([x, GROUND + 52, 548.0]) for x in np.linspace(66, 366, 6)], 11, 9, 58, W.BLUE, normal=Z); w.part = "deck chair"
    for x, t in ((150.0, RUBY), (280.0, GOLD)):
        c = np.array([x, GROUND + 26, 660.0])
        for m in range(5):
            w.plate(c + UP * (16 + 25 * m) + Z * (14 * m - 4), W.unit(-Z + UP * 0.6), X, (28, 10, 72), t if m % 2 else W.BLUE)
        for e in (-1, 1):
            w.rod([c + X * 46 * e + Z * -40, c + X * 46 * e + UP * 60 + Z * 20, c + X * 46 * e + UP * 136 + Z * 70], 10, 10, 70, GOLD if t != GOLD else RUBY, normal=X)
    w.part = "post box"; c = np.array([425.0, GROUND + 14, 640.0]); w.rod([c + UP * y for y in (10, 60, 110)], 16, 16, 50, W.BLUE, normal=Z); w.rod([c + UP * 154 + Z * v for v in (-34, 34)], 58, 52, 64, RUBY, normal=UP); w.plate(c + UP * 154 + Z * 74, Z, X, (12, 9, 36), W.BLUE); w.plate(c + UP * 206 + X * 30, X, UP, (12, 9, 44), GOLD)
    w.part = "line of washing"; A, B = np.array([-300.0, -160.0, 470.0]), np.array([-760.0, -120.0, 420.0])
    for p in (A, B):
        w.rod([np.array([p[0], y, p[2]]) for y in np.linspace(GROUND + 30, p[1], 6)], 14, 14, 76, W.BLUE, normal=Z)
    L = [A + (B - A) * v - UP * 60 * 4 * v * (1 - v) * 0.4 for v in np.linspace(0.04, 0.96, 10)]; w.rod(L, 7, 7, 48, GOLD, normal=Z)
    for q in range(6):
        v = 0.12 + 0.15 * q; p = A + (B - A) * v - UP * (60 * 4 * v * (1 - v) * 0.4 + 56)
        w.plate(p, Z, UP, (52, 9, 84), (W.BLUE, JADE, RUBY)[q % 3])
        if q % 2:
            for e in (-1, 1):
                w.plate(p + X * 40 * e + UP * 24, Z, W.unit(X * e - UP * 0.4), (26, 9, 34), (W.BLUE, JADE, RUBY)[q % 3])
    w.part = "tall cactus"
    for x, z, H, k in ((880.0, 130.0, 620, 1.0), (-880.0, 120.0, 700, 1.0), (760.0, -330.0, 800, 1.1), (-800.0, -330.0, 640, 1.1)):
        c = np.array([x, GROUND + 20, z]); n = int(H / 58)
        for m in range(n):
            w.ring(c + UP * (30 + 58 * m), UP, (48 if m < n - 1 else 30) * k, 50, 26, 9, JADE if m % 3 else W.BLUE)
        for e, y in ((-1, 0.38), (1, 0.52)):
            b = c + UP * H * y; w.rod([b + X * 64 * e, b + X * 118 * e + UP * 16, b + X * 136 * e + UP * 70, b + X * 134 * e + UP * 150], 48, 44, 52, JADE, normal=Z)
        orb(w, c + UP * (H + 26), 18, 8, RUBY, 9)
    w.part = "sign with an arrow"
    for e in (-1, 1):
        c = np.array([560.0 * e, 60.0, 250.0]); w.rod([np.array([c[0], y, c[2]]) for y in np.linspace(GROUND + 24, 0, 9)], 16, 16, 66, W.BLUE, normal=Z); w.plate(c + UP * 40, Z, X, (74, 14, 150), GOLD); w.plate(c + UP * 40 + Z * 15 - X * 14 * e, Z, X, (14, 9, 80), RUBY)
        for v in (-1, 1):
            w.plate(c + UP * (40 + 13 * v) + Z * 15 + X * 32 * e, Z, W.unit(X * e - UP * v), (12, 9, 42), RUBY)
    w.part = "white line of the road"
    for j in range(4):
        w.plate(np.array([0.0, GROUND + 20, 830.0 - 128 * j]), UP, Z, (26, 9, 78), W.BLUE)
    for i in range(-3, 4):
        w.plate(np.array([84.0 * i, GROUND + 20, 512.0]), UP, X, (40, 9, 70), W.BLUE)
    w.part = "dune"
    for i in range(-9, 10):
        for j in range(13):
            x, z = i * 112.0, 830.0 - 126 * j; far = max(0.0, abs(x) - 520); y = GROUND + 0.10 * far + 30 * math.sin(j * 0.9 + i * 0.7) * min(1.0, far / 200); p = np.array([x, y, z])
            if np.linalg.norm(p) < 1055:
                road = abs(i) <= 4 and True; w.part = "road" if abs(i) <= 2 else "dune"; w.plate(p, W.unit(np.array([-0.10 * np.sign(x) * (far > 0), 1, 0])), Z, (107, 14, 121), JADE if abs(i) <= 2 else (GOLD if (j + abs(i) // 2) % 2 else W.BLUE))


def build(w):
    red_light(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hood of the light", "rim of the light", "red light", "case of the light", "wheel of a car", "small car", "lamp of a car", "driver in a hat", "geranium in a pot", "camel", "saddle", "lawn", "low fence", "deck chair", "post box", "line of washing", "tall cactus", "sign with an arrow", "white line of the road", "road", "dune")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Parasols", "membrane": "Onlysomuch", "cytoplasm": ("Underarock", "rings"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
