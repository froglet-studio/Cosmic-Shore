"""The inside of a tobacco pipe, in a shed, in the evening, with the rain on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "pipesmoker"
SEED = 5432
NAME = "It Keeps Going Out"
DESCRIPTION = "He has got a pipe because his grandfather had one, and he does not like it, and he thinks that nobody has noticed. The core is the bit that is alight. It is very small and it is doing its best. He sucks, and it goes orange, and he coughs, and it goes out. There are nineteen matches in here now, all burnt. The bowl is made out of a very old root, and you can see all the rings, going round and round, and it had been in the ground for sixty years, minding its own business. There is a small hole in the wall. That is the way to him. If you go down there you will meet a pipe cleaner coming up. The smoke is trying to be a ring. It has been a sausage twice and a sort of a boot. On the edge there is an earwig with an umbrella, warming the backs of her legs. She has told him that it is a filthy habit. She has not gone in."
ORIGIN = {
    "maker": "her",
    "today": "warming the backs of her legs",
    "needs": "the inside of a wooden bowl with rings in the wood that go round and round, a lump that glows with cracks in it, curls of brown leaf, burnt matches standing about, a hole in the wall with a furry pipe cleaner coming out of it, smoke that is a ring, a sausage and a boot, an earwig with an umbrella on the edge, a big thumb with a lit match, rain, a moustache a long way up, a tin with the lid off, and a crack that somebody mended with a gold band",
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
def ember(w):
    w.part = "crack that glows"; r = np.random.default_rng(3)
    for q in range(9):
        a = 2 * math.pi * q / 9; d = W.unit(np.array([0.25 * math.cos(a), 0.2 + 0.25 * math.sin(a), 1.0]))
        for m in range(7):
            g = np.cross(d, W.unit(np.array([math.cos(a + 1.57), math.sin(a + 1.57), 0]))) * (-1 if q % 2 else -1); g = W.unit(np.array([math.cos(a), math.sin(a), 0]) + r.normal(size=3) * 0.55); g = W.unit(g - d * (g @ d)); e = W.unit(d + g * 0.17); w.plate((d + e) / 2 * 506, W.unit(d + e), g, (22, 26, 84), RUBY if m > 3 else W.BLUE); d = e
    w.part = "lump that is alight"; N = 330
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * (478 + r.uniform(0, 12)), W.unit(d + 0.10 * r.normal(size=3)), W.unit(np.cross(d, r.normal(size=3))), (74, 24, 74), GOLD if d[1] + 0.35 * r.normal() > -0.45 else JADE)


def bowl(w):
    w.part = "old root with rings in it"
    for k in range(9):
        z = 660.0 - 118 * k; n = 30; R0 = 860.0
        for q in range(n):
            b = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * (R0 + 14 * math.sin(3 * b + k)) + Z * z
            if np.linalg.norm(p) > 1105 or math.hypot(p[0] + 800, p[2] - 150) < 190 and abs(p[1] + 180) < 170:
                continue
            wave = math.sin(3 * b + 0.8 * math.sin(2 * b) + k * 0.85); w.plate(p, o, W.unit(np.array([-o[1], o[0], 0]) + Z * 0.34 * math.cos(3 * b + k)), (112, 30, 2 * math.pi * R0 / n - 4), RUBY if wave > 0.45 else GOLD if wave > -0.35 else W.BLUE)
    w.part = "knot in the wood"
    for x, y, z in ((800.0, 150.0, 420.0), (-640.0, 540.0, 360.0), (560.0, -600.0, 330.0)):
        o = W.unit(np.array([x, y, 0]))
        for m in range(4):
            w.ring(o * 822 + Z * z, o, 26 + 32 * m, 17, 12, 9 + 5 * m, RUBY if m % 2 else JADE)
    w.part = "gold band where it was mended"
    for q in range(38):
        b = 2 * math.pi * q / 38; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(o * 825 + Z * 700, o, np.array([-o[1], o[0], 0]), (46, 26, 132), GOLD)
    w.part = "hole that goes to him"; c = np.array([-800.0, -180.0, 150.0]); w.ring(c, X, 142, 44, 34, 20, JADE); w.ring(c - X * 60, X, 118, 44, 26, 17, RUBY); w.part = "pipe cleaner"; P = W.resample(np.array([[-860.0, -180, 150], [-720.0, -170, 200], [-600.0, -250, 330], [-590.0, -130, 440], [-680.0, -50, 520]]), 30.0); r = np.random.default_rng(4); w.rod(P, 14, 14, 30, W.BLUE, normal=Z)
    for p in P[2:]:
        for q in range(5):
            d = W.unit(r.normal(size=3)); w.plate(p + d * 32, W.unit(np.cross(d, X + 0.1 * Z)), d, (9, 6, 42), W.BLUE)
    w.part = "curl of brown leaf"
    for q in range(64):
        a = 2 * math.pi * r.random(); R = r.uniform(470, 780); p = np.array([R * math.cos(a), -560 + r.uniform(-90, 90) + 0.00042 * (R * math.cos(a)) ** 2, 260 + R * 0.62 * math.sin(a)])
        if not 540 < np.linalg.norm(p) < 1010 or (-380 < p[0] < 120 and p[2] > 330):
            continue
        f = W.unit(r.normal(size=3)); s = W.unit(np.cross(f, r.normal(size=3))); u = np.cross(f, s); T = (JADE, RUBY, JADE, GOLD)[q % 4]; k = r.uniform(26, 44)
        for m in range(6):
            t = 0.9 * m; w.plate(p + (s * math.cos(t) + u * math.sin(t)) * k * (1 - 0.09 * m) + f * 7 * m, W.unit(s * math.cos(t) + u * math.sin(t)), -s * math.sin(t) + u * math.cos(t), (24, 8, k * 0.86), T)


def match(w, a, b, lit=False):
    w.part = "match"; a, b = np.array(a), np.array(b); g = W.unit(b - a); P = [a + (b - a) * t + UP * 12 * math.sin(3 * t) for t in np.linspace(0, 1, 6)]; w.rod(P, 20, 20, 50, W.BLUE if lit else JADE, normal=Z); w.part = "match head"; orb(w, b + g * 22, 25, 12, RUBY, 12)


def others(w):
    r = np.random.default_rng(19)
    for q in range(19):
        a = 3.35 + 2.75 * q / 18; R = 700 + 40 * (q % 3); p = np.array([R * math.cos(a), R * math.sin(a) * 0.92, 470 + 70 * (q % 4)]); g = W.unit(np.array([-math.cos(a) * 0.4 + r.uniform(-0.6, 0.6), 1.0, r.uniform(-0.4, 0.4)]))
        if np.linalg.norm(p) < 1010 and not -380 < p[0] < 130:
            match(w, p - g * 60, p + g * 90)
    w.part = "smoke that is a ring"; w.ring(np.array([-290.0, 610.0, 420.0]), W.unit(Z + UP * 0.4), 128, 48, 44, 20, W.BLUE); w.ring(np.array([-290.0, 610.0, 440.0]), W.unit(Z + UP * 0.4), 98, 30, 20, 16, JADE)
    w.part = "smoke that is a sausage"; w.rod([np.array([60.0, 640.0, 480.0]), np.array([150.0, 600.0, 490.0]), np.array([240.0, 612.0, 490.0]), np.array([320.0, 668.0, 470.0])], 74, 60, 40, W.BLUE, normal=Z, taper=lambda t: 0.55 + 1.6 * t * (1 - t))
    w.part = "smoke that is a boot"; c = np.array([560.0, 500.0, 500.0])
    for m in range(5):
        w.ring(c + UP * (30 + 32 * m), UP, 40 + 3 * m, 29, 14, 12, W.BLUE)
    w.rod([c + np.array([30.0, 0, 0]), c + np.array([-110.0, -14, 30])], 64, 52, 36, W.BLUE, normal=UP)
    w.part = "earwig"; c = np.array([-170.0, -520.0, 660.0]); g = W.unit(np.array([1.0, 0.22, 0]))
    for m in range(7):
        w.ring(c + g * (32.0 * m - 90), g, 22 + 5 * math.sin(0.5 * m + 0.4), 28, 14, 11, RUBY if m % 2 else GOLD)
    h = c + g * 146; orb(w, h, 32, 18, GOLD, 12)
    for e in (-1, 1):
        w.rod([h + g * 26, h + g * 60 + UP * 60 + Z * 20 * e, h + g * 120 + UP * 80 + Z * 40 * e], 6, 6, 30, RUBY, normal=Z); w.rod([c - g * 108, c - g * 150 + Z * 14 + UP * 32 * e, c - g * 196 + UP * 6 * e], 14, 12, 30, RUBY, normal=Z)
        w.ring(h + np.array([8.0 * e + 6, 6, 32]), Z, 9, 9, 8, 7, W.BLUE)
        for m in range(3):
            q = c + g * (62.0 - 44 * m); w.rod([q - UP * 18, q - UP * 44 + Z * 40 * e + X * 12, q - UP * 82 + Z * 50 * e], 8, 8, 26, GOLD, normal=Z)
    w.part = "umbrella"; b = c + np.array([110.0, 40, 40]); w.rod([b, b + UP * 170 - X * 20], 9, 9, 40, W.BLUE, normal=Z); t = b + UP * 176 - X * 20
    for q in range(10):
        a = 2 * math.pi * q / 10; o = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(3):
            w.plate(t + o * (28 + 38 * m) - UP * (4 + 9 * m * m), W.unit(UP + o * (0.2 + 0.32 * m)), W.unit(o - UP * (0.2 + 0.32 * m)), (2 * math.pi * (28 + 38 * m) / 10 - 3, 8, 38), JADE if q % 2 else RUBY)
    w.part = "thumb with a match"; a = np.array([760.0, 40.0, 640.0]); b = np.array([560.0, -60.0, 690.0]); g = W.unit(b - a); P = W.resample(np.array([a + X * 160 + UP * 50, a, b]), 54.0)
    for i, p in enumerate(P):
        w.ring(p, g, 58 - 1.5 * i, 50, 26, 15, GOLD if i % 2 else W.BLUE)
    w.plate(b + UP * 48 + g * 6, W.unit(UP + Z), g, (58, 14, 66), RUBY); match(w, b + UP * 10 + g * 20, b + np.array([-130.0, 116, 10]), True); w.part = "flame on the match"; f = b + np.array([-156.0, 156, 10])
    for m in range(5):
        w.ring(f + UP * 24 * m, UP, (16, 28, 27, 17, 6)[m], 22, 11, 8, GOLD if m % 2 else RUBY)
    w.part = "tin with the lid off"; c = np.array([440.0, -560.0, 720.0]); w.ring(c, W.unit(UP + Z * 0.5), 88, 48, 14, 20, JADE); w.ring(c - UP * 24, W.unit(UP + Z * 0.5), 48, 12, 62, 12, W.BLUE); c = c + np.array([-190.0, -30, 60]); w.ring(c, W.unit(UP * 0.5 + Z - X * 0.4), 84, 16, 14, 18, RUBY); w.ring(c, W.unit(UP * 0.5 + Z - X * 0.4), 42, 12, 60, 12, GOLD)


def build(w):
    ember(w)
    others(w)
    bowl(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crack that glows", "lump that is alight", "old root with rings in it", "knot in the wood", "gold band where it was mended", "hole that goes to him", "pipe cleaner", "curl of brown leaf", "match", "match head", "smoke that is a ring", "smoke that is a sausage", "smoke that is a boot", "earwig", "umbrella", "thumb with a match", "flame on the match", "tin with the lid off")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Piedpiper", "membrane": "Woodgrain", "cytoplasm": ("Elementary", "streams"), "sky": "Divers"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Earwig", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beaver", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
