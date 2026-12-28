"""The sack race on the village green, with thirty yards to go."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "vicarinthelead"
SEED = 5571
NAME = "The Vicar Is in the Lead"
DESCRIPTION = "It is the sack race, and the prize is the cake. The core is the cake. Mrs Pargeter makes it once a year, and it has got three kinds of jam in it, and people have moved to this village because of it. The vicar went off very fast. He has been practising on the stairs. The policeman is second, and he says that he is only trying to keep an eye on the vicar. The baker is third, and wants to know what she does to it. Nobody can say who number four is. He was in the sack already when they came to give them out, and he has got very round ears, and he has not paid his ten pence. He is not really in the race. He is going to the cake. The lady who started them off has just worked that out. She has got a megaphone, but she cannot think how to put it."
ORIGIN = {
    "maker": "number four",
    "today": "who was in the sack already",
    "needs": "a cake with layers, jam, cream, cherries and candles, a vicar with a white collar and a wide hat, a policeman with a helmet, a baker with a tall hat, a bear with round ears, a farmer with a cap, a lady with a bun, sacks tied with a cord, hands that hold the sacks, a lady with a megaphone, strings of flags, a tape between two posts, a tent in stripes, lanes on the grass and a church with a tower",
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


def cake(w):
    w.part = "cherry of the cake"
    for q in range(9):
        a = 2 * math.pi * q / 9; orb(w, np.array([math.cos(a) * 300, 452.0, math.sin(a) * 300]), 34, 11, RUBY, 10)
    w.part = "candle of the cake"
    for q in range(5):
        a = 2 * math.pi * q / 5 + 0.3; c = np.array([math.cos(a) * 130, 500.0, math.sin(a) * 130]); w.rod([c, c + UP * 60, c + UP * 120], 20, 20, 58, W.BLUE if q % 2 else JADE, normal=Z); w.plate(c + UP * 148, Z, UP, (18, 14, 36), GOLD)
    w.part = "layer of the cake"
    for m in range(9):
        v = -1.02 + 0.235 * m; R = 482 * math.cos(v); n = 26 if abs(v) < 0.8 else 16; t = (GOLD, GOLD, RUBY, W.BLUE, GOLD, RUBY, W.BLUE, W.BLUE, W.BLUE)[m]
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 480, d, np.array([-math.sin(a), 0, math.cos(a)]), (106, 16, 2 * math.pi * R / n - 7), t)
    w.part = "cream of the cake"
    for q in range(20):
        a = 2 * math.pi * (q + 0.5) / 20; w.plate(np.array([math.cos(a) * 492, 186.0 - 34 * (q % 2), math.sin(a) * 492]), np.array([math.cos(a), 0.2, math.sin(a)]), UP, (96, 18, 90 + 60 * (q % 2)), W.BLUE)


def racer(w, x, z, y, k, sort, t, lean):
    """Somebody in a sack who is y above the grass, looking at the way in."""
    c = np.array([x, GROUND + 20 + y, z]); h = c + UP * 330 * k + X * lean * 60; f = W.unit(np.array([-x * 0.9, 90.0, 1120 - z])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); fur = GOLD if sort != "bear" else RUBY; w.part = "eye of a racer"
    for e in (-1, 1):
        w.ring(h + (f * 47 + s * 18 * e + u * 8) * k, f, 13 * k, 11, 9, 9, W.BLUE); w.plate(h + (f * 51 + s * 18 * e + u * 8) * k, f, u, (8, 8, 10), RUBY if sort != "bear" else JADE)
    w.part = {"vicar": "vicar", "police": "policeman", "baker": "baker", "bear": "bear in a sack", "farmer": "farmer", "lady": "lady with a bun"}[sort]
    if sort == "bear":
        w.ring(h + f * 56 * k - u * 18 * k, f, 24 * k, 22, 13, 9, W.BLUE); w.plate(h + (f * 70 - u * 10) * k, f, s, (17 * k, 11, 26 * k), JADE)
        for e in (-1, 1):
            w.ring(h + (u * 54 + s * 42 * e) * k, f, 21 * k, 15, 14, 9, fur); w.plate(h + (u * 54 + s * 42 * e) * k, f, u, (19 * k, 9, 19 * k), GOLD)
    else:
        w.plate(h + (f * 49 - u * 21) * k, f, s, (11, 9, 24), RUBY)
    orb(w, h, 46 * k, 19, fur, 10)
    if sort == "vicar":
        w.ring(h + UP * 44 * k, UP, 84 * k, 10, 38, 16, JADE); w.ring(h + UP * 66 * k, UP, 40 * k, 32, 16, 11, JADE); w.ring(h - UP * 54 * k, UP, 44 * k, 17, 13, 13, W.BLUE)
    elif sort == "police":
        for m in range(4):
            w.ring(h + UP * (50 + 27 * m) * k, UP, (56, 52, 40, 20)[m] * k, 25 * k, 14, (14, 13, 10, 6)[m], JADE)
        w.plate(h + (UP * 78 + f * 58) * k, f, UP, (28 * k, 10, 28 * k), GOLD)
    elif sort == "baker":
        for m in range(3):
            w.ring(h + UP * (52 + 34 * m) * k, UP, (46, 52, 66)[m] * k, 31 * k, 15, 13, W.BLUE)
    elif sort == "farmer":
        w.ring(h + UP * 42 * k, UP, 60 * k, 22, 20, 14, JADE); w.plate(h + (UP * 34 + f * 78) * k, UP, s, (36, 9, 70), JADE)
    elif sort == "lady":
        orb(w, h + UP * 74 * k, 30 * k, 11, W.BLUE, 9); w.ring(h + UP * 42 * k, UP, 44 * k, 16, 14, 13, W.BLUE)
    b = h + (c - h) * 0.28; w.ring(b + UP * 14 * k, UP, 52 * k, 34 * k, 15, 13, t); w.part = "hand on the sack"
    for e in (-1, 1):
        g = b - UP * 34 * k + s * 62 * e * k + f * 44 * k; w.rod([b + UP * 20 * k + s * 66 * e * k, b + s * 96 * e * k + f * 14 - UP * 4, g], 22 * k, 20 * k, 40 * k, t, normal=f); w.plate(g + f * 14 * k, f, UP, (26 * k, 18, 28 * k), fur)
    w.part = "cord of a sack"; w.ring(b - UP * 38 * k, UP, 62 * k, 15, 13, 15, GOLD if sort != "bear" else W.BLUE); w.part = "sack"
    for m in range(5):
        q = b + (c - b) * (0.36 + 0.155 * m); w.ring(q + s * 6 * math.sin(m * 2.0), UP, (64, 74, 80, 78, 60)[m] * k, 36 * k, 14, 13, (RUBY if m % 2 else W.BLUE) if sort != "bear" else W.BLUE)
    w.part = "dust under a sack"
    for q in range(5):
        a = 1.25 * q; w.plate(np.array([x + math.cos(a) * 70 * k, GROUND + 24, z + math.sin(a) * 46 * k]), UP, X, (26, 10, 26), GOLD)


def green(w):
    for a in ((10.0, 730.0, 30, 0.78, "vicar", W.BLUE, 0.2), (-330.0, 610.0, 24, 1.0, "police", JADE, -0.3), (345.0, 590.0, 50, 1.05, "bear", RUBY, 0.1), (860.0, 230.0, 10, 1.25, "baker", W.BLUE, 0.3), (-860.0, 230.0, 60, 1.25, "farmer", GOLD, 0.2), (820.0, 490.0, 20, 1.1, "lady", RUBY, -0.2)):
        racer(w, *a)
    h = np.array([-800.0, -170.0, 490.0]); f = W.unit(np.array([0.62, 0, 0.78])); s = W.unit(np.cross(UP, f)); w.part = "lady with a megaphone"
    for e in (-1, 1):
        w.plate(h + f * 56 + s * 18 * e + UP * 8, f, UP, (12, 9, 14), RUBY)
    orb(w, h, 50, 20, GOLD, 10); w.ring(h + UP * 40, UP, 92, 10, 40, 17, RUBY); w.ring(h + UP * 62, UP, 44, 34, 16, 11, RUBY)
    for m in range(7):
        w.ring(h - UP * (72 + 44 * m), UP, 54 + 9 * m, 40, 15, 13, JADE if m % 2 else W.BLUE)
    w.part = "megaphone"; d = W.unit(np.array([0.9, 0.05, 0.3]))
    for m in range(4):
        w.ring(h + f * 46 + d * (60 + 28 * m) - UP * 22, d, 16 + 15 * m, 26, 11, 8 + 2 * m, GOLD if m % 2 else W.BLUE)
    w.part = "string of flags"
    for a, b, c in (((-940, 520, 220), (0, 640, 520), (940, 520, 220)), ((-700, 760, 60), (0, 600, 40), (700, 760, 60)), ((-960, 330, -220), (0, 740, -300), (960, 330, -220))):
        a, b, c = (np.array(v, float) for v in (a, b, c)); P = [a * (1 - v) ** 2 + (2 * b) * v * (1 - v) + c * v * v for v in np.linspace(0, 1, 19)]
        P = [p for p in P if 560 < np.linalg.norm(p) < 1040]
        for q, p in enumerate(P):
            t = (GOLD, RUBY, JADE)[q % 3]; w.plate(p, UP, X, (8, 8, 76), W.BLUE); w.plate(p - UP * 32, Z, UP, (58, 9, 40), t); w.plate(p - UP * 68, Z, UP, (28, 9, 26), t)
    w.part = "tape"; w.rod([np.array([x, -430.0 + 10 * math.sin(x * 0.02), 815.0]) for x in np.linspace(-230, 230, 9)], 9, 16, 56, GOLD, normal=Z)
    for e in (-1, 1):
        w.rod([np.array([250.0 * e, y, 815.0]) for y in (-560, -480, -400)], 16, 16, 76, RUBY, normal=Z)
    w.part = "tent in stripes"
    for e in (-1, 1):
        for j in range(5 if e < 0 else 2):
            z = -30.0 - 120 * j
            for m in range(4):
                p = np.array([820.0 * e, -510 + 122.0 * m, z])
                if np.linalg.norm(p) < 1050:
                    w.plate(p, X, UP, (112, 14, 116), W.BLUE if j % 2 else (JADE if e > 0 else GOLD))
            for m in range(2):
                p = np.array([(785.0 - 96 * m) * e, 10 + 66.0 * m, z])
                if 560 < np.linalg.norm(p) < 1050:
                    w.plate(p, W.unit(np.array([0.55 * e, 0.83, 0])), Z, (112, 14, 112), RUBY if j % 2 else W.BLUE)
    w.part = "church"
    for m in range(8):
        for i in (-1, 0, 1):
            w.plate(np.array([840.0 + 74 * i, -480 + 104.0 * m, -330.0]), Z, UP, (70, 16, 99), GOLD if m == 6 and i == 0 else W.BLUE if (m + i) % 2 else RUBY)
    for m in range(4):
        w.ring(np.array([840.0, 324 + 46.0 * m, -330.0]), UP, 92 - 24 * m, 48, 14, 10, JADE)
    w.part = "grass in lanes"
    for i in range(-8, 9):
        for j in range(12):
            p = np.array([i * 116.0, GROUND, 790.0 - 148 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, Z, (108, 14, 143), W.BLUE if i in (-6, -3, 0, 3, 6) else JADE)


def build(w):
    cake(w)
    green(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cherry of the cake", "candle of the cake", "layer of the cake", "cream of the cake", "eye of a racer", "vicar", "policeman", "baker", "bear in a sack", "farmer", "lady with a bun", "hand on the sack", "cord of a sack", "sack", "dust under a sack", "lady with a megaphone", "megaphone", "string of flags", "tape", "tent in stripes", "church", "grass in lanes")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Cupfinal", "cytoplasm": ("Prizegiving", "rays"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
