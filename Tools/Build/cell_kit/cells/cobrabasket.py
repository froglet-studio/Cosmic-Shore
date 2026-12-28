"""The inside of a snake charmer's basket, in a market square, in the hot part of the day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "cobrabasket"
SEED = 5426
NAME = "She Is Not Coming Up for That"
DESCRIPTION = "He is doing the one about the river. He has done it four times. There are people standing round with their arms folded, and a small boy has asked in a loud voice if it is empty. The core is her head. She has got her hood out, but that is only because there is a draught. She can not hear it. Snakes can not hear a tune. She has gone up for him for eleven years because of the way that he moves his elbows, and today he has got a bad shoulder. She has got it quite nice in here. The light comes in at the gaps, and it goes round the wall with the sun. There is a cushion. There is a mouse, who came with the first basket, and nobody has ever brought it up. There are four coins that people have missed with. He has put his eye to the top now, to see. She has looked at him. It is the look that she gave him the time that he bought the trumpet."
ORIGIN = {
    "maker": "a man with a flute",
    "today": "with a bad shoulder",
    "needs": "a round basket from inside with its canes going over and under, light in the gaps, a cobra with her hood out and marks on it like a pair of glasses, thick coils in scales going round and round the wall, a tongue with two ends, a flute coming in at the top with beads on it, an eye and an eyebrow over the edge and a turban with a jewel, a lid with a loop, a cushion with tassels, a mouse at home, coins, a shed skin, a fig, a brass bowl of milk, a fly, and dust in the light",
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
def head(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "eye of the cobra"
    for e in (-1, 1):
        d = f(0.42 * e, 0.24); c = d * 530; n = W.unit(d + Z * 0.6); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.ring(c, n, 82, 32, 28, 22, RUBY); w.ring(c + n * 6, n, 50, 34, 30, 15, GOLD); w.plate(c + n * 14, n, u, (24, 26, 78), RUBY); w.plate(c + n * 32 + s * 16 + u * 22, n, u, (13, 8, 13), W.BLUE); w.plate(c + u * 104 - s * 6 * e, W.unit(n + u * 0.6), W.unit(s - u * 0.30 * e), (30, 26, 190), JADE)
    w.part = "mouth of the cobra"
    for q in range(19):
        a = -0.95 + 0.1055 * q; b = -0.30 + 0.12 * math.cos(3.2 * a); d = f(a, b); d2 = f(a + 0.02, -0.30 + 0.12 * math.cos(3.2 * (a + 0.02))); w.plate(d * 512, d, W.unit(d2 - d), (22, 32, 50), RUBY)
    w.part = "tongue with two ends"; a = f(0, -0.24) * 520; b = a + np.array([0, -60.0, 120]); w.rod([a, b], 24, 13, 44, RUBY, normal=UP)
    for e in (-1, 1):
        w.rod([b, b + np.array([46.0 * e, -30, 60]), b + np.array([96.0 * e, 10, 90])], 17, 12, 36, RUBY, normal=UP); w.part = "nose of the cobra"; d = f(0.13 * e, -0.02); w.plate(d * 514, d, W.unit(UP + X * 0.3 * e), (22, 24, 34), RUBY); w.part = "tongue with two ends"
    w.part = "scale of the head"
    for m in range(-7, 8):
        b = 0.196 * m; n = max(5, int(math.cos(b) * 36))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); w.plate(d * 490, W.unit(d - UP * 0.14 * math.cos(b)), W.unit(np.cross(d, UP) + 0.001 * X), (88, 17, 80 * min(1.0, math.cos(b) + 0.15)), W.BLUE if d[1] < -0.32 else GOLD if (q + m) % 6 == 0 else JADE)
    w.part = "hood of the cobra"
    for e in (-1, 1):
        for y in range(-7, 7):
            v = y / 7; wide = 850 * math.sqrt(max(0, 1 - ((v - 0.02) / 1.05) ** 2))
            for x in range(5):
                q = 520 + 62 * x
                if q < wide:
                    p = np.array([q * e, 72.0 * y + 10, 40 + 0.45 * (q - 480)]); r = math.hypot(q - 640, 72.0 * y - 60); w.plate(p, W.unit(Z - X * 0.55 * e), UP, (60, 22, 68), RUBY if 50 < r < 125 else GOLD if r <= 50 else JADE if x < 4 and q + 62 < wide else W.BLUE)


def coils(w):
    """She goes round the wall, two and a half times, and gets thinner."""
    w.part = "coil of the cobra"; n = 74
    for i in range(n):
        t = i / (n - 1); a = -1.3 + 2.45 * 2 * math.pi * t; y = -600 + 340 * t; R = 700 + 60 * t; T = 84 - 48 * t ** 2; o = np.array([math.cos(a), 0, math.sin(a)]); g = W.unit(np.array([-math.sin(a), 0.05, math.cos(a)])); c = o * R + UP * y + Z * 0
        if np.linalg.norm(c) > 1020:
            continue
        for q in range(9):
            b = 2 * math.pi * q / 9; d = -o * math.cos(b) + UP * math.sin(b); w.plate(c + d * T, W.unit(d - g * 0.12), g, (T * 0.68, 15, 2 * math.pi * 2.45 * R / n - 2), W.BLUE if d[1] < -0.55 else GOLD if i % 5 == 0 else RUBY if i % 5 == 1 else JADE)


def basket(w):
    w.part = "cane of the basket"
    n = 30
    for k in range(13):
        y = -640.0 + 112 * k; R = 905 - 0.00022 * y * y
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(a), 0, math.sin(a)]); p = o * (R + 16 * (-1) ** (q + k) - 14) + UP * y
            if np.linalg.norm(p) > 1120 or p[2] > 500:
                continue
            w.plate(p, W.unit(o), UP, (2 * math.pi * R / n + 6, 22, 76), GOLD if (q + k) % 2 else W.BLUE)
    w.part = "post of the basket"
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(8):
            y = -590.0 + 165 * m; p = o * (958 - 0.00022 * y * y) + UP * y
            if np.linalg.norm(p) < 1125 and p[2] < 500:
                w.plate(p, o, UP, (34, 26, 160), RUBY)
    w.part = "edge of the basket"
    for q in range(34):
        a = math.pi * (0.88 + 1.24 * q / 33); o = np.array([math.cos(a), 0, math.sin(a)]); p = o * 780 + UP * 768; w.plate(p, UP, W.unit(np.array([-o[2], 0.12 * (-1) ** q, o[0]])), (60, 34, 78), RUBY if q % 2 else GOLD)


def visitors(w):
    w.part = "flute with beads"; a = np.array([-560.0, 850.0, 330.0]); b = np.array([-250.0, 560.0, 560.0]); g = W.unit(b - a); L = np.linalg.norm(b - a)
    for m in range(8):
        w.ring(a + g * L * (m + 0.5) / 8, g, (30, 30, 74, 92, 74, 32, 32, 38)[m], L / 8 - 3, 20, (9, 9, 14, 17, 14, 9, 9, 10)[m], GOLD if m % 2 else RUBY)
    for q in range(5):
        w.plate(a + g * L * (0.66 + 0.06 * q) + W.unit(Z - g * g[2]) * 42, W.unit(Z - g * g[2]), g, (13, 9, 13), W.BLUE)
    w.part = "eye over the edge"; c = np.array([330.0, 640.0, 480.0]); f = W.unit(np.array([-0.25, -0.5, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c, f, 88, 28, 34, 22, GOLD); w.ring(c + f * 6, f, 56, 26, 26, 16, W.BLUE); w.ring(c + f * 10, f, 32, 26, 22, 11, JADE); w.plate(c + f * 12, f, u, (36, 22, 36), RUBY); w.plate(c + f * 26 + s * 14 + u * 14, f, u, (13, 8, 13), W.BLUE)
    for q in range(5):
        w.plate(c + s * 44 * (q - 2) + u * (128 - 7 * (q - 2) ** 2), f, W.unit(s - u * 0.3 * (q - 2)), (28, 26, 46), RUBY)
    w.part = "turban with a jewel"
    for m in range(4):
        for q in range(7):
            w.plate(c + u * (176 + 32 * m) + s * 58 * (q - 3) * (1 - 0.1 * m) - f * 20, W.unit(f + u * 0.4), W.unit(s + u * 0.3 * (-1) ** m), (34, 24, 60), W.BLUE if m % 2 else JADE)
    w.ring(c + u * 200 + f * 22, f, 27, 18, 18, 10, GOLD); w.plate(c + u * 200 + f * 28, f, W.unit(s + u), (30, 22, 30), RUBY); r = np.random.default_rng(11); w.part = "cushion with tassels"; c = np.array([-90.0, -640.0, 740.0]); A = W.unit(UP + Z * 0.28); S = X; V = W.unit(Z - A * A[2])
    for x in range(-3, 4):
        for z in range(-2, 3):
            w.plate(c + S * 66 * x + V * 62 * z - A * (3.0 * (x * x + z * z)), W.unit(A + S * 0.09 * x + V * 0.09 * z), V, (63, 30, 59), RUBY if (x + z) % 2 else GOLD)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + S * 246 * e + V * (120 + 12 * q) - A * 30, A, W.unit(S * e + V * (0.3 * q)), (9, 9, 60), W.BLUE)
    w.part = "mouse at home"; c = np.array([440.0, -560.0, 720.0]); orb(w, c, np.array([66, 52, 56]), 34, W.BLUE, 12); h = c + np.array([-56.0, 42, 30]); orb(w, h, 38, 22, W.BLUE, 11); w.plate(h + np.array([-24.0, -8, 34]), Z, UP, (13, 12, 13), RUBY)
    for e in (-1, 1):
        w.ring(h + np.array([24.0 * e, 42, 4]), W.unit(Z + X * 0.2), 16, 10, 16, 9, RUBY); w.plate(h + np.array([-8.0 + 14 * e, 10, 37]), Z, UP, (9, 8, 12), RUBY)
    w.part = "bowl of milk"; c = np.array([270.0, -650.0, 800.0])
    for m in range(3):
        w.ring(c + UP * (26 * m - 20), W.unit(UP + Z * 0.25), 48 + 20 * m, 25, 13, 13 + 3 * m, GOLD)
    w.ring(c + UP * 14, W.unit(UP + Z * 0.25), 34, 9, 52, 10, W.BLUE); w.part = "coin that missed"
    for q in range(6):
        w.ring(np.array([-430.0 + 52 * q, -640.0 + 30 * (q % 2), 690.0 + 40 * math.sin(2 * q)]), W.unit(UP + Z * 0.5 + X * 0.3 * (-1) ** q), 20, 9, 22, 8, GOLD)
    w.part = "fig"; c = np.array([-560.0, -520.0, 640.0]); orb(w, c, np.array([50, 56, 50]), 30, RUBY, 12); w.plate(c + UP * 70, Z, UP, (16, 16, 36), JADE); w.part = "light in the gap"
    for q in range(8):
        a = -2.7 + 0.32 * q; p = np.array([650 * math.cos(a) * (1.0), 520 - 40.0 * (q % 3), 120 + 230 * abs(math.sin(a))]); w.plate(p, Z, W.unit(np.array([math.cos(a), 0.5, 0.2])), (8, 8, 190), W.BLUE)
    w.part = "dust in the light"
    for q in range(60):
        d = W.unit(r.normal(size=3) + UP * 0.6 + Z * 0.6); w.plate(d * r.uniform(580, 760), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (10, 6, 12), W.BLUE)


def build(w):
    head(w)
    visitors(w)
    coils(w)
    basket(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the cobra", "mouth of the cobra", "tongue with two ends", "nose of the cobra", "scale of the head", "hood of the cobra", "coil of the cobra", "cane of the basket", "post of the basket", "edge of the basket", "flute with beads", "eye over the edge", "turban with a jewel", "cushion with tassels", "mouse at home", "bowl of milk", "coin that missed", "fig", "light in the gap", "dust in the light")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Peel", "membrane": "Rainforest", "cytoplasm": ("Charmed", "braid"), "sky": "Slowlyatfirst"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Scarab", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
