"""The inside of a baker's van, at ten to five in the morning, on the way to a wedding."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "therewasabump"
SEED = 5477
NAME = "There Was a Bump"
DESCRIPTION = "He did see it. He saw it when he was on it. Everything went up, and most of it came down. The core is the cottage loaf. It is a big one on the bottom and a little one on the top, and it has not moved, because it weighs what a small pony weighs. It is for the window. The buns are all right. The rolls went the length of the van and came back. It is the cake. It had four floors, and it still has, but they are not all over each other. The bride is stood on the top with her flowers. She looks very well. She is by herself. He is on the floor of the van in among the doughnuts, and he has got jam on him, and he is smiling, because it was painted on. The boy has stopped the van. He has turned round. He is ten to five in the morning all over."
ORIGIN = {
    "maker": "the bride",
    "today": "who looks very well, and is by herself",
    "needs": "a huge cottage loaf with cuts in its crust and flour on it and a small loaf on its head, racks down both sides with trays that go away from you, buns with crosses on them, long loaves, a wedding cake with four floors on pillars leaning the wrong way with icing in loops, a small bride on the top and a small groom on the floor, doughnuts with jam, rolls in the air, jam tarts, a plait, a tin of eggs with two broken, a sack of flour with a cloud coming out, a wind screen at the far end with the moon in it, a boy's face looking round with his mouth open and a white hat, and a mouse who is having the best morning of its life",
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
def cottage(w):
    r = np.random.default_rng(4); w.part = "cut in the crust"
    for q in range(10):
        a = 2 * math.pi * q / 10 + 0.1
        for m in range(7):
            b = 0.30 - 0.13 * m; d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); u = np.array([-math.sin(b) * math.sin(a), math.cos(b), -math.sin(b) * math.cos(a)]); t = np.cross(u, d); w.plate(d * (506 + 4), d, W.unit(u + t * 0.18), (46 * math.sin(math.pi * (m + 0.7) / 7.4) + 8, 22, 64), W.BLUE)
            for e in (-1, 1):
                w.plate(d * 524 + t * e * (30 * math.sin(math.pi * (m + 0.7) / 7.4) + 12), W.unit(d + t * 0.5 * e), u, (17, 26, 62), RUBY)
    c = np.array([0, 636.0, 0.0]); w.part = "dent in the top"; w.ring(c + UP * 198, UP, 34, 30, 22, 12, RUBY); w.part = "small loaf on its head"
    for i in range(190):
        v = 1 - 2 * (i + 0.5) / 190; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = c + d * np.array([270, 190, 270]); n = W.unit(d / np.array([270, 190, 270]))
        if np.linalg.norm(p) > 540:
            w.plate(p, n, W.unit(np.cross(n, UP) + 0.01 * X), (54, 22, 56), GOLD if i % 5 else RUBY)
    w.part = "flour on the crust"
    for i in range(130):
        d = W.unit(r.normal(size=3)); d[1] = abs(d[1]) * 0.8; d = W.unit(d); w.plate(d * 532, d, W.unit(np.cross(d, r.normal(size=3))), (13, 6, 13), W.BLUE)
    w.part = "crust"
    for m in range(17):
        b = -1.42 + 0.178 * m; R = 494 * math.cos(b); n = max(5, int(2 * math.pi * R / 84))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.plate(d * 488, d, np.array([math.cos(a), 0, -math.sin(a)]), (80, 20, 2 * math.pi * R / n - 5), GOLD)


def bun(w, c, k, T, cross_=True):
    orb(w, c, np.array([40, 26, 38]) * k, 13, T, 11)
    if cross_:
        w.plate(c + UP * 29 * k, UP, X, (9, 6, 58 * k), W.BLUE); w.plate(c + UP * 29 * k, UP, Z, (9, 6, 56 * k), W.BLUE)


def van(w):
    for e in (-1, 1):
        for s in range(4):
            y = -440.0 + 290 * s
            for k in range(8):
                z = 520.0 - 134 * k; p = np.array([800.0 * e, y, z])
                if 660 < np.linalg.norm(p) < 1075:
                    w.part = "tray of the rack"; w.plate(p, UP, Z, (190, 11, 128), JADE); w.part = "edge of the tray"; w.plate(p + np.array([-98.0 * e, 12, 0]), X, Z, (30, 9, 128), W.BLUE); w.part = "bun on a tray"
                    if k % 2 == (s % 2):
                        q = p + np.array([-46.0 * e, 34, 0])
                        if s == 2:
                            w.rod([q - Z * 56, q + Z * 56], 44, 36, 30, GOLD, normal=UP)
                        else:
                            bun(w, q, 1.0, GOLD if s % 2 else RUBY, s != 3)
        w.part = "post of the rack"
        for z in (590.0, 60.0, -470.0):
            for m in range(8):
                p = np.array([905.0 * e, -560.0 + 160 * m, z])
                if 640 < np.linalg.norm(p) < 1092:
                    w.plate(p, X, UP, (34, 28, 152), RUBY)
    w.part = "floor of the van"
    for k in range(8):
        for q in range(5):
            p = np.array([-560.0 + 280 * q, -760.0, 480.0 - 142 * k])
            if np.linalg.norm(p) < 1088:
                w.plate(p, UP, X, (126, 13, 264), JADE if (q + k) % 2 else W.BLUE)
    w.part = "roof of the van"
    for k in range(9):
        for q in range(7):
            a = 0.62 + 1.90 * (q + 0.5) / 7; p = np.array([math.cos(a) * 900, math.sin(a) * 900, 480.0 - 128 * k])
            if np.linalg.norm(p) < 1094 and k % 2 == 0:
                w.plate(p, W.unit(np.array([math.cos(a), math.sin(a), 0])), np.array([-math.sin(a), math.cos(a), 0]), (44, 22, 236), RUBY)


def cake(w):
    c = np.array([-500.0, -420.0, 600.0]); w.part = "floor of the wedding cake"; ax = [np.array([0, 1.0, 0]), W.unit(np.array([0.16, 1.0, 0])), W.unit(np.array([-0.14, 1.0, 0.1])), W.unit(np.array([0.30, 1.0, 0]))]; p = c - UP * 110; off = (0.0, 34.0, -26.0, 40.0); tops = []
    for j, R in enumerate((132, 98, 68, 42)):
        g = ax[j]; p = p + X * off[j]
        for m in range(2):
            w.ring(p + g * (26 * m), g, R, 24, 13, int(R / 6) + 6, W.BLUE)
        w.ring(p + g * 40, g, R - 14, 9, 30, int(R / 6) + 4, W.BLUE); w.part = "icing in loops"; n = int(R / 11) + 4
        for q in range(n):
            a = 2 * math.pi * q / n; s = W.unit(np.cross(g, Z)); u = np.cross(s, g); o = s * math.cos(a) + u * math.sin(a); t = -s * math.sin(a) + u * math.cos(a); L = math.pi * R / n
            for v in (-1, 1):
                w.plate(p + g * 22 + o * (R + 11) + t * L * 0.5 * v - g * 6, o, W.unit(t + g * 0.55 * v), (8, 8, L * 0.98), RUBY)
            orb(w, p + g * 40 + o * (R + 4), 8, 6, GOLD, 7)
        w.part = "pillar of the cake"
        if j < 3:
            for q in range(4):
                a = 2 * math.pi * q / 4 + 0.6; s = W.unit(np.cross(g, Z)); u = np.cross(s, g); o = s * math.cos(a) + u * math.sin(a); w.rod([p + g * 50 + o * R * 0.45, p + g * 96 + o * R * 0.45], 12, 12, 24, GOLD, normal=Z)
        tops.append(p + g * 48); p = p + g * 106; w.part = "floor of the wedding cake"
    w.part = "bride by herself"; b = tops[3] + UP * 6
    for m in range(4):
        w.ring(b + UP * (13 * m + 6), UP, 24 - 5 * m, 13, 8, 11, W.BLUE)
    orb(w, b + UP * 66, 11, 7, GOLD, 9); w.plate(b + np.array([0, 58.0, -14]), Z, UP, (30, 6, 54), W.BLUE); orb(w, b + np.array([0, 34.0, 19]), 9, 6, RUBY, 7); w.part = "groom on the floor"; c = np.array([240.0, -650.0, 740.0]); g = W.unit(np.array([1.0, 0.12, 0.2])); w.rod([c - g * 60, c + g * 20], 34, 28, 26, RUBY, normal=UP); orb(w, c + g * 44, 17, 9, GOLD, 10); w.plate(c + g * 68, g, UP, (30, 22, 30), RUBY); w.plate(c + g * 56, g, UP, (46, 6, 46), RUBY); w.plate(c + g * 6 + UP * 18, UP, g, (12, 7, 26), W.BLUE)


def loose(w):
    r = np.random.default_rng(50); w.part = "doughnut with jam"
    for x, y, z in ((390.0, -580.0, 740.0), (100.0, -640.0, 780.0), (330.0, -470.0, 800.0), (520.0, -520.0, 660.0)):
        g = W.unit(np.array([r.uniform(-0.4, 0.4), 0.8, 0.9])); c = np.array([x, y, z]); w.ring(c, g, 38, 30, 30, 14, GOLD); w.ring(c + g * 16, g, 38, 8, 24, 12, RUBY)
    w.part = "roll in the air"
    for q in range(12):
        a = 0.5 + 2.2 * q / 11; c = np.array([math.cos(a) * (660 + 60 * (q % 2)), math.sin(a) * 620, 560.0 - 60 * (q % 3)]); g = W.unit(r.normal(size=3))
        if 690 < np.linalg.norm(c) < 1000:
            w.rod([c - g * 34, c, c + g * 34], 34, 32, 28, GOLD, normal=W.unit(np.cross(g, Z))); w.plate(c + W.unit(np.cross(g, Z)) * 19, W.unit(np.cross(g, Z)), g, (7, 6, 52), RUBY)
    w.part = "jam tart"
    for q in range(5):
        c = np.array([560.0 + 40 * (q % 2), -60.0 + 74 * q - 100, 680.0 - 12 * q]); g = W.unit(np.array([-0.4, 0.4, 1.0])); w.ring(c, g, 31, 18, 14, 12, GOLD); w.ring(c + g * 4, g, 13, 10, 24, 8, RUBY)
    w.part = "plait"
    for q in range(9):
        c = np.array([-620.0 + 34 * q, -80.0 + 14 * q, 700.0]); w.plate(c + UP * 15, Z, W.unit(X + UP * 1.0), (30, 26, 50), GOLD); w.plate(c - UP * 15, Z, W.unit(X - UP * 1.0), (30, 26, 50), RUBY)
    w.part = "egg"
    for i in range(4):
        for j in range(3):
            c = np.array([440.0 + 50 * i, 330.0 + 46 * j, 700.0 - 10 * j]); w.ring(c - Z * 10, Z, 23, 14, 6, 8, JADE)
            if (i, j) in ((1, 0), (2, 0)):
                w.part = "broken egg"; w.ring(c + np.array([0, -30.0, 20]), Z, 16, 7, 14, 9, GOLD); w.plate(c + np.array([0, -84.0, 20]), Z, UP, (15, 8, 56), GOLD); w.part = "egg"
            else:
                orb(w, c + Z * 8, np.array([17, 21, 17]), 10, W.BLUE, 9)
    w.part = "sack of flour"; c = np.array([-690.0, 330.0, 620.0])
    for m in range(5):
        w.ring(c + UP * (38 * m - 90), UP, (62, 72, 70, 58, 34)[m], 35, 13, 15, JADE if m != 2 else RUBY)
    w.part = "cloud of flour"
    for q in range(70):
        a = r.uniform(-0.4, 1.9); R = r.uniform(20, 170); w.plate(c + np.array([math.cos(a) * R, 110 + math.sin(a) * R, r.uniform(-60, 60)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (12, 5, 12), W.BLUE)


def front(w):
    c = np.array([330.0, 600.0, 440.0]); f = W.unit(np.array([-0.3, -0.3, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the boy"
    for e in (-1, 1):
        p = c + (s * 0.42 * e + u * 0.14 + f) * 112; w.ring(p + f * 9, f, 9, 11, 19, 8, JADE); w.ring(p, f, 31, 13, 20, 13, W.BLUE); w.part = "eyebrow gone up"; w.plate(p + u * 52, f, W.unit(s - u * 0.3 * e), (13, 14, 48), RUBY); w.part = "eye of the boy"
    w.part = "boy's mouth open"; w.ring(c + (f - u * 0.52) * 112, f, 24, 15, 13, 11, RUBY); w.part = "white hat"
    for m in range(3):
        w.ring(c + u * (96 + 34 * m) - f * 10, u, (92, 108, 100)[m], 31, 16, 18, W.BLUE)
    w.part = "boy's head"; orb(w, c, np.array([112, 114, 102]), 56, GOLD, 14); w.part = "wind screen"
    for x in (-330.0, 0.0, 330.0):
        for q in range(4):
            p = np.array([x, 560.0 + 0 * q, -660.0]) + UP * (70 * q - 100)
            if np.linalg.norm(p) < 1090:
                w.plate(p, Z, UP, (26, 24, 66), RUBY)
    for y in (430.0, 740.0):
        for q in range(8):
            p = np.array([-385.0 + 110 * q, y, -650.0])
            if np.linalg.norm(p) < 1090:
                w.plate(p, Z, X, (26, 24, 104), RUBY)
    w.part = "moon in the wind screen"; c = np.array([170.0, 610.0, -700.0])
    for q in range(8):
        a = 0.9 + 0.55 * q; w.plate(c + np.array([math.cos(a), math.sin(a), 0]) * 46, Z, np.array([-math.sin(a), math.cos(a), 0]), (26 - 5 * abs(q - 3.5), 10, 28), W.BLUE)
    w.part = "mouse having the best morning"; c = np.array([-90.0, -620.0, 780.0]); orb(w, c, np.array([34, 25, 26]), 12, RUBY, 11); orb(w, c + np.array([36.0, 16, 8]), 18, 9, RUBY, 9)
    for e in (-1, 1):
        w.ring(c + np.array([30.0 + 14 * e, 38, 6]), Z, 11, 8, 10, 9, GOLD)
    w.rod([c - X * 34, c + np.array([-70.0, 14, 0]), c + np.array([-100.0, -4, 0])], 6, 6, 24, GOLD, normal=Z)


def build(w):
    cottage(w)
    front(w)
    cake(w)
    loose(w)
    van(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cut in the crust", "small loaf on its head", "dent in the top", "flour on the crust", "crust", "tray of the rack", "edge of the tray", "bun on a tray", "post of the rack", "floor of the van", "roof of the van", "floor of the wedding cake", "icing in loops", "pillar of the cake", "bride by herself", "groom on the floor", "doughnut with jam", "roll in the air", "jam tart", "plait", "egg", "broken egg", "sack of flour", "cloud of flour", "eye of the boy", "eyebrow gone up", "boy's mouth open", "white hat", "boy's head", "wind screen", "moon in the wind screen", "mouse having the best morning")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Cutlery", "cytoplasm": ("Cherries", "streams"), "sky": "Cupcakes"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
