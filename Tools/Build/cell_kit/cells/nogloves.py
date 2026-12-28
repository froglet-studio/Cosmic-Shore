"""The inside of the glove box of an old family car, on the wrong road to Wales."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, turned, line

KEY = "nogloves"
SEED = 5473
NAME = "There Are No Gloves in It"
DESCRIPTION = "There never have been. The core is the tin of travel sweets. It came with the car. They are all one sweet now, and the powder has set. A light comes on when the flap comes down, and everybody in here sits up. He wants the map. It is not that map. That is a map of Belgium. The children have been told that they are nearly there four times, and one of them has gone a funny colour, and he has asked for the tin. That is what it is for. Mother has said that they should have turned left at the sheep. He has said that there were a lot of sheep. There is a banana behind the handbook, and it has been to Cornwall. The torch does not work. The other torch is for finding that torch. The dog is the only one who knows the way, and he is asleep."
ORIGIN = {
    "maker": "the dog",
    "today": "who is the only one who knows the way",
    "needs": "a round tin with a lid that says what it is and a ring of sweets on it and powder, a deep box with ribs that goes away from you to a small lamp, a flap that hangs down, a map folded the wrong way in zigzags with roads on it, two torches, a handbook with a car on the front, a banana with spots, sun glasses with one arm, a bunch of keys that fit nothing, a toy car, a father's face and a mother's face looking in at the sides, a small boy who is a funny colour, a girl, a dog asleep with its ears down, a steering wheel, a mirror with dice hung on it, and sheep",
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
def tin(w):
    F = W.unit(np.array([-0.10, 0.16, 1.0])); S = W.unit(np.cross(UP, F)); V = np.cross(F, S); w.part = "sweet on the lid"
    for q in range(12):
        a = 2 * math.pi * q / 12; o = S * math.cos(a) + V * math.sin(a); orb(w, F * 482 + o * 322, 42, 24, (RUBY, GOLD, JADE)[q % 3], 12)
    w.part = "word on the lid"; write_(w, "SWEETS", F * 556, F, V, 11.5, 8, W.BLUE); w.part = "lid of the tin"
    for m in range(8):
        R = 22 + 52 * m; n = max(6, int(2 * math.pi * R / 66))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = S * math.cos(a) + V * math.sin(a); w.plate(F * (516 - 0.36 * R * R / 520) + o * R, W.unit(F + o * R * 0.0009), -S * math.sin(a) + V * math.cos(a), (48, 15, 2 * math.pi * R / n - 5), RUBY if m < 5 else GOLD)
    w.part = "edge of the lid"; n = 52
    for q in range(n):
        a = 2 * math.pi * q / n; o = S * math.cos(a) + V * math.sin(a); w.plate(F * 300 + o * 496, o, F, (30, 40, 150), GOLD); w.plate(F * 300 + o * 530, o, F, (12, 16, 140), W.BLUE)
    w.part = "side of the tin"; n = 40
    for m in range(5):
        R = (520, 528, 520, 500, 462)[m]
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = S * math.cos(a) + V * math.sin(a); w.plate(F * (150 - 96 * m) + o * R, o, -S * math.sin(a) + V * math.cos(a), (88, 20, 2 * math.pi * R / n - 6), JADE if m in (1, 3) else GOLD)
    w.part = "powder"; r = np.random.default_rng(3)
    for i in range(80):
        a = r.uniform(0, 6.28); o = S * math.cos(a) + V * math.sin(a); p = F * r.uniform(330, 500) + o * r.uniform(560, 700); w.plate(p, F, o, (8, 8, 8), W.BLUE)


def box(w):
    """Four walls with ribs, and a lamp at the far end."""
    for k in range(9):
        z = 540.0 - 126 * k; A = 910 - 14 * k; B = 660 - 10 * k; T = JADE
        for e in (-1, 1):
            for q in range(6):
                p = np.array([A * e, B * (-0.83 + 1.66 * (q + 0.5) / 6), z])
                if 640 < np.linalg.norm(p) < 1090:
                    w.part = "wall of the glove box"; w.plate(p, X, UP, (100 if k % 2 else 40, 14, B * 1.66 / 6 - 8), RUBY if k % 2 else W.BLUE)
            for q in range(8):
                x = A * (-0.88 + 1.76 * (q + 0.5) / 8); p = np.array([x, B * e * 1.06, z])
                if 640 < np.linalg.norm(p) < 1090:
                    w.part = "wall of the glove box"; w.plate(p, UP, X, (100 if k % 2 else 40, 14, A * 1.76 / 8 - 8), JADE if k % 2 else W.BLUE)
    w.part = "small lamp"; c = np.array([0, 640.0, -330.0]); c = np.array([-470.0, 540.0, 60.0]); orb(w, c, 40, 24, W.BLUE, 12); w.ring(c + UP * 40, UP, 50, 18, 16, 13, GOLD); w.part = "light of the small lamp"
    for q in range(11):
        a = -0.2 - 2.6 * q / 10
        for m in range(3):
            w.plate(c + np.array([math.cos(a), math.sin(a), 0.4]) * (74 + 48 * m), Z, np.array([math.cos(a), math.sin(a), 0.0]), (7, 7, 34), W.BLUE)
    w.part = "flap that hangs down"
    for q in range(10):
        for m in range(3):
            p = np.array([-765.0 + 170 * q, -700.0 - 40 * m, 600.0 + 0 * m]) + np.array([0, 0.0, 30.0]) * m
            if np.linalg.norm(p) < 1095:
                w.plate(p, W.unit(UP + Z * 0.5), X, (48, 22, 158), GOLD if m == 2 else JADE)


def rubbish(w):
    w.part = "map folded the wrong way"; c = np.array([-560.0, -270.0, 620.0]); f = W.unit(np.array([0.45, 0.25, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(6):
        n = W.unit(f + s * 0.75 * (-1) ** i); g = W.unit(np.cross(u, n)); p0 = c + s * (62 * i - 155)
        for j in range(3):
            p = p0 + u * (104 * j - 104); w.part = "road on the map"
            for m in range(2):
                w.plate(p + n * 13 + u * (30 * m - 15) + g * 6 * (-1) ** (i + m), n, W.unit(g + u * (0.8 if (i + j + m) % 2 else -0.5)), (8, 7, 60), RUBY if (i + j) % 2 else GOLD)
            w.part = "map folded the wrong way"; w.plate(p, n, u, (74, 8, 98), W.BLUE)
    w.part = "torch"
    for c, g, T in ((np.array([590.0, -390.0, 640.0]), W.unit(np.array([-1.0, 0.35, 0.2])), RUBY), (np.array([640.0, -230.0, 600.0]), W.unit(np.array([-1.0, -0.12, 0.3])), GOLD)):
        w.rod([c - g * 110, c + g * 40], 46, 44, 38, T, normal=Z)
        for m in range(2):
            w.ring(c + g * (58 + 24 * m), g, 34 + 11 * m, 22, 13, 13, W.BLUE)
    w.part = "handbook"; c = np.array([380.0, 440.0, 640.0]); f = W.unit(np.array([-0.3, -0.2, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, u, (190, 30, 230), JADE); w.plate(c - s * 88, f, u, (12, 40, 234), GOLD); w.part = "car on the handbook"; k = c + f * 22 - u * 16; w.plate(k, f, s, (30, 9, 128), W.BLUE); w.plate(k + u * 28, f, s, (28, 9, 70), W.BLUE)
    for e in (-1, 1):
        w.ring(k + s * 38 * e - u * 20 + f * 6, f, 14, 10, 9, 10, RUBY)
    w.part = "banana with spots"; P = [np.array([170.0 + 190 * math.cos(a), -470.0 + 150 * math.sin(a), 760.0]) for a in np.linspace(3.5, 5.9, 11)]; w.rod(P, 50, 46, 40, GOLD, normal=Z, taper=lambda t: 0.35 + 0.65 * math.sin(math.pi * min(0.94, max(0.06, t))) ** 0.6)
    for q in (2, 4, 5, 7, 8):
        w.plate(P[q] + Z * 27 + UP * 8 * (-1) ** q, Z, X, (11, 6, 15), RUBY)
    w.part = "sun glasses with one arm"; c = np.array([-250.0, -560.0, 760.0]); f = W.unit(np.array([0.1, 0.5, 1.0]))
    for e in (-1, 1):
        w.ring(c + X * 50 * e, f, 36, 13, 13, 14, RUBY); w.plate(c + X * 50 * e, f, X, (50, 6, 50), JADE)
    w.plate(c, f, X, (11, 11, 26), RUBY); w.rod([c + X * 88, c + X * 120 - Z * 110], 13, 9, 38, RUBY, normal=UP); w.part = "toy car"; c = np.array([20.0, -610.0, 780.0]); w.plate(c, Z, X, (28, 48, 100), GOLD); w.plate(c + UP * 24, Z, X, (24, 40, 54), W.BLUE)
    for e in (-1, 1):
        w.ring(c + np.array([30.0 * e, -16, 30]), Z, 11, 10, 11, 9, RUBY)
    w.part = "key that fits nothing"; c = np.array([700.0, 40.0, 620.0]); w.ring(c, Z, 38, 9, 9, 14, W.BLUE)
    for q in range(3):
        a = -1.1 - 0.5 * q; o = np.array([math.cos(a), math.sin(a), 0]); w.ring(c + o * 62, Z, 18, 10, 10, 9, GOLD); w.plate(c + o * 122, Z, o, (11, 9, 78), GOLD); w.plate(c + o * 148 + np.array([-o[1], o[0], 0]) * 11, Z, np.array([-o[1], o[0], 0]), (10, 9, 16), GOLD)


def face_(w, c, k, T, H, name, mum=False):
    f = W.unit(np.array([-c[0] * 0.0012, -0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of " + name
    for e in (-1, 1):
        p = c + (s * 0.42 * e + u * 0.18 + f * 1.0) * 100 * k; w.ring(p + f * 8, f, 9 * k, 11, 17 * k, 8, JADE); w.ring(p, f, 23 * k, 10, 17 * k, 11, W.BLUE); w.part = "brow of " + name; w.plate(p + u * 40 * k, f, W.unit(s + u * 0.35 * e * (1 if mum else -1)), (11 * k, 12, 44 * k), RUBY); w.part = "eye of " + name
    w.part = "nose of " + name; w.plate(c + (f * 1.06 - u * 0.1) * 100 * k, f, u, (22 * k, 34, 42 * k), GOLD); w.part = "mouth of " + name; w.plate(c + (f * 1.0 - u * 0.52) * 100 * k, f, s, (12 * k, 13, 52 * k), RUBY); w.part = "hair of " + name; n = 14
    for q in range(n):
        a = -0.25 + (math.pi + 0.5) * q / (n - 1) if not mum else -1.0 + (math.pi + 2.0) * q / (n - 1); o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 128 * k - f * 14 * k, W.unit(o), np.cross(f, o), (60 * k, 26, (364 if not mum else 520) * k / n * 0.92), H)
    w.part = "head of " + name; orb(w, c, np.array([100, 108, 96]) * k, 52, T, 14)


def family(w):
    face_(w, np.array([-700.0, 330.0, 560.0]), 1.05, GOLD, RUBY, "father"); face_(w, np.array([700.0, 330.0, 560.0]), 1.0, GOLD, JADE, "mother", True); face_(w, np.array([-170.0, 660.0, 480.0]), 0.7, JADE, RUBY, "a boy who is a funny colour"); face_(w, np.array([90.0, 680.0, 470.0]), 0.7, GOLD, W.BLUE, "a girl", True); w.part = "mirror with dice on it"; c = np.array([260.0, 640.0, 650.0]); w.plate(c, Z, X, (44, 16, 128), W.BLUE)
    for q in range(2):
        d = c + np.array([-20.0 + 40 * q, -80 - 26 * q, 12]); w.plate(d + UP * 36, Z, UP, (5, 5, 46), W.BLUE)
        for m, n in ((X, UP), (UP, Z), (Z, X)):
            for e in (-1, 1):
                w.plate(d + m * 15 * e, m, n, (27, 5, 27), RUBY)
        w.plate(d + Z * 21, Z, UP, (7, 5, 7), W.BLUE); w.plate(d + np.array([8.0, 8, 21]), Z, UP, (6, 5, 6), W.BLUE); w.plate(d + np.array([-8.0, -8, 21]), Z, UP, (6, 5, 6), W.BLUE)
    w.part = "steering wheel"; c = np.array([-830.0, 40.0, 520.0]); g = W.unit(np.array([0.5, 0.3, 1.0])); w.ring(c, g, 104, 23, 22, 24, RUBY); w.ring(c, g, 22, 26, 20, 8, W.BLUE)
    for q in range(3):
        a = math.pi / 2 + 2.094 * q; s = W.unit(np.cross(UP, g)); o = s * math.cos(a) + np.cross(g, s) * math.sin(a); w.plate(c + o * 62, g, o, (16, 14, 62), W.BLUE)
    w.part = "dog asleep"; c = np.array([460.0, 120.0, 740.0]); orb(w, c, np.array([54, 46, 46]), 28, RUBY, 12); w.plate(c + np.array([0, -18.0, 56]), Z, X, (36, 40, 46), GOLD); w.plate(c + np.array([0, -6.0, 80]), Z, X, (14, 10, 20), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([58.0 * e, -8, 14]), W.unit(X * e + Z), W.unit(UP - X * 0.2 * e), (36, 13, 78), GOLD); w.plate(c + np.array([24.0 * e, 18, 48]), Z, W.unit(X + UP * 0.3 * e), (7, 9, 26), W.BLUE)
    w.part = "sheep"
    for q in range(5):
        c = np.array([880.0 - 8 * q, -120.0 - 30 * (q % 2), 400.0 - 110 * q])
        if np.linalg.norm(c) < 1040:
            orb(w, c, np.array([30, 30, 42]), 14, W.BLUE, 10); w.plate(c + np.array([-6.0, 10, 54]), X, UP, (22, 24, 30), RUBY)
            for e in (-1, 1):
                w.plate(c + np.array([0, -44.0, 20 * e]), X, UP, (8, 8, 32), RUBY)


def build(w):
    tin(w)
    family(w)
    rubbish(w)
    box(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sweet on the lid", "word on the lid", "lid of the tin", "edge of the lid", "side of the tin", "powder", "wall of the glove box", "small lamp", "light of the small lamp", "flap that hangs down", "map folded the wrong way", "road on the map", "torch", "handbook", "car on the handbook", "banana with spots", "sun glasses with one arm", "toy car", "key that fits nothing", "eye of father", "head of father", "eye of mother", "head of mother", "eye of a boy who is a funny colour", "head of a boy who is a funny colour", "eye of a girl", "head of a girl", "mirror with dice on it", "steering wheel", "dog asleep", "sheep")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rushhour", "membrane": "Trafficjam", "cytoplasm": ("Button", "streams"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
