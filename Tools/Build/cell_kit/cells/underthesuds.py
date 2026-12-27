"""The bottom of the washing up bowl, on Sunday night, under the suds."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "underthesuds"
SEED = 5463
NAME = "They Have Left It to Soak"
DESCRIPTION = "They have had their dinner. There were eleven of them, and there was a rota, and it is on the fridge, and nobody has looked at the rota. It has been left to soak. It is very quiet down here, and warm, and the light comes down through the bubbles. The core is the big one. It came out of the gravy boat, and it can not make up its mind to go up. You can see the kitchen window in it. The forks are standing up like reeds. The plates go away down both sides. There is a pea, and it has been to every plate, and it is looking for somebody. The pan at the end has been in here since Thursday. Somebody has come. There is a yellow glove. It is feeling about, and it is very near the bread knife, and it is Dad."
ORIGIN = {
    "maker": "the pea",
    "today": "who is looking for somebody",
    "needs": "an enormous bubble with a window in it four panes across and a bright edge, plates standing in two rows that go away on both sides, each one with a rim and a pattern, forks and spoons standing up, a sharp knife, a gravy boat on its side, a pan at the far end with a black ring in it, a cup with a ring of tea, a rubber glove coming down through the top with drops, a layer of suds over your head, a brush with bristles, a sponge with holes, a pea, half a potato, a bit of cauliflower like a tree, a wishbone, threads of grease in rings, small bubbles going up in strings, and a tea spoon that has sunk",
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
def bubble(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "window in the bubble"
    for i in range(3):
        for q in range(8):
            t = -0.24 + 0.52 * (q + 0.5) / 8; d = f(-0.62 + 0.26 * i + 0.10 * t, 0.42 + t); w.plate(d * 536, d, W.unit(f(-0.62 + 0.26 * i, 0.45 + t) - f(-0.62 + 0.26 * i, 0.40 + t)), (17, 13, 34), W.BLUE); a = -0.62 + 0.52 * (q + 0.5) / 8; d = f(a, 0.18 + 0.26 * i + 0.05 * math.sin(3 * a)); w.plate(d * 538, d, W.unit(np.cross(UP, d)), (17, 13, 33), W.BLUE)
    for i in range(2):
        for j in range(2):
            for q in range(3):
                d = f(-0.49 + 0.26 * i, 0.24 + 0.26 * j + 0.052 * q); w.plate(d * 516, d, W.unit(np.cross(UP, d)), (24, 10, 92), GOLD)
    w.part = "bright edge"
    for m in range(3):
        for q in range(16 - 3 * m):
            a = -0.75 + 0.078 * (q + 1.5 * m); d = W.unit(X * 0.80 * math.cos(a) - UP * 0.80 * math.sin(a + 0.6) + Z * (0.60 + 0.13 * m)); d2 = W.unit(X * 0.80 * math.cos(a + 0.05) - UP * 0.80 * math.sin(a + 0.65) + Z * (0.60 + 0.13 * m)); w.plate(d * (530 - 5 * m), d, d2 - d, (22 - 6 * m, 12, 38), W.BLUE)
    w.part = "skin of the bubble"; n, K = 36, 17
    for k in range(K):
        b = -1.47 + 2.94 * k / (K - 1); m = max(4, int(n * math.cos(b)))
        for q in range(m):
            a = 2 * math.pi * (q + 0.5 * (k % 2)) / m; d = f(a, b); h = math.sin(3 * a + 2.2 * b) + 0.6 * math.sin(5 * b - a); w.plate(d * 496, d, W.unit(np.cross(UP, d) + 0.5 * (UP - d * d[1]) * math.sin(4 * b + a) + 1e-6 * X), (70, 13, 2 * math.pi * 496 * math.cos(b) / m - 8), JADE if h > 0.25 else (RUBY if h > -0.7 else W.BLUE))


def plates(w):
    for e in (-1, 1):
        for k in range(8):
            z = 540.0 - 160 * k; R = (205, 190, 215, 180, 205, 190, 205, 180)[k]; c = np.array([(745 - 5 * k) * e, -330.0 + R + 14 * math.sin(k * 2), z]); f = W.unit(np.array([-0.62 * e, 0.10, 1.0])); T = (JADE, W.BLUE, GOLD, RUBY)[(k + (e > 0)) % 4]; U = (RUBY, GOLD, JADE, W.BLUE)[(k + (e > 0)) % 4]
            if np.linalg.norm(c) > 1000:
                continue
            w.part = "rim of a plate"; w.ring(c, f, R - 20, 16, 40, 28, T); w.part = "pattern on a plate"; s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
            for q in range(12):
                a = 2 * math.pi * q / 12; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * (R - 62) + f * 3, f, W.unit(o + 0.6 * (-1) ** q * np.cross(f, o)), (13, 11, 36), U)
            w.part = "middle of a plate"; w.ring(c - f * 6, f, (R - 90) * 0.62, 12, (R - 90) * 0.72, 15, W.BLUE if T != W.BLUE else JADE)


def standing(w):
    w.part = "fork standing up"
    for x, z, L, b in ((-420.0, 600.0, 300, 0.10), (-540.0, 480.0, 340, -0.10), (440.0, 590.0, 320, -0.12), (330.0, 670.0, 280, 0.06), (-250.0, 690.0, 260, -0.05)):
        g = W.unit(np.array([b, 1.0, 0])); c = np.array([x, -640.0, z]); s = np.cross(g, Z); w.rod([c, c + g * L * 0.55], 20, 15, 44, W.BLUE, normal=Z); w.plate(c + g * (L * 0.55 + 22), Z, g, (60, 14, 40), W.BLUE)
        for q in range(4):
            w.plate(c + g * (L * 0.55 + 78) + s * (17 * q - 25.5), Z, g, (9, 11, 72), W.BLUE)
    w.part = "spoon standing up"
    for x, z, L, b in ((560.0, 480.0, 330, 0.10), (-120.0, 740.0, 190, 0.2)):
        g = W.unit(np.array([b, 1.0, 0])); c = np.array([x, -640.0, z]); w.rod([c, c + g * L * 0.62], 18, 15, 40, GOLD, normal=Z); h = c + g * (L * 0.62 + 52); s = np.cross(g, Z)
        for q in range(12):
            a = 2 * math.pi * q / 12; o = s * math.cos(a) * 36 + g * math.sin(a) * 52; w.plate(h + o, W.unit(o + Z * 40), W.unit(-s * math.sin(a) * 36 + g * math.cos(a) * 52), (15, 13, 26), GOLD)
        w.plate(h - Z * 8, Z, g, (40, 9, 62), W.BLUE)
    w.part = "sharp knife"; c = np.array([190.0, -600.0, 720.0]); g = W.unit(np.array([1.0, 0.16, -0.1])); w.rod([c - g * 130, c - g * 20], 34, 24, 36, RUBY, normal=UP)
    for q in range(6):
        w.plate(c + g * (16 + 38 * q), Z, g, (40 - 4.5 * q, 9, 36), W.BLUE)
    w.part = "gravy boat"; c = np.array([-430.0, -520.0, 480.0]); g = W.unit(np.array([0.7, 0.45, 0.5]))
    for m in range(5):
        w.ring(c + g * (30 * m - 60), g, (40, 66, 82, 88, 90)[m], 28, 13, 16, GOLD if m % 2 else W.BLUE)
    w.part = "pan with a black ring"; c = np.array([0.0, 190.0, -760.0])
    for m in range(5):
        k = 50 - 7 * m; R = 700 - 105 * m
        for q in range(k):
            a = 2 * math.pi * q / k; o = np.array([math.cos(a), math.sin(a), 0]); p = np.array([o[0] * R, o[1] * R, -770.0 - 8 * m])
            if np.linalg.norm(p) < 1100:
                w.plate(p, Z, np.array([-o[1], o[0], 0]), (72, 18, 2 * math.pi * R / k - 6), RUBY if m % 2 else GOLD)
    w.part = "cup with a ring of tea"; c = np.array([560.0, -520.0, 330.0]); g = W.unit(np.array([-0.5, 0.5, 0.8]))
    for m in range(4):
        w.ring(c + g * (32 * m - 40), g, 62 + 6 * m, 30, 12, 15, JADE if m != 2 else RUBY)


def above(w):
    r = np.random.default_rng(11); w.part = "suds over your head"
    for i in range(9):
        for j in range(8):
            c = np.array([-800.0 + 200 * i + r.uniform(-50, 50), 700.0 + r.uniform(-34, 40), 640.0 - 175 * j + r.uniform(-40, 40)]); R = r.uniform(46, 84)
            if 660 < np.linalg.norm(c) < 1040:
                for m in range(2):
                    w.ring(c + UP * (-24 * m), W.unit(UP + r.uniform(-0.4, 0.4, 3)), R - 22 * m, 12, 9, 13, W.BLUE if (i + j) % 3 else JADE)
    w.part = "rubber glove"; c = np.array([330.0, 520.0, 640.0]); g = W.unit(np.array([-0.25, -1.0, 0.15])); s = W.unit(np.cross(g, Z)); u = np.cross(s, g); w.plate(c - g * 20, u, g, (130, 52, 60), GOLD); w.plate(c + g * 40, u, g, (138, 54, 56), GOLD)
    for q in range(4):
        b = c + g * 72 + s * (35 * q - 52); L = (100, 124, 118, 88)[q]; h = W.unit(g + s * 0.13 * (q - 1.5)); w.rod([b, b + h * L * 0.55, b + h * L + u * 22], 29, 29, 32, GOLD, normal=u)
    w.rod([c + s * 76 - g * 10, c + s * 128 + g * 40, c + s * 140 + g * 84], 30, 30, 32, GOLD, normal=u); w.part = "cuff of the glove"
    for m in range(5):
        w.ring(c - g * (72 + 36 * m), g, 72 + 5 * m, 33, 13, 16, GOLD if m % 2 else RUBY)
    w.part = "string of small bubbles"
    for x, z, n in ((-330.0, 620.0, 8), (-560.0, 330.0, 6), (470.0, 640.0, 5), (620.0, 200.0, 5), (120.0, 720.0, 4)):
        for q in range(n):
            c = np.array([x + 22 * math.sin(q * 1.4), -330.0 + 116 * q, z]); w.ring(c, Z, 10 + 2.4 * q, 9, 8, 9, W.BLUE) if 640 < np.linalg.norm(c) < 1060 else None


def bits(w):
    w.part = "brush"; c = np.array([-600.0, 330.0, 600.0]); g = W.unit(np.array([0.5, 1.0, 0])); w.rod([c + g * 60, c + g * 240], 24, 20, 44, RUBY, normal=Z); w.plate(c + g * 10, Z, g, (74, 30, 100), RUBY); s = np.cross(g, Z)
    for q in range(6):
        for m in range(3):
            w.plate(c + g * (18 * q - 34) + s * 62 + Z * (13 * m - 13), Z, s, (8, 7, 50), W.BLUE if (q + m) % 2 else JADE)
    w.part = "sponge with holes"; c = np.array([620.0, 120.0, 640.0]); f = W.unit(np.array([-0.4, 0, 1.0])); s = np.cross(UP, f)
    for i in range(5):
        for j in range(3):
            if (i * 2 + j) % 5 != 3:
                w.plate(c + s * (36 * i - 72) + UP * (36 * j - 36), f, UP, (32, 58, 32), GOLD if j else JADE)
    w.part = "pea"; orb(w, np.array([-20.0, -540.0, 760.0]), 40, 26, JADE, 11); w.part = "half a potato"; c = np.array([330.0, -330.0, 720.0]); orb(w, c, np.array([58, 42, 38]), 26, GOLD, 12); w.ring(c + W.unit(np.array([-0.3, 0.4, 1.0])) * 40, W.unit(np.array([-0.3, 0.4, 1.0])), 16, 12, 30, 10, W.BLUE)
    w.part = "bit of cauliflower"; c = np.array([-400.0, -300.0, 680.0]); w.rod([c - UP * 74, c - UP * 20], 28, 28, 28, JADE, normal=Z)
    for q, (x, y, R) in enumerate(((-44, 6, 27), (0, 30, 34), (44, 8, 28), (-22, 50, 24), (26, 52, 24))):
        orb(w, c + np.array([x, y, 6 * (q % 2)]), R, 14, W.BLUE, 11)
    w.part = "wishbone"; c = np.array([110.0, -480.0, 780.0])
    for e in (-1, 1):
        w.rod([c + UP * 56, c + np.array([34.0 * e, 14, 0]), c + np.array([48.0 * e, -54, 0])], 13, 13, 28, W.BLUE, normal=Z)
    w.plate(c + UP * 74, Z, UP, (20, 14, 34), W.BLUE); w.part = "ring of grease"
    for x, y, z, R in ((-150.0, 640.0, 640.0, 60), (90.0, 600.0, 700.0, 44), (-420.0, 560.0, 600.0, 50), (560.0, 340.0, 660.0, 36)):
        w.ring(np.array([x, y, z]), W.unit(UP + Z * 0.7), R, 7, 8, 16, GOLD)


def build(w):
    bubble(w)
    standing(w)
    bits(w)
    plates(w)
    above(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "window in the bubble", "bright edge", "skin of the bubble", "rim of a plate", "pattern on a plate", "middle of a plate", "fork standing up", "spoon standing up", "sharp knife", "gravy boat", "pan with a black ring", "cup with a ring of tea", "suds over your head", "rubber glove", "cuff of the glove", "string of small bubbles", "brush", "sponge with holes", "pea", "half a potato", "bit of cauliflower", "wishbone", "ring of grease")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Dresser", "cytoplasm": ("Washday", "streams"), "sky": "Aquarium"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Salvinia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Caddis", "element": "Mass", "count": 4},
    {"species": "Triturus", "element": "Time", "count": 2},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
