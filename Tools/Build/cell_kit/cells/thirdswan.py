"""The Theatre Royal, Bury, in the second act, by the lake, with the full orchestra."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "thirdswan"
SEED = 5563
NAME = "The Third Swan Is a Goose"
DESCRIPTION = "The core is the moon. It is plywood, and it comes down on a rope. There were meant to be six swans, and one of them had a cold. So Madame went out to the stage door in rather a state, and somebody was standing there. She did ask, have you danced before, and there was a honk. It was taken for a yes. And it has to be said that the goose has not put a foot wrong. She has got the neck for it. She came in on the beat, she keeps the line, and when they all go up on their toes she goes up on hers, and they are the only real ones on the stage. The others have been at it since they were four. They are very tired, and their feet hurt. They are doing it beautifully, and they are all looking sideways. It is not the steps. It is that she so obviously means it."
ORIGIN = {
    "maker": "the third swan",
    "today": "who has not put a foot wrong",
    "needs": "a big round moon on a rope with a pale face of rings, six dancers in short stiff skirts with their arms up over their heads and feathers in their hair, one of whom is a goose with a long neck, a gold beak, wide wings and a skirt like the others, heavy stage curtains with gold tassels on both sides, painted trees that stand behind each other, a row of footlights in shells, reeds, a painted lake and boards",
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
GROUND = -580.0


def stage_moon(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "rope of the moon"; w.rod([UP * y for y in (510, 600, 700, 800, 900, 990)], 20, 20, 88, GOLD, normal=Z); w.part = "ring of the moon"
    for R, n, t in ((60.0, 8, GOLD), (134.0, 14, W.BLUE), (210.0, 20, W.BLUE), (286.0, 26, JADE), (358.0, 32, W.BLUE), (424.0, 38, W.BLUE)):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (int(R) % 2)) / n; u = np.array([math.cos(a), math.sin(a), 0]); p = f(u[0] * R, u[1] * R, 484); w.plate(p, W.unit(p), u, (2 * math.pi * R / n - 5, 13, 72), t)
    w.part = "rim of the moon"; w.ring(Z * 20, Z, 502, 90, 30, 40, GOLD); w.part = "back of the moon"
    for m in range(9):
        v = -1.2 + 0.3 * m; R = 474 * math.cos(v); n = max(6, int(2 * math.pi * R / 122))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)])
            if d[2] < -0.1:
                w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (128, 14, 2 * math.pi * R / n - 6), JADE)


def skirt(w, c, k, t):
    w.part = "stiff skirt"
    for m, R in enumerate((44.0, 80.0, 114.0)):
        w.ring(c + UP * (8 - 9 * m) * k, UP, R * k, 11, 33 * k, 10 + 4 * m, W.BLUE if m != 1 else t)


def dancer(w, c, k, t, side):
    """Stands on the toes of one foot at c."""
    f = W.unit(np.array([-c[0] * 0.0004, 0.05, 1.0])); s = W.unit(np.cross(UP, f)); hip = c + UP * 196 * k; w.part = "leg of a dancer"; w.rod([c + UP * 10 * k, c + UP * 60 * k, c + UP * 120 * k, c + UP * 178 * k], 21 * k, 21 * k, 56 * k, W.BLUE, normal=f, taper=lambda t: 0.6 + 0.6 * t); w.plate(c + UP * 8 * k, f, UP, (17 * k, 15, 40 * k), RUBY if t != RUBY else GOLD); e = side; w.rod([hip - UP * 24 * k + s * 24 * e * k, hip - UP * 70 * k + s * 88 * e * k, hip - UP * 122 * k + s * 26 * e * k + f * 16], 21 * k, 20 * k, 56 * k, W.BLUE, normal=f); skirt(w, hip, k, t); w.part = "dancer"
    for m in range(3):
        w.ring(hip + UP * (36 + 30 * m) * k, UP, (30, 34, 38)[m] * k, 28 * k, 13, 10, t)
    h = hip + UP * 166 * k; w.part = "face of a dancer"; g = W.unit(f + s * 0.35 * side)
    for j in (-1, 1):
        w.plate(h + g * 34 * k + s * 13 * j * k + UP * 2, g, UP, (9 * k, 8, 12 * k), RUBY if t != RUBY else JADE)
    w.plate(h + g * 34 * k - UP * 15 * k, g, s, (8 * k, 8, 16 * k), RUBY); orb(w, h, 31 * k, 13, GOLD, 9); w.part = "feather of a dancer"
    for j in (-1, 1):
        w.rod([h + UP * 24 * k + s * 24 * j * k, h + UP * 50 * k + s * 38 * j * k - f * 8, h + UP * 66 * k + s * 24 * j * k - f * 20], 24 * k, 9, 28 * k, W.BLUE, normal=f)
    w.part = "arm of a dancer"
    for j in (-1, 1):
        w.rod([hip + UP * 108 * k + s * 42 * j * k, hip + UP * 176 * k + s * 88 * j * k, hip + UP * 250 * k + s * 82 * j * k, hip + UP * 300 * k + s * 30 * j * k], 17 * k, 16 * k, 44 * k, GOLD, normal=f)


def goose(w, c, k):
    f = W.unit(np.array([-c[0] * 0.0006, 0.05, 1.0])); s = W.unit(np.cross(UP, f)); w.part = "foot of the goose"
    for j in (-1, 1):
        w.rod([c + UP * 14 + s * 26 * j, c + UP * 70 * k + s * 30 * j, c + UP * 124 * k + s * 34 * j], 17, 17, 50, GOLD, normal=f)
        for q in (-1, 0, 1):
            w.plate(c + s * (26 * j + 17 * q) + f * 28 + UP * 6, UP, f + s * 0.4 * q, (12, 11, 46), GOLD)
    skirt(w, c + UP * 180 * k, k * 1.12, RUBY); w.part = "goose"
    for m in range(5):
        w.ring(c + UP * (214 + 31 * m) * k, UP, (62, 72, 70, 56, 36)[m] * k, 29 * k, 17, 13, JADE)
    N = [c + UP * 360 * k, c + UP * 410 * k + s * 26, c + UP * 460 * k + s * 24, c + UP * 508 * k]; w.rod(N, 38 * k, 36 * k, 40 * k, JADE, normal=f); h = c + UP * 540 * k + f * 6; w.part = "beak of the goose"; w.rod([h + f * 34 * k, h + f * 60 * k - UP * 4, h + f * 88 * k - UP * 10], 32 * k, 24 * k, 28 * k, GOLD, normal=UP, taper=lambda t: 1.1 - 0.4 * t); w.part = "eye of the goose"
    for j in (-1, 1):
        w.plate(h + f * 30 * k + s * 22 * j * k + UP * 14 * k, W.unit(f + s * 0.5 * j), UP, (12, 10, 14), RUBY)
    w.part = "goose"; orb(w, h, 36 * k, 14, JADE, 10); w.part = "feather of a dancer"
    for j in (-1, 1):
        w.rod([h + UP * 28 * k + s * 26 * j * k, h + UP * 56 * k + s * 40 * j * k - f * 8, h + UP * 74 * k + s * 26 * j * k - f * 20], 24 * k, 9, 28 * k, W.BLUE, normal=f)
    w.part = "wing of the goose"
    for j in (-1, 1):
        for q in range(6):
            a = 0.55 + 0.17 * q; b = c + UP * (300 - 14 * q) * k + s * 66 * j * k; w.rod([b, b + (s * j * math.cos(1.2 - 0.18 * q) + UP * math.sin(1.35 - 0.25 * q)) * (110 - 6 * q) * k, b + (s * j * math.cos(1.2 - 0.18 * q) + UP * math.sin(1.35 - 0.25 * q)) * (205 - 16 * q) * k + UP * 12], 30 * k, 10, 90 * k, JADE if q % 2 else W.BLUE, normal=f)


def stage(w):
    T = (RUBY, RUBY, RUBY, RUBY); xs = ((-860.0, 200.0), (-650.0, 330.0), (-400.0, 480.0), (400.0, 480.0), (650.0, 330.0), (860.0, 200.0)); goose(w, np.array([400.0, GROUND + 14, 480.0]), 1.08)
    for q, (x, z) in enumerate(xs):
        if x != 400.0:
            dancer(w, np.array([x, GROUND + (16 if z < 600 else 14), z]), 1.26, T[q % 4], 1 if q % 2 else -1)
    w.part = "footlight"
    for q in range(13):
        x = -540.0 + 90 * q; c = np.array([x, GROUND + 4, 690.0 - 0.00022 * x * x])
        if np.linalg.norm(c) < 1040:
            w.plate(c + UP * 12, Z, UP, (54, 12, 40), GOLD); w.plate(c + UP * 12 - Z * 22, UP, X, (22, 26, 26), W.BLUE)
    for e in (-1, 1):
        w.part = "stage curtain"
        for q in range(7):
            x = (690.0 + 40 * q) * e; zz = 560.0 - 20 * (q % 2); H = math.sqrt(max(1, 1055 ** 2 - x * x - zz * zz))
            if H < 160:
                continue
            for y in np.arange(-H + 50, H - 30, 96.0):
                pinch = 34 * math.exp(-((y + 120) / 120) ** 2) * q / 3; w.plate(np.array([x + pinch * e, y, zz]), W.unit(Z + X * (0.5 if q % 2 else -0.5)), UP, (45, 22, 92), RUBY if q % 3 else GOLD)
        w.part = "painted tree"
        for q in range(4):
            z = 120.0 - 200 * q; x = (640.0 - 0 * q) * e
            if np.hypot(x, z) > 960:
                continue
            w.rod([np.array([x + 24 * math.sin(y * 0.01 + q) * e, y, z]) for y in np.arange(-440, 380, 80.0)], 74, 16, 78, RUBY, normal=Z, taper=lambda t: 1.15 - 0.5 * t)
            for m in range(5):
                a = 0.3 + 0.55 * m; c = np.array([x, 420.0, z]); p = c + np.array([math.cos(a) * 150, math.sin(a) * 90, 0])
                if np.linalg.norm(p) < 1010:
                    w.ring(p, Z, 50, 14, 48, 10, JADE)
    w.part = "reed"; r = np.random.default_rng(9)
    for q in range(26):
        x = (-1 if q % 2 else 1) * (300 + 440 * r.random()); z = 40.0 + 120 * r.random(); H = 90 + 90 * r.random(); b = np.array([x, GROUND + 14, z]); w.rod([b, b + UP * H * 0.5 + X * 6, b + UP * H + X * 20], 8, 8, H * 0.46, JADE, normal=Z); w.plate(b + UP * (H + 24) + X * 24, Z, UP, (15, 15, 44), GOLD)
    w.part = "painted lake"
    for m in range(4):
        for q in range(14):
            p = np.array([-760.0 + 117 * q, GROUND + 24 + 52 * m + 12 * math.sin(q * 1.3 + m), -430.0 - 40 * m])
            if np.linalg.norm(p) < 1040:
                w.plate(p, Z, X, (40, 20, 110), W.BLUE if (q + m) % 2 else JADE)
    w.part = "board of the stage"
    for i in range(-9, 10):
        for j in range(9):
            p = np.array([i * 100.0, GROUND - 12, 720.0 - 142 * j - 70 * (i % 2)])
            if np.linalg.norm(p) < 1055:
                w.plate(p, UP, Z, (95, 16, 137), GOLD if i % 3 == 0 else W.BLUE)


def build(w):
    stage_moon(w)
    stage(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rope of the moon", "ring of the moon", "rim of the moon", "back of the moon", "leg of a dancer", "stiff skirt", "dancer", "face of a dancer", "feather of a dancer", "arm of a dancer", "foot of the goose", "goose", "beak of the goose", "eye of the goose", "wing of the goose", "footlight", "stage curtain", "painted tree", "reed", "painted lake", "board of the stage")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Theatre", "cytoplasm": ("Pirouette", "whorl"), "sky": "Cygnets"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Egret", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
