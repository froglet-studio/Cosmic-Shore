"""Larkin's, everything electrical, opposite the station, at one minute to six."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "turnthemoff"
SEED = 5567
NAME = "He Is Going to Turn Them All Off"
DESCRIPTION = "There are two hundred lamps in Larkin's, and Mr Larkin keeps them all on, because you cannot sell one that is off. You can see it from the hills. The core is the big one from the window. Word got about in the spring. The first of them only came from the next street, and then there was a party from the coast, and now they come from three counties. It takes some of them nearly all their lives to get here, which is a week and a half. They have each brought one bag. They have not touched anything. They have stood here since it got dark, with their wings folded, and somebody at the back has been crying a little, in a good way. It is one minute to six. Mr Larkin has got his coat on, and his finger is on the switch. He looked round to see that everything was in order. He has been standing like that for some time now. He has never been late for his tea before."
ORIGIN = {
    "maker": "the party from the coast",
    "today": "who have each brought one bag",
    "needs": "a lamp as big as the room with a glass globe in bands and a brass cap, two walls of shelves full of lamps with shades, round lamps, lamps with long necks and lamps in the shape of a flower, lamps that hang on cords, a crowd of moths with folded wings, feathery feelers and big eyes, each with a small suitcase, Mr Larkin in his coat and hat with a finger on a big switch and a floor in stripes",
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


def big_lamp(w):
    w.part = "brass of the big lamp"
    for m, (y, R) in enumerate(((470.0, 190), (508.0, 130), (548.0, 80))):
        w.ring(UP * y, UP, R, 38, 34, 26 - 6 * m, GOLD if m % 2 == 0 else RUBY)
    w.rod([UP * y for y in (590, 680, 770, 860, 950)], 24, 24, 86, GOLD, normal=Z)
    for m, (y, R) in enumerate(((-486.0, 150), (-524.0, 96))):
        w.ring(UP * y, UP, R, 36, 34, 22 - 6 * m, GOLD)
    w.part = "glass of the big lamp"
    for m in range(13):
        v = -1.17 + 0.195 * m; R = 484 * math.cos(v); n = 24 if abs(v) < 0.9 else 12; t = GOLD if m in (6,) else W.BLUE if m % 2 else JADE
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 480, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 14, 2 * math.pi * R / n - 12), t)


def lamp(w, p, sort, t):
    """A lamp that stands at p."""
    o = W.BLUE if t != W.BLUE else GOLD; w.part = "foot of a lamp"; w.ring(p + UP * 8, UP, 26, 14, 20, 9, o); w.part = "lamp"
    if sort == 0:
        w.rod([p + UP * 20, p + UP * 66], 11, 11, 44, o, normal=Z)
        for m in range(3):
            w.ring(p + UP * (76 + 22 * m), UP, 50 - 11 * m, 21, 11, 12 - m, t)
    elif sort == 1:
        w.rod([p + UP * 20, p + UP * 40], 13, 13, 22, o, normal=Z); orb(w, p + UP * 88, 42, 17, t, 10)
    elif sort == 2:
        e = -1 if p[0] > 0 else 1; w.rod([p + UP * 18, p + UP * 70 - X * 22 * e, p + UP * 122 - X * 4 * e, p + UP * 126 + X * 30 * e], 9, 9, 36, o, normal=Z)
        for m in range(2):
            w.ring(p + UP * (112 - 18 * m) + X * 46 * e, UP, 18 + 15 * m, 18, 10, 9, t)
    else:
        w.rod([p + UP * 20, p + UP * 80], 9, 9, 56, JADE, normal=Z)
        for q in range(7):
            a = 2 * math.pi * q / 7; u = np.array([math.cos(a), 0, math.sin(a)]); w.rod([p + UP * 84 + u * 16, p + UP * 112 + u * 36, p + UP * 126 + u * 58], 28, 8, 30, t if t != JADE else RUBY, normal=u)
        orb(w, p + UP * 108, 15, 6, o, 8)


def moth(w, c, k, t):
    """A moth that stands at c with its wings folded, and looks up."""
    f = W.unit(np.array([-c[0] * 0.0006, 0.0, 1.0])); s = W.unit(np.cross(UP, f)); h = c + UP * 190 * k; g = W.unit(f + UP * 0.12); w.part = "eye of a moth"
    for e in (-1, 1):
        w.ring(h + g * 24 * k + s * 24 * e * k, W.unit(g + s * 0.5 * e), 15 * k, 16, 11 * k, 9, RUBY if t != RUBY else GOLD); w.plate(h + g * 34 * k + s * 27 * e * k, W.unit(g + s * 0.5 * e), UP, (12 * k, 9, 12 * k), W.BLUE)
    w.part = "feeler of a moth"
    for e in (-1, 1):
        P = [h + UP * 28 * k + s * 12 * e * k, h + UP * 62 * k + s * 34 * e * k, h + UP * 88 * k + s * 70 * e * k]; w.rod(P, 7, 7, 40 * k, GOLD if t != GOLD else JADE, normal=f)
        for v in (0.35, 0.6, 0.85):
            b = P[0] + (P[2] - P[0]) * v + UP * 22 * k; w.plate(b, f, UP * 0.9 - s * 0.6 * e, (6, 6, 30 * k), GOLD if t != GOLD else JADE)
    w.part = "moth"; orb(w, h, 32 * k, 13, W.BLUE if t != W.BLUE else GOLD, 9); w.ring(h - UP * 42 * k, UP, 36 * k, 30 * k, 22, 11, W.BLUE if t != W.BLUE else GOLD)
    for m in range(3):
        w.ring(h - UP * (74 + 34 * m) * k, UP, (34, 30, 22)[m] * k, 31 * k, 13, 9, t if m % 2 else W.BLUE if t != W.BLUE else GOLD)
    w.part = "folded wing"
    for e in (-1, 1):
        for m in range(4):
            y = 150 - 42 * m; w.plate(c + UP * y * k + s * (46 + 13 * m) * e * k - f * (12 + 4 * m), W.unit(f + s * 0.55 * e + UP * 0.12), UP - s * 0.28 * e, ((40 + 13 * m) * k, 11, 40 * k), t if m != 2 else (GOLD if t != GOLD else RUBY))
        w.ring(c + UP * 88 * k + s * 68 * e * k + f * 4, W.unit(f + s * 0.55 * e), 12 * k, 10, 9, 8, RUBY if t != RUBY else W.BLUE)
    w.part = "small suitcase"; b = c + s * 116 * k + UP * 28 * k + f * 24; w.plate(b, f, s, (46 * k, 24, 62 * k), RUBY if t != RUBY else JADE); w.plate(b + UP * 32 * k, f, s, (9, 9, 26 * k), GOLD); w.plate(b + f * 15, f, UP, (44 * k, 7, 9), GOLD)


def shop(w):
    T = (GOLD, RUBY, JADE, GOLD, W.BLUE, RUBY)
    for e in (-1, 1):
        for m in range(5):
            y = -380.0 + 196 * m
            for q in range(8):
                p = np.array([765.0 * e, y + 10, 520.0 - 136 * q])
                if np.linalg.norm(p + UP * 70) < 1000 and np.linalg.norm(p) < 1000:
                    lamp(w, p, (q + 2 * m + (e > 0)) % 4, T[(q * 2 + m * 3 + (e > 0)) % 6])
                w.part = "shelf of the shop"; b = np.array([780.0 * e, y - 6, 520.0 - 136 * q])
                if np.linalg.norm(b) < 1035:
                    w.plate(b, UP, Z, (126, 14, 132), RUBY if m % 2 else JADE)
        w.part = "back of the shelves"
        for m in range(5):
            for q in range(8):
                p = np.array([856.0 * e, -290.0 + 196 * m, 520.0 - 136 * q])
                if np.linalg.norm(p) < 1055:
                    w.plate(p, X, UP, (128, 13, 160), W.BLUE)
    w.part = "lamp on a cord"
    for q, (x, y, z) in enumerate(((-520.0, 470.0, 420.0), (-330.0, 590.0, 330.0), (-150.0, 520.0, 520.0), (150.0, 610.0, 420.0), (330.0, 480.0, 480.0), (530.0, 580.0, 300.0))):
        c = np.array([x, y, z]); w.rod([c + UP * v for v in (70, 130, 190)], 7, 7, 58, W.BLUE, normal=Z)
        for m in range(3):
            w.ring(c + UP * (44 - 24 * m), UP, 20 + 17 * m, 24, 11, 9 + 2 * m, T[q]);
        orb(w, c - UP * 26, 17, 7, GOLD if T[q] != GOLD else W.BLUE, 8)
    for x, y, z, k, t in ((-270.0, -576.0, 560.0, 1.15, GOLD), (-90.0, -576.0, 620.0, 1.0, RUBY), (110.0, -576.0, 610.0, 1.1, JADE), (-480.0, -540.0, 420.0, 1.25, W.BLUE), (-640.0, -500.0, 250.0, 1.1, RUBY), (330.0, -560.0, 470.0, 1.15, RUBY), (560.0, -520.0, 300.0, 1.2, GOLD), (640.0, -480.0, 90.0, 1.0, JADE), (-640.0, -480.0, 40.0, 1.0, GOLD)):
        moth(w, np.array([x, y, z]), k, t)
    w.part = "Mr Larkin"; h = np.array([430.0, -190.0, 640.0]); f = W.unit(np.array([-0.4, 0.1, 0.85])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.plate(h + f * 47 + s * 18 * e + u * 5, f, u, (12, 9, 13), RUBY)
    w.plate(h + f * 48 - u * 20, f, s, (10, 9, 14), RUBY); orb(w, h, 44, 18, GOLD, 10); w.part = "hat of Mr Larkin"; w.ring(h + UP * 38, UP, 64, 9, 26, 14, JADE); w.ring(h + UP * 60, UP, 38, 34, 16, 11, JADE); w.plate(h + UP * 80, UP, X, (44, 12, 44), JADE); w.part = "Mr Larkin"
    for m in range(6):
        w.ring(h - UP * (66 + 40 * m), UP, (46, 56, 58, 60, 64, 68)[m], 37, 16, 13, RUBY if m else GOLD)
    g = np.array([585.0, -170.0, 600.0]); w.rod([h - UP * 68 + s * 54 * (1 if s[0] > 0 else -1), h - UP * 76 + X * 96, g - X * 22 + Z * 18], 24, 22, 46, RUBY, normal=UP); w.part = "big switch"; w.plate(g + X * 24, Z, UP, (92, 18, 130), GOLD); w.plate(g + X * 24 + Z * 18 + UP * 6, W.unit(Z + UP * 0.5), UP, (34, 24, 56), W.BLUE); w.part = "stripe of the floor"
    for i in range(-8, 9):
        for j in range(10):
            p = np.array([i * 98.0, GROUND, 740.0 - 150 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, Z, (92, 14, 145), W.BLUE if i % 2 else JADE)


def build(w):
    big_lamp(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass of the big lamp", "glass of the big lamp", "foot of a lamp", "lamp", "eye of a moth", "feeler of a moth", "moth", "folded wing", "small suitcase", "shelf of the shop", "back of the shelves", "lamp on a cord", "Mr Larkin", "hat of Mr Larkin", "big switch", "stripe of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Laboratory", "cytoplasm": ("Moth", "whorl"), "sky": "Tallclocks"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
