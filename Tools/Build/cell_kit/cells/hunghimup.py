"""The back entry between Inkerman Street and Alma Street, on a Monday, with the moon up early."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "hunghimup"
SEED = 5561
NAME = "She Has Hung Him Up as Well"
DESCRIPTION = "It is a good drying wind. The core is the moon, and it has come up over the end of the entry to see what everybody has got out. The sheets are Mrs Dodd's. The long johns are nobody's, she says. Mrs Dodd does everything on a Monday, and she does it at a run, with six pegs in her mouth. She strips the beds and she empties the pockets and she takes the covers off the chairs. This morning Mr Dodd was in one of the chairs. He says that it was very warm in the copper, and that you go round. He went through the mangle sideways. He has been out since eleven, by the shoulders, between a pillow case and a vest. It is not at all bad. There is a view into eleven kitchens. Somebody has passed him up the paper. He could say something, but he has been meaning to have a bath, and she has got to the ironing."
ORIGIN = {
    "maker": "Mr Dodd",
    "today": "who has been meaning to have a bath",
    "needs": "a full moon with craters, two rows of brick houses from the back with lit windows, drain pipes and chimneys, four washing lines across from house to house with sheets, shirts, socks and long johns on pegs, a man pegged up by the shoulders who reads his newspaper, a woman with rolled up sleeves and a basket, yard gates, a cat on a wall, a dust bin and a lane of cobbles",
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


def full_moon(w):
    r = np.random.default_rng(5); w.part = "crater"
    for x, y, R in ((-150.0, 170.0, 74), (120.0, 230.0, 46), (190.0, 20.0, 88), (-60.0, -90.0, 56), (-250.0, -50.0, 44), (90.0, -220.0, 64), (-20.0, 60.0, 30), (-150.0, -240.0, 38), (300.0, 190.0, 40)):
        d = W.unit(np.array([x, y, math.sqrt(484 ** 2 - x * x - y * y)])); w.ring(d * 494, d, R, 24, 17, max(9, int(R / 4.4)), JADE); w.plate(d * 484, d, UP, (R * 1.1, 12, R * 1.1), W.BLUE)
    w.part = "moon"
    for m in range(13):
        v = -1.29 + 0.215 * m; R = 480 * math.cos(v); n = max(6, int(2 * math.pi * R / 108))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 476, d, np.array([-math.sin(a), 0, math.cos(a)]), (98, 13, 2 * math.pi * R / n - 6), W.BLUE if r.random() > 0.16 else JADE)


def line_y(x, top):
    return top - 74 * (1 - (x / 640.0) ** 2)


def peg(w, x, z, top):
    w.part = "peg"; w.plate(np.array([x, line_y(x, top) + 4, z + 13]), Z, UP, (9, 9, 34), GOLD)


def washing(w, z, top, items):
    w.part = "washing line"
    for q in range(16):
        x = -600.0 + 80 * q; w.rod([np.array([x + d, line_y(x + d, top), z]) for d in (-39, 0, 39)], 7, 7, 38, W.BLUE, normal=Z)
    for x, sort, t in items:
        y = line_y(x, top) - 10; o = W.BLUE if t != W.BLUE else RUBY; P = lambda dx, dy: np.array([x + dx, y - dy, z])
        if sort == "sheet":
            w.part = "sheet"
            for i in range(5):
                for m in range(3):
                    w.plate(P(-88 + 44 * i, 40 + 74 * m) + Z * 14 * math.sin(i * 1.5 + m), W.unit(Z + X * 0.35 * math.cos(i * 1.5 + m)), UP, (41, 9, 71), t if m else o)
            peg(w, x - 90, z, top); peg(w, x + 90, z, top)
        elif sort == "shirt":
            w.part = "shirt"
            for i in (-1, 1):
                w.plate(P(23 * i, 62), Z, UP, (43, 11, 112), t); w.plate(P(23 * i, 138), Z, UP, (43, 11, 34), t); w.rod([P(48 * i, 26), P(78 * i, 60), P(90 * i, 104)], 34, 11, 42, t, normal=Z)
            for m in range(3):
                w.plate(P(0, 36 + 34 * m) + Z * 11, Z, UP, (9, 8, 9), o)
            peg(w, x - 34, z, top); peg(w, x + 34, z, top)
        elif sort == "johns":
            w.part = "long johns"; w.plate(P(0, 28), Z, X, (50, 12, 88), t)
            for i in (-1, 1):
                w.rod([P(23 * i, 56), P(27 * i, 116), P(36 * i, 184)], 38, 12, 62, t, normal=Z); w.plate(P(38 * i, 220), Z, UP, (30, 12, 16), o)
            peg(w, x - 34, z, top); peg(w, x + 34, z, top)
        else:
            w.part = "sock"
            for i in (-1, 1):
                w.plate(P(22 * i, 36), Z, UP, (22, 11, 62), t); w.plate(P(22 * i + 10, 78), Z, X, (20, 11, 42), t); w.plate(P(22 * i, 12), Z, UP, (24, 12, 12), o); peg(w, x + 22 * i, z, top)


def dodd(w, x, z, top):
    y = line_y(x, top); h = np.array([x, y - 26, z + 24]); f = W.unit(np.array([-0.25, -0.12, 0.95])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face of Mr Dodd"
    for e in (-1, 1):
        w.ring(h + f * 48 + s * 19 * e + u * 4, f, 13, 9, 7, 9, W.BLUE); w.plate(h + f * 52 + s * 19 * e - u * 1, f, u, (9, 8, 9), RUBY)
    w.rod([h + f * 52 + s * k - u * (22 + 0.012 * k * k) for k in (-24.0, 0.0, 24.0)], 14, 12, 23, RUBY, normal=f); orb(w, h, 46, 19, GOLD, 10); w.part = "cap of Mr Dodd"; w.ring(h + UP * 48, UP, 44, 16, 26, 12, JADE); w.plate(h + UP * 44 + f * 62, UP, s, (32, 9, 62), JADE); w.part = "peg"
    for e in (-1, 1):
        w.plate(h + s * 72 * e + UP * 4 - Z * 14, Z, UP, (13, 12, 54), RUBY)
    w.part = "newspaper"; g = h - UP * 128 + f * 86
    for e in (-1, 1):
        n = W.unit(f + UP * 0.35 + s * 0.3 * e); w.plate(g + s * 46 * e, n, s, (102, 9, 84), W.BLUE)
        for m in range(4):
            w.plate(g + s * 46 * e + n * 9 + UP * (34 - 21 * m), n, s, (6, 6, 62 - 10 * (m % 2)), JADE)
    w.part = "Mr Dodd"
    for m in range(4):
        w.ring(h - UP * (66 + 37 * m), UP, (50, 54, 52, 50)[m], 34, 15, 12, GOLD if m % 2 else RUBY)
    for e in (-1, 1):
        w.rod([h - UP * 48 + s * 62 * e, h - UP * 96 + s * 92 * e + f * 24, g + s * 84 * e - UP * 16], 24, 22, 44, RUBY, normal=f); w.rod([h - UP * 206 + s * 25 * e, h - UP * 262 + s * 26 * e + f * 6, h - UP * 318 + s * 28 * e], 38, 34, 52, JADE, normal=f); w.plate(h - UP * 356 + s * 28 * e + f * 16, UP, f, (32, 24, 62), GOLD)


def entry(w):
    washing(w, 560.0, 500.0, ((-90.0, "sheet", W.BLUE), (110.0, "johns", RUBY), (-280.0, "shirt", JADE), (-440.0, "socks", GOLD))); dodd(w, 350.0, 560.0, 500.0); washing(w, 260.0, 560.0, ((-350.0, "sheet", RUBY), (-120.0, "socks", GOLD), (60.0, "shirt", W.BLUE), (260.0, "sheet", JADE), (470.0, "johns", W.BLUE))); washing(w, -80.0, 600.0, ((-430.0, "shirt", GOLD), (-240.0, "johns", W.BLUE), (240.0, "sheet", GOLD), (430.0, "shirt", RUBY))); w.part = "Mrs Dodd"; h = np.array([-330.0, -260.0, 660.0]); f = W.unit(np.array([0.45, 0.35, 0.75])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.plate(h + f * 47 + s * 18 * e + u * 6, f, u, (12, 9, 13), JADE)
    for q in range(3):
        w.plate(h + f * 54 + s * (-13 + 13 * q) - u * 22, s, f, (7, 8, 26), W.BLUE)
    orb(w, h, 44, 18, GOLD, 10); w.part = "scarf of Mrs Dodd"; w.ring(h + UP * 30 - f * 8, UP, 48, 28, 16, 12, RUBY); w.ring(h + UP * 54 - f * 10, UP, 32, 18, 18, 10, RUBY); w.plate(h + UP * 74 + f * 18, f, s, (18, 14, 44), RUBY); w.part = "Mrs Dodd"
    for m in range(6):
        w.ring(h - UP * (64 + 38 * m), UP, (44, 58, 58, 66, 74, 78)[m], 35, 16, 13, JADE if m in (0, 1) else W.BLUE)
    for e in (-1, 1):
        w.rod([h - UP * 66 + s * 56 * e, h - UP * 40 + s * 100 * e + f * 20, h + UP * 36 + s * 92 * e + f * 40], 26, 24, 48, GOLD, normal=f)
    w.part = "washing basket"; c = np.array([-120.0, GROUND + 50, 730.0])
    for m in range(3):
        w.ring(c + UP * (-24 + 26 * m), UP, 62 + 7 * m, 22, 13, 14, GOLD)
    for q in range(4):
        w.plate(c + np.array([-34 + 24 * q, 42 + 8 * (q % 2), 6 * q - 8]), W.unit(UP + X * 0.4 * (q - 1.5)), Z, (32, 18, 70), W.BLUE if q % 2 else RUBY)
    w.part = "dust bin"; c = np.array([330.0, GROUND + 60, 690.0])
    for m in range(3):
        w.ring(c + UP * (-34 + 36 * m), UP, 48, 33, 13, 12, W.BLUE)
    w.ring(c + UP * 62, UP, 36, 12, 34, 12, JADE); w.plate(c + UP * 76, UP, X, (16, 14, 34), GOLD)
    for e in (-1, 1):
        n = np.array([-1.0 * e, 0, 0])
        for q in range(4):
            z = 470.0 - 300 * q
            for m in range(2):
                c = np.array([706.0 * e, -120.0 + 260 * m, z])
                if np.linalg.norm(c) > 930:
                    continue
                w.part = "lit window"
                for i in (-1, 1):
                    for j in (-1, 1):
                        w.plate(c + Z * 34 * i + UP * 42 * j, n, UP, (58, 12, 74), GOLD if (q + m + (e > 0)) % 3 else W.BLUE)
                w.plate(c, n, UP, (9, 20, 176), W.BLUE); w.plate(c - UP * 96 + n * 12, n, Z, (18, 42, 156), W.BLUE); w.plate(c + UP * 98 + n * 4, n, Z, (24, 30, 156), W.BLUE)
            w.part = "drain pipe"; p = np.array([700.0 * e, 0, z + 150]); H = math.sqrt(max(1, 1040 ** 2 - 700 ** 2 - p[2] ** 2))
            if np.hypot(700, p[2]) < 960:
                w.rod([np.array([p[0], y, p[2]]) for y in np.linspace(-520, min(380, H), 10)], 24, 24, 92, JADE, normal=X)
            w.part = "yard gate"; c = np.array([688.0 * e, GROUND + 100, z + 60])
            if np.linalg.norm(c) < 960:
                for i in range(4):
                    w.plate(c + Z * (-48 + 32 * i), n, UP, (29, 18, 170 + 12 * (i % 2)), JADE if q % 2 else GOLD)
                w.plate(c + Z * 34 + n * 14, n, UP, (13, 13, 24), RUBY)
        w.part = "brick of the houses"
        for m in range(11):
            for q in range(11):
                p = np.array([748.0 * e, GROUND + 50 + 88 * m, 640.0 - 122 * q + 61 * (m % 2)])
                if np.linalg.norm(p) < 1050:
                    w.plate(p, X, Z, (82, 24, 115), (RUBY, GOLD, RUBY, W.BLUE, GOLD)[(q * 2 + m * 3) % 5])
        w.part = "chimney"
        for q in range(3):
            c = np.array([700.0 * e, 520.0, 330.0 - 300 * q])
            if np.linalg.norm(c) < 1000:
                w.plate(c, X, UP, (96, 70, 88), RUBY)
                for i in (-1, 1):
                    w.ring(c + np.array([0, 74, 25 * i]), UP, 14, 48, 10, 8, GOLD)
    w.part = "cat on the wall"; c = np.array([560.0, -330.0, 640.0]); g = W.unit(np.array([-0.4, 0.1, 0.85])); q = W.unit(np.cross(UP, g))
    for m in range(3):
        w.ring(c + UP * (20 + 27 * m), UP, (38, 34, 26)[m], 25, 14, 10, W.BLUE)
    k = c + UP * 118 + g * 8; orb(w, k, 28, 12, W.BLUE, 9)
    for e in (-1, 1):
        w.plate(k + UP * 34 + q * 17 * e, g, UP + q * 0.3 * e, (20, 9, 24), W.BLUE); w.plate(k + g * 31 + q * 12 * e + UP * 3, g, UP, (9, 8, 11), GOLD)
    w.rod([c + q * 34 + UP * 8, c + q * 56 - UP * 40, c + q * 48 - UP * 90], 14, 14, 44, W.BLUE, normal=g); w.part = "yard wall"
    for m in range(3):
        for i in range(3):
            w.plate(np.array([500.0 + 74 * i, GROUND + 40 + 82 * m, 640.0]), Z, X, (76, 50, 70), GOLD if (i + m) % 2 else RUBY)
    w.part = "cobble"
    for i in range(-6, 7):
        for j in range(19):
            x = i * 82.0 + 41 * (j % 2); p = np.array([x, GROUND - 6 + 0.00016 * x * x, 790.0 - 82 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, W.unit(UP - X * 0.0003 * x), X, (70, 24, 72), JADE if (i * 3 + j * 5) % 7 else W.BLUE)


def build(w):
    full_moon(w)
    entry(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crater", "moon", "washing line", "sheet", "shirt", "long johns", "sock", "peg", "face of Mr Dodd", "cap of Mr Dodd", "newspaper", "Mr Dodd", "Mrs Dodd", "scarf of Mrs Dodd", "washing basket", "dust bin", "lit window", "drain pipe", "yard gate", "brick of the houses", "chimney", "cat on the wall", "yard wall", "cobble")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Streetparty", "cytoplasm": ("Sock", "streams"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
