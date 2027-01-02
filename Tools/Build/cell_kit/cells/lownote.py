"""A cathedral, a quarter past four on a wet afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lownote"
SEED = 5592
NAME = "Somebody Has Fallen Asleep on the Low Note"
DESCRIPTION = "He has practised since six, and nobody could blame him. His elbow is on the lowest key there is and his cheek is on the three next to it. It is not a sound so much as a feeling in the teeth. The core is the great bell in the tower, which has begun to join in. The candles are all leaning the same way. Dust that has been up there since the builders is coming down, very slowly, and one of the builders' sandwiches. The choir boys are holding on to their ruffs. A window has started to buzz, and the saint in it looks as if he would like to sit down. The bishop has come up the stairs himself, in his slippers, with a cushion. He does not want to wake him. He only means to slide it in between. Down in the town they think that it is the sea. In the front row there is an old lady who comes every day because she is quite deaf, and she has just looked up and said that it is a lovely tune."
ORIGIN = {
    "maker": "the organist with an elbow on the key",
    "today": "who has practised since six",
    "needs": "a great bell with bands and a clapper, an organ with tall pipes in towers and rows of keys, an organist asleep on the keys, a bishop with a mitre and a cushion, choir boys in ruffs, candles that lean, dust that falls, a sandwich, a window with a saint, pillars with arches, an old lady on a bench and a floor of black and white",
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


def bell(w):
    w.part = "great bell"; pr = [(505, 90), (470, 190), (420, 275), (350, 345), (262, 402), (165, 446), (70, 478), (-28, 490), (-126, 494), (-222, 506), (-314, 530), (-398, 566)]
    for m in range(len(pr) - 1):
        (y0, r0), (y1, r1) = pr[m], pr[m + 1]; r = (r0 + r1) / 2; y = (y0 + y1) / 2; L = math.hypot(r1 - r0, y1 - y0); n = max(9, int(2 * math.pi * r / 92)); band = m in (4, 9)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a), 0, math.sin(a)]); g = W.unit(d * (r1 - r0) + UP * (y1 - y0)); o = W.unit(d * -(y1 - y0) + UP * (r1 - r0)); w.plate(d * r + UP * y + o * (8 if band else 0), o, g, (2 * math.pi * r / n - 5, 16, L - 4), (RUBY if q % 2 else JADE) if band else GOLD)
    w.part = "crown of the bell"
    for q in range(4):
        a = 0.785 + 1.571 * q; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([d * 66 + UP * 520, d * 92 + UP * 570, d * 56 + UP * 622, UP * 640], 28, 26, 50, W.BLUE, normal=np.cross(UP, d))
    w.part = "beam of the bell"
    for q in range(-7, 8):
        w.plate(np.array([88.0 * q, 690.0, 0]), Z, X, (72, 64, 84), JADE if q % 2 else W.BLUE)
    w.part = "clapper"; orb(w, np.array([0, -470.0, 0]), 62, 22, W.BLUE, 13); w.part = "ring of the sound"
    for m in range(3):
        R = 640 + 86 * m; n = 34
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n
            if math.sin(a) < 0.55:
                w.plate(np.array([R * math.cos(a), -40.0 + 70 * m, R * math.sin(a)]), UP, np.array([-math.sin(a), 0, math.cos(a)]), (12, 12, 2 * math.pi * R / n * 0.62), W.BLUE)


def church(w):
    w.part = "organist asleep"; K = np.array([410.0, -330.0, 600.0]); n = W.unit(np.array([-0.62, 0, 0.78])); s = W.unit(np.cross(UP, n)); h = K + n * 70 + UP * 74 - s * 40; f = W.unit(n * 0.55 + UP * 0.35 - s * 0.75); r0 = W.unit(np.cross(f, n)); u = W.unit(np.cross(f, np.cross(-s, f)))
    v = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        for q in range(3):
            a = (q - 1) * 0.5; w.plate(h + f * 45 + v * (19 * e + 14 * math.sin(a)) + UP * (10 - 9 * math.cos(a)), f, v, (8, 10, 14), RUBY)
    w.ring(h + f * 46 - UP * 24, f, 11, 9, 9, 8, RUBY); orb(w, h, 42, 18, GOLD, 10)
    for q in range(7):
        a = 0.9 * q; w.plate(h + W.unit(UP * 0.8 - f * 0.4 + v * math.cos(a) * 0.7 + f * math.sin(a) * 0.5) * 54, W.unit(UP * 0.8 - f * 0.4 + v * math.cos(a) * 0.7), f, (34, 12, 44), W.BLUE)
    b = K + n * 150 - UP * 60 + s * 40
    for m in range(6):
        c = b + UP * (62 - 38 * m) - (n * 46 + s * 40) * max(0, 1 - m / 2.5); w.ring(c, UP, (52, 64, 68, 70, 72, 74)[m], 36, 17, 14, RUBY)
    w.rod([b + UP * 50 - s * 60, K + n * 100 + UP * 20 - s * 120, K + n * 36 + UP * 24 - s * 90], 27, 26, 54, RUBY, normal=UP); w.rod([b + UP * 40 + s * 58, b + s * 88 - UP * 30, b + s * 92 - UP * 96], 26, 25, 56, RUBY, normal=n); w.part = "row of keys"
    for m in range(3):
        for i in range(-8, 9):
            w.plate(K + s * 21 * i - n * (30 * m) + UP * 24 * m, W.unit(UP + n * 0.1), n, (18, 12, 44), W.BLUE if i % 3 else JADE)
    w.part = "case of the organ"
    for i in range(-2, 3):
        for m in range(3):
            w.plate(K + s * 88 * i + n * 14 - UP * (58 + 78 * m), n, UP, (84, 15, 74), GOLD if (i + m) % 2 else JADE)
    for i in (-1, 1):
        for m in range(4):
            w.plate(K + s * 214 * i - n * 40 + UP * (76 * m - 210), s, UP, (120, 16, 72), GOLD)
    w.part = "pipe of the organ"
    for i in range(-5, 6):
        H = 420 + 200 * (1 - abs(i) / 5.0) ** 0.5 + (90 if abs(i) == 5 else 0); r = 30 - abs(i) * 1.0; c = K + s * 70 * i - n * (150 + 6 * abs(i)) - UP * 60; t = W.BLUE if i % 2 else GOLD
        for m in range(int(H / 66)):
            p = c + UP * (33 + 66 * m)
            if np.linalg.norm(p) > 540:
                w.ring(p, UP, r, 63, 11, 9, RUBY if m == 2 else t)
    w.part = "bishop"; h = np.array([110.0, -300.0, 720.0]); f = W.unit(np.array([0.62, 0.20, 0.72])); s2 = W.unit(np.cross(UP, f)); u = np.cross(f, s2)
    for e in (-1, 1):
        w.ring(h + f * 45 + s2 * 18 * e + u * 8, f, 15, 9, 9, 11, JADE); w.plate(h + f * 45 + s2 * 18 * e + u * 8, f, u, (12, 8, 12), W.BLUE)
    w.plate(h + f * 46 - u * 22, f, s2, (9, 8, 20), RUBY); orb(w, h, 40, 17, GOLD, 10); w.part = "mitre"
    for m in range(4):
        for e in (-1, 1):
            w.plate(h + u * (42 + 28 * m) + f * (24 - 5 * m) * e, W.unit(f * e + u * 0.2), s2, (26, 11, (84, 84, 60, 26)[m]), RUBY if m == 1 else W.BLUE)
    w.part = "bishop"
    for m in range(7):
        w.ring(h - UP * (60 + 34 * m), UP, (42, 62, 68, 74, 80, 84, 88)[m], 32, 16, 14, W.BLUE if m == 0 else RUBY if m % 3 else GOLD)
    w.part = "cushion"; p = h - UP * 104 + f * 142
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(p + s2 * 34 * i + W.unit(np.cross(s2, W.unit(UP + f * 0.3))) * 34 * j, W.unit(UP + f * 0.3), s2, (64, 32, 64), JADE)
            orb(w, p + s2 * 78 * i + W.unit(np.cross(s2, W.unit(UP + f * 0.3))) * 78 * j, 10, 5, GOLD, 6)
    w.part = "bishop"
    for e in (-1, 1):
        w.rod([h - UP * 84 + s2 * 64 * e, h - UP * 134 + s2 * 86 * e + f * 34, p + s2 * 78 * e], 25, 24, 50, RUBY, normal=f)
    w.part = "choir boy"
    for q in range(4):
        h = np.array([-330.0 - 116 * q, -250.0 + 8 * q, 610.0 - 130 * q]); f = W.unit(np.array([0.45, 0.10, 0.88])); s2 = W.unit(np.cross(UP, f)); u = np.cross(f, s2); hc = (GOLD, RUBY, JADE, GOLD)[q]
        for e in (-1, 1):
            w.ring(h + f * 44 + s2 * 18 * e + u * 8, f, 15, 9, 9, 11, JADE if hc != JADE else RUBY); w.plate(h + f * 44 + s2 * 18 * e + u * 8, f, u, (12, 8, 12), W.BLUE)
        w.ring(h + f * 44 - u * 22, f, 11, 9, 9, 8, RUBY); orb(w, h, 40, 17, GOLD if q % 2 else W.BLUE, 10); w.ring(h + u * 30 - f * 10, u, 42, 28, 14, 12, hc); w.part = "ruff of a choir boy"
        for i in range(14):
            a = 2 * math.pi * i / 14; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(h - UP * 60 + d * 66, W.unit(UP + np.array([-d[2], 0, d[0]]) * (0.6 if i % 2 else -0.6)), d, (27, 9, 54), W.BLUE)
        w.part = "choir boy"
        for m in range(7):
            w.ring(h - UP * (90 + 36 * m), UP, (50, 58, 62, 66, 70, 74, 78)[m], 33, 16, 13, W.BLUE if m < 4 else RUBY)
        for e in (-1, 1):
            w.rod([h - UP * 96 + s2 * 58 * e, h - UP * 130 + s2 * 98 * e + f * 20, h - UP * 78 + s2 * 92 * e + f * 30], 23, 22, 48, W.BLUE, normal=f)
    w.part = "candle that leans"
    for x, z in ((-170.0, 700.0), (-250.0, 640.0), (-90.0, 740.0), (700.0, 340.0), (780.0, 220.0), (-840.0, 60.0), (-860.0, -80.0)):
        c = np.array([x, GROUND + 26, z]); w.ring(c, UP, 40, 14, 22, 11, GOLD); w.rod([c + UP * 14, c + UP * 70, c + UP * 126], 13, 13, 54, GOLD, normal=Z); w.ring(c + UP * 136, UP, 25, 11, 13, 9, GOLD); d = W.unit(UP + X * -0.34); w.rod([c + UP * 146, c + UP * 146 + d * 46, c + UP * 146 + d * 92], 24, 24, 44, W.BLUE, normal=Z); w.rod([c + UP * 146 + d * 98, c + UP * 146 + d * 122 - X * 14, c + UP * 146 + d * 142 - X * 40], 18, 18, 26, RUBY, normal=Z, taper=lambda t: 1.0 - 0.6 * t)
    w.part = "dust that falls"; r = np.random.default_rng(7)
    for q in range(90):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(600, 860); p = np.array([R * math.cos(a), r.uniform(60, 480), R * math.sin(a)])
        if np.linalg.norm(p) < 1000 and p[2] < 760:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 8, 13), GOLD if q % 2 else W.BLUE)
    w.part = "sandwich"; c = np.array([-330.0, 330.0, 560.0]); n = W.unit(np.array([0.3, 0.75, 0.6])); s2 = W.unit(np.cross(n, X)); x2 = np.cross(s2, n)
    for m, t in enumerate((W.BLUE, JADE, W.BLUE)):
        for q in range(3):
            w.plate(c + n * (20 * m - 20) + s2 * (26 * q - 26), n, x2, (24, 14, 88 - 28 * q), t)
    w.part = "window with a saint"
    for e in (-1, 1):
        c = np.array([890.0 * e, 160.0, -200.0]); nn = W.unit(np.array([-0.94 * e, 0, 0.34])); s2 = W.unit(np.cross(UP, nn))
        for i in range(-2, 3):
            for m in range(7):
                if m == 6 and abs(i) == 2:
                    continue
                t = GOLD if (i == 0 and m == 5) else (W.BLUE if m == 4 else RUBY) if i == 0 and m < 5 else JADE if (i + m) % 2 else W.BLUE; w.plate(c + s2 * 54 * i + UP * (60 * m - 180), nn, UP, (50, 10, 56), t)
        w.ring(c + UP * 120 + nn * 14, nn, 48, 11, 11, 13, GOLD)
        for m in range(8):
            for i in (-1, 1):
                w.plate(c + s2 * 156 * i + UP * (60 * m - 210), nn, UP, (28, 28, 57), GOLD)
        for q in range(7):
            a = math.pi * (q + 0.5) / 7; w.plate(c + UP * 246 + s2 * 150 * math.cos(a) + UP * 100 * math.sin(a), nn, W.unit(-s2 * math.sin(a) * 1.5 + UP * math.cos(a)), (28, 28, 60), GOLD)
    w.part = "pillar"
    for x, z in ((-620.0, -560.0), (620.0, -560.0), (-300.0, -800.0), (300.0, -800.0)):
        for m in range(11):
            p = np.array([x, GROUND + 60 + 92 * m, z])
            if np.linalg.norm(p) < 1040:
                w.ring(p, UP, 62 if m not in (0, 10) else 80, 88, 18, 12, RUBY if m % 5 == 0 else W.BLUE)
    w.part = "old lady on a bench"; h = np.array([-105.0, -400.0, 610.0]); h = np.array([-560.0, -330.0, 700.0]); f = W.unit(np.array([0.60, 0.42, 0.68])); s2 = W.unit(np.cross(UP, f)); u = np.cross(f, s2)
    for e in (-1, 1):
        w.ring(h + f * 42 + s2 * 17 * e + u * 6, f, 15, 9, 8, 11, RUBY); w.plate(h + f * 42 + s2 * 17 * e + u * 6, f, u, (11, 8, 11), W.BLUE)
    for q in range(-1, 2):
        w.plate(h + f * 43 - u * (24 - 6 * abs(q)) + s2 * 12 * q, f, s2, (8, 8, 11), RUBY)
    orb(w, h, 38, 15, GOLD, 10); w.ring(h + u * 32 - f * 10, u, 42, 28, 16, 12, JADE)
    for m in range(4):
        w.ring(h - UP * (58 + 33 * m), UP, (42, 58, 64, 70)[m], 31, 16, 13, JADE)
    for q in range(3):
        w.plate(h - UP * 196 + X * (84 * q - 84), UP, X, (84, 17, 80), GOLD)
    w.part = "floor of black and white"
    for i in range(-8, 9):
        for j in range(14):
            p = np.array([i * 112.0, GROUND, 800.0 - 112 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (107, 14, 107), W.BLUE if (i + j) % 2 else JADE)


def build(w):
    bell(w)
    church(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "great bell", "crown of the bell", "beam of the bell", "clapper", "ring of the sound", "organist asleep", "row of keys", "case of the organ", "pipe of the organ", "bishop", "mitre", "cushion", "choir boy", "ruff of a choir boy", "candle that leans", "dust that falls", "sandwich", "window with a saint", "pillar", "old lady on a bench", "floor of black and white")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Score", "cytoplasm": ("Note", "streams"), "sky": "Lessbrass"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
