"""A hole in the road outside the bank, at ten past two in the morning, with a night watchman beside it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "theirhole"
SEED = 5484
NAME = "They Have Asked Him to Mind the Hole"
DESCRIPTION = "They dug it on Monday. They have all gone home, and they have asked him to mind it. The core is his red lamp. It has got a wire cage and a handle, and it is so that nobody falls in. There are nine more down each side, on the barriers, and he has lit them all himself and said good night to every one. He has got a brazier with holes in it. He has got a kettle that has never been cold since 1951, and a tin mug, and half a pork pie. In thirty years nobody has ever tried to take the hole. He would like to see them try. There is a hedgehog who comes for the crust. She comes at ten past two, and he looks at his watch, and he says that she is late, and she is not. At the bottom there is a pipe with a drip, and a boot that nobody has ever asked about."
ORIGIN = {
    "maker": "the hedgehog",
    "today": "who comes for the crust at ten past two",
    "needs": "a big red lamp with a wire cage and a round handle and a flame, two rows of striped barriers with a little lamp on every one that go away down the road, a hole with layers of road and earth and pipes across it, a drip, a boot at the bottom, a brazier with holes and coals, a kettle with steam, a tin mug, half a pork pie, an old man's face with a flat cap and a scarf and a moustache, a hut of striped canvas, a pocket watch at ten past two, a shovel and a pick, a sign that says UP, cobbles, a moon, and a hedgehog",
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
def lamp(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "wire cage"
    for q in range(8):
        a = 2 * math.pi * (q + 0.5) / 8; w.rod([f(a, -0.86 + 0.172 * m) * 566 for m in range(11)], 17, 17, 86, W.BLUE, normal=f(a, 0))
    for b in (-0.52, 0.0, 0.52):
        w.ring(np.array([0, math.sin(b) * 590, 0]), UP, math.cos(b) * 590, 84, 15, int(40 * math.cos(b)), W.BLUE)
    w.part = "flame of the lamp"
    for m in range(9):
        t = m / 8; y = -190 + 390 * t; k = math.sin(math.pi * min(1, 0.16 + 0.9 * t)) ** 0.8; d = W.unit(np.array([0.03 * math.sin(4 * t), y / 500, 1.0]))
        w.plate(d * 516, d, X, (45, 17, 26 + 150 * k), GOLD)
        if 1 < m < 7:
            w.plate(d * 536, d, X, (36, 13, 70 * k), W.BLUE)
    w.part = "red glass"
    for m in range(11):
        b = -0.80 + 0.16 * m; R = 490 * math.cos(b); n = max(8, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); w.plate(d * 486, d, np.array([math.cos(a), 0, -math.sin(a)]), (74, 17, 2 * math.pi * R / n - 5), RUBY)
    w.part = "tin top of the lamp"
    for m in range(5):
        w.ring(np.array([0, 470.0 + 34 * m, 0]), UP, (330, 270, 200, 200, 110)[m], 86 - 6 * m, 28, (24, 20, 15, 15, 9)[m], GOLD if m % 2 else W.BLUE)
    w.part = "foot of the lamp"
    for m in range(3):
        w.ring(np.array([0, -480.0 - 36 * m, 0]), UP, 310 + 40 * m, 84, 30, 24 + 3 * m, W.BLUE if m % 2 else GOLD)
    w.part = "round handle"; w.rod([np.array([math.cos(a) * 270, 560 + math.sin(a) * 330, -10]) for a in np.linspace(0.05, math.pi - 0.05, 17)], 26, 26, 56, W.BLUE, normal=Z)


def road(w):
    for e in (-1, 1):
        for k in range(8):
            z = 520.0 - 140 * k; x = 790.0 * e
            for y, T0 in ((-150.0, 0), (-300.0, 1)):
                p = np.array([x, y, z])
                if 640 < np.linalg.norm(p) < 1080:
                    w.part = "striped barrier"
                    for q in range(3):
                        w.plate(p + Z * (46 * q - 46), X, W.unit(UP + Z * 0.0), (43, 22, 84), RUBY if (q + k + T0) % 2 else W.BLUE)
            p = np.array([x, -60.0, z])
            if 650 < np.linalg.norm(p) < 1060:
                w.part = "little lamp on a barrier"; w.ring(p + UP * 2, UP, 27, 48, 11, 9, RUBY); w.ring(p + UP * 38, UP, 19, 16, 26, 8, GOLD); w.plate(p, W.unit(Z - X * e * 0.5), UP, (18, 18, 28), GOLD); w.ring(p + UP * 66, W.unit(Z), 19, 8, 7, 9, W.BLUE)
            w.part = "leg of a barrier"; w.rod([np.array([x + 14 * e, -340.0, z - 60]), np.array([x + 40 * e, -500.0, z - 60])], 17, 17, 76, GOLD, normal=Z)
    r = np.random.default_rng(12)
    for k in range(8):
        z = 560.0 - 140 * k
        for e in (-1, 1):
            for m, T in enumerate((W.BLUE, JADE, GOLD, RUBY)):
                p = np.array([(700.0 - 46 * m) * e, -540.0 - 78 * m, z])
                if 640 < np.linalg.norm(p) < 1080:
                    w.part = "layer of the road" if m < 2 else "earth in layers"; w.plate(p, W.unit(X * e - UP * 0.6), Z, (74, 20, 132), T)
            if k < 6:
                w.part = "cobble"
                for q in range(2):
                    p = np.array([(836.0 + 62 * q) * e, -524.0, z + 34 * (q % 2)]); 
                    if np.linalg.norm(p) < 1096:
                        w.plate(p, UP, Z, (54, 24, 92), JADE if (q + k) % 2 else W.BLUE)
    w.part = "pipe across the hole"
    for z, y, R, T in ((430.0, -690.0, 44, JADE), (120.0, -760.0, 54, GOLD), (-260.0, -740.0, 44, JADE)):
        for q in range(8):
            p = np.array([-455.0 + 130 * q, y, z]); w.ring(p, X, R + (9 if q % 3 == 0 else 0), 124, 14, 12, RUBY if q % 3 == 0 else T)
    w.part = "drip"
    for m in range(3):
        orb(w, np.array([150.0, -765.0 - 46 * m, 470.0]), 11 + 3 * m, 6, W.BLUE, 7)
    w.part = "boot at the bottom"; c = np.array([-180.0, -800.0, 520.0])
    for m in range(4):
        w.ring(c + UP * (34 * m), UP, 36 + 2 * m, 31, 13, 9, RUBY)
    w.rod([c + np.array([0, -24.0, 10]), c + np.array([90.0, -30, 40])], 60, 42, 34, RUBY, normal=UP); w.plate(c + np.array([44.0, -58, 24]), UP, W.unit(np.array([1.0, 0, 0.34])), (60, 12, 150), W.BLUE)


def fire(w):
    c = np.array([-560.0, -340.0, 700.0]); w.part = "hole of the brazier"
    for m in range(4):
        n = 13
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + o * 96 + UP * (42 * m - 63), o, UP, (28, 12, 38), RUBY if (m + q) % 2 else GOLD)
    w.part = "coal"; r = np.random.default_rng(3)
    for q in range(17):
        a = 2.4 * q; w.plate(c + np.array([math.cos(a) * 17 * math.sqrt(q), 96 + 10 * (q % 3), math.sin(a) * 17 * math.sqrt(q)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (30, 24, 34), GOLD if q % 3 else RUBY)
    w.part = "kettle"; k = c + UP * 196
    for m in range(4):
        w.ring(k + UP * (30 * m - 40), UP, (72, 80, 68, 40)[m], 28, 14, (15, 16, 14, 9)[m], JADE)
    orb(w, k + UP * 72, 15, 8, RUBY, 9); w.rod([k + np.array([74.0, -10, 0]), k + np.array([120.0, 20, 0]), k + np.array([138.0, 58, 0])], 26, 26, 28, JADE, normal=Z)
    w.rod([k + np.array([math.cos(a) * 82, 40 + math.sin(a) * 88, 0]) for a in np.linspace(0.3, math.pi - 0.3, 8)], 14, 14, 28, W.BLUE, normal=Z); w.part = "steam"
    for q in range(10):
        w.plate(k + np.array([146.0 + 9 * q + 20 * math.sin(q * 1.1), 84 + 25 * q, -7 * q]), Z, W.unit(np.array([math.cos(q * 1.1), 1.0, 0])), (13 + 2 * q, 9, 27), W.BLUE)
    w.part = "tin mug"; c = np.array([-330.0, -600.0, 760.0]); w.ring(c, UP, 38, 66, 10, 12, W.BLUE); w.ring(c + X * 56, Z, 21, 12, 10, 9, W.BLUE); w.part = "half a pork pie"; c = np.array([330.0, -590.0, 770.0])
    for q in range(9):
        a = math.pi * q / 8 + 0.0; o = np.array([math.cos(a), 0, -math.sin(a)]); w.plate(c + o * 66, o, UP, (26, 12, 56), GOLD); w.plate(c + o * 60 + UP * 36, W.unit(UP + o), np.cross(UP, o), (22, 14, 24), GOLD)
    w.plate(c + Z * 5, Z, X, (46, 12, 106), RUBY); w.part = "hedgehog who is not late"; c = np.array([560.0, -540.0, 660.0])
    for i in range(110):
        v = 1 - 2 * (i + 0.5) / 110; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d[1] > -0.45 and d[0] > -0.72:
            g = W.unit(d + X * 0.5); w.plate(c + d * np.array([92, 72, 70]) + g * 12, W.unit(np.cross(g, UP) + 0.01 * Z), g, (8, 8, 52), RUBY if i % 2 else W.BLUE)
    orb(w, c, np.array([72, 54, 52]), 30, RUBY, 12); h = c + np.array([-92.0, -14, 16]); orb(w, h, np.array([44, 34, 34]), 20, GOLD, 11); w.plate(h + np.array([-46.0, 0, 0]), X, UP, (17, 17, 17), RUBY); w.ring(h + np.array([-14.0, 12, 34]), Z, 7, 8, 11, 7, W.BLUE)
    for x in (-50.0, 40.0):
        w.plate(c + np.array([x, -62.0, 34]), Z, UP, (17, 15, 28), GOLD)


def man_(w):
    c = np.array([-420.0, 520.0, 610.0]); f = W.unit(np.array([0.30, -0.18, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the watchman"
    for e in (-1, 1):
        p = c + (s * 0.38 * e + u * 0.12 + f) * 104; w.ring(p + f * 9, f, 9, 12, 18, 8, RUBY); w.ring(p, f, 24, 11, 14, 11, W.BLUE); w.plate(p + u * 40, f, W.unit(s + u * 0.18 * e), (17, 14, 52), W.BLUE)
    w.part = "nose of the watchman"; orb(w, c + (f * 1.08 - u * 0.12) * 104, 23, 11, RUBY, 11); w.part = "moustache of the watchman"
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + (f * 1.04 - u * 0.42) * 104 + s * (14 + 22 * q) * e - u * 8 * q, f, W.unit(s * e - u * 0.4), (32 - 5 * q, 16, 24), W.BLUE)
    w.part = "head of the watchman"; orb(w, c, np.array([102, 108, 94]), 52, GOLD, 14); w.part = "flat cap"
    for m in range(3):
        w.ring(c + u * (70 + 25 * m) - f * 8 * m, W.unit(u + f * 0.16), (106, 88, 40)[m], 24, (16, 40, 66)[m], (18, 16, 10)[m], JADE)
    w.plate(c + u * 62 + f * 116, W.unit(u + f * 0.4), s, (52, 12, 130), JADE); w.part = "scarf"
    for m in range(3):
        w.ring(c - u * (108 + 24 * m), u, 80 + 7 * m, 22, 24, 16, (RUBY, W.BLUE)[m % 2])
    w.part = "striped canvas of the hut"; b = np.array([-640.0, 560.0, 400.0])
    for q in range(8):
        for m in range(4):
            p = b + np.array([-170.0 + 74 * q, 210.0 - 120 * m - 26 * abs(q - 3.5), -40 - 10 * m]); 
            if 640 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(Z + X * 0.4), UP, (68, 12, 114), RUBY if q % 2 else W.BLUE)
    w.part = "pocket watch at ten past two"; c = np.array([420.0, 560.0, 640.0]); g = W.unit(np.array([-0.25, -0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.ring(c, g, 104, 22, 18, 24, GOLD); w.ring(c + u * 134, g, 21, 12, 10, 9, GOLD); hr = lambda a: s * (-math.sin(a)) + u * math.cos(a); sg = -1 if s[0] > 0 else 1
    w.part = "hand of the watch"; hr = lambda a: u * math.cos(a) + X * -1 * math.sin(a); 
    for a, L in ((2 * math.pi * 2.17 / 12, 48), (2 * math.pi * 10 / 60, 74)):
        w.plate(c + g * 13 + hr(a) * L / 2, g, hr(a), (13, 8, L), RUBY)
    w.part = "mark on the watch"
    for q in range(12):
        a = 2 * math.pi * q / 12; w.plate(c + g * 11 + hr(a) * 86, g, hr(a), (8 if q % 3 else 13, 7, 17), JADE)
    w.part = "face of the watch"; w.ring(c, g, 46, 10, 88, 16, W.BLUE); w.part = "sign that says UP"; c = np.array([730.0, 330.0, 560.0]); g = W.unit(np.array([-0.35, 0, 1.0])); write_(w, "UP", c + g * 15, g, UP, 24, 14, GOLD)
    for m in range(4):
        w.plate(c + UP * (44 * m - 66), g, np.cross(UP, g), (41, 10, 250), JADE)
    w.part = "shovel and pick"; w.rod([np.array([690.0, -480.0, 690.0]), np.array([560.0, 60.0, 760.0])], 20, 20, 72, GOLD, normal=Z); w.plate(np.array([704.0, -560.0, 676.0]), Z, UP, (92, 12, 116), JADE); w.part = "moon"; c = np.array([60.0, 990.0, 170.0]); orb(w, c, 62, 30, W.BLUE, 12)


def build(w):
    man_(w)
    lamp(w)
    fire(w)
    road(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wire cage", "flame of the lamp", "red glass", "tin top of the lamp", "foot of the lamp", "round handle", "striped barrier", "little lamp on a barrier", "leg of a barrier", "layer of the road", "earth in layers", "cobble", "pipe across the hole", "drip", "boot at the bottom", "hole of the brazier", "coal", "kettle", "steam", "tin mug", "half a pork pie", "hedgehog who is not late", "eye of the watchman", "nose of the watchman", "moustache of the watchman", "head of the watchman", "flat cap", "scarf", "striped canvas of the hut", "pocket watch at ten past two", "hand of the watch", "mark on the watch", "face of the watch", "sign that says UP", "shovel and pick", "moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Headinthesand", "cytoplasm": ("Candle", "clumps"), "sky": "Owlposts"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
