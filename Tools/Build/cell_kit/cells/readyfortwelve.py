"""Tibbs and Son, clocks mended, Saddler's Row, at one minute to twelve."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "readyfortwelve"
SEED = 5559
NAME = "Nobody Has Ever Been Ready for Twelve"
DESCRIPTION = "There are fifty one of them. The core is the one from the town hall, which only came in to be oiled. For most of the day they are a sort of rustle. People come in and say, doesn't it get on your nerves, and Mr Tibbs says, what. One o'clock is all right. Six is not very nice. Every one of them was sent here because it was wrong, and he has put them right, one after another, for thirty years, and nobody has ever come back for a single one. He did the last one this morning. So this is the first time that they have all been right at once. He has only just thought of it. He has taken off his glasses, and he has put a finger in each ear, and he has shut his eyes. The cat went and stood in the street at five to. There are eleven cuckoos behind eleven little doors, and every one of them has breathed in."
ORIGIN = {
    "maker": "Mr Tibbs",
    "today": "who has only just thought of it",
    "needs": "a town clock as big as the room with twelve gold marks and two hands at one minute to twelve, two walls of clocks that all say the same, round clocks, cuckoo clocks with pointed roofs and pine cones, tall clocks with pendulums and alarm clocks with two bells, a clock mender with shut eyes and a finger in each ear, a bench with cogs and a spring and a wooden floor",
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


def town_clock(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "hand of the town clock"
    for a, L, b in ((0.0, 5, 50), (0.075, 7, 34)):
        u = np.array([math.sin(a), math.cos(a), 0]); w.rod([f(u[0] * R, u[1] * R, 524 if L == 5 else 548) for R in np.linspace(-60, 48 * L, L + 2)], b, 14, 50, RUBY, normal=Z, taper=lambda t: 1.15 - 0.6 * t)
    w.ring(Z * 520, Z, 26, 60, 22, 9, GOLD); w.part = "mark of the town clock"
    for q in range(12):
        a = 2 * math.pi * q / 12; u = np.array([math.sin(a), math.cos(a), 0]); p = f(u[0] * 368, u[1] * 368, 498); w.plate(p, W.unit(p), u, (46 if q % 3 == 0 else 26, 15, 78), GOLD)
    w.part = "rim of the town clock"; w.ring(Z * 176, Z, 468, 60, 36, 40, JADE); w.ring(Z * 90, Z, 506, 70, 28, 40, GOLD); w.part = "face of the town clock"
    for R, n in ((70.0, 8), (150.0, 14), (232.0, 20), (312.0, 26), (392.0, 32)):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; u = np.array([math.cos(a), math.sin(a), 0]); p = f(u[0] * R, u[1] * R, 482); w.plate(p, W.unit(p), u, (2 * math.pi * R / n - 5, 13, 80), W.BLUE)
    w.part = "back of the town clock"
    for m in range(9):
        v = -1.2 + 0.3 * m; R = 474 * math.cos(v); n = max(6, int(2 * math.pi * R / 122))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)])
            if d[2] < 0.1:
                w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (128, 14, 2 * math.pi * R / n - 6), JADE)


def dial(w, c, n, R, t):
    s = W.unit(np.cross(UP, n)); w.part = "hands"; w.plate(c + n * 17 + UP * R * 0.28, n, UP, (9, 7, R * 0.56), RUBY); w.plate(c + n * 25 + UP * R * 0.36 - s * R * 0.05, n, UP - s * 0.1, (6, 7, R * 0.74), RUBY); w.part = "dial"; w.plate(c + n * 4, n, UP, (R * 1.12, 9, R * 1.12), W.BLUE); w.part = "case of a clock"; w.ring(c + n * 8, n, R * 1.0, 24, R * 0.24, 16, t)


def clock(w, p, n, kind, t):
    s = W.unit(np.cross(UP, n))
    if kind == 0:
        dial(w, p, n, 62, t)
    elif kind == 1:
        dial(w, p, n, 38, GOLD if t != GOLD else JADE); w.part = "cuckoo clock"
        for j in (-1, 1):
            w.plate(p + s * 52 * j - UP * 6, n, UP, (30, 30, 104), t); w.plate(p + s * 36 * j + UP * 92 + n * 16, W.unit(UP + s * 0.9 * j), n, (100, 13, 62), RUBY if t != RUBY else GOLD)
        w.plate(p + UP * 64, n, s, (32, 26, 70), t); w.part = "little door"
        w.plate(p + UP * 66 + n * 20, n, UP, (26, 8, 26), GOLD if t != GOLD else W.BLUE); w.part = "pine cone"
        for j in (-1, 1):
            w.rod([p + s * 24 * j - UP * 62, p + s * 24 * j - UP * (104 + 22 * j)], 6, 6, 36, W.BLUE, normal=n); w.plate(p + s * 24 * j - UP * (124 + 22 * j), n, UP, (17, 16, 38), GOLD)
    else:
        dial(w, p, n, 44, t); w.part = "alarm bell"
        for j in (-1, 1):
            w.ring(p + s * 34 * j + UP * 60 + n * 6, UP + s * 0.6 * j, 17, 20, 12, 8, GOLD if t != GOLD else RUBY); w.plate(p + s * 30 * j - UP * 58, n, UP + s * 0.5 * j, (12, 14, 26), GOLD if t != GOLD else RUBY)


def shop(w):
    T = (JADE, RUBY, GOLD, RUBY, JADE)
    for e in (-1, 1):
        n = W.unit(np.array([-1.0 * e, 0, 0.42]))
        for q in range(8):
            z = 580.0 - 158 * q
            for m in range(4):
                p = np.array([(740.0 + 10 * m) * e, -40.0 + 188 * m, z + 30 * (m % 2)])
                if np.linalg.norm(p) < 985:
                    clock(w, p, n, (q + 2 * m + (e > 0)) % 3, T[(q * 2 + m + (e > 0)) % 5])
            c = np.array([745.0 * e, 0, z])
            if q % 2 == 0 and np.linalg.norm(c) < 960:
                c = c + UP * -250; dial(w, c, n, 46, GOLD); s = W.unit(np.cross(UP, n)); w.part = "tall clock"
                for j in (-1, 1):
                    w.plate(c + s * 62 * j, n, UP, (26, 40, 124), RUBY if q % 4 else JADE); w.plate(c + s * 40 * j - UP * 188, n, UP, (24, 34, 230), RUBY if q % 4 else JADE)
                w.plate(c + UP * 76, n, s, (28, 50, 152), GOLD); w.plate(c - UP * 322, n, s, (36, 56, 152), GOLD); w.part = "pendulum"; w.plate(c - UP * 150, n, UP, (8, 9, 140), GOLD); w.ring(c - UP * 240, n, 13, 12, 22, 9, GOLD)
        w.part = "wall of the shop"
        for q in range(10):
            for m in range(9):
                p = np.array([824.0 * e, GROUND + 60 + 118 * m, 560.0 - 120 * q])
                if np.linalg.norm(p) < 1062:
                    w.plate(p, X, UP, (114, 14, 112), W.BLUE if m % 2 else JADE)
    w.part = "shut eye of Mr Tibbs"; h = np.array([-330.0, -190.0, 640.0]); f = W.unit(np.array([0.3, 0.2, 0.9])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.rod([h + f * 64 + s * (24 * e + k) + u * (10 - 0.022 * k * k) for k in (-15.0, 0.0, 15.0)], 10, 10, 17, RUBY, normal=f)
    w.rod([h + f * 64 + s * k - u * (28 - 0.02 * abs(k)) + u * 5 * math.sin(k * 0.3) for k in (-22.0, -8.0, 8.0, 22.0)], 10, 10, 15, RUBY, normal=f); w.part = "nose of Mr Tibbs"; w.plate(h + f * 70 - u * 8, f, u, (17, 20, 26), GOLD); w.part = "head of Mr Tibbs"; orb(w, h, 56, 24, GOLD, 11); w.part = "hair of Mr Tibbs"
    for e in (-1, 1):
        for q in range(4):
            w.plate(h + s * 60 * e + UP * (34 - 6 * q) - f * (6 + 14 * q), s * e, UP + s * 0.7 * e, (22, 16, 34), W.BLUE)
    w.part = "arm of Mr Tibbs"
    for e in (-1, 1):
        w.rod([h - UP * 84 + s * 62 * e, h - UP * 96 + s * 124 * e + f * 14, h - UP * 40 + s * 142 * e + f * 20, h - UP * 6 + s * 104 * e + f * 14], 28, 26, 44, JADE, normal=f); w.plate(h - UP * 2 + s * 78 * e + f * 12, f, s, (12, 14, 40), GOLD)
    w.part = "waistcoat of Mr Tibbs"
    for m in range(5):
        w.ring(h - UP * (84 + 40 * m), UP, (48, 58, 64, 66, 64)[m], 37, 16, 13, RUBY if m < 4 else W.BLUE)
    w.part = "cog on the bench"
    for q, (x, z, R, t) in enumerate(((200.0, 700.0, 44, GOLD), (320.0, 660.0, 34, JADE), (400.0, 700.0, 26, GOLD))):
        c = np.array([x, -352.0 + 0 * q, z]); a = W.unit(np.array([-0.1, 0.8, 0.5])); w.ring(c, a, R, 13, 15, 12, t); b0 = W.unit(np.cross(a, X)); b1 = np.cross(a, b0)
        for k in range(10):
            g = 2 * math.pi * k / 10; o = b0 * math.cos(g) + b1 * math.sin(g); w.plate(c + o * (R + 15), a, o, (13, 12, 15), t)
    w.part = "spring on the bench"; w.rod([np.array([480.0 + 26 * math.cos(a) * (1 - a / 26), -376 + 5 * a, 640.0 + 26 * math.sin(a) * (1 - a / 26)]) for a in np.arange(0, 17, 0.7)], 7, 7, 17, W.BLUE, normal=UP); w.part = "bench"
    for q in range(6):
        w.plate(np.array([170.0 + 74 * q, -400.0, 670.0]), UP, X, (130, 22, 70), W.BLUE if q % 2 else RUBY)
    for q in (175.0, 535.0):
        w.plate(np.array([q, -494.0, 670.0]), X, UP, (110, 24, 156), GOLD)
    w.part = "floor of the shop"
    for i in range(-8, 9):
        for j in range(10):
            p = np.array([i * 92.0, GROUND, 720.0 - 152 * j - 70 * (i % 2)])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, Z, (86, 14, 146), RUBY if i % 3 == 0 else W.BLUE)


def build(w):
    town_clock(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand of the town clock", "mark of the town clock", "rim of the town clock", "face of the town clock", "back of the town clock", "hands", "dial", "case of a clock", "cuckoo clock", "little door", "pine cone", "alarm bell", "tall clock", "pendulum", "wall of the shop", "shut eye of Mr Tibbs", "nose of Mr Tibbs", "head of Mr Tibbs", "hair of Mr Tibbs", "arm of Mr Tibbs", "waistcoat of Mr Tibbs", "cog on the bench", "spring on the bench", "bench", "floor of the shop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Runningout", "cytoplasm": ("Tenpastten", "rings"), "sky": "Pencil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Cicada", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
