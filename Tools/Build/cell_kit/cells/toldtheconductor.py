"""The end of the pier, in the slow part, at a very high tide."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "toldtheconductor"
SEED = 5582
NAME = "Nobody Has Told the Conductor"
DESCRIPTION = "He always does the slow part with his eyes shut. It is the best thing that they play, and it is eleven minutes long, and the tide came in at about minute three. The core is the kettle drum. It still sounds all right. The cellos went first. They are very good floaters, and the cellists have gone with them, and are a little way out now, but you can still hear them. There is a crab on the triangle who has got a real feeling for it. A seal has come up where the second violin was, and that is a good deal better than it has been all week. Everybody in the deck chairs has put their feet up. They do not like to say anything. He is up to his waist, and he is smiling, and he is bringing in the flutes. They are both gurgling. He will open his eyes in about a minute and a half, for the clapping."
ORIGIN = {
    "maker": "the band of the pier",
    "today": "who have not liked to say anything",
    "needs": "a kettle drum with a gold rim, screws, a sea with waves in rows, a conductor in a tail coat with a stick and closed eyes, cellos that float with their players, music stands with sheets, a seal with a violin, a crab with a triangle, people in striped deck chairs with their feet up, a band stand roof with lamps, posts of the pier and gulls",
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
SEA = -400.0


def drum(w):
    w.part = "skin of the drum"
    for m in range(6):
        r = 46 + 80 * m; n = max(6, int(2 * math.pi * r / 100)); y = math.sqrt(496 ** 2 - r * r) * 0.0 + 474
        if r < 200:
            w.ring(UP * 500, UP, r, 15, 74, n, W.BLUE)
    w.part = "rim of the drum"; w.ring(UP * 418, UP, 292, 36, 46, 30, GOLD); w.part = "bowl of the drum"
    for m in range(11):
        v = 0.86 - 0.21 * m; R = 480 * math.cos(v); n = 26 if abs(v) < 0.85 else 13
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 478, d, np.array([-math.sin(a), 0, math.cos(a)]), (94, 15, 2 * math.pi * R / n - 6), W.BLUE if m == 0 else GOLD if m in (3, 7) else RUBY)
    w.part = "screw of the drum"
    for q in range(10):
        a = 2 * math.pi * (q + 0.25) / 10; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([d * 504 + UP * y for y in (120, 190, 260)], 20, 20, 66, W.BLUE, normal=d); w.plate(d * 512 + UP * 310, d, W.unit(np.cross(UP, d)), (20, 15, 64), GOLD)


def sea(w):
    w.part = "wave"
    for j in range(12):
        for i in range(-9, 10):
            x = i * 104.0 + (52 if j % 2 else 0); z = 780.0 - 132 * j; y = SEA + 20 * math.sin(i * 0.9 + j * 1.7); p = np.array([x, y, z]); g = 20 * 0.9 / 104 * math.cos(i * 0.9 + j * 1.7)
            if np.linalg.norm(p) < 1048 and np.linalg.norm(p) > 505:
                w.plate(p, W.unit(np.array([-g, 1, 0.12 if j % 2 else -0.12])), X, (92, 15, 99), W.BLUE if (i + 2 * j) % 5 == 0 else JADE)
                if (i * 5 + j * 3) % 7 == 0:
                    w.plate(p + UP * 26, W.unit(np.array([-g, 1, 0.5])), X, (20, 11, 74), W.BLUE)


def player(w, h, f, k, coat, low=3, shut=False):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        if shut:
            w.rod([h + (f * 45 + s * (18 * e - 12) + u * 10) * k, h + (f * 48 + s * 18 * e + u * 4) * k, h + (f * 45 + s * (18 * e + 12) + u * 10) * k], 7 * k, 8, 13 * k, RUBY, normal=f)
        else:
            w.ring(h + (f * 45 + s * 18 * e + u * 8) * k, f, 12 * k, 11, 9, 8, W.BLUE); w.plate(h + (f * 49 + s * 18 * e + u * 8) * k, f, u, (8, 8, 9), RUBY)
    orb(w, h, 44 * k, 17, GOLD, 10)
    for m in range(low):
        w.ring(h - UP * (62 + 36 * m) * k, UP, (44, 58, 60, 60, 58)[m] * k, 33 * k, 16, 12, coat)
    return f, s, u


def cello(w, c, f, k, bob):
    """A cello that floats on its back rest with somebody on it."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); d = W.unit(UP * 0.86 + s * bob); w.part = "cello"
    for y, r in ((-70, 74), (-30, 66), (4, 44), (38, 56), (66, 46)):
        w.rod([c + d * y * k - W.unit(np.cross(d, f)) * r * k, c + d * y * k, c + d * y * k + W.unit(np.cross(d, f)) * r * k], 36 * k, 26, r * 0.98 * k, GOLD, normal=f)
    w.rod([c + d * (96 + 46 * m) * k for m in range(4)], 19 * k, 19, 44 * k, RUBY, normal=f); w.ring(c + d * 262 * k, W.unit(np.cross(d, f)), 15 * k, 20, 11, 8, RUBY)
    for e in (-1, 1):
        w.plate(c + d * 0 * k + W.unit(np.cross(d, f)) * 24 * e * k + f * 24, f, d, (9, 9, 50 * k), RUBY)


