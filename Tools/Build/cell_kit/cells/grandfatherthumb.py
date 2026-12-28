"""A left mitten on a gate post, the size of a small hotel, in the second week of the snow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "grandfatherthumb"
SEED = 5538
NAME = "Grandfather Has the Thumb"
DESCRIPTION = "It is wool, and it is dry, and it came with five rooms. The core is the stove. It was a thimble. They have been here since the first of December, when it fell from the sky, and nobody has asked for any rent. Mother and Father have the middle finger, because it is the longest. The twins have got one each. Little Pip has got the small one, and he can touch both sides of it, and he is very proud. Grandfather has the thumb. He says that it is quiet, and it has its own front door, and that nobody comes past on the way to the cheese. There has been one mitten on that gate post for eleven days. Today there is a boy in the lane. He has got one warm hand and one cold hand. He has stopped at the gate, and he has said, oh. And they have all just gone to bed."
ORIGIN = {
    "maker": "the boy",
    "today": "who has got one cold hand",
    "needs": "the inside of a mitten, knitted in stripes of small V stitches that run away from you, a cuff with ribs, four round doors to four fingers and one at the side to the thumb, a mouse with big ears and whiskers in every door, each with a night cap, an old mouse with round glasses and a white beard, a stove made from a thimble with dimples all over it, a door with a fire in it, a kettle, a stove pipe, a rag rug, a bed made from a match box, a wedge of cheese with holes and a line with five tiny socks",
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
def mouse(w, c, f, k, t, capc, old=False):
    s = W.unit(np.cross(UP, f)); u = W.unit(np.cross(f, s)); w.part = "eye of a mouse"
    for e in (-1, 1):
        p = c + f * 52 * k + s * 26 * e * k + u * 14 * k; w.ring(p, f, 13 * k, 11 * k, 14 * k, 9, W.BLUE if t != W.BLUE else GOLD); w.plate(p + f * 7 * k, f, u, (12 * k, 11, 11 * k), RUBY)
    if old:
        w.part = "round glasses"
        for e in (-1, 1):
            w.ring(c + f * 72 * k + s * 29 * e * k + u * 14 * k, f, 27 * k, 9 * k, 10 * k, 13, JADE)
        w.part = "white beard"
        for q in range(7):
            w.rod([c + f * 58 * k + s * (q - 3) * 14 * k - u * 34 * k, c + f * 66 * k + s * (q - 3) * 16 * k - u * (112 - 7 * abs(q - 3)) * k], 13 * k, 11 * k, 30 * k, W.BLUE, normal=f)
    w.part = "nose of a mouse"; orb(w, c + f * 82 * k - u * 12 * k, 12 * k, 7, RUBY, 7); w.part = "whisker"
    for e in (-1, 1):
        for m in (-1, 0, 1):
            w.rod([c + f * 66 * k + s * 22 * e * k - u * 14 * k, c + f * 62 * k + s * 96 * e * k - u * (14 - 20 * m) * k], 6 * k, 6 * k, 34 * k, W.BLUE if t != W.BLUE else GOLD, normal=f)
    w.part = "ear of a mouse"
    for e in (-1, 1):
        g = c + s * 58 * e * k + u * 50 * k + f * 8 * k; w.ring(g, f, 36 * k, 17 * k, 16 * k, 11, t); w.plate(g, f, u, (40 * k, 9, 40 * k), W.BLUE)
    w.part = "mouse"; orb(w, c, np.array([60, 56, 58]) * k, 17, t, 14); w.part = "night cap"
    for m in range(5):
        w.ring(c + u * (50 + 21 * m) * k + s * 3.4 * m * m * k, W.unit(u + s * 0.18 * m), (34 - 6 * m) * k, 18 * k, 11 * k, 9 - m, capc if m else W.BLUE)
    orb(w, c + u * 150 * k + s * 82 * k, 14 * k, 8, W.BLUE, 7)


def doors(w):
    D = [(np.array([585.0, 540.0, 270.0]), 0.92, JADE, W.BLUE), (np.array([205.0, 690.0, 270.0]), 1.0, GOLD, JADE), (np.array([-205.0, 690.0, 270.0]), 1.0, JADE, GOLD), (np.array([-570.0, 540.0, 270.0]), 0.80, GOLD, W.BLUE), (np.array([-820.0, -30.0, 300.0]), 1.12, GOLD, JADE)]
    for q, (c, k, t, cap) in enumerate(D):
        f = W.unit(np.array([0, 0, 1120.0]) - c); mouse(w, c + f * 78 - UP * 34, f, k * 1.42, t, cap, q == 4); w.part = "door to a finger"; g = W.unit(f * 0.8 - W.unit(c) * 0.35)
        for m in range(4):
            w.ring(c - f * (46 * m - 30) + W.unit(c) * 14 * m, g, (168 if q != 4 else 186) * (0.86 if q == 3 else 1.0) - 6 * m, 44, 26 if m == 0 else 16, 18, RUBY)


def stove(w):
    w.part = "fire"; c = np.array([0, -40.0, 520.0])
    for q in range(9):
        x = -96.0 + 24 * q; h = 66 + 44 * math.sin(q * 2.1) + 30 * (1 - abs(q - 4) / 4); w.rod([c + np.array([x, -96, 6]), c + np.array([x + 9 * math.sin(q), -96 + h * 0.6, 14]), c + np.array([x - 4, -96 + h * 1.1, 10])], 26, 18, 38, GOLD if q % 3 else W.BLUE, normal=Z, taper=lambda t: 1.1 - 0.8 * t)
    w.part = "stove door"; w.ring(c + Z * 10, Z, 164, 40, 40, 24, GOLD); w.rod([c + np.array([-196.0, -30, 46]), c + np.array([-196.0, 34, 46])], 26, 26, 40, W.BLUE, normal=Z); w.part = "kettle"; k = np.array([210.0, 480.0, 250.0]); orb(w, k, np.array([66, 50, 66]), 28, GOLD, 11); w.rod([k + np.array([58.0, -4, 10]), k + np.array([104.0, 44, 14])], 22, 20, 30, GOLD, normal=Z); w.part = "stove pipe"
    for m in range(8):
        w.ring(np.array([0, 508.0 + 56 * m, 20.0]), UP, 74, 50, 18, 13, W.BLUE if m % 3 == 0 else JADE)
    w.part = "band of the thimble"
    for y in (-330.0, 330.0):
        w.ring(np.array([0, y, 0]), UP, math.sqrt(520 ** 2 - y * y), 52, 26, 34, RUBY)
    w.part = "dimple"
    for m in range(8):
        b = -0.92 + 0.262 * m; R = 500 * math.cos(b); n = int(2 * math.pi * R / 128)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if not (d[2] > 0.55 and np.hypot(d[0], d[1] + 0.08) < 0.43):
                w.ring(d * 500, d, 32, 14, 17, 9, JADE)
    w.part = "thimble"
    for m in range(12):
        b = -1.32 + 0.24 * m; R = 480 * math.cos(b); n = max(6, int(2 * math.pi * R / 124))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (108, 10, 2 * math.pi * R / n - 6), JADE if m % 4 else W.BLUE)


def home(w):
    w.part = "sock on the line"
    for q in range(5):
        x = 960.0 - 88 * q; y = 210.0 - 46 * math.sin(math.pi * (q + 0.5) / 5); c = np.array([x, y, 330.0]); t = (RUBY, GOLD, W.BLUE, JADE, RUBY)[q]; w.rod([c, c - UP * 76, c + np.array([26.0, -98, 0])], 34, 22, 36, t, normal=Z); w.plate(c + UP * 22, Z, UP, (12, 20, 26), W.BLUE if t != W.BLUE else GOLD)
    w.part = "washing line"; w.rod([np.array([1000.0 - 88 * q, 248.0 - 46 * math.sin(math.pi * max(0, min(5, q)) / 5), 330.0]) for q in range(6)], 8, 8, 60, GOLD, normal=Z); w.part = "hole in the cheese"; c = np.array([620.0, -300.0, 480.0])
    for x, y, r in ((-60.0, 20.0, 22.0), (20.0, -16.0, 30.0), (76.0, 26.0, 15.0)):
        w.ring(c + np.array([x, y, 92.0]), Z, r, 11, 13, 10, RUBY)
    w.part = "cheese"
    for i in range(6):
        for j in range(3):
            if j < 1 + i * 0.5 + 0.6:
                w.plate(c + np.array([-125.0 + 50 * i, -50.0 + 50 * j, 74.0]), Z, X, (46, 22, 46), GOLD)
    for i in range(5):
        w.plate(c + np.array([-100.0 + 50 * i, -20.0 + 24 * i, 20.0]), W.unit(UP - X * 0.45), Z, (50, 14, 92), W.BLUE)
    w.part = "pillow"; b = np.array([-430.0, -410.0, 610.0]); orb(w, b + np.array([96.0, 34, 10]), np.array([42, 22, 54]), 18, W.BLUE, 9); w.part = "blanket"
    for i in range(4):
        w.plate(b + np.array([30.0 - 44 * i, 26 + 10 * math.sin(i), 0]), UP, Z, (40, 24, 124), RUBY if i % 2 else GOLD)
    w.part = "bed made from a match box"
    for e in (-1, 1):
        for i in range(5):
            w.plate(b + np.array([-110.0 + 60 * i, -10, 78.0 * e]), Z, X, (62, 13, 56), JADE)
    for x in (-146.0, 156.0):
        w.plate(b + np.array([x, 4, 0]), X, UP, (92, 14, 140), JADE)
    w.part = "rag rug"
    for m in range(6):
        for q in range(int(2 * math.pi * (40 + 46 * m) / 62)):
            a = 2 * math.pi * q / int(2 * math.pi * (40 + 46 * m) / 62); p = np.array([math.cos(a) * (40 + 46 * m) * 1.25, -470.0, 660.0 + math.sin(a) * (40 + 46 * m) * 0.62])
            if np.linalg.norm(p) < 1075:
                w.plate(p, UP, np.array([-math.sin(a) * 1.25, 0, math.cos(a) * 0.62]), (25 + 12 * abs(math.cos(a)), 14, 56), (RUBY, GOLD, JADE, W.BLUE)[m % 4])
    w.part = "knitted stitch"
    for m in range(12):
        z = 420.0 - 104 * m; R = min(955.0, math.sqrt(1030.0 ** 2 - z * z)); n = int(2 * math.pi * R / 128); t = (RUBY, GOLD, W.BLUE, GOLD, W.BLUE)[m % 5]
        for q in range(n):
            a = 2 * math.pi * q / n
            for e in (-1, 1):
                b = a + e * 30 / R; d = np.array([math.cos(b), math.sin(b), 0]); tt = np.array([-math.sin(b), math.cos(b), 0]); w.plate(d * R + Z * z, d, W.unit(Z + tt * 0.52 * e), (36, 18, 92), t)
    w.part = "rib of the cuff"
    n = 60
    for q in range(n):
        a = 2 * math.pi * q / n; d = np.array([math.cos(a), math.sin(a), 0]); w.rod([d * 900 + Z * 490, d * 860 + Z * 590], 58, 30, 100, GOLD if q % 2 else W.BLUE, normal=d)


def build(w):
    doors(w)
    stove(w)
    home(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of a mouse", "round glasses", "white beard", "nose of a mouse", "whisker", "ear of a mouse", "mouse", "night cap", "door to a finger", "fire", "stove door", "kettle", "stove pipe", "band of the thimble", "dimple", "thimble", "sock on the line", "washing line", "hole in the cheese", "cheese", "pillow", "blanket", "bed made from a match box", "rag rug", "knitted stitch", "rib of the cuff")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Icefishing", "cytoplasm": ("Snowflake", "layers"), "sky": "Snowmen"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
