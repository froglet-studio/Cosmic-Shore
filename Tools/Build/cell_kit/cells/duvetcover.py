"""The inside of a duvet cover, on a bed that is not made yet, at a quarter to eleven at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "duvetcover"
SEED = 5437
NAME = "He Went In to Find the Corner"
DESCRIPTION = "He had both the top corners. He is sure that he had them. He went in after the second one, and he turned round to get the first, and now there is stripe in every direction. The core is the duvet. It has gone into a ball, and he is in the middle of it, with his face out, for the air. That was twenty minutes ago. She has said are you all right in there, and he has said yes. There are five buttons, a long way off, and that is where he lives. He has found a sock. He has found the other glove. He has found a pillowcase that they had said was lost in the move, and it has got a tea towel in it, and the tea towel has got a spoon in it. The cat went in first. The cat has got the good corner. She has watched him go by four times. If he asks her nicely she will tell him which way is up."
ORIGIN = {
    "maker": "the cat",
    "today": "who has got the good corner",
    "needs": "a big ball of quilt all puffed up in squares with a cross of thread in each, a man's face in the middle of it with his hair on end, a tent of cloth with stripes that all run away to one far end, buttons with light coming in between them and an eye looking through, a cat curled up in a corner with one eye open, four corners, a sock, a glove, a pillowcase with a tea towel in it, a spoon, a hot water bottle, a feather or two, a label with washing signs, a hand with a torch, and a map that he has drawn on his arm",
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
def quilt(w):
    F = W.unit(np.array([0.0, 0.10, 1.0])); s = W.unit(np.cross(UP, F)); u = np.cross(F, s); g = lambda a, b: W.unit(F * math.cos(a) * math.cos(b) + s * math.sin(a) * math.cos(b) + u * math.sin(b))
    for e in (-1, 1):
        w.part = "his eye"; d = g(0.17 * e, 0.10); w.ring(d * 512, d, 58, 24, 24, 17, W.BLUE); w.plate(d * 516 + np.array([12.0, 14, 0]), d, UP, (34, 24, 34), RUBY); w.part = "his brow"
        for q in range(4):
            d = g((0.08 + 0.07 * q) * e, 0.27 - 0.045 * q); w.plate(d * 514, d, W.unit(np.cross(u, d) * e - u * 0.5), (22, 20, 38), RUBY)
    w.part = "his nose"; w.plate(g(0, -0.02) * 520, F, u, (50, 50, 84), GOLD); w.part = "his mouth"
    for q in range(12):
        t = 2 * math.pi * q / 12; d = g(0.10 * math.cos(t), -0.225 + 0.055 * math.sin(t)); w.plate(d * 512, d, W.unit(-s * math.sin(t) * 0.10 + u * 0.055 * math.cos(t)), (18, 22, 25), RUBY)
    w.part = "his face"
    for x in range(-6, 7):
        for y in range(-7, 7):
            a, b = 0.068 * x, 0.068 * y
            if (a / 0.42) ** 2 + (b / 0.46) ** 2 < 1:
                d = g(a, b); w.plate(d * 488, d, u, (33, 18, 33), GOLD)
    w.part = "his hair on end"; r = np.random.default_rng(22)
    for q in range(30):
        a = -0.44 + 0.88 * q / 29; d = g(a, 0.40 + 0.06 * math.cos(3 * a)); w.plate(d * 535, W.unit(F), W.unit(u + s * a * 1.6 + 0.3 * r.normal(size=3)), (13, 12, 90), RUBY)
    w.part = "thread in the quilt"; pts = []; N = 118
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d @ F < 0.84:
            pts.append(d)
    for d in pts:
        a = W.unit(np.cross(d, UP + 0.02 * X)); b = np.cross(d, a)
        for m in (1, -1):
            w.plate(d * 548, d, W.unit(a + b * m), (10, 9, 52), GOLD)
    w.part = "puff of the quilt"
    for i, d in enumerate(pts):
        a = W.unit(np.cross(d, UP + 0.02 * X)); b = np.cross(d, a); T = W.BLUE if i % 4 else JADE; w.plate(d * 516, d, a, (62, 44, 62), T)
        for q in range(8):
            t = 2 * math.pi * q / 8 + 0.39; o = a * math.cos(t) + b * math.sin(t); w.plate(d * 496 + o * 55, W.unit(d + o * 0.75), W.unit(np.cross(d, o)), (46, 22, 46), T)


def tent(w):
    w.part = "stripe of the cover"; n = 30
    for q in range(n):
        b = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(b), math.sin(b), 0])
        for k in range(10):
            z = 680.0 - 118 * k; R = 850 + 46 * math.sin(3 * b + 0.011 * z) + 20 * math.sin(7 * b); p = np.array([o[0] * R * 1.08, o[1] * R * 0.90, z])
            if np.linalg.norm(p) < 1112:
                sl = 0.011 * 46 * math.cos(3 * b + 0.011 * z); w.plate(p, W.unit(o - Z * sl), W.unit(Z + o * sl), (2 * math.pi * 850 / n - 8, 20, 116), (RUBY, W.BLUE, JADE, W.BLUE, GOLD, W.BLUE)[q % 6])
    w.part = "button a long way off"
    for q in range(5):
        c = np.array([-430.0 + 215 * q, 690.0 - 0.0005 * (-430.0 + 215 * q) ** 2, 330.0]); f = W.unit(np.array([0, -0.55, 1.0])); w.ring(c, f, 58, 20, 24, 15, GOLD); w.ring(c, f, 28, 14, 26, 9, RUBY)
        if q < 4:
            m = c + np.array([107.0, 6, 0]); w.plate(m, f, W.unit(X), (34, 10, 84), W.BLUE)
    w.part = "eye looking in"; c = np.array([107.0, 600.0, 560.0]); f = W.unit(np.array([-0.05, -0.4, 1.0])); w.ring(c, f, 74, 20, 28, 20, W.BLUE); w.ring(c + f * 4, f, 42, 20, 26, 13, JADE); w.plate(c + f * 6, f, UP, (42, 20, 42), RUBY)


def cat(w):
    w.part = "cat in the good corner"; c = np.array([-570.0, -430.0, 620.0]); f = W.unit(np.array([0.45, 0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(26):
        t = 0.5 + 2 * math.pi * 0.86 * q / 25; o = s * math.cos(t) + u * math.sin(t) * 0.78; R = 52 * (0.55 + 0.6 * math.sin(math.pi * min(1, q / 21)))
        for m in range(6):
            a = 2 * math.pi * m / 6; d = o * math.cos(a) + f * math.sin(a); w.plate(c + o * 108 + d * R, d, W.unit(-s * math.sin(t) + u * math.cos(t) * 0.78), (R * 1.0, 15, 32), RUBY if q % 4 == 0 else GOLD)
    h = c + s * 70 - u * 66 + f * 62; w.part = "one eye open"; w.ring(h + s * 24 + u * 10 + f * 54, f, 17, 12, 16, 9, JADE); w.plate(h - s * 24 + u * 8 + f * 56, f, s, (8, 10, 30), RUBY); w.part = "cat in the good corner"; orb(w, h, 56, 32, GOLD, 13)
    for e in (-1, 1):
        for m in range(3):
            w.plate(h + s * 34 * e + u * (46 + 17 * m), f, s, (16, 14, 40 - 13 * m), RUBY)
        for m in (-1, 0, 1):
            w.plate(h + s * 74 * e - u * (12 - 9 * m) + f * 46, f, W.unit(s * e + u * 0.2 * m), (4, 4, 52), W.BLUE)
    w.plate(h + f * 60 - u * 14, f, s, (12, 10, 18), RUBY)


def finds(w):
    w.part = "hand with a torch"; a = np.array([560.0, -330.0, 640.0]); g = W.unit(np.array([-0.55, 0.75, 0.25])); w.rod([a - g * 260 + X * 60, a - g * 60], 74, 62, 44, W.BLUE, normal=Z); orb(w, a, 58, 26, GOLD, 15)
    for m in range(5):
        w.ring(a + g * (10 + 40 * m), g, 34 if m < 4 else 58, 38, 16, 12, JADE if m % 2 else RUBY)
    for q in range(4):
        w.plate(a + Z * 40 + g * (-36 + 24 * q), Z, W.unit(np.cross(g, Z)), (22, 24, 84), GOLD)
    w.part = "map on his arm"
    for q in range(5):
        p = a - g * (90 + 34 * q) + X * (8 + 9 * q) + Z * 44; w.plate(p + X * 14 * (-1) ** q, Z, W.unit(-g + X * (-1) ** q), (7, 7, 44), RUBY)
    w.part = "sock"; c = np.array([720.0, 330.0, 450.0]); w.rod([c + UP * 120, c, c + np.array([-30.0, -40, 20]), c + np.array([-130.0, -60, 40])], 74, 24, 36, lambda k, n: RUBY if k % 2 else GOLD, normal=Z); w.part = "glove"; c = np.array([-710.0, 300.0, 460.0]); w.plate(c, Z, UP, (96, 24, 100), JADE); w.plate(c - UP * 74, Z, UP, (80, 26, 42), GOLD)
    for q in range(4):
        w.plate(c + np.array([-36.0 + 24 * q, 92 - 7 * abs(q - 1.5), 0]), Z, UP, (21, 20, 80), JADE)
    w.plate(c + np.array([70.0, 8, 0]), Z, W.unit(X + UP), (21, 20, 70), JADE); w.part = "pillowcase with a tea towel in it"; c = np.array([170.0, -560.0, 760.0]); f = W.unit(np.array([0, 0.5, 1.0])); s = X; u = np.cross(f, s)
    for x in range(4):
        for y in range(3):
            w.plate(c + s * (62.0 * x - 93) + u * (56 * y - 56), f, s, (54, 14, 60), W.BLUE if (x + y) % 2 else JADE)
    for x in range(3):
        for y in range(2):
            w.plate(c + s * (124 + 34 * x) + u * (34 * y - 17), f, s, (32, 12, 32), RUBY if (x + y) % 2 else W.BLUE)
    w.part = "spoon"; p = c + s * 232; w.rod([p, p + X * 90 + UP * 30], 13, 11, 46, GOLD, normal=f); w.ring(p + X * 122 + UP * 40, f, 26, 11, 18, 10, GOLD); w.part = "hot water bottle"; c = np.array([-210.0, -580.0, 780.0]); f = W.unit(np.array([0, 0.6, 1.0])); s = W.unit(np.cross(np.array([0.3, 1.0, 0]), f)); u = np.cross(f, s)
    for y in range(5):
        w.plate(c + u * (34 * y - 68), f, s, (32, 34, 122 - 5 * abs(y - 2)), RUBY); w.plate(c + u * (34 * y - 68) + f * 21, f, s, (8, 8, 90), GOLD)
    w.plate(c + u * 106, f, s, (36, 26, 40), RUBY); w.plate(c + u * 136, f, s, (22, 24, 56), W.BLUE); w.part = "label with washing signs"; c = np.array([500.0, 540.0, 560.0]); f = W.unit(np.array([-0.3, -0.3, 1.0])); w.plate(c, f, UP, (96, 9, 210), W.BLUE); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c + u * 62 + f * 9, f, 22, 8, 7, 12, RUBY)
    for m in (1, -1):
        w.plate(c + f * 9, f, W.unit(s + u * m), (7, 7, 52), RUBY)
    w.plate(c - u * 60 + f * 9, f, s, (7, 7, 52), RUBY); w.plate(c - u * 40 + s * 26 + f * 9, f, u, (7, 7, 36), RUBY); w.plate(c - u * 40 - s * 26 + f * 9, f, u, (7, 7, 36), RUBY); w.part = "feather"; r = np.random.default_rng(5)
    for q in range(9):
        p = np.array([r.uniform(-560, 560), r.uniform(-260, 420), r.uniform(640, 780)]); g = W.unit(np.array([r.normal(), r.normal(), 0.2])); s = W.unit(np.cross(Z, g)); w.plate(p, Z, g, (5, 5, 74), W.BLUE)
        for m in range(4):
            for e in (-1, 1):
                w.plate(p + g * (15 * m - 22) + s * e * 11, Z, W.unit(s * e + g), (9, 4, 22), W.BLUE)


def build(w):
    quilt(w)
    cat(w)
    finds(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "his eye", "his brow", "his nose", "his mouth", "his face", "his hair on end", "thread in the quilt", "puff of the quilt", "stripe of the cover", "button a long way off", "eye looking in", "cat in the good corner", "one eye open", "hand with a torch", "map on his arm", "sock", "glove", "pillowcase with a tea towel in it", "spoon", "hot water bottle", "label with washing signs", "feather")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Underthebed", "cytoplasm": ("Bedtime", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