def band(w):
    sea(w); w.part = "conductor"; h = np.array([-70.0, -255.0, 690.0]); f, s, u = player(w, h, (0.10, 0.22, 0.95), 0.95, RUBY, 4, True); w.rod([h + f * 46 - u * 20 + s * v for v in (-20, 0, 20)], 8, 8, 19, RUBY, normal=f)
    for q in range(3):
        w.plate(h - UP * (76 + 26 * q) + f * 66, f, UP, (24, 9, 24), W.BLUE)
    w.part = "hair of the conductor"
    for q in range(9):
        a = -1.5 + 0.375 * q; d = UP * math.cos(a) + s * math.sin(a); w.rod([h + d * 52 - f * 10, h + d * 78 - f * 18, h + d * 92 - f * 34], 18, 14, 26, W.BLUE, normal=f)
    w.part = "arm of the conductor"
    for e in (-1, 1):
        P = [h - UP * 72 + s * 56 * e, h - UP * 60 + s * 112 * e + f * 10, h + UP * 8 + s * 150 * e + f * 24]; w.rod(P, 24, 23, 52, RUBY, normal=f); w.plate(P[-1] + UP * 40, f, UP, (28, 18, 32), GOLD)
    w.part = "stick of the conductor"; g = h + UP * 56 - s * 152 + f * 24; w.rod([g, g + UP * 46 - s * 24, g + UP * 92 - s * 48], 8, 8, 50, W.BLUE, normal=f)
    for x, z, k, b, t in ((430.0, 560.0, 1.05, 0.35, W.BLUE), (690.0, 330.0, 1.2, -0.3, RUBY), (-700.0, 330.0, 1.2, 0.35, W.BLUE)):
        c = np.array([x, SEA + 66, z]); f = np.array([-x * 0.0010, 0, 0.9]); cello(w, c + W.unit(f) * 66, f, k, b); w.part = "player of the cello"; player(w, c + UP * 170 * k, f, k * 0.95, t, 4)
    w.part = "seal"; c = np.array([-420.0, SEA + 20, 570.0]); f = W.unit(np.array([0.45, 0.1, 0.85])); s = W.unit(np.cross(UP, f)); h = c + UP * 196 + f * 24
    for e in (-1, 1):
        w.ring(h + f * 42 + s * 22 * e + UP * 14, W.unit(f + s * 0.3 * e), 13, 11, 10, 8, W.BLUE)
        for q in range(2):
            w.rod([h + f * 54 + s * 16 * e - UP * 12, h + f * 60 + s * 66 * e - UP * (24 - 16 * q)], 5, 5, 48, W.BLUE, normal=f)
    w.plate(h + f * 62 - UP * 2, f, s, (16, 14, 24), RUBY); orb(w, h, 44, 17, JADE, 10)
    for m in range(5):
        w.ring(h - UP * (54 + 34 * m) - f * (6 + 5 * m), UP, (42, 52, 60, 66, 70)[m], 32, 16, 13, JADE if m != 2 else W.BLUE)
    w.rod([h - UP * 96 + s * 52, h - UP * 90 + s * 104 + f * 40, h - UP * 40 + s * 118 + f * 70], 34, 16, 48, JADE, normal=f); w.rod([h - UP * 96 - s * 52, h - UP * 110 - s * 100 + f * 40, h - UP * 60 - s * 92 + f * 80], 34, 16, 48, JADE, normal=f); w.part = "violin"; v = h - UP * 40 + f * 66 + s * 40; d = W.unit(s * 0.95 + UP * 0.1)
    for m, r in enumerate((24, 17, 30)):
        w.ring(v - d * 32 * m + s * 10, W.unit(f + UP * 0.4), r, 15, r * 0.9, 9, GOLD)
    w.rod([v + d * 42, v + d * 84, v + d * 118], 11, 11, 38, GOLD, normal=f)
    w.part = "crab"; c = np.array([190.0, SEA + 40, 730.0]); w.ring(c, UP, 34, 24, 26, 12, RUBY); w.plate(c + UP * 18, UP, X, (44, 13, 58), RUBY)
    for e in (-1, 1):
        w.rod([c + UP * 24 + X * 16 * e + Z * 18, c + UP * 54 + X * 18 * e + Z * 20], 9, 9, 28, W.BLUE, normal=Z); w.rod([c + X * 42 * e, c + X * 78 * e + UP * 34, c + X * 66 * e + UP * 84], 17, 15, 40, RUBY, normal=Z)
        for q in range(3):
            w.rod([c + X * 36 * e + Z * (14 * q - 14), c + X * 72 * e + Z * (20 * q - 20) - UP * 20], 9, 9, 36, RUBY, normal=Z)
    w.part = "triangle"; t = c + X * 66 + UP * 150
    for a, b in ((UP * 48, X * 44 - UP * 30), (X * 44 - UP * 30, -X * 44 - UP * 30), (-X * 44 - UP * 30, UP * 48)):
        w.rod([t + a * 0.86, t + (a + b) / 2, t + b * 0.86], 11, 11, 36, GOLD, normal=Z)
    w.part = "music stand"
    for x, z in ((290.0, 640.0), (-250.0, 640.0), (560.0, 440.0), (-560.0, 440.0)):
        c = np.array([x, SEA + 118, z]); n = W.unit(np.array([0, 0.4, 0.9])); w.rod([c - UP * y for y in (30, 74, 112)], 10, 10, 40, W.BLUE, normal=Z)
        for e in (-1, 1):
            w.plate(c + X * 27 * e, W.unit(n + X * 0.15 * e), UP, (50, 9, 62), W.BLUE)
            for v in (-18, 0, 18):
                w.plate(c + X * 27 * e + n * 12 + UP * v, W.unit(n + X * 0.15 * e), X, (6, 6, 36), RUBY)
    w.part = "deck chair"
    for e in (-1, 1):
        for q in range(4):
            c = np.array([(880.0 - 20 * q) * e, SEA + 40, 250.0 - 170 * q]); f = W.unit(np.array([-0.75 * e, 0, 0.66])); s = W.unit(np.cross(UP, f))
            for m in range(5):
                w.plate(c + UP * (18 + 34 * m) - f * (34 + 14 * m), W.unit(f + UP * 0.4), s, (34, 11, 96), RUBY if m % 2 else W.BLUE)
            for v in (-1, 1):
                w.rod([c + s * 58 * v + f * 40 - UP * 20, c + s * 58 * v - f * 30 + UP * 40, c + s * 58 * v - f * 100 + UP * 190], 12, 12, 70, GOLD, normal=s)
            w.part = "person in a deck chair"; h = c + UP * 186 - f * 40; player(w, h, f, 0.85, (JADE, GOLD, RUBY, JADE)[q], 3)
            for v in (-1, 1):
                w.rod([c + UP * 66 + s * 20 * v, c + UP * 92 + s * 20 * v + f * 60, c + UP * 96 + s * 20 * v + f * 116], 20, 18, 56, W.BLUE, normal=s); w.plate(c + UP * 112 + s * 20 * v + f * 146, f, UP, (20, 14, 44), RUBY)
            w.part = "deck chair"
    w.part = "roof of the band stand"
    for q in range(16):
        a = 2 * math.pi * (q + 0.5) / 16; d = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(3):
            r = 760 - 170 * m; p = d * r + UP * (590 + 84 * m)
            if np.linalg.norm(p) < 1055:
                w.plate(p, W.unit(UP + d * 0.5), d, (2 * math.pi * r / 16 - 8, 14, 178), GOLD if q % 2 else (RUBY if m % 2 else W.BLUE))
        w.plate(d * 846 + UP * 520, d, UP, (300 * 0.9, 12, 62), W.BLUE if q % 2 else RUBY)
    w.part = "lamp of the band stand"
    for q in range(8):
        a = 2 * math.pi * q / 8 + 0.2; c = np.array([math.cos(a) * 700, 470.0, math.sin(a) * 700]); w.rod([c + UP * 26, c + UP * 62], 7, 7, 36, W.BLUE, normal=Z); orb(w, c, 22, 8, GOLD, 9)
    w.part = "post of the pier"
    for q in range(8):
        a = 2 * math.pi * (q + 0.5) / 8; c = np.array([math.cos(a) * 850, 0.0, math.sin(a) * 850])
        if abs(c[0]) > 300 and c[2] < 600:
            w.rod([c + UP * y for y in np.linspace(SEA + 60, 470, 10)], 26, 26, 92, JADE, normal=Z)
    w.part = "gull"
    for x, y, z, b in ((-300.0, 330.0, 640.0, 0.5), (360.0, 260.0, 660.0, -0.4)):
        c = np.array([x, y, z]); s = np.array([math.cos(b), math.sin(b), 0.0]); u = np.array([-math.sin(b), math.cos(b), 0.0]); w.rod([c + Z * v for v in (-24, 10, 40)], 24, 22, 32, W.BLUE, normal=UP); w.plate(c + Z * 64, UP, Z, (10, 9, 18), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 20 * e, c + s * 74 * e + u * 26, c + s * 134 * e + u * 8], 38, 9, 58, W.BLUE if e > 0 else W.BLUE, normal=u)


def build(w):
    drum(w)
    band(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin of the drum", "rim of the drum", "bowl of the drum", "screw of the drum", "wave", "conductor", "hair of the conductor", "arm of the conductor", "stick of the conductor", "cello", "player of the cello", "seal", "violin", "crab", "triangle", "music stand", "deck chair", "person in a deck chair", "roof of the band stand", "lamp of the band stand", "post of the pier", "gull")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Fishingvillage", "cytoplasm": ("Seabreeze", "streams"), "sky": "Aurora"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Pelican", "element": "Space", "count": 3},
]
HIVES = []
