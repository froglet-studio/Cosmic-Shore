"""The branch library in Lower Mill Street, on a wet afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "somewheretosit"
SEED = 5581
NAME = "He Only Wanted Somewhere to Sit"
DESCRIPTION = "He asked first. He knelt down in the road and asked through the letter box, very quietly, and it blew all of the leaflets off the desk. Miss Quill said that the library was for everybody. That took some courage, and it also took the back wall off. The core is his reading glass. The part in the middle is his eye. He has got the smallest finger of each hand on a corner of the book, and he is holding his breath at the bottom of each page. It is a book about ships in bottles. He wants to know how they get them in. The children from the reading corner have gone to sit on his boots, since they are warm. He has been here since two o'clock and has only sneezed once. Miss Quill has had a word with him about the ceiling. She has put his name on the ticket, and it goes over onto the back."
ORIGIN = {
    "maker": "the reader in the back room",
    "today": "who asked through the letter box",
    "needs": "a reading glass as big as the room with a gold rim, a handle and an eye in it, two very big hands, a small book held by two finger tips, two walls of book shelves with ladders, two boots as big as sheds with laces, children who sit on them, a librarian with a bun, spectacles and a finger to her lips, a sign that says QUIET and a floor of boards",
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


def reading_glass(w):
    w.part = "eye in the glass"; n = Z; w.ring(Z * 520, Z, 62, 22, 62, 14, GOLD); w.ring(Z * 508, Z, 128, 20, 60, 24, JADE); w.plate(Z * 516, Z, UP, (74, 14, 74), RUBY); w.plate(Z * 540 + UP * 40 + X * 40, Z, UP, (32, 10, 32), W.BLUE); w.part = "white of the eye"
    for m, (R, k) in enumerate(((196, 28), (262, 34))):
        z = math.sqrt(500 ** 2 - R * R) - 6
        for q in range(k):
            a = 2 * math.pi * (q + 0.5) / k; y = math.sin(a); d = np.array([math.cos(a) * R, y * R, z]); u = d / np.linalg.norm(d); w.plate(d, u, np.array([-y, math.cos(a), 0]), (58, 13, 2 * math.pi * R / k - 5), W.BLUE if abs(y * R) < 170 else RUBY)
    w.part = "eye lash"
    for q in range(9):
        a = 0.62 + 0.24 * q; d = np.array([math.cos(a), math.sin(a), 0]); w.rod([d * 300 + Z * 420, d * 345 + Z * 440, d * 385 + Z * 430], 18, 15, 44, RUBY, normal=Z)
    w.part = "rim of the reading glass"
    for r, t, hh in ((520, GOLD, 60), (566, RUBY, 26)):
        w.ring(Z * 0, Z, r, 74 if r < 540 else 44, 34, 44, t)
    w.part = "glass"
    for m in range(9):
        v = -1.15 + 0.2875 * m
        for q in range(14):
            a = -math.pi + math.pi * (q + 0.5) / 14; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 470, d, np.array([-math.sin(a), 0, math.cos(a)]), (128, 12, max(24, math.pi * 470 * math.cos(v) / 14 - 8)), JADE if (m + q) % 2 else W.BLUE)
    w.part = "handle of the reading glass"; w.rod([X * -v - UP * v * 0.72 for v in (478, 540, 610, 680, 750)], 84, 74, 80, RUBY, normal=Z)


def big_hand(w, e):
    """The hand on the side e, whose finger and thumb hold a corner of the book."""
    B = np.array([152.0 * e, -300.0, 660.0]); C = np.array([560.0 * e, -300.0, 470.0]); w.part = "very big hand"
    for m in range(4):
        w.ring(C + np.array([96.0 * m * e, 26 * m - 20, -30.0 * m]), W.unit(np.array([0.93 * e, 0.24, -0.28])), 122 - 7 * m, 92, 26, 15, GOLD if m < 3 else W.BLUE)
    F = [[C + np.array([-40 * e, 90, 40]), C + np.array([-190 * e, 130, 110]), C + np.array([-300 * e, 100, 160]), B + UP * 26 + X * 20 * e], [C + np.array([-60 * e, -70, 60]), C + np.array([-200 * e, -96, 130]), C + np.array([-310 * e, -70, 170]), B - UP * 44 + X * 14 * e]]
    for q, P in enumerate(F):
        w.rod(P, 62, 58, 56, GOLD, normal=UP, taper=lambda t: 1.15 - 0.45 * t)
    w.part = "finger that curls"
    for q in range(3):
        a = C + np.array([-20 * e, 110 - 62 * q, 90.0]); w.rod([a, a + np.array([-80 * e, 8, 60]), a + np.array([-60 * e, -4, 128])], 52, 50, 60, GOLD if q % 2 else RUBY, normal=UP)


def child(w, c, f, k, coat, hair):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); h = c + UP * 112 * k; w.part = "child on a boot"
    for e in (-1, 1):
        w.plate(h + f * 41 * k + s * 14 * e * k + UP * 6 * k, f, UP, (11 * k, 9, 12 * k), RUBY if coat != RUBY else JADE); w.rod([c + s * 17 * e * k + f * 26 * k, c + s * 18 * e * k + f * 66 * k, c + s * 18 * e * k + f * 74 * k - UP * 40 * k], 18 * k, 16, 36 * k, W.BLUE, normal=s)
    orb(w, h, 36 * k, 14, GOLD, 9)
    for m in range(2):
        w.ring(c + UP * (20 + 32 * m) * k, UP, (42, 38)[m] * k, 30 * k, 13, 11, coat)
    w.part = "hair of a child"; w.ring(h + UP * 48 * k, UP, 33 * k, 18 * k, 18, 8, hair); w.plate(h + UP * 62 * k, UP, s, (44 * k, 13, 44 * k), hair); w.part = "open book"
    for e in (-1, 1):
        w.plate(c + UP * 44 * k + f * 76 * k + s * 19 * e * k, W.unit(UP * 0.7 - f * 0.6 - s * 0.3 * e), W.unit(s - UP * 0.2 * e), (36 * k, 8, 34 * k), W.BLUE)


def library(w):
    for e in (-1, 1):
        big_hand(w, e)
    w.part = "small book"
    for e in (-1, 1):
        n = W.unit(np.array([-0.35 * e, 0.42, 0.85])); c = np.array([62.0 * e, -312.0, 668.0]); w.plate(c, n, UP, (150, 10, 112), W.BLUE); w.plate(c - n * 16, n, UP, (164, 9, 122), RUBY)
        for v in (-48, -24, 0, 24, 48):
            w.plate(c + n * 12 + UP * v, n, W.unit(np.cross(UP, n)), (7, 7, 78), JADE)
    for e in (-1, 1):
        c = np.array([520.0 * e, GROUND + 14, 560.0]); w.part = "boot of the reader"
        for m in range(4):
            w.ring(c + np.array([30.0 * e, 40 + 74 * m, -150]), UP, 128, 70, 28, 16, JADE if m != 3 else GOLD)
        for m in range(3):
            w.ring(c + np.array([-26.0 * e * m, 76, -30 + 74.0 * m]), W.unit(Z - X * 0.35 * e), (108, 102, 84)[m], 71, 26, 14, JADE if m < 2 else RUBY)
        w.part = "lace of a boot"
        for m in range(3):
            p = c + np.array([-26.0 * e * m, (224, 214, 194)[m], -36 + 66.0 * m])
            for i in (-1, 1):
                w.plate(p + UP * (8 if i > 0 else 0), UP, W.unit(X + Z * 0.5 * i), (15, 10, 110), W.BLUE)
    child(w, np.array([468.0, -352.0, 610.0]), (-0.4, 0, 0.85), 0.92, W.BLUE, JADE); child(w, np.array([-468.0, -352.0, 610.0]), (0.4, 0, 0.85), 0.92, RUBY, W.BLUE)
    w.part = "librarian"; h = np.array([-20.0, -455.0, 760.0]); h = np.array([240.0, -400.0, 735.0]); f = W.unit(np.array([-0.25, 0.55, 0.80])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 38 + s * 16 * e + u * 6, f, 13, 9, 8, 10, RUBY); w.plate(h + f * 38 + s * 16 * e + u * 6, f, u, (10, 8, 10), W.BLUE)
    w.rod([h + f * 48 - u * 46, h + f * 50 - u * 22, h + f * 50 - u * 4], 10, 10, 20, GOLD, normal=f); orb(w, h, 34, 14, GOLD, 9); w.part = "bun of the librarian"; orb(w, h + u * 50 - f * 12, 21, 9, W.BLUE, 8); w.ring(h + u * 30 - f * 6, u, 33, 14, 12, 11, W.BLUE); w.part = "librarian"
    for m in range(3):
        w.ring(h - UP * (50 + 30 * m), UP, (34, 44, 50)[m], 27, 13, 11, JADE)
    w.part = "sign"; n = W.unit(np.array([0, -0.22, 0.97])); c = np.array([0.0, 690.0, 380.0]); write_(w, "QUIET", c + n * 18, n, UP, 14, 13, GOLD)
    for i in range(-2, 3):
        w.plate(c + X * 98 * i, n, UP, (150, 12, 93), RUBY if i % 2 else W.BLUE)
    for e in (-1, 1):
        w.rod([c + np.array([180.0 * e, y, -10]) for y in (90, 150, 210)], 11, 11, 56, GOLD, normal=Z)
    w.part = "book shelf"
    for e in (-1, 1):
        for m in range(7):
            for j in range(5):
                p = np.array([850.0 * e, -480 + 152.0 * m, 400.0 - 190 * j])
                if np.linalg.norm(p) < 1050:
                    w.part = "book shelf"; w.plate(p, UP, Z, (120, 14, 184), GOLD); r = np.random.default_rng(1000 + 100 * m + 10 * j + (e > 0)); z = p[2] - 90; w.part = "book on a shelf"
                    while z < p[2] + 78:
                        t = r.uniform(16, 30); hh = r.uniform(78, 126)
                        if z + t > p[2] + 90:
                            break
                        w.plate(np.array([p[0] - 18 * e, p[1] + 12 + hh / 2, z + t / 2]), X, UP, (t - 4, 60, hh), (RUBY, JADE, W.BLUE, GOLD, RUBY, W.BLUE)[int(r.integers(6))]); z += t + (18 if r.random() < 0.12 else 1)
    w.part = "ladder"
    for e in (-1, 1):
        a, b = np.array([640.0 * e, GROUND + 20, -20.0]), np.array([770.0 * e, 420.0, -20.0])
        for v in (-1, 1):
            w.rod([a + (b - a) * t + Z * 44 * v for t in np.linspace(0, 1, 12)], 16, 16, 90, W.BLUE, normal=Z)
        for m in range(1, 13):
            w.plate(a + (b - a) * m / 13.0, UP, Z, (20, 13, 68), RUBY)
    w.part = "board of the library"
    for i in range(-9, 10):
        for j in range(9):
            p = np.array([i * 104.0, GROUND, 790.0 - 180 * j - (90 if i % 2 else 0)])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, Z, (97, 14, 173), W.BLUE if (i + j) % 2 else JADE)


def build(w):
    reading_glass(w)
    library(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye in the glass", "white of the eye", "eye lash", "rim of the reading glass", "glass", "handle of the reading glass", "very big hand", "finger that curls", "small book", "boot of the reader", "lace of a boot", "child on a boot", "hair of a child", "open book", "librarian", "bun of the librarian", "sign", "book shelf", "book on a shelf", "ladder", "board of the library")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Oneumbrella", "cytoplasm": ("Homework", "even"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
