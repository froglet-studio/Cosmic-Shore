"""The village green at Nether Wallop Parva, the day after the storm, or possibly a year after it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "bitaboutrain"
SEED = 5522
NAME = "He Did Not Read the Bit About Rain"
DESCRIPTION = "He only stopped to ask the way. The core is Sir Percival, and he had just put up his hand to point, and then it came on to rain. It was in the instructions. It was on page four, under Care of Your Armour, and he had meant to look at it. That was in the spring of last year. He cannot move at all, apart from his eyes. The village was very nice about it. For the first week somebody brought him soup. Then Mrs Oddy said that it was a shame to waste that arm, and she put a line up, from his hand to the oak. They do the whites on a Monday. There is a family of robins in his visor, and he has been told not to talk while they are sitting. He has never been so happy. He was on his way to a dragon. Yesterday a boy came by with an oil can, and he looked up at him, and he said, shall I? Sir Percival has asked him to come back on Tuesday, when the sheets are dry."
ORIGIN = {
    "maker": "the robin",
    "today": "who has four in the visor",
    "needs": "a great helmet with a crest, a visor that is up, slots, rivets and patches of rust, two eyes that look sideways, a nest in the visor with a robin and four small beaks, a tall plume, shoulder plates and an arm that points, a washing line on both sides with sheets, shirts, socks and long johns on pegs that run away from you, a shield that somebody uses for a notice board, an oil can, a boy with a cap, a duck pond with ducks, cottages with thatched roofs and small clouds",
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
def helmet(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "eye that looks sideways"
    for e in (-1, 1):
        p = f(140.0 * e, 40.0, 536); g = W.unit(p + Z * 360); w.plate(p + g * 18 + X * 28 - UP * 4, g, UP, (70, 20, 62), RUBY); w.ring(p + g * 2 + X * 6, g, 92, 24, 26, 18, RUBY); w.rod([p + g * 6 + np.array([x, 138.0 - 0.0035 * x * x + 8 * e * x / 80, 0]) for x in (-76.0, -25.0, 25.0, 76.0)], 30, 22, 48, RUBY, normal=g)
    w.part = "small beak"; c = np.array([-96.0, 236.0, 590.0])
    for q in range(4):
        h = c + np.array([-54.0 + 36 * q, 40 + 10 * (q % 2), 26]); f2 = W.unit(np.array([0.1, 0.75, 0.65])); w.plate(h + UP * 20 + X * 7, W.unit(X), f2, (15, 7, 26), GOLD); w.plate(h + UP * 20 - X * 7, W.unit(X), f2, (15, 7, 26), GOLD); orb(w, h, 15, 7, JADE, 8)
    w.part = "nest in the visor"
    for m in range(3):
        w.ring(c + UP * (16 - 24 * m), UP, 84 - 12 * m, 23, 24, 15 - m, W.BLUE if m % 2 else GOLD)
    w.part = "robin"; b = c + np.array([176.0, 40, 20]); orb(w, b, np.array([34, 36, 32]), 17, JADE, 10); orb(w, b + np.array([-8.0, 46, 14]), 23, 12, JADE, 9); w.plate(b + np.array([-18.0, 48, 46]), UP, Z, (11, 9, 22), GOLD); w.plate(b + np.array([-8.0, 4, 38]), Z, UP, (44, 10, 48), RUBY); w.rod([b + np.array([26.0, 6, -14]), b + np.array([72.0, 34, -30])], 22, 9, 26, JADE, normal=Z)
    for e in (-1, 1):
        w.rod([b + np.array([10.0 * e, -36, 0]), b + np.array([10.0 * e, -62, 4])], 6, 6, 22, GOLD, normal=Z)
    w.part = "visor that is up"
    for m in range(3):
        for q in range(13):
            a = math.pi * (0.06 + 0.88 * q / 12); r = 552.0; y = 196 + 66 * m - 34 * abs(math.cos(a)); s = math.sqrt(max(100.0, r * r - y * y)); d = np.array([math.cos(a) * s, y, math.sin(a) * s]); w.plate(d, W.unit(d), UP, (58, 24, math.pi * 0.88 * s / 12.6), JADE if m != 1 or q % 2 else GOLD)
    w.part = "slot of the helmet"
    for e in (-1, 1):
        for i in range(3):
            for j in range(4):
                p = f((66.0 + 58 * j) * e, -134.0 - 62 * i, 512); w.plate(p, W.unit(p), UP, (34, 10, 15), RUBY)
    w.part = "crest of the helmet"
    for q in range(15):
        a = -0.35 + 2.3 * q / 14; d = np.array([0, math.sin(a + 0.4), math.cos(a + 0.4)]); 
        if d[1] > 0.60:
            w.plate(d * 560, X, d, (78, 26, 118), GOLD)
    for q in range(6):
        w.plate(f(0, -56.0 - 62 * q, 522), Z, UP, (54, 30, 40), GOLD)
    w.part = "rivet"
    for m in (-1, 1):
        for q in range(26):
            a = 2 * math.pi * q / 26; y = -88.0 if m > 0 else -350.0; s = math.sqrt(508.0 ** 2 - y * y); d = np.array([math.cos(a) * s, y, math.sin(a) * s]); w.plate(d, W.unit(d), UP, (20, 16, 20), JADE)
    r = np.random.default_rng(5); w.part = "steel of the helmet"
    for m in range(14):
        b = -1.35 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 112)); 
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); rust = math.sin(3 * d[0] + 5 * d[1] + 1) * math.sin(4 * d[2] - 3 * d[0]) > 0.35; w.part = "patch of rust" if rust else "steel of the helmet"; w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), GOLD if rust else W.BLUE)
    w.part = "tall plume"
    for q in range(15):
        t = q / 14.0; p = np.array([-30 + 330.0 * t ** 1.6, 570.0 + 420 * t - 330 * t ** 3, 250.0 + 60 * t]); s = W.unit(np.array([528.0 * t ** 0.6, 420 - 990 * t * t, 60]))
        o = W.unit(np.cross(Z, s))
        for e in (-1, 0, 1):
            for m in ((0, 1) if e else (0,)):
                w.plate(p + o * (40 + 60 * m) * e - Z * 14 * abs(e) - s * 26 * m * abs(e), Z, W.unit(o * e + s * 0.9) if e else s, (40, 20, 74 if e else 56), RUBY)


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


def washing(real):
    w = real
    r = np.random.default_rng(9)
    for e in (-1, 1):
        L = [np.array([(600.0 + 20 * math.sin(s * 3)) * e, 300.0 - 60 * math.sin(math.pi * s), 690.0 - 1380 * s]) for s in np.linspace(0, 1, 12)]; w.part = "washing line"; w.rod([p + UP * 16 for p in L], 11, 11, 66, W.BLUE, normal=UP); T = lambda s: L[min(10, int(s * 11))] * (1 - (s * 11 - min(10, int(s * 11)))) + L[min(10, int(s * 11)) + 1] * (s * 11 - min(10, int(s * 11)))
        things = ("shirt", "sheet", "sock", "long johns", "sheet", "shirt", "sock", "sheet")
        for k in range(6):
            s = 0.07 + 0.17 * k; c = T(s); w = Bigger(real, 1.65, c * (1 - 1.65)); u = W.unit(T(min(1, s + 0.03)) - T(max(0, s - 0.03))); n = W.unit(np.cross(UP, u)); t = (W.BLUE, RUBY, GOLD, W.BLUE)[(k + (e > 0)) % 4]; blow = n * 26 * e * -1; w.part = "washing on the line"; kind = things[(k + 3 * (e > 0)) % 8]
            if kind == "sheet":
                for i in range(3):
                    for j in range(4):
                        w.plate(c + u * (52.0 * (i - 1)) - UP * (24 + 52 * j) + blow * (j * j / 9.0), W.unit(n + UP * 0.1 * j), UP, (50, 9, 49), t if (i + j) % 2 else W.BLUE)
            elif kind == "shirt":
                for i in range(2):
                    for j in range(3):
                        w.plate(c + u * (46.0 * (i - 0.5)) - UP * (22 + 50 * j) + blow * (j * 0.3), n, UP, (44, 11, 47), t)
                for a in (-1, 1):
                    w.rod([c + u * 52 * a - UP * 16, c + u * 92 * a - UP * 60 + blow * 0.4, c + u * 100 * a - UP * 112 + blow * 0.8], 36, 11, 38, t, normal=n)
            elif kind == "sock":
                for a in (-1, 0, 1):
                    p = c + u * 48 * a; w.rod([p - UP * 4, p - UP * 74], 27, 13, 34, t, normal=n); w.plate(p - UP * 84 + u * 14, n, u, (24, 13, 50), t)
            else:
                w.plate(c - UP * 22, n, u, (44, 12, 104), t)
                for a in (-1, 1):
                    w.rod([c + u * 28 * a - UP * 48, c + u * 34 * a - UP * 120 + blow * 0.4, c + u * 32 * a - UP * 196 + blow], 42, 12, 46, t, normal=n)
            w.part = "peg"
            for a in (-1, 1):
                w.plate(c + u * 34 * a + UP * 14 + n * 11, n, UP, (9, 9, 26), GOLD)
        w = real
    w.part = "shoulder plate"
    for e in (-1, 1):
        for m in range(4):
            w.ring(np.array([(360.0 + 48 * m) * e, -420.0 - 14 * m, 210.0]), W.unit(np.array([e, 0.35, 0])), 150 - 10 * m, 74, 20, 16, JADE if m % 2 else GOLD)
    w.part = "arm that points"; P = [np.array([-540.0, -400.0, 260.0]), np.array([-700.0, -240.0, 420.0]), np.array([-660.0, -20.0, 600.0]), np.array([-618.0, 230.0, 690.0])]; w.rod(P, 104, 80, 62, W.BLUE, normal=Z, taper=lambda t: 1 - 0.35 * t); w.ring(P[1], W.unit(P[2] - P[1]), 74, 34, 16, 13, GOLD)


def green(w):
    w.part = "oil can"; c = np.array([190.0, -420.0, 760.0])
    for m in range(4):
        w.ring(c + UP * (22 * m - 40), UP, 40 - 8 * m, 24, 13, 12 - m, GOLD)
    w.rod([c + UP * 40, c + np.array([-26.0, 86, 10]), c + np.array([-70.0, 118, 16])], 14, 14, 30, W.BLUE, normal=Z, taper=lambda t: 1 - 0.4 * t); w.ring(c + np.array([44.0, 6, 0]), Z, 22, 13, 11, 9, RUBY); w.part = "boy with a cap"; h = np.array([330.0, -300.0, 720.0]); f = W.unit(np.array([-0.35, 0.55, 0.45])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.ring(h + s * 14 * e + f * 38, f, 10, 8, 8, 8, W.BLUE)
    orb(w, h, 36, 19, GOLD, 10); w.ring(h + UP * 28, UP, 27, 16, 30, 10, RUBY); w.plate(h + UP * 24 + f * 46, W.unit(UP + f * 0.2), s, (32, 9, 44), RUBY)
    for m in range(3):
        w.ring(h - UP * (50 + 30 * m), UP, 28 + 4 * m, 27, 14, 10, RUBY if m % 2 else W.BLUE)
    w.rod([h + np.array([-30.0, -52, 10]), h + np.array([-76.0, -60, 26]), h + np.array([-104.0, -84, 34])], 20, 18, 30, GOLD, normal=Z)
    for e in (-1, 1):
        w.rod([h + np.array([16.0 * e, -138, 0]), h + np.array([18.0 * e, -210, 0])], 22, 22, 34, JADE, normal=Z)
    w.part = "notice on the shield"; c = np.array([-280.0, -350.0, 700.0]); g = W.unit(np.array([0.15, 0.35, 0.93])); u = W.unit(np.cross(g, X)); u = u if u[1] > 0 else -u
    for x, y, a in ((-36.0, 44.0, 0.1), (38.0, 50.0, -0.15), (4.0, -18.0, 0.05)):
        w.plate(c + g * 16 + X * x + u * y, g, W.unit(u + X * a), (46, 7, 58), W.BLUE); w.plate(c + g * 24 + X * x + u * (y + 20), g, X, (9, 9, 9), GOLD)
    w.part = "shield"
    for i in range(5):
        hw = (88, 88, 82, 62, 30)[i]
        for e in (-1, 1):
            w.plate(c + X * hw / 2 * e + u * (80 - 44 * i), g, X, (41, 13, hw - 4), RUBY if (i + (e > 0)) % 2 else JADE)
    w.part = "duck"
    for x, z in ((-120.0, 700.0), (30.0, 640.0), (110.0, 720.0)):
        c = np.array([x, -540.0, z]); orb(w, c, np.array([34, 20, 24]), 12, W.BLUE, 9); orb(w, c + np.array([30.0, 32, 6]), 15, 7, JADE, 8); w.plate(c + np.array([52.0, 30, 8]), UP, X, (13, 8, 20), GOLD)
    w.part = "duck pond"
    for m in range(4):
        w.ring(np.array([0, -590.0, 600.0]), UP, 44 + 44 * m, 10, 26, 12 + 6 * m, W.BLUE if m % 2 else JADE)
    for k, (x, z, t) in enumerate(((-560.0, -420.0, RUBY), (-250.0, -640.0, JADE), (200.0, -660.0, RUBY), (560.0, -430.0, JADE))):
        c = np.array([x, -330.0, z]); g = W.unit(np.array([-x * 0.4, 0, 500.0])); s = W.unit(np.cross(UP, g)); w.part = "thatched roof"
        for m in range(4):
            for e in (-1, 1):
                w.plate(c + UP * (92 + 30 * m) + g * e * (84 - 24 * m), W.unit(g * e + UP * 0.8), s, (42, 20, 236 - 20 * m), GOLD)
        w.part = "cottage"
        for i in range(3):
            for j in range(2):
                p = c + s * 72 * (i - 1) + UP * (38 - 66 * j) + g * 56; w.plate(p, g, s, (62, 16, 68), RUBY if (i == 1 and j == 1) else W.BLUE)
                if i != 1 and j == 0:
                    w.plate(p + g * 16, g, UP, (30, 10, 30), GOLD)
        w.plate(c + s * 74 + UP * 218, g, UP, (84, 34, 36), RUBY)
    w.part = "small cloud"
    for x, y, z in ((-330.0, 700.0, 380.0), (360.0, 760.0, 200.0), (-60.0, 960.0, -60.0)):
        for q in range(3):
            orb(w, np.array([x + 58 * (q - 1), y + 14 * (q == 1), z]), 42 if q == 1 else 30, 18 if q == 1 else 11, W.BLUE, 10)


def build(w):
    helmet(w)
    green(w)
    washing(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye that looks sideways", "small beak", "nest in the visor", "robin", "visor that is up", "slot of the helmet", "crest of the helmet", "rivet", "patch of rust", "steel of the helmet", "tall plume", "washing line", "washing on the line", "peg", "shoulder plate", "arm that points", "oil can", "boy with a cap", "notice on the shield", "shield", "duck", "duck pond", "thatched roof", "cottage", "small cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Weatherworks", "cytoplasm": ("Sock", "streams"), "sky": "Justbehindtheears"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Gallus", "element": "Charge", "count": 3},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
