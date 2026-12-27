"""The breakfast table in the third caravan along, behind Fanshawe's Circus, on a Monday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, line

KEY = "lionatwork"
SEED = 5520
NAME = "He Is Only a Lion at Work"
DESCRIPTION = "He does the roaring at two o'clock and again at half past seven. The core is the lion, and it is ten to nine, and nobody is to talk to him yet. He has got his small glasses on. His mane is in curlers. He has six of them, and they stay in until one. He is doing the crossword, and he is stuck on nine across. On the other side of the table is Mr Fanshawe, who is the tamer, and who puts his head in the lion's mouth twice a day in front of nine hundred people. Mr Fanshawe has cut the toast into soldiers. He has poured the tea, and he has asked if he can have the bit with the racing when the lion has finished with it. The lion has said mm. They have shared this caravan for eleven years. On the wall is a picture of the lion being ferocious. He thinks that it makes him look fat."
ORIGIN = {
    "maker": "the mouse",
    "today": "who gets the crusts",
    "needs": "a lion's face with small round glasses on the end of the nose, half closed eyes, a muzzle and whiskers, a mane of long tufts with six curlers in it, ears, two paws that hold a newspaper with a crossword, a round table with a cloth, a tea pot with a spout, two cups, a rack of toast, two eggs in egg cups, a tamer with a big moustache and a top hat, two sides of a caravan window with curtains, shelves with plates, a picture on the wall, a hoop and a round stool and a roof with boards that bend over",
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
def lion(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "small round glasses"
    for e in (-1, 1):
        c = np.array([92.0 * e, 6.0, 706.0]); w.ring(c, W.unit(Z + UP * 0.15), 74, 20, 17, 20, W.BLUE); w.rod([c + X * 84 * e, np.array([300.0 * e, 60.0, 560.0]), np.array([420.0 * e, 90.0, 380.0])], 15, 15, 44, W.BLUE, normal=UP)
    w.rod([np.array([-18.0, 16.0, 712.0]), np.array([0, 26.0, 716.0]), np.array([18.0, 16.0, 712.0])], 15, 15, 16, W.BLUE, normal=Z); w.part = "half closed eye"
    for e in (-1, 1):
        p = f(134.0 * e, 22.0, 535); g = W.unit(p + Z * 260); w.plate(p + g * 20 - UP * 22, g, X, (46, 18, 50), RUBY)
        for q in range(5):
            w.plate(p + g * 12 + np.array([(-64.0 + 32 * q) * e, 24 - 5 * abs(q - 2), 0]), g, X, (54, 20, 30), GOLD)
        w.rod([p + g * 18 + np.array([x * e, -4 - 0.0014 * x * x, 0]) for x in (-84.0, -28.0, 28.0, 84.0)], 13, 13, 40, RUBY, normal=g); w.rod([p + g * 8 + np.array([x * e, -62 + 0.004 * x * x, 0]) for x in (-62.0, 0.0, 62.0)], 12, 12, 34, RUBY, normal=g)
    w.part = "muzzle"
    for e in (-1, 1):
        orb(w, np.array([74.0 * e, -122.0, 574.0]), np.array([92, 70, 74]), 46, W.BLUE, 13)
    w.part = "nose of the lion"
    for m in range(3):
        w.plate(np.array([0, -48.0 - 25 * m, 668.0 - 6 * m]), Z, X, (22, 24, 108 - 34 * m), RUBY)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(3):
            w.rod([np.array([150.0 * e, -112.0 - 24 * q, 620.0]), np.array([250.0 * e, -96.0 - 42 * q, 650.0]), np.array([340.0 * e, -104.0 - 62 * q, 640.0])], 8, 8, 50, JADE, normal=Z)
    w.part = "curler in the mane"
    for q in range(6):
        a = math.pi * (0.10 + 0.8 * q / 5); d = np.array([math.cos(a), math.sin(a), 0.0]); s = np.array([-d[1], d[0], 0]); c = d * 610 + Z * 330
        for m in (-1, 0, 1):
            w.ring(c + s * 46 * m, s, 54, 41, 16, 12, RUBY)
        w.plate(c + Z * 70, Z, s, (18, 11, 170), W.BLUE)
    w.part = "ear of the lion"
    for e in (-1, 1):
        d = W.unit(np.array([0.60 * e, 0.80, 0.0])); c = d * 560 + Z * 250; w.ring(c, W.unit(Z + d * 0.3), 52, 24, 34, 12, GOLD); w.ring(c, W.unit(Z + d * 0.3), 17, 13, 30, 7, RUBY)
    w.part = "tuft of the mane"
    for m in range(3):
        n = 26
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a), math.sin(a), 0.0]); z = 210.0 - 130 * m; l = 150 + 30 * m + 22 * math.sin(3 * q); p = d * (498 - 8 * m) + Z * z; w.rod([p, p + d * l * 0.5 + Z * 14, p + d * l - UP * 20 - Z * 20], 86, 22, 50, RUBY if m == 1 else GOLD, normal=Z, taper=lambda t: 1 - 0.6 * t)
    w.part = "face of the lion"
    for m in range(14):
        b = -1.35 + 0.18 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 112))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (82, 11, 2 * math.pi * R / n - 6), GOLD)


def table(w):
    w.part = "newspaper"; c = np.array([0, -330.0, 640.0]); g = W.unit(np.array([0, 0.62, 0.78])); u = W.unit(np.cross(g, X)); u = u if u[1] > 0 else -u; w.part = "crossword"; B = "1011010 0010101 1110001 0101010 1000111 1010100 0101101".split()
    for i, row in enumerate(B):
        for j, ch in enumerate(row):
            if ch == "0":
                w.plate(c + g * 12 + X * (-102.0 - 17 * 3 + 17.6 * j + 34) * 1.0 + u * (52 - 17.6 * i), g, X, (14, 8, 14), RUBY)
    w.part = "line of print"
    for i in range(7):
        w.plate(c + g * 12 + X * 104 + u * (54 - 18 * i), g, X, (7, 8, 124 - 40 * (i % 3 == 2)), JADE)
    w.part = "newspaper"
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + X * (34.0 + 62 * q) * e, g, u, (58, 10, 178), W.BLUE)
    w.part = "paw"
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + X * 214 * e + u * (40 - 27 * q) + g * 16, g, X, (24, 36, 52), GOLD)
        w.rod([c + np.array([244.0 * e, -6, 0]), c + np.array([330.0 * e, -30, -90]), c + np.array([360.0 * e, 10, -210])], 98, 78, 56, GOLD, normal=UP)
    T = np.array([0, -560.0, 560.0]); cups = ((-330.0, 610.0), (330.0, 560.0)); w.part = "tea pot"; c = np.array([330.0, -440.0, 660.0])
    for m in range(4):
        w.ring(c + UP * (30 * m - 44), UP, (44, 60, 58, 40)[m], 29, 13, 14, JADE)
    w.ring(c + UP * 70, UP, 20, 16, 34, 9, RUBY); orb(w, c + UP * 90, 11, 6, W.BLUE, 8); w.rod([c + np.array([-64.0, -16, 6]), c + np.array([-104.0, 20, 10]), c + np.array([-122.0, 60, 12])], 22, 22, 28, JADE, normal=Z, taper=lambda t: 1 - 0.4 * t); w.ring(c + X * 88, Z, 32, 15, 13, 11, JADE); w.part = "tea cup"
    for x, z in ((180.0, 730.0), (-440.0, 640.0)):
        c = np.array([x, -450.0, z])
        for m in range(3):
            w.ring(c + UP * (18 * m - 20), UP, 24 + 7 * m, 17, 10, 11, W.BLUE)
        w.ring(c + X * 48, Z, 15, 11, 10, 8, W.BLUE); w.ring(c - UP * 36, UP, 36, 9, 42, 12, RUBY)
    w.part = "slice of toast"; c = np.array([-250.0, -430.0, 720.0])
    for q in range(4):
        p = c + np.array([-45.0 + 30 * q, 4, 0]); w.plate(p, W.unit(X + Z * 0.25), UP, (78, 13, 74), GOLD); w.plate(p + np.array([15.0, 6, 0]), W.unit(X + Z * 0.25), UP, (6, 6, 96), W.BLUE)
    w.plate(c - UP * 50, UP, X, (76, 9, 150), W.BLUE); w.part = "egg in an egg cup"
    for x, z in ((-120.0, 770.0), (-380.0, 730.0)):
        c = np.array([x, -430.0, z]); w.ring(c, UP, 19, 24, 9, 10, W.BLUE); w.ring(c + UP * 23, UP, 13, 21, 9, 9, W.BLUE); w.ring(c - UP * 23, UP, 22, 21, 11, 10, RUBY); w.ring(c - UP * 44, UP, 11, 21, 12, 8, RUBY)
    w.part = "table cloth"
    for m in range(5):
        r = 90.0 + 96 * m; n = int(2 * math.pi * r / 88)
        for q in range(n):
            a = 2 * math.pi * q / n; p = np.array([r * math.cos(a), -490.0, 560 + r * math.sin(a)])
            if 590 < np.linalg.norm(p) < 1090:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (90, 13, 82), RUBY if (q + m) % 2 else W.BLUE)


def tamer(w):
    w.part = "tamer"; h = np.array([-470.0, -170.0, 660.0]); f = W.unit(np.array([0.45, 0.08, 0.85])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(h + f * 50 + s * 19 * e + UP * 13, f, UP, (13, 11, 18), RUBY)
    w.part = "big moustache"
    for e in (-1, 1):
        w.rod([h + f * 56 - UP * 14 + s * 6 * e, h + f * 56 - UP * 20 + s * 40 * e, h + f * 44 - UP * 2 + s * 74 * e, h + f * 40 + UP * 16 + s * 80 * e], 21, 13, 24, RUBY, normal=f, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "tamer"; orb(w, h, 45, 25, GOLD, 11); w.part = "top hat"; w.ring(h + UP * 38, UP, 58, 13, 42, 15, JADE)
    for m in range(3):
        w.ring(h + UP * (62 + 34 * m), UP, 38 + 3 * m, 31, 14, 12, RUBY if m == 0 else JADE)
    w.part = "tamer"
    for m in range(4):
        w.ring(h - UP * (62 + 34 * m), UP, 42 + 9 * m, 31, 15, 12, RUBY)
        w.plate(h - UP * (62 + 34 * m) + f * (60 + 9 * m), f, s, (9, 9, 44), W.BLUE)
    for e in (-1, 1):
        w.plate(h - UP * 58 + s * 66 * e, UP, s, (56, 17, 52), W.BLUE)


def caravan(w):
    w.part = "side of the window"
    for e in (-1, 1):
        for m in range(7):
            w.plate(np.array([690.0 * e, 400.0 - 122 * m, 590.0]), Z, UP, (58, 46, 116), JADE if m % 2 else W.BLUE)
        w.part = "curtain"
        for q in range(4):
            for m in range(4):
                w.plate(np.array([(636.0 - 40 * q * (1 - 0.22 * m)) * e, 390.0 - 98 * m, 616.0 + 16 * (q % 2)]), Z, UP, (36, 12, 94), JADE if q % 2 else RUBY)
        w.part = "side of the window"
    for e in (-1, 1):
        for m in range(3):
            y = 190.0 - 230 * m; w.part = "plate on the shelf"
            for q in range(4):
                p = np.array([770.0 * e, y + 66, 230.0 - 170 * q])
                if np.linalg.norm(p) < 1060:
                    w.ring(p, X, 40, 14, 32, 12, W.BLUE); w.ring(p, X, 11, 12, 20, 7, RUBY)
            w.part = "shelf"
            for q in range(6):
                p = np.array([800.0 * e, y, 260.0 - 120 * q])
                if np.linalg.norm(p) < 1080:
                    w.plate(p, UP, Z, (84, 16, 114), GOLD if m % 2 else JADE)
    w.part = "board of the roof"
    for q in range(11):
        a = math.pi * (0.22 + 0.56 * q / 10)
        for m in range(8):
            z = 420.0 - 142 * m; R = 860.0; p = np.array([math.cos(a) * R * 0.95, math.sin(a) * R * 0.98, z])
            if np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(np.array([math.cos(a), math.sin(a), 0])), Z, (112, 14, 136), RUBY if m % 4 == 3 else W.BLUE if q % 2 else JADE)
    w.part = "stool with stars"; c = np.array([420.0, -420.0, -520.0])
    for m in range(4):
        w.ring(c - UP * 46 * m, UP, 92 + 18 * m, 42, 16, 14, RUBY if m % 2 else W.BLUE)
    w.part = "hoop"; w.ring(np.array([-430.0, -200.0, -600.0]), Z, 190, 26, 30, 28, GOLD); w.part = "picture on the wall"; c = np.array([0, 90.0, -760.0]); w.ring(c, Z, 70, 20, 40, 14, RUBY)
    for q in range(4):
        d = np.array([math.cos(math.pi * q / 2), math.sin(math.pi * q / 2), 0]); w.plate(c + d * 140, Z, np.array([-d[1], d[0], 0]), (30, 24, 250), JADE)


def build(w):
    lion(w)
    table(w)
    tamer(w)
    caravan(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small round glasses", "half closed eye", "muzzle", "nose of the lion", "whisker", "curler in the mane", "ear of the lion", "tuft of the mane", "face of the lion", "crossword", "line of print", "newspaper", "paw", "tea pot", "tea cup", "slice of toast", "egg in an egg cup", "table cloth", "tamer", "big moustache", "top hat", "side of the window", "curtain", "plate on the shelf", "shelf", "board of the roof", "stool with stars", "hoop", "picture on the wall")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Funfair", "cytoplasm": ("Teacup", "streams"), "sky": "Teapots"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
