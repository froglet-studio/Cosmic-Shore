"""The inside of the airing cupboard, at the top of the stairs, with the door nearly shut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "goodtablecloth"
SEED = 5481
NAME = "It Is the Good Tablecloth"
DESCRIPTION = "There are four of them. There were none yesterday. The core is the tank. It is copper, and it has got a red jacket on with three belts, and it is the warmest thing in the house, and she has known about it since she was small. The blankets were too scratchy. The towels had a draught. So she went up a shelf, and she found the good tablecloth, the one with the lace, that comes out for the bishop. The bishop is coming on Sunday. One of them is going to be black. One of them has got its foot in another one's ear. Somebody has come up the stairs and opened the door this much, and has stopped, and has gone down again very quietly, and has said to everybody in the kitchen that nobody is to go up there. Then they all went up there. She does not mind. She would like them to know what she did."
ORIGIN = {
    "maker": "the cat",
    "today": "who would like them to know what she did",
    "needs": "a round copper tank in a quilted red jacket with three belts and buckles, a tap and a pipe with a coat of knitting on it, shelves of slats that go away from you on both sides, towels folded in heaps with stripes, a mother cat on a lace tablecloth with four kittens, a row of socks on a line and one odd one, a hot water bottle in a cover, a door open a crack with four faces one above another, a teddy bear drying by his ears, a dial that says warm, an iron, and bread rising in a bowl",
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
def tank(w):
    ring = lambda a: (np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])); w.part = "buckle"
    for y in (-190.0, 0.0, 190.0):
        R = math.sqrt(548 ** 2 - y * y); c = np.array([-0.22, 0, 1.0]); c = W.unit(c); s = np.cross(UP, c); p = c * R + UP * y
        for e in (-1, 1):
            w.plate(p + c * 26 + UP * 42 * e, c, s, (13, 15, 98), W.BLUE); w.plate(p + c * 26 + s * 48 * e, c, UP, (13, 15, 98), W.BLUE)
        w.plate(p + c * 34, c, s, (9, 9, 66), W.BLUE)
    w.part = "belt round the tank"
    for y in (-190.0, 0.0, 190.0):
        R = math.sqrt(536 ** 2 - y * y); n = 44
        for q in range(n):
            o, t = ring(2 * math.pi * q / n); w.plate(o * R + UP * y, o, t, (50, 20, 2 * math.pi * R / n - 4), GOLD)
    w.part = "button of the quilt"; N = 18
    for m in range(-5, 6):
        b = m * 0.235; 
        for q in range(N):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / N; o, t = ring(a); d = o * math.cos(b) + UP * math.sin(b)
            if min(abs(d[1] * 540 - y) for y in (-190, 0, 190)) > 44:
                w.ring(d * 512, d, 8, 15, 12, 7, W.BLUE)
    w.part = "quilted jacket"
    for y in (-430.0, -345.0, -262.0, -118.0, -72.0, 72.0, 118.0, 262.0, 345.0, 430.0):
        h = 42 if abs(y) < 130 else 74; R = math.sqrt(502 ** 2 - y * y); n = 2 * int(math.pi * R / 88)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; o, t = ring(a); d = W.unit(o * R + UP * y); u = np.cross(d, t); u = u if u[1] > 0 else -u; w.plate(d * (498 + 12 * (q % 2)), d, u, (2 * math.pi * R / n - 7, 24, h), RUBY)
    w.part = "copper of the tank"; w.ring(UP * 520, UP, 130, 90, 40, 18, GOLD); w.ring(UP * 560, UP, 62, 60, 34, 12, GOLD); w.part = "pipe with a coat of knitting"; P = [UP * 590, UP * 700 + X * 10, UP * 770 + X * 120, UP * 790 + X * 330, UP * 760 + X * 540]; w.rod(P, 62, 60, 40, lambda q, n: (RUBY, W.BLUE, JADE, W.BLUE)[q % 4], normal=Z); w.part = "tap"; c = np.array([0, -470.0, 440.0]); w.rod([c, c + Z * 120, c + Z * 170 - UP * 60], 40, 40, 38, GOLD, normal=X); w.plate(c + Z * 110 + UP * 50, Z, UP, (18, 18, 50), GOLD); w.plate(c + Z * 110 + UP * 82, UP, X, (22, 18, 116), GOLD); w.part = "dial that says warm"; c = np.array([210.0, 330.0, 470.0]); f = W.unit(c); s = W.unit(np.cross(UP, f)); w.ring(f * 600, f, 60, 26, 15, 17, W.BLUE); w.plate(f * 598, f, s, (62, 8, 62), JADE); w.plate(f * 610 + s * 12 + UP * 12, f, W.unit(s + UP), (8, 8, 56), RUBY)


def shelves(w):
    w.part = "slat of a shelf"; Y = (-600.0, -270.0, 60.0, 390.0)
    for e in (-1, 1):
        for y in Y:
            for m in range(4):
                x = (690.0 + 72 * m) * e
                for k in range(8):
                    p = np.array([x, y, 540.0 - 134 * k])
                    if 650 < np.linalg.norm(p) < 1092:
                        w.plate(p, UP, Z, (42, 17, 128), GOLD)
        w.part = "post of the shelf"
        for z in (600.0, 60.0, -480.0):
            for m in range(8):
                p = np.array([960.0 * e, -560.0 + 150 * m, z])
                if 640 < np.linalg.norm(p) < 1100:
                    w.plate(p, X, UP, (32, 24, 142), JADE)
        w.part = "slat of a shelf"
    r = np.random.default_rng(60); w.part = "folded towel"
    for e in (-1, 1):
        for j, y in enumerate(Y):
            for k in range(5):
                z = 440.0 - 215 * k
                if e > 0 and j == 3 and k == 0:
                    continue
                n = 3 + int(r.integers(0, 3)); T = (RUBY, JADE, W.BLUE, GOLD)[(k + j + (e > 0)) % 4]
                for m in range(n):
                    p = np.array([(800.0 + r.uniform(-8, 8)) * e, y + 32 + 38 * m, z + r.uniform(-8, 8)])
                    if 665 < np.linalg.norm(p) < 1062:
                        w.part = "folded towel"; w.plate(p, UP, Z, (190, 31, 168), T); w.part = "stripe of a towel"; w.plate(p + np.array([-99.0 * e, 0, 0]), X, Z, (9, 8, 162), W.BLUE if T != W.BLUE else RUBY)


def catsandkittens(w):
    c = np.array([600.0, 470.0, 560.0]); w.part = "eye of the cat"; h = c + np.array([-92.0, 70, 60])
    for e in (-1, 1):
        w.plate(h + np.array([19.0 * e, 6, 46]), Z, W.unit(X + UP * 0.3 * e), (9, 9, 22), JADE); w.plate(h + np.array([31.0 * e, 50, 6]), Z, W.unit(UP + X * 0.35 * e), (32, 12, 46), GOLD)
        for q in range(3):
            w.plate(h + np.array([50.0 * e, -14 - 8 * q, 36]), Z, W.unit(X * e + UP * (0.2 - 0.2 * q)), (4, 4, 48), W.BLUE)
    w.plate(h + np.array([0, -12.0, 50]), Z, X, (10, 10, 14), RUBY); w.part = "cat on the good tablecloth"; orb(w, h, np.array([50, 44, 40]), 26, GOLD, 12)
    for m in range(8):
        a = -0.7 + 0.42 * m; w.ring(c + np.array([math.cos(a) * 92 + 10, math.sin(a) * 34 + 6, 0]), W.unit(np.array([-math.sin(a) * 92, math.cos(a) * 34, 0])), 46 - 3 * abs(m - 3), 36, 14, 13, GOLD if m % 2 else RUBY)
    w.part = "kitten"
    for q in range(4):
        k = c + np.array([-60.0 + 48 * q, -36 - 6 * (q % 2), 84.0 - 6 * q]); T = (RUBY, W.BLUE, GOLD, JADE)[q]; orb(w, k, np.array([24, 18, 26]), 10, T, 9); orb(w, k + np.array([-14.0, 12, 22]), 14, 7, T, 8)
        for e in (-1, 1):
            w.plate(k + np.array([-14.0 + 8 * e, 26, 22]), Z, W.unit(UP + X * 0.3 * e), (8, 6, 12), T)
    w.part = "lace of the tablecloth"
    for q in range(13):
        p = c + np.array([-190.0 + 28 * q, -84 - 8 * (q % 2), 100]); w.ring(p, Z, 13, 6, 5, 8, W.BLUE); w.ring(p - UP * 30 + X * 14, Z, 11, 6, 5, 8, W.BLUE); w.plate(p + UP * 24, W.unit(UP + Z), X, (24, 8, 27), W.BLUE)


def washing(w):
    w.part = "sock on the line"; P = [np.array([-560.0, 600.0, 560.0]), np.array([-300.0, 560.0, 690.0]), np.array([0.0, 552.0, 740.0]), np.array([300.0, 590.0, 690.0])]; Q = W.resample(np.array(P), 92.0)
    for i, p in enumerate(Q[1:-1]):
        T = (RUBY, W.BLUE, RUBY, JADE, RUBY, W.BLUE, GOLD, JADE)[i % 8]
        for m in range(3):
            w.plate(p - UP * (28 + 34 * m), Z, UP, (36, 15, 31), T if m != 1 else W.BLUE if T != W.BLUE else RUBY)
        w.plate(p + np.array([-22.0, -124, 0]), Z, X, (30, 15, 70), T)
    w.part = "washing line"; w.rod(P, 8, 8, 56, W.BLUE, normal=Z); w.part = "face round the door"
    for q in range(4):
        c = np.array([-690.0 - 6 * q, -330.0 + 170 * q, 610.0 - 10 * q]); f = W.unit(np.array([0.5, 0, 1.0])); s = W.unit(np.cross(UP, f)); w.part = "face round the door"; T = (JADE, RUBY, W.BLUE, RUBY)[q]
        for e in (-1, 1):
            w.ring(c + s * 24 * e + UP * 10 + f * 58, f, 6, 9, 11, 7, RUBY); w.ring(c + s * 24 * e + UP * 10 + f * 52, f, 14, 8, 9, 9, W.BLUE)
        w.ring(c - UP * 28 + f * 56, f, 8, 8, 8, 7, RUBY)
        for m in range(9):
            a = 0.1 + 2.94 * m / 8; o = s * math.cos(a) + UP * math.sin(a); w.plate(c + o * 76, o, np.cross(f, o), (46, 20, 24), T)
        orb(w, c, np.array([60, 64, 56]), 30, GOLD, 12)
    w.part = "door nearly shut"
    for m in range(5):
        p = np.array([-860.0, -480.0 + 230 * m, 560.0])
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(np.array([0.9, 0, 0.5])), UP, (110, 20, 220), JADE)
    w.part = "teddy bear by his ears"; c = np.array([470.0, -330.0, 720.0])
    for e in (-1, 1):
        w.ring(c + np.array([42.0 * e, 66, 0]), Z, 15, 18, 14, 9, GOLD); w.rod([c + np.array([42.0 * e, 84, 0]), c + np.array([42.0 * e, 130, 0])], 10, 14, 24, RUBY, normal=Z); w.ring(c + np.array([18.0 * e, 30, 44]), Z, 5, 8, 8, 6, RUBY); w.rod([c + np.array([34.0 * e, -40, 0]), c + np.array([86.0 * e, -90, 10])], 28, 26, 28, GOLD, normal=Z); w.rod([c + np.array([24.0 * e, -110, 0]), c + np.array([40.0 * e, -170, 14])], 32, 30, 30, GOLD, normal=Z)
    orb(w, c + UP * 24, np.array([50, 46, 42]), 26, GOLD, 12); orb(w, c - UP * 70, np.array([50, 58, 42]), 28, GOLD, 12); w.part = "hot water bottle in a cover"; c = np.array([-430.0, -520.0, 700.0]); g = W.unit(np.array([0.35, 1.0, -0.3])); f = W.unit(np.array([0, 0.3, 1.0]))
    for m in range(6):
        w.plate(c + g * (32 * m - 90), f, W.unit(np.cross(g, f)), (30, 34, (104, 124, 128, 122, 104, 50)[m]), JADE if m % 2 else W.BLUE)
    w.rod([c + g * 94, c + g * 140], 34, 26, 24, RUBY, normal=f); w.part = "bread rising in a bowl"; c = np.array([90.0, -640.0, 760.0])
    for m in range(3):
        w.ring(c + UP * (24 * m - 24), UP, 60 + 15 * m, 23, 11, 15 + 2 * m, W.BLUE if m != 1 else JADE)
    orb(w, c + UP * 40, np.array([82, 44, 72]), 32, GOLD, 13); w.part = "iron"; c = np.array([330.0, -590.0, 740.0])
    for m in range(5):
        w.plate(c + X * (25 * m - 50), UP, Z, (24, 26, 92 - 17 * m), W.BLUE)
    w.rod([c + np.array([-44.0, 14, 0]), c + np.array([-40.0, 60, 0]), c + np.array([24.0, 60, 0]), c + np.array([34.0, 14, 0])], 15, 17, 28, RUBY, normal=Z)


def build(w):
    tank(w)
    catsandkittens(w)
    washing(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "buckle", "belt round the tank", "button of the quilt", "quilted jacket", "copper of the tank", "pipe with a coat of knitting", "tap", "dial that says warm", "slat of a shelf", "post of the shelf", "folded towel", "stripe of a towel", "eye of the cat", "cat on the good tablecloth", "kitten", "lace of the tablecloth", "sock on the line", "washing line", "face round the door", "door nearly shut", "teddy bear by his ears", "hot water bottle in a cover", "bread rising in a bowl", "iron")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Knitting", "cytoplasm": ("Sock", "streams"), "sky": "Notafool"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
