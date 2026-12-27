"""The front room floor of Number Eleven, behind the curtains, on a Sunday, at the worst possible time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "itisonlyus"
SEED = 5536
NAME = "Coo-ee, It Is Only Us"
DESCRIPTION = "Everybody get down. The core is Aunt Hilda, and she has got her face against the glass. There are three of them. There is Hilda, and there is Aunt Winnie, and there is Aunt Dot with the parrot. They have got their bags with them. They have got all of their bags with them. They said that they might be passing, and they live in Aberdeen. Father is lying behind the sofa with a tea pot in his arms. Mother has got one hand over the baby. Nobody is to breathe. Aunt Winnie has said that she is sure that she saw somebody, and Aunt Hilda has said that the kettle is on, she can see the steam. The cat has jumped up on the window sill. He is walking up and down, he is so pleased, and he is looking at Aunt Hilda, and then he is looking down behind the sofa at Father. Then he is looking at Aunt Hilda. The parrot has looked in as well. He has seen all five of them. He has said, who is on the floor?"
ORIGIN = {
    "maker": "the cat",
    "today": "who has never liked Father",
    "needs": "three aunts who look in through a window, the one in the middle with a very big hat full of fruit and birds, round glasses and a nose pressed flat, one thin one with a tall hat, one round one, a parrot in a cage, a stack of cases, a window with bars and a sill, long curtains with a pattern on both sides, with one eye that looks round the edge, a cat on the sill with his tail up, and four people who lie flat on the floor with one finger up",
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
def hilda(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "round glasses"
    for e in (-1, 1):
        p = f(156.0 * e, 70.0, 540); g = W.unit(p + Z * 340); w.plate(p + g * 18 - UP * 10, g, UP, (38, 18, 38), RUBY); w.ring(p + g * 6, g, 52, 20, 42, 14, W.BLUE); w.ring(p + g * 26, g, 100, 20, 18, 22, JADE); w.rod([p + g * 8 + np.array([x * e, 136 - 0.0030 * x * x + 0.14 * x, 0]) for x in (-84.0, -28.0, 28.0, 84.0)], 22, 20, 52, RUBY, normal=g)
    w.rod([f(-50.0, 90.0, 575), f(0, 104.0, 580), f(50.0, 90.0, 575)], 18, 18, 34, JADE, normal=Z); w.part = "nose pressed flat"; c = np.array([0, -46.0, 552.0]); w.ring(c, Z, 34, 16, 34, 12, GOLD); w.ring(c - Z * 4, Z, 74, 18, 28, 18, GOLD); w.part = "mouth that says coo-ee"; p = f(0, -210.0, 530); w.ring(p, W.unit(p), 46, 26, 26, 14, RUBY); w.part = "powdered cheek"
    for e in (-1, 1):
        p = f(270.0 * e, -120.0, 508); w.ring(p, W.unit(p), 34, 13, 36, 11, RUBY)
    w.part = "fruit on the hat"
    for q, (x, y, z, k, t) in enumerate(((-250.0, 520.0, 330.0, 62, RUBY), (-120.0, 560.0, 380.0, 74, GOLD), (30.0, 545.0, 400.0, 66, JADE), (170.0, 560.0, 380.0, 78, RUBY), (300.0, 515.0, 320.0, 60, GOLD), (-40.0, 660.0, 330.0, 60, RUBY), (100.0, 680.0, 310.0, 56, W.BLUE))):
        orb(w, np.array([x, y, z]), k, int(k * 0.5), t, 11); w.rod([np.array([x, y + k, z]), np.array([x + 12, y + k + 34, z])], 9, 9, 18, JADE if t != JADE else GOLD, normal=Z)
    w.part = "bird on the hat"; c = np.array([240.0, 690.0, 260.0]); orb(w, c, np.array([52, 36, 38]), 19, W.BLUE, 10); orb(w, c + np.array([-44.0, 38, 12]), 25, 12, W.BLUE, 8); w.plate(c + np.array([-80.0, 34, 18]), UP, X, (13, 9, 28), GOLD)
    for q in range(3):
        o = W.unit(np.array([1.0, 0.3 + 0.35 * q, 0])); w.rod([c + np.array([40.0, 6, 0]), c + np.array([40.0, 6, 0]) + o * 110], 20, 8, 36, JADE if q % 2 else W.BLUE, normal=Z)
    w.part = "brim of the hat"
    for m in range(4):
        r = 330.0 + 82 * m; n = int(2 * math.pi * r / 92)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; w.plate(np.array([math.cos(a) * r, 420.0 + 0.04 * r - 0.30 * math.sin(a) * r, math.sin(a) * r]), W.unit(UP + Z * 0.1), np.array([-math.sin(a), 0, math.cos(a)]), (79, 18, 87), JADE if m != 3 else W.BLUE)
    w.part = "face of the aunt"
    for m in range(14):
        b = -1.35 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), GOLD)


def others(w):
    for e in (-1, 1):
        h = np.array([660.0 * e, 40.0 if e < 0 else -20.0, 180.0]); S = np.array([96, 140, 100]) if e < 0 else np.array([140, 122, 112]); w.part = "eye of an aunt"
        for k in (-1, 1):
            p = h + np.array([-16.0 * e + 42 * k, 24.0, S[2] - 4.0]); w.ring(p, Z, 19, 16, 20, 11, W.BLUE); w.plate(p + Z * 8 - X * 6 * e, Z, UP, (18, 16, 17), RUBY)
        w.part = "mouth of an aunt"; w.rod([h + np.array([x - 16.0 * e, -62.0 + 0.012 * x * x, S[2] - 8.0]) for x in (-40.0, 0.0, 40.0)], 15, 16, 38, RUBY, normal=Z); w.part = "aunt"; orb(w, h, S, 62, GOLD, 13); w.part = "hat of an aunt"
        if e < 0:
            w.ring(h + UP * 128, UP, 98, 18, 52, 20, RUBY)
            for m in range(5):
                w.ring(h + UP * (158 + 40 * m), UP, 72 + 3 * m, 37, 18, 16, RUBY if m else W.BLUE)
        else:
            for m in range(4):
                w.ring(h + UP * (92 + 28 * m), UP, 118 - 30 * m, 30, 32, 20 - 4 * m, W.BLUE if m % 2 else RUBY)
        w.part = "coat of an aunt"
        for m in range(5):
            R = (84 if e < 0 else 118) + 13 * m; p = h - UP * (S[1] + 28 + 52 * m)
            w.ring(p, UP, R, 48, 20, 18, (JADE if e < 0 else RUBY) if m != 0 else W.BLUE)
    w.part = "parrot"; c = np.array([420.0, -260.0, 420.0]); orb(w, c + UP * 34, 27, 13, RUBY, 9); w.plate(c + np.array([0, 30.0, 32]), W.unit(UP + Z), UP, (22, 11, 15), GOLD); w.rod([c + UP * 10, c - UP * 40, c - UP * 84], 36, 28, 32, JADE, normal=Z, taper=lambda t: 1 - 0.5 * t)
    for e in (-1, 1):
        w.ring(c + np.array([13.0 * e, 42, 25]), Z, 7, 8, 7, 7, W.BLUE)
    w.part = "cage"
    for q in range(14):
        a = 2 * math.pi * q / 14; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c - UP * 110 + d * 78, c + UP * 50 + d * 78, c + UP * 104 + d * 48, c + UP * 126 + d * 14], 6, 6, 54, GOLD, normal=d)
    w.ring(c - UP * 118, UP, 74, 14, 28, 18, GOLD); w.ring(c + UP * 146, Z, 16, 9, 9, 9, GOLD); w.part = "case"
    for k, (x, y, z, wd, h, t) in enumerate(((-430.0, -500.0, 420.0, 250, 88, RUBY), (-440.0, -400.0, 415.0, 210, 88, JADE), (-425.0, -306.0, 420.0, 160, 80, GOLD))):
        for i in range(4):
            w.plate(np.array([x - wd / 2 + wd * (i + 0.5) / 4, y, z]), Z, X, (h, 80, wd / 4 - 4), t if i not in (1, 2) or k == 2 else (W.BLUE if i == 1 else t))
        w.ring(np.array([x, y + h * 0.18, z + 52]), Z, 20, 10, 9, 9, W.BLUE if t != W.BLUE else GOLD)


def parlour(w):
    w.part = "cat on the sill"; c = np.array([-240.0, -330.0, 700.0]); w.rod([c + np.array([-62.0, 0, 0]), c + np.array([0, 6.0, 0]), c + np.array([60.0, 0, 0])], 54, 46, 40, W.BLUE, normal=Z); h = c + np.array([84.0, 42, 14]); orb(w, h, 34, 18, W.BLUE, 9)
    for e in (-1, 1):
        w.plate(h + np.array([18.0 * e, 38, 0]), Z, UP, (17, 10, 30), RUBY); w.plate(h + np.array([13.0 * e, 5, 34]), Z, UP, (12, 9, 14), JADE)
        for x in (-52.0, 48.0):
            w.rod([c + np.array([x, -26, 13.0 * e]), c + np.array([x, -68, 13.0 * e])], 14, 14, 22, W.BLUE, normal=Z)
    w.rod([c + np.array([-72.0, 14, 0]), c + np.array([-104.0, 80, 0]), c + np.array([-92.0, 160, 0]), c + np.array([-66.0, 194, 0])], 21, 18, 34, W.BLUE, normal=Z); w.part = "bar of the window"
    for x in (-590.0, 590.0):
        w.rod([np.array([x, y, 560.0]) for y in (-420.0, -140.0, 140.0, 420.0)], 40, 36, 92, W.BLUE, normal=Z)
    w.rod([np.array([x, 500.0, 560.0]) for x in (-590.0, -200.0, 200.0, 590.0)], 40, 36, 92, W.BLUE, normal=Z); w.part = "window sill"
    for i in range(13):
        w.plate(np.array([-600.0 + 100 * i, -425.0, 640.0]), UP, X, (150, 26, 95), W.BLUE if i % 2 else JADE)
    for e in (-1, 1):
        w.part = "eye round the curtain"
        if e > 0:
            p = np.array([452.0, 130.0, 806.0]); w.ring(p, Z, 22, 14, 20, 12, W.BLUE); w.plate(p + Z * 6, Z, UP, (18, 16, 18), RUBY)
        w.part = "curtain"
        for i in range(5):
            for j in range(11):
                y = 540.0 - 100 * j; t = abs(y + 60) / 520.0; x = 690.0 - 58 * i * (0.42 + 0.62 * min(1, t)); p = np.array([x * e, y, 740.0 + 20 * (i % 2)])
                if np.linalg.norm(p) < 1085:
                    w.plate(p, W.unit(Z + X * 0.25 * (-1) ** i), UP, (54, 12, 96), RUBY if (i + j) % 3 else GOLD)
    w.part = "person flat on the floor"
    for q in range(4):
        x = -330.0 + 220 * q; c = np.array([x, -500.0, 760.0]); t = (RUBY, JADE, GOLD, RUBY)[q]; k = 1.0 if q != 2 else 0.7; h = c + UP * 14 + Z * 30; w.part = "eye of a hider"
        for e in (-1, 1):
            w.ring(h + np.array([14.0 * e, 34, 20]) * k, W.unit(UP + Z), 10 * k, 10 * k, 10 * k, 8, W.BLUE)
        w.part = "person flat on the floor"; orb(w, h, 34 * k, 17, GOLD if t != GOLD else W.BLUE, 9)
        for m in range(4):
            w.ring(c - Z * (30 + 34 * m) * k, Z, (30 + 5 * m) * k, 32 * k, 15 * k, 10, t)
        w.rod([h + np.array([40.0, -10, 6]) * k, h + np.array([44.0, 30, 30]) * k, h + np.array([10.0, 26, 52]) * k], 13 * k, 12 * k, 26 * k, GOLD if t != GOLD else W.BLUE, normal=Z)


def build(w):
    hilda(w)
    parlour(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "round glasses", "nose pressed flat", "mouth that says coo-ee", "powdered cheek", "fruit on the hat", "bird on the hat", "brim of the hat", "face of the aunt", "eye of an aunt", "mouth of an aunt", "aunt", "hat of an aunt", "coat of an aunt", "parrot", "cage", "case", "cat on the sill", "bar of the window", "window sill", "eye round the curtain", "curtain", "eye of a hider", "person flat on the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Bunting", "cytoplasm": ("Envelope", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
