"""Class Four, Saint Werburgh's Primary, on a Friday afternoon, with the windows open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, turned, line

KEY = "showandtell"
SEED = 5564
NAME = "He Has Brought It for Show and Tell"
DESCRIPTION = "Susan has brought a shell. Everybody had a listen. Paul has got a conker that beat eleven others, and Janet has got a tooth, and it is not one of hers. The core is the globe from the teacher's desk. Then it was Timothy's turn. Timothy does not say very much, as a rule, and he sits near the back. He stood up, and he said, this is my dragon. He said that it was a boy one, and that he found it, and that it likes toast. He said that they can live to be nine hundred. Nobody put a hand up. It came in by the big doors, and it has gone right round the room behind the desks, and its tail has knocked over the nature table. It is being ever so good. Miss Bell is under her desk. She has asked, in quite a small voice, if it does anything. Timothy has turned round to it, and he has said, go on then."
ORIGIN = {
    "maker": "the dragon",
    "today": "who is being ever so good and likes toast",
    "needs": "a school globe with lands and seas on a brass stand, a dragon with horns and a long neck who goes right round the room behind the children, with scales, back spikes, two wings, a tail with a point and a puff of smoke, eight children at desks with lids who hold up a shell, a conker, a tooth, a boat and a toy bear, tall windows, pictures on a string and a floor of wood blocks",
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


def globe(w):
    A = W.unit(np.array([0.38, 0.90, 0.10])); a0 = W.unit(np.cross(A, Z)); b0 = np.cross(A, a0); r = np.random.default_rng(12); blobs = [(W.unit(np.array(p, float)), s) for p, s in (((0.1, 0.45, 0.9), 0.36), ((0.3, -0.1, 0.95), 0.30), ((-0.65, 0.35, 0.65), 0.34), ((-0.5, -0.45, 0.72), 0.26), ((0.85, 0.3, 0.4), 0.3), ((0.75, -0.5, 0.4), 0.24), ((0.2, 0.2, -1), 0.5), ((-0.9, 0.0, -0.3), 0.3))]; w.part = "brass stand of the globe"
    w.rod([(A * math.cos(v) + a0 * math.sin(v)) * 526 for v in np.linspace(-0.14, math.pi + 0.14, 23)], 40, 22, 72, GOLD, normal=b0)
    for e in (-1, 1):
        w.plate(A * 512 * e, A, a0, (44, 34, 44), RUBY)
    w.part = "globe"
    for m in range(15):
        v = -1.33 + 0.19 * m; R = 484 * math.cos(v); n = max(6, int(2 * math.pi * R / 88))
        for q in range(n):
            a = 2 * math.pi * q / n; u = a0 * math.cos(a) + b0 * math.sin(a); d = u * math.cos(v) + A * math.sin(v); land = any(math.acos(max(-1, min(1, d @ b))) < s * (0.85 + 0.3 * r.random()) for b, s in blobs); w.part = "land on the globe" if land else "sea on the globe"; w.plate(d * (486 if land else 478), d, np.cross(A, u), (88, 20 if land else 11, 2 * math.pi * R / n - 5), (GOLD if v > 0.2 else JADE) if land else W.BLUE)


class Bigger:
    """Draws the same things K times as large, standing at OFF."""

    def __init__(self, w, k, off):
        self.__dict__.update(w=w, k=k, off=off)

    def __setattr__(self, name, value):
        setattr(self.w, name, value)

    def plate(self, c, n, a, size, t):
        self.w.plate(c * self.k + self.off, n, a, tuple(q * self.k for q in size), t)

    def ring(self, c, n, r, a, b, count, t):
        self.w.ring(c * self.k + self.off, n, r * self.k, a * self.k, b * self.k, count, t)

    def rod(self, p, a, b, step, t, **kw):
        self.w.rod([q * self.k + self.off for q in p], a * self.k, b * self.k, step * self.k, t, **kw)


SPINE = [np.array(p, float) for p in ((-470, 230, 620), (-610, 370, 530), (-740, 380, 370), (-810, 250, 190), (-800, 80, 40), (-760, -80, -90), (-700, -190, -300), (-480, -210, -560), (-160, -200, -690), (180, -210, -680), (480, -230, -540), (700, -250, -310), (800, -270, -60), (820, -200, 160), (800, -60, 300), (740, 90, 380))]


def dragon(w):
    P = W.resample(np.array(SPINE), 58.0); n = len(P); h = P[0]; real = w; w = Bigger(real, 1.35, h * (1 - 1.35)); f = W.unit(np.array([0.74, -0.34, 0.50])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the dragon"
    for e in (-1, 1):
        o = h + f * 54 + s * 48 * e + u * 34; w.ring(o, W.unit(f + s * 0.4 * e), 19, 14, 13, 9, W.BLUE); w.plate(o + f * 9, W.unit(f + s * 0.4 * e), u, (9, 10, 25), RUBY)
    w.part = "snout of the dragon"; w.rod([h + f * 66 - u * 12, h + f * 112 - u * 18, h + f * 160 - u * 22], 74, 46, 48, JADE, normal=u, taper=lambda t: 1.05 - 0.3 * t)
    for e in (-1, 1):
        w.ring(h + f * 178 + s * 22 * e + u * 14, W.unit(f + u * 0.7), 9, 14, 9, 8, RUBY); w.plate(h + f * 150 + s * 28 * e - u * 58, u, f, (12, 24, 12), W.BLUE)
    w.part = "horn of the dragon"
    for e in (-1, 1):
        w.rod([h + u * 48 + s * 34 * e, h + u * 92 + s * 54 * e - f * 30, h + u * 128 + s * 62 * e - f * 76, h + u * 144 + s * 56 * e - f * 120], 26, 24, 44, GOLD, normal=f, taper=lambda t: 1.1 - 0.7 * t); w.plate(h + s * 82 * e + u * 8 - f * 18, W.unit(s * e + f), u + s * 0.8 * e, (44, 10, 58), RUBY)
    w.part = "head of the dragon"; orb(w, h, 66, 26, JADE, 12); w.part = "puff of smoke"
    for q, (a, R) in enumerate(((206.0, 9), (232.0, 13))):
        c = h + f * a * 0.94 + UP * 0.35 * (a - 200) + s * 14 * (-1) ** q
        if np.linalg.norm(c) > 540:
            orb(w, c, R, 9, W.BLUE, 9)
    w = real
    for i in range(1, n):
        d = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); c = P[i]; t = i / n; R = 58 + 52 * math.sin(math.pi * min(1, max(0, (t - 0.05) / 0.72))) if t < 0.77 else 58 * (1 - (t - 0.77) / 0.23) + 13
        if np.linalg.norm(c) + R > 1090:
            c = c * (1090 - R) / np.linalg.norm(c)
        w.part = "dragon"; w.ring(c, d, R, 50, 18, max(8, int(R / 6)), JADE if i % 4 else GOLD); w.part = "spike of the dragon"; up = W.unit(UP - d * (UP @ d)) if abs(d[1]) < 0.9 else W.unit(-c)
        if i % 2 == 0:
            w.rod([c + up * (R + 10), c + up * (R + 34 + 14 * math.sin(math.pi * t))], 14, 38, 28, RUBY, normal=np.cross(up, d), taper=lambda v: 1.2 - 0.8 * v)
    w.part = "point of the tail"; e0 = P[-1]; d = W.unit(P[-1] - P[-3]); a = W.unit(np.cross(d, Z)); w.plate(e0 + d * 46, Z, d, (30, 14, 60), RUBY)
    for e in (-1, 1):
        w.plate(e0 + d * 26 + a * 26 * e, Z, d - a * 0.9 * e, (18, 13, 58), RUBY)
    w.part = "wing of the dragon"; r0 = np.array([-790.0, 60.0, -120.0])
    for q in range(5):
        a = 1.9 - 0.24 * q; tip = np.array([-560.0 + 130 * q, 640.0 + 60 * math.sin(q * 0.8) - 22 * q, -330.0 - 60 * q]); w.rod([r0 + (tip - r0) * v for v in np.linspace(0.12, 1, 9)], 17, 17, 90, GOLD, normal=Z)
        if q < 4:
            t2 = np.array([-560.0 + 130 * (q + 1), 640.0 + 60 * math.sin((q + 1) * 0.8) - 22 * (q + 1), -330.0 - 60 * (q + 1)])
            for m in range(6):
                v = 0.36 + 0.115 * m; A0 = r0 + (tip - r0) * v; B0 = r0 + (t2 - r0) * v; c = (A0 + B0) / 2; k = np.linalg.norm(B0 - A0)
                if k > 26 and np.linalg.norm(c) > 560:
                    w.plate(c, np.cross(B0 - A0, tip - r0), B0 - A0, (84, 9, k - 20), RUBY if (q + m) % 2 else JADE)


def pupil(w, x, z, y, t, thing):
    h = np.array([x, y + 226, z]); f = W.unit(np.array([0.0, 130.0, 1080.0]) - h); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "child"
    for e in (-1, 1):
        w.ring(h + f * 42 + s * 16 * e + u * 4, f, 12, 9, 8, 8, W.BLUE); w.plate(h + f * 47 + s * 16 * e + u * 4, f, u, (8, 8, 10), RUBY)
    w.plate(h + f * 45 - u * 18, f, s, (9, 9, 22), RUBY); orb(w, h, 41, 16, GOLD, 10); w.part = "hair of a child"
    for q in range(5):
        a = -1.1 + 0.55 * q; w.plate(h + u * 57 * math.cos(a) + s * 57 * math.sin(a) + f * 4, u * math.cos(a) + s * math.sin(a), f, (27, 14, 50), t)
    w.part = "child"
    for m in range(3):
        w.ring(h - UP * (58 + 34 * m), UP, (34, 42, 44)[m], 31, 14, 11, t)
    g = h + s * 74 + f * 40 + UP * 24; w.rod([h - UP * 54 + s * 42, h - UP * 50 + s * 76 + f * 20, g - UP * 34], 16, 15, 36, t, normal=f); w.part = "thing for show and tell"
    if thing == 0:
        for m in range(5):
            w.ring(g + s * (-18 + 10 * m), s, 26 - 5 * m, 10, 10, 9, GOLD if m % 2 else W.BLUE)
    elif thing == 1:
        w.plate(g + UP * 22, f, UP, (4, 5, 66), W.BLUE); orb(w, g - UP * 22, 19, 9, RUBY, 9)
    elif thing == 2:
        w.plate(g + UP * 8, f, UP, (28, 18, 24), W.BLUE); w.plate(g - UP * 12 + s * 8, f, UP, (9, 14, 18), W.BLUE); w.plate(g - UP * 12 - s * 8, f, UP, (9, 14, 18), W.BLUE)
    elif thing == 3:
        w.plate(g - UP * 8, UP, s, (24, 18, 66), RUBY); w.plate(g + UP * 26, f, UP, (6, 6, 50), GOLD); w.plate(g + UP * 28 + s * 16, f, UP, (26, 6, 38), W.BLUE)
    else:
        orb(w, g + UP * 14, 17, 7, GOLD, 8); w.ring(g - UP * 14, UP, 14, 24, 11, 8, GOLD)
        for e in (-1, 1):
            w.plate(g + UP * 34 + s * 14 * e, f, UP, (11, 8, 11), GOLD)
    w.part = "desk"; b = np.array([x, y + 90, z + 84]); w.plate(b, W.unit(UP + Z * 0.22), X, (96, 16, 170), GOLD if t != GOLD else RUBY); w.plate(b + UP * -46 + Z * 40, Z, X, (62, 14, 160), W.BLUE)
    for e in (-1, 1):
        w.plate(b + X * 72 * e - UP * 62, X, UP, (74, 13, 100), RUBY)


def class_room(w):
    T = (RUBY, W.BLUE, GOLD, RUBY)
    for q, (x, z, y) in enumerate(((-260.0, 690.0, -560.0), (260.0, 690.0, -560.0), (-420.0, 440.0, -520.0), (420.0, 440.0, -520.0), (-640.0, 420.0, -480.0), (640.0, 420.0, -480.0), (-600.0, 130.0, -400.0), (600.0, 130.0, -400.0))):
        pupil(w, x, z, y, T[(q * 3 + q // 2) % 4], q % 5)
    w.part = "tall window"
    for q in range(3):
        c = np.array([870.0, 220.0, 300.0 - 270 * q])
        if np.linalg.norm(c) < 960:
            for i in (-1, 1):
                for m in (-1, 0, 1):
                    w.plate(c + np.array([0, 118 * m, 48 * i]), X, UP, (86, 12, 108), W.BLUE)
            for i in (-1, 1):
                w.plate(c + np.array([-6, 0, 102 * i]), X, UP, (20, 26, 350), GOLD)
            w.plate(c - UP * 184, X, Z, (20, 40, 210), GOLD)
    w.part = "picture on a string"
    for q in range(9):
        v = (q - 4) / 4; p = np.array([500 * v, 500 + 50 * v * v, 330.0]); w.plate(p, Z, UP + X * 0.12 * (-1) ** q, (74, 9, 60), (W.BLUE, RUBY, GOLD)[q % 3]); w.plate(p + Z * 12, Z, UP + X * 0.4, (26, 8, 26), (GOLD, W.BLUE, JADE)[q % 3]); w.plate(p + UP * 44, UP, X, (7, 7, 108), W.BLUE)
    w.part = "wood block of the floor"
    for i in range(-8, 9):
        for j in range(16):
            p = np.array([i * 98.0, GROUND - 6, 770.0 - 98 * j])
            if np.linalg.norm(p) < 1055:
                for k in (-1, 1):
                    o = (X if (i + j) % 2 else Z); w.plate(p + o * 24 * k, UP, Z if (i + j) % 2 else X, (44, 13, 92), W.BLUE if (i + j) % 2 else RUBY)


def build(w):
    globe(w)
    dragon(w)
    class_room(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass stand of the globe", "globe", "land on the globe", "sea on the globe", "eye of the dragon", "snout of the dragon", "horn of the dragon", "head of the dragon", "puff of smoke", "dragon", "spike of the dragon", "point of the tail", "wing of the dragon", "child", "hair of a child", "thing for show and tell", "desk", "tall window", "picture on a string", "wood block of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Script", "cytoplasm": ("Bubbles", "braid"), "sky": "Horizon"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
