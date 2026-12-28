"""The inside of a giant's left boot, from the toe end, while he looks for what is in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "giantshoe"
SEED = 5419
NAME = "He Has Been Limping since the Alps"
DESCRIPTION = "He has walked from Norway on that. He thought it was the boot. He has blamed the cobbler and the cobbler's wife, and he has sat down on a hill now that was quite a nice hill, and he is having it off. The core is the stone. It is only a small one. It is a church tower. There was somebody in it, for the bells, and he is in it yet, and he has been ringing them at every step since Innsbruck. The giant had thought that was his knee. The laces go across from side to side up there, and you can see the sky in between, and a bit of sock. There are goats. They came in at the hole in the sole on the way over the pass, and they like it, and one of them has had most of the lining. There is a nail that has come through. A hand is on its way in at the top. It can not get past the ankle. It never can."
ORIGIN = {
    "maker": "a man with a bell rope",
    "today": "from Innsbruck",
    "needs": "the walls of a huge boot with rows of stitches and patches, laces that cross over the top with sky between them, eyelets, a tongue that hangs down, a sole with nails in rows and a hole you can see out of, a great stone with the top of a church on it and a clock and a bell, a man holding on to a rope, three goats, a hand coming in at the top with a ring on it, a hole in a sock, straw, a nail that has come through, and a pine tree that got in",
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
def stone(w):
    """A lump of a hill, with the church still on it: clock, window, bell and roof."""
    w.part = "clock of the church"; c = np.array([0, 110.0, 560.0]); w.ring(c, Z, 118, 30, 28, 24, GOLD); w.ring(c - Z * 6, Z, 78, 40, 20, 16, W.BLUE); w.ring(c - Z * 6, Z, 38, 38, 20, 9, W.BLUE); w.plate(c + Z * 12 + UP * 32, Z, UP, (14, 11, 84), RUBY); w.plate(c + Z * 14 + X * 24 - UP * 10, Z, W.unit(X - UP * 0.4), (15, 11, 60), RUBY); w.part = "door of the church"; c = np.array([0, -250.0, 520.0])
    for x in range(-2, 3):
        w.plate(c + X * 38 * x, Z, UP, (35, 24, 190 - 14 * x * x), RUBY)
    for q in range(9):
        b = math.pi * q / 8; w.plate(c + np.array([112 * math.cos(b), 80 + 78 * math.sin(b), 6]), Z, np.array([-math.sin(b), math.cos(b), 0]), (30, 34, 42), GOLD)
    w.part = "stone of the tower"; r = np.random.default_rng(44); N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); m = np.abs(d); k = (m[0] ** 5 + (m[1] * 0.98) ** 5 + m[2] ** 5) ** (-0.2); p = d * 486 * (0.45 + 0.55 * k)
        n = W.unit(np.sign(d) * m ** 4); w.plate(p, W.unit(n + 0.05 * r.normal(size=3)), W.unit(np.cross(n, UP + 0.02 * X) + 0.001 * Z), (50, 32, 62), W.BLUE if r.random() < 0.72 else JADE)
    w.part = "roof of the tower"
    for m in range(5):
        h = 545 + 48 * m; e = 330 - 62 * m
        for q in range(4):
            n = (X, Z, -X, -Z)[q]; s = (Z, X, Z, X)[q]; K = max(1, int(2 * e / 74))
            for j in range(K):
                w.plate(n * e + s * (-e + 2 * e * (j + 0.5) / K) + UP * h, W.unit(n + UP * 1.1), s, (66, 18, 2 * e / K - 4), RUBY if (m + j) % 2 else GOLD)
    w.part = "bell"; c = np.array([360.0, 330.0, 470.0]); g = W.unit(np.array([0.35, 1.0, 0.1]))
    for m, R in enumerate((84, 66, 58, 52, 34)):
        w.ring(c + g * 30 * m, g, R, 28, 17, max(9, int(R / 5)), GOLD)
    orb(w, c - g * 34, 24, 12, RUBY, 10); w.part = "man on the bell rope"; w.rod([c - g * 40, np.array([470.0, 120.0, 540.0]), np.array([505.0, -120.0, 580.0])], 12, 12, 44, W.BLUE, normal=Z); folk(w, np.array([520.0, -330.0, 600.0]), W.unit(np.array([-0.3, 0, 1.0])), GOLD, 1.75, RUBY)


def wide(z):
    return 850 - 0.00020 * (z - 200) ** 2


def boot(w):
    w.part = "wall of the boot"
    for e in (-1, 1):
        for k in range(9):
            z = 640.0 - 118 * k
            for m in range(8):
                b = -0.62 + 0.235 * m; o = np.array([math.cos(b) * e, math.sin(b), 0]); p = np.array([o[0] * wide(z), o[1] * 800 , z])
                if np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(np.array([o[0], o[1] * 0.9, 0])), Z, (188, 26, 113), JADE if (m == 7 or m == 3) else RUBY)
        w.part = "row of stitches"
        for k in range(30):
            z = 690 - 33 * k
            for b in (0.18, 0.98):
                o = np.array([math.cos(b) * e, math.sin(b), 0]); p = np.array([o[0] * (wide(z) - 26), o[1] * 774, z])
                if np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(np.array([o[0], o[1], 0])), Z, (10, 9, 24), GOLD)
        w.part = "wall of the boot"
    w.part = "patch"; b = 0.05; c = np.array([-wide(500.0) + 34, -40.0, 470.0])
    for y in range(-1, 2):
        for z in range(-1, 2):
            w.plate(c + np.array([0, 78.0 * y, 78 * z]), W.unit(X + UP * 0.05), Z, (75, 20, 75), GOLD if (y + z) % 2 else W.BLUE)
    w.part = "eyelet"; E = {}
    for e in (-1, 1):
        for k in range(6):
            z = 620.0 - 165 * k; p = np.array([390.0 * e, 762.0, z]); E[e, k] = p; w.ring(p, W.unit(UP - X * 0.45 * e), 34, 20, 18, 12, GOLD)
    w.part = "lace"
    for k in range(5):
        for e in (-1, 1):
            a, b = E[e, k], E[-e, k + 1]; w.rod([a + UP * 24, (a + b) / 2 + UP * (56 + 22 * e), b + UP * 24], 44, 18, 74, W.BLUE, normal=UP)
    w.part = "tongue of the boot"
    for x in range(-3, 4):
        for k in range(4):
            p = np.array([88.0 * x, 660.0 - 0.0007 * (88 * x) ** 2 - 46 * k, -40.0 - 96 * k])
            if np.linalg.norm(p) > 600:
                w.plate(p, W.unit(UP - Z * 0.45), W.unit(Z + UP * 0.45), (83, 20, 100), GOLD if x % 2 else RUBY)
    w.part = "sole"; h = np.array([-330.0, 0, 560.0])
    for x in range(-8, 9):
        for k in range(10):
            p = np.array([100.0 * x, -640.0 + 0.00012 * (100 * x) ** 2, 780.0 - 104 * k])
            if abs(p[0]) > wide(p[2]) - 40 or np.linalg.norm(p) > 1120 or math.hypot(p[0] - h[0], p[2] - h[2]) < 165:
                continue
            w.plate(p, W.unit(UP - X * 0.00024 * p[0]), Z, (95, 34, 99), JADE if (x // 2 + k) % 3 else W.BLUE)
    w.part = "edge of the hole in the sole"
    for q in range(20):
        a = 2 * math.pi * q / 20; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(h - UP * 628 + o * (158 + 14 * (q % 2)), W.unit(UP + o * 0.4), o, (44, 30, 54), RUBY if q % 2 else GOLD)
    w.part = "nail of the sole"
    for x in range(-6, 7, 2):
        for k in range(1, 7, 2):
            p = np.array([100.0 * x + 50, -606.0, 780.0 - 104 * k])
            if math.hypot(p[0] - h[0], p[2] - h[2]) > 190:
                w.plate(p, UP, Z, (30, 18, 30), GOLD)
    w.part = "nail that has come through"; w.rod([np.array([250.0, -620.0, 760.0]), np.array([262.0, -470.0, 756.0]), np.array([290.0, -390.0, 750.0])], 30, 30, 44, W.BLUE, normal=Z, taper=lambda t: 1 - 0.8 * t)


def hand(w):
    w.part = "hand that can not get past the ankle"
    for q in range(4):
        a = np.array([-430.0 + 128 * q * 0.0 - 0, 0, 0]); x = -800.0 + 150 * q; base = np.array([x * 0.86, 690.0 - 24 * (q in (0, 3)), 330.0]); tip = np.array([x * 0.92, 380.0 - 70 * (q in (1, 2)), 640.0 - 10 * q]); mid = (base + tip) / 2 + np.array([0, 60.0, 60])
        P = [base, mid, tip]
        if q == 2:
            w.part = "ring on the hand"; g = W.unit(mid - base); w.ring(base + g * 70, g, 60, 36, 24, 14, RUBY); w.plate(base + g * 70 + Z * 74, Z, X, (44, 30, 44), JADE); w.part = "hand that can not get past the ankle"
        for i in range(2):
            g = W.unit(P[i + 1] - P[i]); L = np.linalg.norm(P[i + 1] - P[i])
            for m in range(4):
                w.ring(P[i] + g * L * (m + 0.5) / 4, g, 45 - 3 * i - 1.5 * m, L / 4 - 3, 22, 12, GOLD)
        orb(w, tip, 39, 22, GOLD, 12); w.plate(tip + np.array([0, -6.0, 40]), W.unit(Z + UP * 0.4), W.unit(tip - mid), (58, 13, 62), W.BLUE)


def goats(w):
    for i, (x, z, e, k) in enumerate(((-600.0, 620.0, 1, 1.0), (-90.0, 800.0, -1, 0.9), (620.0, 480.0, -1, 0.95))):
        w.part = "goat"; c = np.array([x, -500.0, z]); w.plate(c, UP, X, (62 * k, 74 * k, 142 * k), W.BLUE)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + np.array([54.0 * a, -74, 20 * b]) * k, Z, UP, (18 * k, 18 * k, 76 * k), W.BLUE)
        h = c + np.array([100.0 * e, 76, 8]) * k; w.rod([c + np.array([60.0 * e, 20, 0]) * k, h], 42 * k, 40 * k, 40, W.BLUE, normal=Z); w.plate(h + np.array([24.0 * e, 0, 0]) * k, Z, W.unit(X * e - UP * 0.5), (40 * k, 38 * k, 84 * k), JADE); w.plate(h + np.array([46.0 * e, -46, 0]) * k, Z, UP, (16 * k, 14 * k, 44 * k), GOLD)
        for b in (-1, 1):
            w.rod([h + np.array([0, 26.0, 13 * b]) * k, h + np.array([-22.0 * e, 80, 18 * b]) * k, h + np.array([-70.0 * e, 92, 24 * b]) * k], 14 * k, 13 * k, 30, GOLD, normal=Z)
        w.plate(h + np.array([20.0 * e, 12, 22]) * k, Z, X, (13, 9, 13), RUBY); w.plate(c + np.array([-82.0 * e, 36, 0]) * k, Z, W.unit(UP - X * 0.5 * e), (20 * k, 18 * k, 40 * k), W.BLUE); w.part = "bell of a goat"; w.ring(c + np.array([92.0 * e, 8, 24]) * k, UP, 13, 24, 9, 8, GOLD)
    w.part = "pine tree that got in"; c = np.array([420.0, -600.0, 760.0])
    for m in range(4):
        w.ring(c + UP * (70 + 44 * m), UP, 62 - 15 * m, 50, 22, max(7, 14 - 2 * m), JADE)
    w.plate(c + UP * 20, Z, UP, (26, 24, 60), GOLD); w.plate(c + UP * 256, Z, UP, (20, 20, 50), JADE); w.part = "straw"; r = np.random.default_rng(7)
    for q in range(40):
        p = np.array([r.uniform(-640, 640), -590.0 + r.uniform(0, 16), r.uniform(500, 780)]); w.plate(p, UP, W.unit(np.array([r.normal(), 0.1, r.normal()])), (9, 8, 70), GOLD)


def build(w):
    stone(w)
    hand(w)
    goats(w)
    boot(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "clock of the church", "door of the church", "stone of the tower", "roof of the tower", "bell", "man on the bell rope", "wall of the boot", "row of stitches", "patch", "eyelet", "lace", "tongue of the boot", "sole", "edge of the hole in the sole", "nail of the sole", "nail that has come through", "hand that can not get past the ankle", "ring on the hand", "goat", "bell of a goat", "pine tree that got in", "straw")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Tieddown", "cytoplasm": ("Button", "rings"), "sky": "Foothills"}
FLORA = [
    {"species": "Spruce", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.43},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
