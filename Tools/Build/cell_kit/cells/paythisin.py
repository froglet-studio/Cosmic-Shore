"""The banking hall of the Midshires and Counties, Bridge Street, on a Tuesday, just after they opened."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "paythisin"
SEED = 5558
NAME = "He Would Like to Pay This In"
DESCRIPTION = "There was a bit of a silence, and then everybody went on writing. He has wiped his boots. He has taken a ticket, and he has waited behind the rope, and he let a lady with a pushchair go in front of him. The core is the door of the vault. It is three feet thick, and there is a man who only does that. It took four of them to bring the chest up the steps, and he has sent them outside to wait. He has been thinking about it for some time, he says. You bury it, and then you have to remember, and then there is a map, and people get hold of the map. It is no way to live. He would like something with a little book. The young man at window three has asked him if it is a current account that he wants or a deposit. He has asked what the difference is. The parrot has said, three per cent."
ORIGIN = {
    "maker": "the parrot",
    "today": "who has been reading up about it",
    "needs": "the round steel door of a vault with bolts, a wheel with handles and a big hinge, a pirate with a wide hat, an eye patch, a beard, a hook and a shovel, a parrot on his shoulder, an open chest of coins, two rows of bank windows with brass bars and a clerk behind each, desk lamps, an old lady with a handbag and a small dog in the queue, brass posts with a rope, pillars and a marble floor",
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


def vault(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); c = Z * 520; w.part = "wheel of the vault"; w.ring(c + Z * 50, Z, 120, 26, 24, 26, GOLD); w.ring(c + Z * 50, Z, 34, 34, 30, 10, RUBY)
    for q in range(5):
        a = 2 * math.pi * q / 5 + 0.3; u = np.array([math.cos(a), math.sin(a), 0]); w.rod([c + Z * 50 + u * r for r in (52, 78, 104)], 20, 20, 25, GOLD, normal=Z); w.rod([c + Z * 50 + u * r for r in (136, 162, 186)], 24, 24, 25, RUBY, normal=Z)
    w.part = "bolt of the vault"
    for q in range(16):
        a = 2 * math.pi * (q + 0.5) / 16; p = f(math.cos(a) * 366, math.sin(a) * 366, 500); w.ring(p + Z * 20, Z, 25, 40, 18, 9, GOLD if q % 2 else JADE)
    w.part = "plate of the vault"
    for R, n, t in ((74.0, 10, W.BLUE), (156.0, 14, JADE), (236.0, 18, W.BLUE), (308.0, 24, RUBY), (404.0, 30, W.BLUE)):
        for q in range(n):
            a = 2 * math.pi * q / n; u = np.array([math.cos(a), math.sin(a), 0]); p = f(u[0] * R, u[1] * R, 484); w.plate(p, W.unit(p), np.array([-u[1], u[0], 0]), (74 if R < 400 else 88, 16, 2 * math.pi * R / n - 6), t)
    w.part = "rim of the vault"; w.ring(Z * 40, Z, 512, 120, 34, 38, JADE); w.ring(-Z * 90, Z, 512, 110, 30, 38, W.BLUE); w.part = "hinge of the vault"
    for y in (-190.0, 0.0, 190.0):
        w.ring(np.array([588.0, y, 40.0]), UP, 40, 130, 26, 10, GOLD)
    w.part = "back of the vault"
    for m in range(9):
        v = -1.2 + 0.3 * m; R = 474 * math.cos(v); n = max(6, int(2 * math.pi * R / 122))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)])
            if d[2] < -0.35:
                w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (128, 14, 2 * math.pi * R / n - 6), JADE)


def pirate(w):
    h = np.array([-350.0, -165.0, 625.0]); f = W.unit(np.array([0.35, 0.22, 0.86])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "skull on the hat"; b = h + UP * 100 + f * 44; w.plate(b, f, UP, (34, 10, 30), W.BLUE); w.plate(b - UP * 22, f, s, (12, 10, 20), W.BLUE)
    for e in (-1, 1):
        w.plate(b - UP * 40, f, s + UP * 0.55 * e, (8, 9 + e, 62), W.BLUE)
    w.part = "eye patch"; w.plate(h + f * 56 + s * 20 + u * 6, f, u, (24, 11, 26), JADE); w.rod([h + f * 54 + s * 38 + u * 14, h + f * 40 + s * 50 + u * 24], 8, 8, 20, JADE, normal=f); w.part = "eye of the pirate"; w.ring(h + f * 54 - s * 20 + u * 6, f, 13, 9, 8, 9, W.BLUE); w.plate(h + f * 58 - s * 20 + u * 6, f, u, (10, 9, 11), RUBY); w.part = "beard"
    for q in range(7):
        a = -1.25 + 2.5 * q / 6; r = h + f * (46 - 10 * abs(a)) + s * 44 * math.sin(a) - u * 26; w.rod([r, r - u * 36 + f * 6, r - u * (78 - 14 * abs(a)) + f * 4], 17, 15, 34, RUBY, normal=f, taper=lambda t: 1 - 0.45 * t)
    w.plate(h + f * 58 - u * 14, f, s, (13, 12, 62), RUBY); w.part = "face of the pirate"; orb(w, h, 51, 22, GOLD, 11); w.part = "wide hat"
    for q in range(9):
        v = -1 + 2 * q / 8; w.plate(h + UP * (64 + 34 * (1 - abs(v)) ** 0.7 - 26 * abs(v) ** 2) + s * 122 * v + f * (20 - 30 * v * v), W.unit(f + UP * 0.15), UP, (28, 40, 58 - 26 * abs(v)), JADE)
    w.part = "coat of the pirate"
    for m in range(5):
        w.ring(h - UP * (78 + 40 * m), UP, (50, 60, 64, 72, 82)[m], 37, 17, 13, JADE if m != 2 else GOLD)
    for m in range(4):
        w.plate(h - UP * (78 + 40 * m) + f * (64 + 5 * m), f, UP, (16, 10, 16), GOLD if m != 2 else RUBY)
    w.part = "shovel"; k = h - s * 128 + f * 24 - UP * 30; w.rod([k + UP * y for y in (120, 40, -40, -120)], 16, 16, 74, W.BLUE, normal=f); w.plate(k + UP * 150, f, s, (16, 16, 60), RUBY); w.plate(k - UP * 194, f, UP, (76, 13, 84), W.BLUE); w.part = "arm of the pirate"; w.rod([h - UP * 74 - s * 62, h - UP * 110 - s * 100, k + UP * 14], 30, 28, 44, JADE, normal=f); q0 = h - UP * 176 + s * 112 + f * 44; w.rod([h - UP * 74 + s * 62, h - UP * 128 + s * 96 + f * 10, q0], 30, 28, 46, JADE, normal=f); w.part = "hook"; w.rod([q0 + s * 14 + UP * 2 + f * 16, q0 + s * 34 + f * 24, q0 + s * 52 + UP * 24 + f * 24, q0 + s * 34 + UP * 46 + f * 24], 11, 11, 26, GOLD, normal=f)
    w.part = "parrot"; g = h + s * 88 - UP * 14 + f * 10
    for m in range(3):
        w.ring(g + UP * (-16 + 24 * m), UP, (17, 21, 19)[m], 22, 12, 9, RUBY)
    orb(w, g + UP * 66 + f * 4, 21, 10, RUBY, 8); w.plate(g + UP * 60 + f * 32, W.unit(f + UP * 0.6), UP, (14, 16, 26), GOLD)
    for e in (-1, 1):
        w.plate(g + UP * 72 + f * 20 + s * 14 * e, W.unit(f + s * 0.8 * e), UP, (10, 7, 10), W.BLUE); w.plate(g + s * 30 * e + UP * 4, s * e, UP, (30, 9, 58), JADE)
    w.rod([g - UP * 30 - f * 16, g - UP * 70 - f * 34, g - UP * 104 - f * 44], 18, 9, 36, GOLD, normal=f)
    w.part = "coin"; c = np.array([60.0, GROUND + 66, 745.0]); r = np.random.default_rng(4)
    for q in range(34):
        a = r.random() * 6.3; R = 62 * r.random() ** 0.5; w.ring(c + np.array([math.cos(a) * R * 1.35, 30 + 34 * (1 - R / 62), math.sin(a) * R * 0.7]), W.unit(np.array([r.random() - 0.5, 1.6, r.random() - 0.2])), 11, 9, 9, 6, GOLD)
    w.part = "treasure chest"
    for v, o, l, d in ((Z, X, 216, 62), (X, Z, 118, 108)):
        for j in (-1, 1):
            for m in range(2):
                w.plate(c + v * j * d + UP * (-32 + 44 * m), v, o, (40, 14, l), RUBY if m else W.BLUE)
    for q in range(5):
        a = 0.25 + 0.42 * q; w.plate(c + np.array([0, 66 + 74 * math.sin(a), -76 - 74 * (1 - math.cos(a)) + 0]), W.unit(np.array([0, math.sin(a), math.cos(a)])), X, (32, 13, 216), RUBY if q % 2 else GOLD)
    w.plate(c + np.array([0, -10, 76]), Z, UP, (40, 13, 44), GOLD)


def lady(w):
    h = np.array([335.0, -250.0, 640.0]); f = W.unit(np.array([-0.35, 0.18, 0.85])); s = W.unit(np.cross(UP, f)); w.part = "old lady"
    for e in (-1, 1):
        w.ring(h + f * 42 + s * 17 * e, f, 13, 9, 7, 9, W.BLUE); w.plate(h + f * 45 + s * 17 * e, f, UP, (8, 8, 9), RUBY)
    w.plate(h + f * 44 - UP * 22, f, s, (9, 9, 18), RUBY); orb(w, h, 41, 17, GOLD, 10); w.part = "bun"; w.ring(h + UP * 38 - f * 8, UP, 36, 22, 18, 11, W.BLUE); orb(w, h + UP * 66 - f * 12, 19, 9, W.BLUE, 9); w.part = "old lady"
    for m in range(5):
        w.ring(h - UP * (58 + 35 * m), UP, (34, 44, 52, 58, 64)[m], 32, 14, 12, RUBY if m % 4 else JADE)
    b = h - UP * 170 + f * 84 - s * 26; w.rod([h - UP * 66 - s * 44, h - UP * 110 - s * 58 + f * 40, b + UP * 40], 15, 14, 34, RUBY, normal=f); w.part = "handbag"; w.plate(b, f, s, (52, 30, 74), JADE); w.rod([b + UP * 28 - s * 22, b + UP * 52, b + UP * 28 + s * 22], 8, 8, 28, GOLD, normal=f); w.part = "small dog"; d = np.array([400.0, GROUND + 66, 745.0]); g = W.unit(np.array([-0.5, 0.3, 0.8])); q = W.unit(np.cross(UP, g)); w.rod([d - g * 60, d - g * 20, d + g * 14], 44, 40, 36, GOLD, normal=UP); orb(w, d + g * 44 + UP * 28, 26, 12, GOLD, 9)
    for e in (-1, 1):
        w.plate(d + g * 40 + UP * 54 + q * 18 * e, g, UP + q * 0.4 * e, (14, 8, 24), RUBY); w.plate(d + g * 66 + UP * 34 + q * 10 * e, g, UP, (8, 7, 9), JADE)
        for v in (-1, 1):
            w.plate(d + g * (24 * v - 18) + q * 14 * e - UP * 38, g, UP, (11, 11, 34), GOLD)
    w.plate(d + g * 72 + UP * 22, g, q, (9, 9, 12), RUBY)


def hall(w):
    T = (RUBY, W.BLUE, GOLD, RUBY)
    for e in (-1, 1):
        n = np.array([-1.0 * e, 0, 0])
        for q in range(6):
            z = 520.0 - 214 * q; x = 670.0
            if np.hypot(x, z) > 920:
                continue
            f = W.unit(np.array([-0.62 * e, 0.1, 0.75])); s = W.unit(np.cross(UP, f)); h = np.array([(x + 74) * e, -230.0, z - 20]); t = T[(q + (e > 0)) % 4]; w.part = "bar of the window"
            for i in range(7):
                w.rod([np.array([x * e, y, z - 72 + 24 * i]) for y in (-316.0, -240.0, -160.0, -84.0)], 8, 8, 72, GOLD, normal=X)
            w.plate(np.array([x * e, -330.0, z]), X, Z, (16, 20, 172), GOLD); w.plate(np.array([x * e, -64.0, z]), X, Z, (22, 24, 172), GOLD); w.part = "clerk"
            for j in (-1, 1):
                w.plate(h + f * 43 + s * 15 * j, f, UP, (11, 9, 12), RUBY if t != RUBY else JADE)
            w.plate(h + f * 43 - UP * 18, f, s, (9, 9, 20), RUBY if t != RUBY else JADE); orb(w, h, 38, 15, GOLD if t != GOLD else W.BLUE, 10); w.ring(h + UP * 34, UP, 34, 18, 16, 10, JADE)
            for m in range(3):
                w.ring(h - UP * (54 + 33 * m), UP, (34, 44, 48)[m], 30, 14, 11, t)
            w.part = "desk lamp"; c = np.array([(x - 44) * e, -320.0, z + 58]); w.rod([c, c + UP * 50], 9, 9, 46, GOLD, normal=Z); w.plate(c + UP * 60, UP, Z, (34, 20, 54), JADE); w.part = "bank counter"; w.plate(np.array([(x - 24) * e, -352.0, z]), UP, Z, (128, 20, 208), W.BLUE)
            for i in (-1, 0, 1):
                for m in (0, 1):
                    w.plate(np.array([(x - 6) * e, -412.0 - 92 * m, z + 69 * i]), n, UP, (63, 18, 86), RUBY if (i + m) % 2 else GOLD)
            w.part = "pillar of the bank"; p = np.array([(x + 14) * e, 0, z - 107]); H = math.sqrt(max(1, 1040 ** 2 - p[0] ** 2 - p[2] ** 2)) - 40
            for m in range(8):
                y = -20.0 + 78 * m
                if y < min(H, 230):
                    w.ring(p + UP * y, UP, 30 if m not in (0, 3) else 40, 73, 18, 8, JADE if m % 2 else W.BLUE)
        w.part = "arch over the windows"
        for q in range(5):
            z = 520.0 - 214 * q; P = [np.array([684.0 * e, 256.0 + 140 * math.sin(v), z - 100 * math.cos(v)]) for v in np.linspace(0.05, math.pi - 0.05, 8)]; P = [p for p in P if np.linalg.norm(p) < 1040]
            if len(P) > 2:
                w.rod(P, 50, 30, 52, GOLD if q % 2 else RUBY, normal=X)
    w.part = "brass post"
    for x in (-420.0, 150.0, 470.0):
        c = np.array([x, GROUND + 14, 470.0]); w.ring(c, UP, 36, 14, 18, 10, GOLD); w.rod([c + UP * 16, c + UP * 90, c + UP * 170], 17, 17, 72, GOLD, normal=Z); orb(w, c + UP * 190, 18, 9, GOLD, 9)
    w.part = "rope"; w.rod([np.array([x, GROUND + 178 - 60 * (1 - ((x - 310) / 160) ** 2), 470.0]) for x in np.linspace(172, 448, 8)], 16, 16, 38, RUBY, normal=UP); w.rod([np.array([x, GROUND + 178 - 80 * (1 - ((x + 135) / 285) ** 2), 470.0]) for x in np.linspace(-398, 128, 12)], 16, 16, 44, RUBY, normal=UP); w.part = "marble of the floor"
    for i in range(-5, 6):
        for j in range(14):
            p = np.array([i * 118.0, GROUND - 14, 780.0 - 118 * j])
            if np.linalg.norm(p) < 1055:
                w.plate(p, UP, X, (112, 14, 112), W.BLUE if (i + j) % 2 else RUBY)


def build(w):
    vault(w)
    pirate(w)
    lady(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wheel of the vault", "bolt of the vault", "plate of the vault", "rim of the vault", "hinge of the vault", "back of the vault", "skull on the hat", "eye patch", "eye of the pirate", "beard", "face of the pirate", "wide hat", "coat of the pirate", "shovel", "arm of the pirate", "hook", "parrot", "coin", "treasure chest", "old lady", "bun", "handbag", "small dog", "bar of the window", "clerk", "desk lamp", "bank counter", "pillar of the bank", "arch over the windows", "brass post", "rope", "marble of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Girders", "cytoplasm": ("Envelope", "braid"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
