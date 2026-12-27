"""The inside of a doughnut machine, at five in the morning, at the back of a shop."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "onlythehole"
SEED = 5506
NAME = "Nobody Asks What Happens to the Middle"
DESCRIPTION = "It makes four hundred an hour, and every one of them has got a hole in it, and nobody asks. The core is a middle. It was the first one out this morning. It has been rolling about in here for an hour, and it has picked up the sugar, and the pink stuff, and quite a lot of the hundreds and thousands, and it has got bigger. It has seen how they do it. They come down the chute, and they float along, and halfway down the river there is a paddle that turns them over, and they all go wheee. There is a mouse on the third one from the left. She does this every morning. She has got a towel. Round the back of the machine there are eleven thousand other middles in a bucket, and they have been talking. They would like a word about the name. They say that a doughnut is mostly a middle that has had something put round it, and that it is time somebody was told."
ORIGIN = {
    "maker": "the mouse",
    "today": "who has got a towel",
    "needs": "a very big round ball of dough with icing that drips and hundreds and thousands all over it, doughnuts in rows on both sides that go away from you with icing in three colours, a river of hot oil with waves and bubbles, a chute with a ring cutter, a paddle wheel, a mouse in a doughnut like a rubber ring with a towel, a bucket of small middles with eyes, sugar that falls like snow, an icing bag with a nozzle, a rolling pin, a sleeping baker in a tall hat, a clock at five, and a sign that says HOT",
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
def middle(w):
    r = np.random.default_rng(12); drip = lambda a: 0.06; w.part = "hundreds and thousands"
    for i in range(120):
        v = r.uniform(0.12, 0.99); a = r.uniform(0, 2 * math.pi); q = math.sqrt(1 - v * v); d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if math.asin(v) > drip(a) + 0.14:
            w.plate(d * 531, d, W.unit(np.cross(d, r.normal(size=3))), (13, 13, 40), (JADE, W.BLUE, GOLD)[i % 3])
    w.part = "icing that drips"
    for q in range(17):
        a = 2 * math.pi * q / 17; L = (0.34, 0.14, 0.48, 0.22, 0.40)[q % 5]; P = [np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]) * 512 for b in np.linspace(0.0, -L, 2 + int(L * 9))]; o = W.unit(P[0]); w.rod(P, 96, 30, 60, RUBY, normal=o); w.ring(P[-1] - UP * 22, W.unit(P[-1]), 27, 30, 52, 11, RUBY)
    for m in range(12):
        b = -0.36 + 0.158 * m; R = 505 * math.cos(b); n = max(5, int(2 * math.pi * R / 74))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if b > drip(a):
                w.plate(d * 507, d, np.array([-math.sin(a), 0, math.cos(a)]), (74, 21, 2 * math.pi * R / n - 4), RUBY)
    w.part = "sugar on the dough"
    for i in range(80):
        v = r.uniform(-0.95, 0.0); a = r.uniform(0, 2 * math.pi); q = math.sqrt(1 - v * v); d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if math.asin(v) < drip(a) - 0.12:
            w.plate(d * 497, d, W.unit(np.cross(d, r.normal(size=3))), (11, 10, 13), W.BLUE)
    w.part = "ball of dough"
    for m in range(9):
        b = -1.30 + 0.16 * m; R = 480 * math.cos(b); n = max(6, int(2 * math.pi * R / 90))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if b < drip(a) + 0.03:
                w.plate(d * 478, d, np.array([-math.sin(a), 0, math.cos(a)]), (74, 18, 2 * math.pi * R / n - 5), GOLD)


def nut(w, c, g, R, T, seed, icing=True):
    g = W.unit(g); s = W.unit(np.cross(g, Z if abs(g[2]) < 0.8 else UP)); u = np.cross(g, s); r = np.random.default_rng(seed); n = 13
    if icing:
        w.part = "sprinkle on a doughnut"
        for q in range(9):
            a = r.uniform(0, 6.28); o = s * math.cos(a) + u * math.sin(a); x = r.uniform(0.86, 1.16); w.plate(c + o * R * x + g * R * 0.51, g, W.unit(s * r.normal() + u * r.normal()), (6, 8, 17), (W.BLUE, JADE if T != JADE else GOLD)[q % 2])
        w.part = "icing on a doughnut"; w.ring(c + g * R * 0.40, g, R, R * 0.13, R * 0.44, n, T)
        for e in (-1, 1):
            w.ring(c + g * R * 0.27, g, R * (1 + 0.335 * e), R * 0.17, R * 0.15, n, T)
    w.part = "doughnut"; w.ring(c - g * R * 0.02, g, R * 1.40, R * 0.34, R * 0.16, n, GOLD if T != GOLD else JADE); w.ring(c - g * R * 0.02, g, R * 0.56, R * 0.34, R * 0.16, 9, GOLD if T != GOLD else JADE); w.ring(c - g * R * 0.32, g, R, R * 0.14, R * 0.62, n, GOLD if T != GOLD else JADE)


def river(w):
    k = 0
    for e in (-1, 1):
        for lv, (x, y) in enumerate(((660.0, -400.0), (800.0, -110.0), (800.0, 200.0))):
            for q in range(6):
                z = 520.0 - 215 * q - 60 * lv; p = np.array([x * e, y + 14 * math.sin(k * 1.7), z])
                if 660 < np.linalg.norm(p) < 1010 and not (lv == 2 and q == 0):
                    nut(w, p, UP * 0.9 + X * (-0.45 * e * (1 + lv * 0.6)) + Z * (0.35 + 0.2 * math.sin(k)), 78.0, (RUBY, W.BLUE, GOLD)[k % 3], k)
                k += 1
    w.part = "wave of hot oil"
    for m in range(-7, 7):
        for q in range(11):
            x = 150.0 * q - 750; z = 96.0 * m + 30 * (q % 2); y = -632 + 22 * math.sin(0.9 * m + 0.8 * q); p = np.array([x, y, z])
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(UP + Z * 0.25 * math.cos(0.9 * m + 0.8 * q)), X, (74, 11, 140), W.BLUE if (m + q) % 3 else JADE)
    w.part = "bubble"; r = np.random.default_rng(5)
    for q in range(22):
        p = np.array([r.uniform(-560, 560), r.uniform(-590, -500), r.uniform(-300, 700)])
        if 610 < np.linalg.norm(p) < 1100:
            w.ring(p, W.unit(Z + UP * 0.4), r.uniform(12, 24), 9, 7, 9, W.BLUE)


def works(w):
    w.part = "mouse with a towel"; c = np.array([10.0, -430.0, 730.0]); nut(w, c, UP + Z * 0.8, 84.0, W.BLUE, 91); h = c + np.array([0, 90.0, 20]); w.part = "eye of the mouse"
    for e in (-1, 1):
        w.ring(h + np.array([17.0 * e, 10, 38]), Z, 6, 9, 11, 7, RUBY)
    w.ring(h + np.array([0, -6.0, 46]), Z, 5, 12, 11, 7, RUBY); w.part = "mouse with a towel"
    for e in (-1, 1):
        w.ring(h + np.array([36.0 * e, 38, 0]), Z, 24, 11, 10, 11, JADE); w.ring(h + np.array([36.0 * e, 38, 0]), Z, 10, 9, 13, 8, RUBY); w.rod([h + np.array([28.0 * e, -34, 0]), h + np.array([70.0 * e, -4, 14]), h + np.array([96.0 * e, 36, 14])], 13, 13, 24, JADE, normal=Z)
    orb(w, h, np.array([36, 33, 34]), 18, JADE, 9); w.ring(h - UP * 40, UP, 27, 16, 13, 9, GOLD); w.part = "paddle wheel"; c = np.array([-660.0, 400.0, 560.0]); g = W.unit(np.array([0.45, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.ring(c, g, 26, 60, 16, 10, GOLD)
    for q in range(8):
        a = 2 * math.pi * q / 8; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 84, g, o, (13, 14, 82), JADE); w.plate(c + o * 148, W.unit(np.cross(o, g)), g, (56, 13, 96), RUBY)
    w.part = "ring cutter on the chute"; c = np.array([0, 700.0, 330.0]); d = W.unit(np.array([0, -1.0, 0.45]))
    for m in range(4):
        w.ring(c - d * (62 * m - 30), d, 122 + 5 * m, 56, 18, 18, JADE if m % 2 else W.BLUE)
    w.ring(c + d * 24, d, 44, 40, 14, 12, GOLD); nut(w, c + d * 110, -d, 70.0, GOLD, 5, False); w.part = "icing bag"; c = np.array([330.0, 640.0, 520.0]); d = W.unit(np.array([-0.35, -1.0, 0.1]))
    for m in range(5):
        w.ring(c - d * (42 * m - 40), d, 26 + 16 * m - 6 * (m == 4), 38, 14, 12, RUBY if m % 2 else W.BLUE)
    w.ring(c + d * 72, d, 14, 34, 12, 8, GOLD); w.rod([c + d * 92, c + d * 134 + X * 10, c + d * 170 - X * 6], 17, 16, 20, RUBY, normal=Z)


def shop(w):
    w.part = "letters on the sign"; c = np.array([690.0, 440.0, 540.0]); g = W.unit(np.array([-0.45, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "HOT", c + g * 16, g, u, 9.5, 11, GOLD); w.part = "sign"; w.plate(c, g, s, (118, 10, 240), W.BLUE); w.ring(c - g * 2, g, 150, 10, 12, 26, RUBY); w.part = "middle with eyes"; c = np.array([-480.0, -440.0, 690.0])
    for x, y, z in ((-44.0, 74.0, 20.0), (10.0, 84.0, 34.0), (56.0, 70.0, 14.0), (-16.0, 126.0, 6.0), (34.0, 122.0, 0.0)):
        p = c + np.array([x, y, z])
        for e in (-1, 1):
            w.ring(p + np.array([9.0 * e, 5, 26]), Z, 4, 8, 8, 6, RUBY)
        orb(w, p, 23, 11, GOLD, 8)
    w.part = "bucket"
    for m in range(3):
        w.ring(c + UP * (38 * m - 46), UP, 58 + 9 * m, 35, 13, 13, JADE if m != 1 else W.BLUE)
    w.rod([c + np.array([-84.0, 50, 0]), c + np.array([-70.0, 140, -40]), c + np.array([0, 186.0, -50]), c + np.array([70.0, 140, -40]), c + np.array([84.0, 50, 0])], 9, 9, 40, W.BLUE, normal=Z); w.part = "closed eye of the baker"; h = np.array([-640.0, 90.0, 640.0]); f = W.unit(np.array([0.4, 0, 1.0])); s = W.unit(np.cross(UP, f)); s = W.unit(s + UP * 0.25); s = W.unit(s - f * np.dot(s, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.rod([h + (s * (0.40 * e + 0.17 * t) + u * (0.12 - 0.09 * (1 - t * t)) + f * 1.02) * 76 for t in (-1.0, 0.0, 1.0)], 11, 11, 18, RUBY, normal=f)
    w.ring(h + (f * 1.06 - u * 0.42) * 76, f, 10, 11, 11, 8, RUBY); w.part = "baker"; orb(w, h + f * 82 - u * 6, 13, 6, RUBY, 9); orb(w, h, 72, 36, GOLD, 12); w.part = "tall hat"
    for m in range(3):
        w.ring(h + u * (72 + 36 * m), u, 52 + 7 * m, 33, 18, 12, W.BLUE)
    orb(w, h + u * 180, np.array([74, 36, 66]), 20, W.BLUE, 13); w.part = "clock at five"; c = np.array([640.0, 130.0, 660.0]); g = W.unit(np.array([-0.35, 0, 1.0])); w.ring(c, g, 66, 19, 16, 17, RUBY); w.plate(c + g * 12 + UP * 22, g, UP, (9, 8, 44), JADE); s = W.unit(np.cross(UP, g)); d = W.unit(-UP * 0.87 - s * 0.5); w.plate(c + g * 12 + d * 16, g, d, (12, 8, 30), JADE); w.ring(c, g, 28, 9, 54, 12, W.BLUE); w.part = "rolling pin"; a, b = np.array([380.0, -400.0, 700.0]), np.array([610.0, -330.0, 640.0]); d = W.unit(b - a)
    for m in range(5):
        w.ring(a + d * 48 * m, d, 28, 45, 17, 10, GOLD)
    for t in (-52.0, 244.0):
        w.ring(a + d * t, d, 11, 40, 11, 7, RUBY)
    w.part = "sugar that falls"; r = np.random.default_rng(7)
    for q in range(90):
        p = np.array([r.uniform(-620, 620), r.uniform(-300, 700), r.uniform(-500, 740)])
        if 600 < np.linalg.norm(p) < 1080:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (10, 9, 11), W.BLUE)


def build(w):
    middle(w)
    works(w)
    shop(w)
    river(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hundreds and thousands", "icing that drips", "sugar on the dough", "ball of dough", "sprinkle on a doughnut", "icing on a doughnut", "doughnut", "wave of hot oil", "bubble", "mouse with a towel", "eye of the mouse", "paddle wheel", "ring cutter on the chute", "icing bag", "letters on the sign", "sign", "middle with eyes", "bucket", "closed eye of the baker", "baker", "tall hat", "clock at five", "rolling pin", "sugar that falls")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Factory", "cytoplasm": ("Elevenses", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
