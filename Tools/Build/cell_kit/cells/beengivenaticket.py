"""The lane outside Much Cackling Village Hall, at twenty past midnight, on the last night of October."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "beengivenaticket"
SEED = 5524
NAME = "She Has Been Given a Ticket"
DESCRIPTION = "It is a double line. It has always been a double line. The core is the moon, and it saw the whole thing. There are eleven brooms outside the hall tonight and they have all been left very nicely, in a row, with their bristles in. The twelfth one is Griselda's. She came late, and she was only going to be a minute, and she had a sponge to drop off. Mr Tidy is the warden for the whole of the valley. He is not afraid of anything. He has a hat, and a torch, and a little book, and he has written down the make, and the colour, and the number of twigs. Under Reason he has put, no lights. He has tied the ticket on with a bit of string. The broom has not moved, but it has got a good bit warmer. Eleven faces have come to the window of the hall. Mr Tidy has wished them all a pleasant evening. He is walking home. Something has started to follow him, and it hops."
ORIGIN = {
    "maker": "the toad",
    "today": "who used to be the warden",
    "needs": "a moon with a hooked nose, a pointed chin with a wart, two sly eyes and a wide smile with one tooth, a tall bent hat with a buckle, a row of broomsticks on each side that lean on a rail and run away from you, with bound twigs and polished sticks, one broom that stands by itself with a ticket on a string, two yellow lines along the lane, a warden with a flat cap and a note book, a cat with a high back, a small toad, a village hall with a lit window and pointed hats in it, bare trees, bats and a few stars",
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
def moon(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "sly eye"
    for e in (-1, 1):
        p = f(158.0 * e, 92.0, 536); g = W.unit(p + Z * 320); w.plate(p + g * 18 + X * 16, g, UP, (44, 16, 30), RUBY); w.rod([p + g * 8 + np.array([x * e, 34 + 0.16 * x - 0.003 * x * x, 0]) for x in (-78.0, -26.0, 26.0, 78.0)], 24, 20, 48, RUBY, normal=g); w.rod([p + g * 6 + np.array([x * e, -36 + 0.002 * x * x + 0.12 * x, 0]) for x in (-70.0, 0.0, 70.0)], 14, 16, 48, RUBY, normal=g); w.rod([p + g * 8 + np.array([x * e, 92 + 0.42 * x - 0.0016 * x * x, 0]) for x in (-96.0, -32.0, 32.0, 96.0)], 34, 24, 58, JADE, normal=g)
    w.part = "hooked nose"; w.rod([np.array([0, 110.0, 520.0]), np.array([0, 40.0, 640.0]), np.array([0, -50.0, 720.0]), np.array([0, -126.0, 710.0])], 88, 74, 52, GOLD, normal=X, taper=lambda t: 1.05 - 0.5 * t); w.part = "pointed chin"; w.rod([np.array([0, -300.0, 470.0]), np.array([0, -340.0, 590.0]), np.array([0, -300.0, 690.0])], 150, 74, 50, GOLD, normal=UP, taper=lambda t: 1 - 0.6 * t); w.part = "wart"; orb(w, np.array([46.0, -270.0, 640.0]), 15, 7, RUBY, 8); w.part = "wide smile"
    w.plate(f(-70.0, -184.0, 556), Z, UP, (44, 16, 34), W.BLUE); w.rod([f(x, -196.0 + 0.0022 * x * x, 540) for x in (-215.0, -145.0, -72.0, 0.0, 72.0, 145.0, 215.0)], 28, 20, 66, RUBY, normal=Z); w.part = "crater"
    for x, y, r in ((300.0, -60.0, 40.0), (-290.0, -90.0, 52.0), (70.0, 300.0, 44.0), (-120.0, 260.0, 30.0)):
        p = f(x, y, 502); w.ring(p, W.unit(p), r, 14, 14, 11, W.BLUE)
    w.part = "moon"
    for m in range(15):
        b = -1.40 + 0.2 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * abs(R) / 108))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (92, 11, 2 * math.pi * abs(R) / n - 6), GOLD)
    w.part = "buckle"; w.ring(np.array([0, 520.0, 330.0]), W.unit(Z + UP * 0.2), 40, 26, 17, 10, GOLD); w.part = "tall bent hat"
    for m in range(4):
        r = 300.0 + 76 * m; n = int(2 * math.pi * r / 96)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; w.plate(np.array([math.cos(a) * r, 476.0 - 10 * m + 12 * math.sin(3 * a) - 0.28 * math.sin(a) * r, math.sin(a) * r]), W.unit(UP + Z * 0.28), np.array([-math.sin(a), 0, math.cos(a)]), (74, 18, 90), JADE)
    for m in range(8):
        t = m / 7.0; c = np.array([210.0 * t ** 2.4, 510.0 + 64 * m - 8 * m * t, 40.0 + 190 * t]); r = 236 * (1 - t) ** 0.85 + 22; w.ring(c, W.unit(np.array([0.9 * t * t, 1, 0.35])), r, 56, 20, max(7, int(2 * math.pi * r / 72)), RUBY if m == 0 else JADE)


def broom(w, b, u, k, t):
    """A broomstick with its twigs at B, along U."""
    s = W.unit(np.cross(u, Z)); w.part = "polished stick"; w.rod([b + u * 120 * k, b + u * 260 * k + s * 7, b + u * 400 * k - s * 4], 24 * k, 24 * k, 50 * k, t, normal=Z); w.part = "binding"
    for m in range(2):
        w.ring(b + u * (96 + 24 * m) * k, u, 23 * k, 18 * k, 13 * k, 9, GOLD)
    w.part = "twigs of a broom"; v = W.unit(np.cross(s, u))
    for q in range(13):
        a = 2.4 * q; r = 0.36 * math.sqrt(q / 13.0) * 1.2; o = s * math.cos(a) * r + v * math.sin(a) * r; w.rod([b + u * 84 * k + o * 42 * k, b + o * 150 * k, b - u * (86 + 12 * (q % 3)) * k + o * 150 * k], 17 * k, 13 * k, 44 * k, GOLD if q % 3 else RUBY, normal=v, taper=lambda t: 1 - 0.4 * t)


def lane(w):
    w.part = "ticket"; b = np.array([-300.0, -430.0, 690.0]); u = W.unit(np.array([0.10, 1.0, 0.06])); c = b + u * 330 + np.array([92.0, -20, 40]); g = W.unit(np.array([0.15, 0.1, 1.0])); w.plate(c, g, UP, (120, 8, 92), W.BLUE)
    for m in range(4):
        w.plate(c + g * 12 + UP * (38 - 24 * m), g, X, (9, 8, 66 - 24 * (m == 3)), RUBY)
    w.rod([c + UP * 60, c + np.array([-34.0, 86, -10]), b + u * 380 + Z * 14], 7, 7, 26, W.BLUE, normal=Z); broom(w, b, u, 1.12, RUBY); w.part = "rail"
    for e in (-1, 1):
        w.rod([np.array([780.0 * e, -90.0, 560.0 - 150 * q]) for q in range(8)], 26, 26, 142, W.BLUE, normal=UP)
        for q in range(6):
            z = 520.0 - 185 * q; b = np.array([690.0 * e, -400.0, z])
            if np.linalg.norm(b) < 1010:
                broom(w, b, W.unit(np.array([0.17 * e, 1.0, 0.05 * math.sin(q * 2.0)])), 1.18, (JADE, W.BLUE, RUBY)[q % 3])
    w.part = "yellow line"
    for x in (-150.0, -90.0):
        for q in range(17):
            p = np.array([x, -590.0, 700.0 - 88 * q])
            if np.linalg.norm(p) < 1060:
                w.plate(p, UP, Z, (34, 13, 80), GOLD)
    w.part = "stone of the lane"; r = np.random.default_rng(8)
    for q in range(90):
        p = np.array([r.uniform(-20, 460) if q % 3 else r.uniform(-460, -200), -590.0, 700.0 - 1450 * q / 90])
        if np.linalg.norm(p) < 1050:
            w.ring(p, UP, 19, 12, 32, 7, W.BLUE if q % 2 else JADE)
    w.part = "warden with a flat cap"; h = np.array([330.0, -170.0, 690.0]); f = W.unit(np.array([-0.55, 0.0, 0.83])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(h + f * 47 + s * 18 * e + UP * 4, f, UP, (15, 11, 13), RUBY)
    w.rod([h + f * 52 + s * -36 - UP * 24, h + f * 58 - UP * 16, h + f * 52 + s * 36 - UP * 24], 17, 12, 34, W.BLUE, normal=f); orb(w, h, 42, 22, GOLD, 10); w.ring(h + UP * 36, UP, 40, 24, 24, 12, JADE); w.ring(h + UP * 56, UP, 30, 15, 58, 11, JADE); w.plate(h + UP * 28 + f * 56, W.unit(UP + f * 0.25), s, (36, 9, 68), RUBY)
    for m in range(5):
        w.ring(h - UP * (60 + 34 * m), UP, 40 + 6 * m, 31, 15, 12, JADE if m != 2 else W.BLUE)
    for e in (-1, 1):
        w.rod([h + s * 26 * e - UP * 232, h + s * 28 * e - UP * 330], 34, 34, 46, RUBY, normal=f)
    w.part = "note book"; c = h + f * 104 - UP * 88; w.rod([h - UP * 74 + s * 50, h - UP * 116 + s * 56 + f * 50, c - UP * 12 + s * 14], 27, 24, 34, JADE, normal=UP); w.plate(c, W.unit(UP - f * 0.6), s, (54, 12, 66), W.BLUE); w.part = "toad"; c = np.array([120.0, -500.0, 730.0]); orb(w, c, np.array([44, 28, 40]), 19, JADE, 10)
    for e in (-1, 1):
        orb(w, c + np.array([19.0 * e, 30, 20]), 12, 7, GOLD, 7); w.rod([c + np.array([34.0 * e, -8, -12]), c + np.array([62.0 * e, 8, -4]), c + np.array([58.0 * e, -26, 14])], 17, 14, 22, JADE, normal=Z)
    w.part = "cat with a high back"; c = np.array([-90.0, -470.0, 660.0]); w.rod([c + np.array([-52.0, 0, 0]), c + np.array([-20.0, 50, 0]), c + np.array([24.0, 48, 0]), c + np.array([56.0, 0, 0])], 42, 38, 27, RUBY, normal=Z)
    for x in (-54.0, -38.0, 44.0, 60.0):
        w.rod([c + np.array([x, -14, 0]), c + np.array([x, -80, 4])], 12, 13, 32, RUBY, normal=Z)
    w.rod([c + np.array([64.0, 14, 0]), c + np.array([92.0, 70, 0]), c + np.array([80.0, 136, 0])], 22, 18, 30, RUBY, normal=Z); h = c + np.array([-82.0, 8, 12]); orb(w, h, 24, 12, RUBY, 9)
    for e in (-1, 1):
        w.plate(h + np.array([14.0 * e, 28, 0]), Z, UP, (13, 9, 24), RUBY); w.plate(h + np.array([10.0 * e, 4, 25]), Z, UP, (9, 8, 12), GOLD)


def hall(w):
    w.part = "pointed hat in the window"; c = np.array([0, 40.0, -640.0])
    for q in range(6):
        p = np.array([-250.0 + 100 * q, 30.0 + 12 * (q % 2), -640.0])
        for m in range(3):
            w.plate(p + UP * 32 * m, Z, UP, (54 - 20 * m, 16, 31), JADE)
        w.plate(p - UP * 24, Z, X, (13, 18, 88), JADE)
    w.part = "lit window"
    for q in range(7):
        for m in range(3):
            w.plate(np.array([-300.0 + 100 * q, -30.0 + 100 * m, -690.0]), Z, X, (92, 12, 92), GOLD)
    w.part = "bare tree"
    for e in (-1, 1):
        b = np.array([560.0 * e, -480.0, -560.0]); P = [b, b + np.array([20.0 * e, 330, 0]), b + np.array([-40.0 * e, 640, 0]), b + np.array([-20.0 * e, 860, 40])]; w.rod(P, 80, 76, 76, RUBY, normal=Z, taper=lambda t: 1 - 0.6 * t)
        for i, l, y in ((1, 170.0, 100.0), (1, -210.0, 150.0), (2, 190.0, 90.0), (2, -180.0, 70.0)):
            w.rod([P[i] + X * 30 * np.sign(l * e), P[i] + np.array([l * 0.6 * e, y * 0.4, 30]), P[i] + np.array([l * e, y, 40])], 30, 26, 46, RUBY, normal=Z, taper=lambda t: 1 - 0.6 * t)
    w.part = "bat"
    for x, y, z in ((-420.0, 520.0, 560.0), (460.0, 460.0, 580.0), (-590.0, 330.0, 480.0), (560.0, 680.0, 330.0)):
        c = np.array([x, y, z]); orb(w, c, 14, 7, RUBY, 9)
        for e in (-1, 1):
            w.rod([c + X * 17 * e, c + np.array([54.0 * e, 30, 0]), c + np.array([96.0 * e, 0, 0])], 36, 9, 29, RUBY, normal=Z, taper=lambda t: 1 - 0.5 * t)
    w.part = "star"
    for x, y, z in ((-700.0, 640.0, 200.0), (690.0, 300.0, 500.0), (-250.0, 900.0, 300.0), (750.0, 620.0, -100.0), (-820.0, 420.0, 100.0)):
        for q in range(3):
            a = math.pi * q / 3; w.plate(np.array([x, y, z + 14 * q]), Z, np.array([math.cos(a), math.sin(a), 0]), (12, 10, 66), W.BLUE)


def build(w):
    moon(w)
    lane(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sly eye", "hooked nose", "pointed chin", "wart", "wide smile", "crater", "moon", "buckle", "tall bent hat", "polished stick", "binding", "twigs of a broom", "ticket", "rail", "yellow line", "stone of the lane", "warden with a flat cap", "note book", "toad", "cat with a high back", "pointed hat in the window", "lit window", "bare tree", "bat", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Onetallgentleman", "cytoplasm": ("Nightwatch", "streams"), "sky": "Windowopen"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
