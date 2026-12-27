"""Number eleven, Orchard Terrace, on the afternoon that the painting was finished."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "donotlean"
SEED = 5570
NAME = "Do Not Lean on Anything"
DESCRIPTION = "The house has been painted today, every room of it, and it has taken nine days. Mr Dabney put the signs up at two. At four minutes past two he heard the lid of the blue go. The core is the lamp in the hall. He has followed them since then, the little blue feet. They go up the wall, which he had thought was not possible, and over the ceiling, which he had thought was not possible either. They go along all of the keys of the piano, twice, and once more for the low ones. They go round the lamp. At the end of them there is the wardrobe, and on the wardrobe there is the cat, who used to be white, and who is looking at Mr Dabney as if he had done it. He would like to go up there and have a word. He is standing on the last dry piece of the floor. It is about the size of a tea tray."
ORIGIN = {
    "maker": "the cat from number eleven",
    "today": "who used to be white",
    "needs": "a lamp as big as the hall in clear glass with a brass top, walls in fresh paint, a ceiling with a border, paw prints that go up the wall and over the ceiling and round the lamp, signs that say WET PAINT, a piano with keys, a wardrobe with two doors and a cat on it, a ladder with a pot, a decorator with a cap, a moustache and a roller, a pot that lies on its side in a puddle, brushes and a floor of boards",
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


def paw(w, c, n, u, k=1.0):
    """The print of a paw on a wall that looks along n, with the toes along u."""
    s = W.unit(np.cross(n, u)); w.part = "paw print"; w.plate(c - u * 14 * k, n, s, (46 * k, 18, 54 * k), JADE)
    for q, (a, b) in enumerate(((-39, 18), (-14, 38), (14, 38), (39, 18))):
        w.plate(c + s * a * k + u * b * k, n, W.unit(u + s * a * 0.008), (20 * k, 18, 28 * k), JADE)


def trail(w, P, N, step, k=1.0):
    """Prints along a line of points P, on surfaces that look along the normals N."""
    j = 0
    for a, b, n in zip(P[:-1], P[1:], N):
        a, b, n = (np.array(v, float) for v in (a, b, n)); L = np.linalg.norm(b - a); u = (b - a) / L; s = np.cross(n, u); m = max(1, int(L / step))
        for q in range(m):
            paw(w, a + (b - a) * (q + 0.5) / m + s * (34 if j % 2 else -34) * k, n, u, k); j += 1


def lamp_of_the_hall(w):
    w.part = "brass of the lamp"; w.ring(UP * 484, UP, 150, 34, 34, 24, GOLD); w.ring(UP * 520, UP, 92, 34, 34, 16, RUBY); w.rod([UP * y for y in (560, 640, 720)], 26, 26, 78, GOLD, normal=Z)
    for q in range(9):
        a = 0.9 + 0.62 * q; v = -0.5 + 0.115 * q; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); u = W.unit(np.cross(np.cross(d, np.array([-math.sin(a), 0.3, math.cos(a)])), d)); paw(w, d * 494, d, u, 1.25)
    w.part = "glass of the lamp"
    for m in range(11):
        v = -1.25 + 0.25 * m; R = 470 * math.cos(v); n = 20 if abs(v) < 0.8 else 10
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 468, d, np.array([-math.sin(a), 0, math.cos(a)]), (110, 13, 2 * math.pi * R / n - 10), GOLD if m in (0, 5, 10) else W.BLUE)


def cat_on_top(w, c):
    f = W.unit(np.array([-c[0], 120.0, 1050 - c[2]])); s = W.unit(np.cross(UP, f)); h = c + UP * 208 + f * 20; w.part = "eye of the cat"
    for e in (-1, 1):
        w.ring(h + f * 58 + s * 25 * e + UP * 8, W.unit(f + s * 0.3 * e), 15, 12, 11, 9, GOLD); w.plate(h + f * 62 + s * 26 * e + UP * 8, W.unit(f + s * 0.3 * e), UP, (7, 8, 20), RUBY)
    w.plate(h + f * 68 - UP * 14, f, s, (12, 10, 16), RUBY); w.part = "whisker"
    for e in (-1, 1):
        for q in range(3):
            w.rod([h + f * 62 + s * 24 * e - UP * 20, h + f * 60 + s * 96 * e - UP * (34 - 18 * q)], 6, 6, 74, W.BLUE, normal=f)
    w.part = "cat"; orb(w, h, 56, 24, JADE, 10)
    for e in (-1, 1):
        for m in range(3):
            w.plate(h + UP * (64 + 17 * m) + s * (36 + 3 * m) * e, f, UP, (40 - 12 * m, 12, 16), JADE)
        w.rod([c + UP * 112 + s * 24 * e + f * 46, c + UP * 62 + s * 25 * e + f * 58, c + UP * 14 + s * 26 * e + f * 66], 27, 26, 48, JADE, normal=f)
    for m in range(5):
        w.ring(c + UP * (26 + 32 * m) - f * 6, UP, (66, 66, 58, 48, 40)[m], 30, 15, 13, JADE if m != 2 else W.BLUE)
    w.rod([c - f * 40 + s * 60 + UP * 12, c + s * 112 + UP * 2, c + s * 124 + f * 50 - UP * 40, c + s * 116 + f * 74 - UP * 104, c + s * 132 + f * 76 - UP * 160], 22, 22, 46, JADE, normal=f)


def decorator(w):
    h = np.array([235.0, -225.0, 640.0]); f = W.unit(np.array([-0.52, 0.30, 0.80])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "decorator"
    for e in (-1, 1):
        w.ring(h + f * 48 + s * 18 * e + u * 8, f, 13, 11, 9, 9, W.BLUE); w.plate(h + f * 51 + s * 18 * e + u * 10, f, u, (8, 8, 9), RUBY)
        w.rod([h + f * 52 + s * 8 * e - u * 16, h + f * 50 + s * 34 * e - u * 24, h + f * 42 + s * 54 * e - u * 14], 13, 11, 27, RUBY, normal=f)
    orb(w, h, 47, 20, GOLD, 10); w.part = "cap of the decorator"; w.ring(h + UP * 44, UP, 58, 32, 18, 14, W.BLUE); w.plate(h + UP * 60, UP, X, (56, 14, 56), W.BLUE); w.plate(h + UP * 34 + f * 72, W.unit(UP + f * 0.2), s, (32, 9, 66), RUBY); w.part = "decorator"
    for m in range(8):
        w.ring(h - UP * (68 + 38 * m), UP, (46, 58, 60, 60, 62, 60, 58, 56)[m], 35, 16, 13, W.BLUE if m % 4 else GOLD)
    w.rod([h - UP * 74 - s * 58, h - UP * 130 - s * 104 + f * 30, h - UP * 96 - s * 150 + f * 60], 25, 23, 54, W.BLUE, normal=f); g = h - UP * 60 - s * 160 + f * 70; w.part = "roller"; w.rod([g - UP * 50, g, g + UP * 60, g + UP * 110], 14, 14, 54, GOLD, normal=f)
    for m in range(4):
        w.ring(g + UP * 150 + s * (32 * m - 48), s, 30, 29, 16, 10, RUBY)
    w.part = "last dry piece of the floor"; w.plate(np.array([h[0], GROUND + 24, h[2]]), UP, X, (190, 15, 190), GOLD)


def hall(w):
    decorator(w); q0 = np.array([-640.0, 20.0, 330.0]); cat_on_top(w, q0 + UP * 14); w.part = "wardrobe"
    for e in (-1, 1):
        for m in range(4):
            w.plate(q0 + np.array([62.0 * e, -78 - 146 * m, 92]), Z, UP, (116, 18, 138), GOLD if m != 1 else W.BLUE)
        w.ring(q0 + np.array([18.0 * e, -290, 110]), Z, 11, 14, 9, 7, RUBY)
        for m in range(4):
            w.plate(q0 + np.array([136.0 * e, -78 - 146 * m, 0]), X, UP, (160, 18, 138), GOLD)
    w.plate(q0, UP, X, (212, 22, 300), RUBY); w.part = "key of the piano"; p0 = np.array([700.0, -330.0, 350.0]); d = W.unit(np.array([0.32, 0, 0.95])); n = W.unit(np.array([-0.95, 0, 0.32]))
    for q in range(22):
        w.plate(p0 + d * (22 * q - 231) + n * 74 + UP * 10, UP, n, (19, 13, 86), W.BLUE)
        if q % 7 not in (2, 6):
            w.plate(p0 + d * (22 * q - 220) + n * 56 + UP * 26, UP, n, (12, 13, 50), RUBY)
    w.part = "piano"
    for m in range(4):
        for q in range(4):
            w.plate(p0 + d * (126 * q - 189) + n * (6 if m > 1 else 40) + UP * (-196 + 112 * m + (24 if m > 1 else 0)), n, UP, (120, 18, 106), RUBY if (m + q) % 2 else GOLD)
    w.plate(p0 + UP * 216 - n * 34, UP, d, (110, 16, 510), RUBY)
    for e in (-1, 1):
        w.rod([p0 + d * 232 * e + n * 100 + UP * y for y in (-20, -120, -230)], 26, 26, 100, GOLD, normal=n)
    w.part = "sign"
    for c, nn, uu in ((np.array([-300.0, -430.0, 690.0]), W.unit(np.array([0.2, 0.25, 0.95])), UP),):
        write_(w, "WET", c + UP * 40 + nn * 22, nn, uu, 9, 12, RUBY); write_(w, "PAINT", c - UP * 40 + nn * 22, nn, uu, 7, 12, RUBY); w.plate(c, nn, uu, (300, 14, 190), W.BLUE)
        for e in (-1, 1):
            w.rod([c + X * 120 * e - UP * 110, c + X * 124 * e - UP * 150], 16, 14, 46, GOLD, normal=nn)
    N1, N2 = (-1, 0, 0), (0, -1, 0); trail(w, [(-160, GROUND + 26, 700), (250, GROUND + 26, 420), (560, GROUND + 26, 520)], [(0, 1, 0)] * 2, 112, 1.1)
    trail(w, [(846, -140, 470), (846, 110, 350), (846, 380, 260), (846, 560, 120)], [N1] * 3, 116, 1.35); trail(w, [(700, 706, 300), (380, 706, 460), (0, 706, 520), (-380, 706, 430), (-660, 706, 250)], [N2] * 4, 118, 1.35); trail(w, [(-846, 560, 160), (-846, 330, 230)], [(1, 0, 0)], 116, 1.35)
    w.part = "pot that lies on its side"; c = np.array([40.0, GROUND + 62, 690.0]); d2 = W.unit(np.array([0.9, 0, 0.42]))
    for m in range(4):
        w.ring(c + d2 * (30 * m - 40), d2, 46, 28, 13, 12, GOLD if m in (0, 3) else W.BLUE)
    w.part = "puddle"
    for q in range(7):
        a = 0.9 * q; w.plate(np.array([-110.0 + 62 * math.cos(a) * (q > 0), GROUND + 24, 740.0 + 46 * math.sin(a) * (q > 0)]), UP, X, (60, 12, 60), JADE)
    w.part = "ladder"; b = np.array([700.0, GROUND + 20, -250.0]); t = np.array([560.0, 420.0, -330.0]); s = W.unit(np.cross(t - b, UP))
    for e in (-1, 1):
        w.rod([b + (t - b) * v + s * 52 * e for v in np.linspace(0, 1, 11)], 18, 18, 96, GOLD, normal=X)
    for m in range(1, 11):
        w.plate(b + (t - b) * m / 11.0, UP, s, (24, 14, 80), W.BLUE)
    w.part = "wall in fresh paint"
    for e in (-1, 1):
        for j in range(8):
            for m in range(9):
                p = np.array([872.0 * e, -500 + 138.0 * m, 540.0 - 150 * j])
                if np.linalg.norm(p) < 1062:
                    w.plate(p, X, UP, (143, 14, 131), GOLD if m == 2 else W.BLUE if m in (3, 8) else RUBY)
    w.part = "ceiling"
    for i in range(-6, 7):
        for j in range(8):
            p = np.array([i * 128.0, 732.0, 640.0 - 150 * j])
            if np.linalg.norm(p) < 1062 and math.hypot(p[0], p[2]) > 70:
                w.plate(p, UP, X, (143, 14, 121), RUBY if abs(i) == 6 or (abs(i) == 5) else W.BLUE)
    w.part = "board of the floor"
    for i in range(-9, 10):
        for j in range(8):
            p = np.array([i * 98.0, GROUND, 760.0 - 190 * j - (95 if i % 2 else 0)])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, Z, (91, 14, 183), W.BLUE if (i + j) % 4 else JADE)


def build(w):
    lamp_of_the_hall(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass of the lamp", "glass of the lamp", "paw print", "eye of the cat", "whisker", "cat", "decorator", "cap of the decorator", "roller", "last dry piece of the floor", "wardrobe", "key of the piano", "piano", "sign", "pot that lies on its side", "puddle", "ladder", "wall in fresh paint", "ceiling", "board of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Masonry", "cytoplasm": ("Feather", "rays"), "sky": "Hearth"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
