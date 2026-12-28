"""The inside of an oven, at a hundred and eighty, on the day before a birthday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "risingcake"
SEED = 5396
NAME = "It Has Not Risen and Nobody Is to Open the Door"
DESCRIPTION = "It is doing its best. It went in at ten past four, and the book says forty minutes, and the book has never met this oven. They have all come to look. That is the whole trouble. He says that it is sinking. She says that it is not sinking, it is thinking. Somebody small wants to know whether you can put a jumper on it. If anybody opens that door now the cold gets in and it is finished, so nobody is to touch the handle, and nobody is to slam anything, and will somebody please hold the dog. There is a chip under the bars at the back that has been in here since Easter. It has seen eleven cakes. It does not say anything to them. The core is the cake. It has shut its eyes and it is pushing."
ORIGIN = {
    "maker": "a book, a wooden spoon, and four people who all know best",
    "today": "is it meant to do that",
    "needs": "a cake in a crinkled tin, pushing up with its eyes screwed shut and its cheeks out, a crack across the top, a thumb print where somebody could not wait, two red hot bars going to and fro above it and two below, a shelf of wires, rails up both sides, a round glass door with a face at it on every side, a man in glasses, a grandmother, a small girl standing on something, a dog with its nose flat on the glass, breath on the glass, a handle with a tea towel on it, six buns that have come out perfectly, a lamp behind a small cage, a hanging dial that says one hundred and eighty, a chip that has been here since Easter, a lost pie crust, drips, sultanas, and heat going up",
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
def cake(w):
    N = 430
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v < -0.30:
            continue
        crack = v > 0.74 and abs(d[0] * 0.8 + 0.12 * math.sin(9 * d[2]) + 0.05) < 0.055; w.part = "crack across the top" if crack else "cake"; w.plate(d * (484 if crack else 496 + 9 * math.sin(7 * d[0]) * math.cos(6 * d[2])), d, W.unit(np.cross(d, UP) + 0.01 * X), (60, 13, 60), RUBY if crack else GOLD)
    w.part = "crinkled tin"
    for q in range(66):
        b = math.tau * q / 66
        for k in range(3):
            y = -190.0 - 110 * k; r = 540 - 34 * k + (20 if q % 2 else -4); p = np.array([math.cos(b) * r, y, math.sin(b) * r]); w.plate(p, W.unit(np.array([math.cos(b), -0.3, math.sin(b)]) + np.array([-math.sin(b), 0, math.cos(b)]) * 0.5 * (-1) ** q), UP, (52, 12, 104), JADE)
    w.part = "edge of the tin"; w.ring(np.array([0, -118.0, 0]), UP, 590, 22, 24, 54, W.BLUE); w.part = "eye screwed shut"
    for e in (-1, 1):
        d = W.unit(np.array([0.34 * e, 0.16, 0.92])); s = W.unit(np.cross(UP, d)) * e; u = np.array([0, 1.0, 0]) - d * d[1]; c = d * 524
        for m in (-1, 1):
            for q in range(3):
                w.plate(c - s * 62 + s * 50 * q + u * (14 + 27 * q) * m, d, W.unit(s + u * 0.54 * m), (32, 34, 56), RUBY)
        w.part = "eyebrow of the cake"
        for q in range(4):
            w.plate(c + s * (44 * q - 70) + u * (142 + 14 * q), d, W.unit(s + u * 0.32), (30, 30, 46), RUBY)
        w.part = "cheek of the cake"; g = W.unit(np.array([0.50 * e, -0.05, 0.86])); orb(w, g * 508, np.array([80, 72, 60]), 36, GOLD, 13); w.part = "eye screwed shut"
    w.part = "mouth pushing"
    for q in range(9):
        t = q / 4 - 1; p = W.unit(np.array([0.20 * t, -0.075 + 0.03 * math.sin(4.2 * t + 0.6), 0.95])); w.plate(p * 528, p, W.unit(X + UP * 0.5 * math.cos(4.2 * t + 0.6)), (34, 34, 38), RUBY)
    w.part = "thumb print"; p = W.unit(np.array([-0.50, 0.62, 0.58])); w.ring(p * 512, p, 40, 18, 16, 11, JADE); w.part = "drop of sweat"
    for x, y in ((0.66, 0.46), (-0.72, 0.30), (0.20, 0.56)):
        p = W.unit(np.array([x, y, 0.62])); g = W.unit(UP - p * p[1]); w.plate(p * 540, p, g, (38, 24, 42), JADE); w.plate(p * 540 + g * 36, p, g, (19, 18, 32), JADE)


def oven(w):
    w.part = "red hot bar"
    for y, zs, T in ((742.0, 0, RUBY), (-770.0, 0, RUBY)):
        for k in range(7):
            z = 150.0 * (k - 3) + 60
            for i in range(-6, 7):
                p = np.array([82.0 * i, y, z])
                if np.linalg.norm(p) < 1120:
                    w.plate(p, UP, X, (34, 34, 78), T)
            if k < 6:
                p = np.array([530.0 * (-1) ** k, y, z + 75])
                if np.linalg.norm(p) < 1120:
                    w.plate(p, UP, Z, (34, 34, 110), T)
    w.part = "shelf of wires"
    for i in range(-14, 15):
        x = 58.0 * i; zmax = math.sqrt(max(0, 1075.0 ** 2 - x * x - 520 ** 2)); n = max(1, int(2 * zmax / 120))
        for q in range(n):
            z = -zmax + (q + 0.5) * 2 * zmax / n; w.plate(np.array([x, -512.0, z]), UP, Z, (11, 11, 2 * zmax / n * 0.95), W.BLUE)
    for z in (-560.0, 0.0, 560.0, 700.0):
        for i in range(-7, 8):
            p = np.array([100.0 * i, -526.0, z])
            if np.linalg.norm(p) < 1090:
                w.plate(p, UP, X, (17, 13, 96), W.BLUE)
    w.part = "wall of the oven"
    for e in (-1, 1):
        for j in range(-6, 7):
            for k in range(4, 9):
                p = np.array([905.0 * e, 94.0 * j, 94.0 * k])
                if np.linalg.norm(p) < 1118:
                    w.plate(p, X, Z, (88, 16, 88), JADE if (j * 3 + k * 5) % 11 == 0 else W.BLUE)
        w.part = "rail for the shelves"
        for j in (-3, -1, 1, 3, 5):
            for k in range(4, 7):
                p = np.array([872.0 * e, 94.0 * j + 47, 100.0 * k])
                if np.linalg.norm(p) < 1105:
                    w.plate(p, UP, Z, (32, 13, 94), GOLD if j == 1 else W.BLUE)
        w.part = "wall of the oven"


def head(w, c, f, r, T, hair, name):
    f = W.unit(f); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = name
    for i in range(110):
        v = 1 - 2 * (i + 0.5) / 110; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = s * m * math.cos(a) + u * v + f * m * math.sin(a); h = v > 0.52 or d @ f < -0.22; w.plate(c + d * r * (1.05 if h else 1), d, W.unit(np.cross(d, UP) + 0.01 * X), (r * 0.31, 14, r * 0.31), hair if h else T)
    for e in (-1, 1):
        w.plate(c + (s * 0.36 * e + u * 0.12 + f * 0.98) * r, f, u, (r * 0.2, 15, r * 0.3), W.BLUE if T != W.BLUE else JADE); w.plate(c + (s * 0.33 * e + u * 0.09 + f * 1.07) * r, f, u, (r * 0.1, 13, r * 0.14), RUBY if hair != RUBY else GOLD); w.plate(c + (s * 0.38 * e + u * 0.40 + f * 0.98) * r, f, W.unit(s + u * 0.4 * e), (r * 0.09, 14, r * 0.34), hair)
    return s, u, f


def family(w):
    """The door is the far wall, and everybody is on the other side of it."""
    w.part = "frame of the door"
    for q in range(48):
        b = math.tau * q / 48; o = np.array([math.cos(b) * 1010, math.sin(b) * 620, 20.0]); g = W.unit(np.array([-math.sin(b) * 1010, math.cos(b) * 620, 0])); w.plate(o, Z, g, (56, 34, 104), GOLD if q % 6 else RUBY)
    C = np.array([850.0, 260.0, 60.0]); s, u, f = head(w, C, np.array([-0.5, -0.05, 1.0]), 205, GOLD, JADE, "man in glasses"); w.part = "his glasses"
    for e in (-1, 1):
        w.ring(C + (s * 0.36 * e + u * 0.12 + f * 1.13) * 205, f, 44, 11, 12, 15, RUBY)
    w.part = "his moustache"
    for e in (-1, 1):
        w.plate(C + (s * 0.2 * e - u * 0.34 + f * 1.04) * 205, f, W.unit(s - u * 0.35 * e), (30, 18, 62), JADE)
    C = np.array([-850.0, 265.0, 60.0]); s, u, f = head(w, C, np.array([0.5, -0.1, 1.0]), 195, W.BLUE, RUBY, "grandmother"); w.part = "bun on her head"; orb(w, C + u * 236, 74, 30, RUBY, 13); w.part = "grandmother"; w.plate(C + (-u * 0.45 + f * 1.0) * 195, f, s, (20, 15, 70), RUBY)
    C = np.array([840.0, -165.0, 80.0]); s, u, f = head(w, C, np.array([-0.6, 0.15, 1.0]), 140, JADE, GOLD, "small girl")
    for e in (-1, 1):
        orb(w, C + (s * 1.25 * e + u * 0.55) * 140, 46, 20, GOLD, 12)
    w.ring(C + (-u * 0.42 + f * 1.0) * 140, f, 20, 14, 12, 9, RUBY); C = np.array([-840.0, -165.0, 80.0]); s, u, f = head(w, C, np.array([0.6, 0.15, 1.0]), 145, GOLD, GOLD, "dog at the glass"); w.plate(C + (-u * 0.18 + f * 1.10) * 145, f, s, (62, 20, 78), RUBY)
    for e in (-1, 1):
        w.plate(C + (s * 1.12 * e + u * 0.10) * 145, f, u, (66, 24, 175), RUBY)
    w.part = "tongue of the dog"; w.plate(C + (-u * 0.72 + f * 1.05) * 145, f, u, (44, 13, 88), JADE); w.part = "breath on the glass"
    for x, y in ((-690.0, -40.0), (690.0, 90.0), (660.0, -110.0)):
        for q in range(9):
            b = 2.4 * q; r = 15 * math.sqrt(q); w.plate(np.array([x + r * math.cos(b), y + r * math.sin(b), 330.0]), Z, W.unit(X + UP * 0.3 * (q % 3)), (18, 6, 18), W.BLUE)
    w.part = "paw on the glass"
    for e in (-1, 1):
        c = np.array([-790.0 + 115 * e, -390.0, 260.0]); w.plate(c, Z, UP, (54, 11, 46), GOLD)
        for q in range(3):
            w.plate(c + np.array([20.0 * (q - 1), 36, 0]), Z, UP, (15, 11, 19), RUBY)


def shelf(w):
    y = -500.0; w.part = "tray of buns"
    for i in range(-4, 5):
        for k in range(3):
            w.plate(np.array([84.0 * i, y + 9, 650.0 + 80 * k]), UP, X, (76, 11, 80), JADE)
    w.part = "perfect bun"
    for q in range(6):
        c = np.array([-280.0 + 112 * q, y + 24, 700.0 + 88 * (q % 2)]); w.ring(c + UP * 18, UP, 42, 36, 11, 12, RUBY if q % 2 else W.BLUE); orb(w, c + UP * 52, np.array([51, 42, 51]), 30, GOLD, 12); w.plate(c + UP * 101, UP, X, (17, 15, 17), RUBY)
    w.part = "lamp in a cage"; c = np.array([-740.0, 470.0, 500.0]); orb(w, c, 56, 34, GOLD, 13)
    for k in range(3):
        w.ring(c, W.unit(np.array([math.cos(1.05 * k), 0.0, math.sin(1.05 * k)])), 84, 9, 9, 16, W.BLUE)
    w.part = "hanging dial"; c = np.array([600.0, 300.0, 600.0]); w.plate(c + UP * 190, Z, UP, (9, 9, 170), GOLD); w.ring(c, Z, 96, 24, 18, 22, GOLD); w.plate(c - Z * 14, Z, UP, (150, 9, 150), W.BLUE); write_(w, "180", c + Z * 9 - UP * 10, Z, UP, 7.6, 9, RUBY); w.part = "chip that has been here since Easter"; c = np.array([330.0, -650.0, 620.0]); w.plate(c, W.unit(UP + X * 0.2), W.unit(X + Z * 0.5), (34, 34, 190), GOLD); g = W.unit(X + Z * 0.5)
    for e in (-1, 1):
        w.plate(c + g * 60 + np.cross(g, UP) * 20 * e * 0 + W.unit(np.array([-0.45, 0, 0.9])) * 20 + g * 17 * e + UP * 7, W.unit(np.array([-0.45, 0, 0.9])), UP, (8, 9, 12), RUBY)
    w.part = "lost bit of crust"; r = np.random.default_rng(5)
    for q in range(16):
        p = np.array([r.uniform(-560, 560), -690.0, r.uniform(380, 760)])
        if np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(UP + X * r.uniform(-0.4, 0.4)), W.unit(X + Z * r.uniform(-1, 1)), (r.uniform(18, 40), 13, r.uniform(20, 52)), GOLD if q % 3 else RUBY)
    w.part = "heat going up"
    for k in range(6):
        x = (-480, -380, -240, 240, 380, 480)[k]
        for q in range(5):
            p = np.array([x + 26 * math.sin(0.9 * q + k), 470.0 + 62 * q, 420.0 + 40 * (k % 3)])
            if np.linalg.norm(p) < 1095:
                w.plate(p, Z, W.unit(UP + X * 0.32 * math.cos(0.9 * q + k)), (11, 7, 60), RUBY if k % 2 else GOLD)
    w.part = "drip on the wall"
    for q in range(12):
        e = 1 if q % 2 else -1; p = np.array([884.0 * e, 380.0 - 60 * (q % 7), -100.0 + 61 * q])
        if np.linalg.norm(p) < 1100:
            w.plate(p, X, UP, (15, 11, 60 + 20 * (q % 3)), GOLD)
    w.part = "handle with a tea towel"; w.plate(np.array([0, 645.0, -420.0]), Z, X, (38, 40, 520), W.BLUE)
    for i in range(6):
        for j in range(3):
            w.plate(np.array([-120.0 + 48 * i, 700.0 + 62 * j - 60, -470.0]), Z, UP, (45, 11, 59), RUBY if (i + j) % 2 else JADE)


def build(w):
    cake(w)
    oven(w)
    family(w)
    shelf(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cake", "crack across the top", "crinkled tin", "edge of the tin", "eye screwed shut", "eyebrow of the cake", "cheek of the cake", "mouth pushing", "thumb print", "drop of sweat", "red hot bar", "shelf of wires", "wall of the oven", "rail for the shelves", "frame of the door", "man in glasses", "his glasses", "his moustache", "grandmother", "bun on her head", "small girl", "dog at the glass", "tongue of the dog", "breath on the glass", "paw on the glass", "tray of buns", "perfect bun", "lamp in a cage", "hanging dial", "chip that has been here since Easter", "lost bit of crust", "heat going up", "drip on the wall", "handle with a tea towel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Makeawish", "cytoplasm": ("Candle", "rings"), "sky": "Bothsides"}
FLORA = [
    {"species": "Strawberry", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Chalcosoma", "element": "Space", "count": 4},
]
HIVES = []
