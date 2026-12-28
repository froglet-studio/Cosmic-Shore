"""The basket of a hot air balloon, two thousand feet over Somerset, with a hen in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "somewherequiet"
SEED = 5498
NAME = "She Was Looking for Somewhere Quiet"
DESCRIPTION = "It was in a field, and it was the right size, and it had straw in it. The core is the hen. She sat down at six o'clock this morning, and shut her eyes, and at half past six the field went away. She has not moved. She does not hold with it. There are two men in here with her, in leather hats, and one of them is called Sir Humphrey, and they are going to be the first people ever to have breakfast above the clouds. They have brought a table, and a pot of coffee, and a frying pan. They have brought everything except the eggs. They have both just thought of it at the same time. They are looking at her very politely. She has got one eye open. She has seen that look before. There is one under her, as it happens. It is still warm. She would like to know what they are going to do about getting her home. The swift has never been overtaken by a hen."
ORIGIN = {
    "maker": "the swift",
    "today": "who has never been overtaken by a hen",
    "needs": "a very big hen with a comb and a beak and folded wings and scalloped feathers and one eye open, straw, an egg showing under her, a basket woven in squares whose walls go away from you with a padded rim, ropes that go up to a ring, the mouth of a striped balloon with a flame under it, sandbags, a coffee pot and cups and a frying pan with nothing in it, two men in leather hats and goggles who are both looking, a telescope, a barometer, clouds, a slice of toast on a fork, and a swift",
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


def head_(w):
    h = np.zeros(3); fw = W.unit(np.array([-0.95, -0.05, 0.75])); s = W.unit(np.cross(UP, fw)); u = np.cross(fw, s); w.part = "beak of the hen"
    for e in (-1, 1):
        for m in range(3):
            w.plate(h + fw * (112 + 27 * m) - u * (14 - 15 * e + 7 * m), fw, s, (28 - 6 * m, 26, 66 - 20 * m), GOLD)
    w.part = "eye that is open"; p = h + (s * 0.62 + u * 0.24 + fw * 0.86) * 104; d = W.unit(s * 0.5 + fw); w.ring(p + d * 12, d, 13, 15, 22, 9, RUBY); w.ring(p + d * 3, d, 38, 13, 22, 14, W.BLUE); w.part = "eye that is shut"
    for q in range(5):
        t = -1 + 0.5 * q; w.plate(h + (-s * (0.62 - 0.0) + u * (0.18 + 0.07 * t * t) + fw * 0.88) * 108 + s * 25 * t, W.unit(-s * 0.5 + fw), W.unit(s + u * 0.4 * t), (14, 17, 24), JADE)
    w.part = "comb of the hen"
    for q in range(5):
        t = q / 4; c = h + u * (116 + 34 * math.sin(math.pi * t)) + fw * (90 - 130 * t)
        w.plate(c, s, u, (44, 28, (62, 86, 96, 80, 54)[q]), RUBY)
    w.part = "wattle"
    for e in (-1, 1):
        w.plate(h + fw * 96 - u * 92 + s * 26 * e, W.unit(fw + s * 0.3 * e), u, (38, 22, 74), RUBY)
    w.part = "head of the hen"; orb(w, h, np.array([108, 110, 104]), 58, W.BLUE, 14)


def hen(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); h = np.array([-20.0, 300.0, 600.0]); head_(Bigger(w, 1.42, h)); w.part = "folded wing"
    for e in (-1, 1):
        for m in range(5):
            for q in range(6 - (m > 3)):
                a = e * (0.40 + 0.27 * q); b = 0.24 - 0.17 * m + 0.05 * q; d = f(a, b); t = W.unit(np.array([0.0, -0.45, -1.0]) - d * np.dot(np.array([0.0, -0.45, -1.0]), d) + X * 1e-3); w.plate(d * (546 - 7 * m), W.unit(d - t * 0.18), t, (76, 18, 142), RUBY if (m + q) % 2 else GOLD)
    w.part = "egg under her"; c = np.array([330.0, -440.0, 520.0]); orb(w, c, np.array([70, 88, 68]), 40, W.BLUE, 13); w.part = "scalloped feather"
    for m in range(12):
        b = 0.98 - 0.20 * m; R = 494 * math.cos(b); n = max(6, int(2 * math.pi * R / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); t = W.unit(-UP + d * d[1] + X * 1e-3)
            if np.dot(d * 494 - h, d * 494 - h) < 150 ** 2:
                continue
            w.plate(d * 494, W.unit(d - t * 0.16), t, (2 * math.pi * R / n - 6, 17, 92), W.BLUE if (2 * q + m) % 7 else GOLD); 
            if d[2] > -0.3 and b < 0.7:
                w.plate(d * 510 + t * 26, W.unit(d - t * 0.16), np.cross(d, t), (15, 9, 54), RUBY)
    w.part = "tail of the hen"
    for q in range(7):
        a = -0.6 + 0.2 * q; w.plate(np.array([math.sin(a) * 200, 420.0 + 130 * math.cos(a), -330.0]), W.unit(Z + UP * 0.3), W.unit(np.array([math.sin(a), 1.3, -0.4])), (66, 16, 240), RUBY if q % 2 else GOLD)


def basket(w):
    for k in range(9):
        z = 540.0 - 128 * k
        for e in (-1, 1):
            for q in range(6):
                p = np.array([(800.0 + 7 * (-1) ** (q + k)) * e, -540.0 + 104 * q, z])
                if 650 < np.linalg.norm(p) < 1086:
                    w.part = "basket weave"; w.plate(p, W.unit(X + Z * 0.16 * (-1) ** (q + k)), Z if (q + k) % 2 else UP, (98, 18, 122) if (q + k) % 2 else (122, 18, 98), GOLD if (q + k) % 2 else JADE)
            w.part = "padded rim"; p = np.array([800.0 * e, 88.0, z])
            if 650 < np.linalg.norm(p) < 1086:
                w.ring(p, Z, 38, 121, 18, 9, RUBY)
        for q in range(5):
            p = np.array([-600.0 + 300 * q, -620.0, z])
            if 650 < np.linalg.norm(p) < 1088:
                w.part = "floor of the basket"; w.plate(p, UP, X if (q + k) % 2 else Z, (121, 16, 290) if (q + k) % 2 else (290, 16, 121), JADE if (q + k) % 2 else GOLD)
    w.part = "straw"; r = np.random.default_rng(6)
    for q in range(130):
        a = r.uniform(0, 6.28); R = r.uniform(470, 700); p = np.array([math.sin(a) * R, -500 - 90 * r.uniform(), math.cos(a) * R]); w.plate(p, UP, W.unit(np.array([r.uniform(-1, 1), r.uniform(-0.2, 0.3), r.uniform(-1, 1)])), (7, 7, r.uniform(80, 140)), GOLD if q % 3 else W.BLUE)
    w.part = "rope to the balloon"
    for e in (-1, 1):
        for z in (430.0, 60.0, -330.0):
            w.rod([np.array([790.0 * e, 130.0, z]), np.array([330.0 * e, 720.0, z * 0.6])], 15, 15, 66, W.BLUE, normal=Z)
    w.part = "mouth of the balloon"
    for m in range(3):
        R = 330.0 + 90 * m; n = 22 if m < 3 else 0
        for q in range(n):
            a = 2 * math.pi * q / n; p = np.array([math.cos(a) * R, 800.0 + 70 * m, math.sin(a) * R])
            if 650 < np.linalg.norm(p) < 1094 and p[2] < 150:
                o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(p, W.unit(o - UP * 0.9), np.cross(UP, o), (112, 14, 2 * math.pi * R / n - 6), (RUBY, W.BLUE)[(q // 2) % 2])
    w.part = "flame of the balloon"
    for q in range(6):
        a = 2 * math.pi * q / 6; c = np.array([math.cos(a) * 60, 770.0, math.sin(a) * 60 - 60]); w.rod([c, c + UP * 60 + X * 10, c * np.array([0.3, 1, 0.6]) + UP * (120 + 20 * (q % 2))], 26, 22, 34, GOLD if q % 2 else RUBY, normal=Z, taper=lambda t: 1.2 - 0.8 * t)


def man_(w, c, f, k, T):
    s = W.unit(np.cross(UP, f)); u = np.cross(f, s); R = 94 * k; w.part = "polite eye"
    for e in (-1, 1):
        p = c + (s * 0.38 * e + u * 0.10 + f) * R; w.ring(p + f * 9, f, 8, 11, 15, 8, JADE); w.ring(p, f, 25 * k, 11, 14, 11, W.BLUE)
    w.part = "nose of a man"; orb(w, c + (f * 1.10 - u * 0.14) * R, 20, 9, RUBY, 10); w.part = "moustache"
    for e in (-1, 1):
        w.plate(c + (f * 1.03 - u * 0.44) * R + s * 30 * e, f, W.unit(s * e + u * 0.35), (20, 15, 58), T)
    w.part = "face of a man"; orb(w, c, np.array([90, 98, 86]) * k, 50, GOLD, 13); w.part = "leather hat"
    for m in range(3):
        w.ring(c + u * (52 + 30 * m) - f * 8, u, (96, 78, 38)[m] * k, (30, 30, 14)[m], (16, 20, 60)[m], (17, 14, 9)[m], RUBY)
    w.part = "goggles pushed up"
    for e in (-1, 1):
        w.ring(c + u * 76 + s * 36 * e + f * 92, W.unit(f + u * 0.4), 28, 18, 11, 11, JADE)
    w.part = "scarf in the wind"; w.ring(c - u * R * 1.12, u, R * 0.72, 32, 24, 14, W.BLUE); w.rod([c - u * R * 1.1 + s * 70, c - u * R * 1.0 + s * 150, c - u * R * 1.2 + s * 230], 38, 11, 44, W.BLUE, normal=f)


def breakfast(w):
    w.part = "frying pan with nothing in it"; c = np.array([480.0, -330.0, 720.0]); g = W.unit(np.array([-0.15, 0.7, 1.0])); w.ring(c + g * 12, g, 88, 30, 14, 18, JADE)
    for m in range(2):
        w.ring(c, g, 54 - 34 * m, 12, 36, 13 - 6 * m, RUBY)
    d = W.unit(np.cross(g, UP)); d = d * np.sign(d[0]); w.rod([c + d * 100, c + d * 230], 26, 17, 44, GOLD, normal=g); w.part = "coffee pot"; c = np.array([-420.0, -430.0, 720.0])
    for m in range(5):
        w.ring(c + UP * 30 * m, UP, (56, 52, 46, 40, 36)[m], 28, 13, (13, 12, 11, 10, 9)[m], RUBY if m % 2 else W.BLUE)
    orb(w, c + UP * 150, 16, 8, GOLD, 9); w.rod([c + np.array([54.0, 40, 0]), c + np.array([96.0, 90, 0]), c + np.array([112.0, 126, 0])], 22, 22, 28, W.BLUE, normal=Z); w.ring(c + np.array([-76.0, 60, 0]), Z, 34, 15, 13, 12, GOLD); w.part = "cup"
    for x in (-240.0, -120.0):
        c = np.array([x, -520.0, 770.0]); w.ring(c, UP, 28, 38, 9, 10, W.BLUE); w.ring(c + X * 40, Z, 13, 9, 7, 8, W.BLUE); w.ring(c - UP * 24, UP, 42, 8, 24, 12, RUBY)
    w.part = "slice of toast on a fork"; c = np.array([250.0, -540.0, 780.0]); w.plate(c, W.unit(Z + UP * 0.4), UP, (78, 17, 82), GOLD); w.rod([c - UP * 40, c + np.array([130.0, -20, -20])], 9, 9, 40, W.BLUE, normal=Z); w.part = "barometer"; c = np.array([700.0, 300.0, 560.0]); g = W.unit(np.array([-0.45, 0, 1.0])); s = W.unit(np.cross(UP, g)); w.ring(c, g, 70, 24, 20, 17, GOLD); w.plate(c + g * 16 + UP * 14, g, W.unit(UP + s * 0.5), (11, 8, 60), RUBY); w.ring(c, g, 32, 9, 60, 11, W.BLUE); w.part = "sandbag"
    for q, (x, y, z) in enumerate(((-700.0, -230.0, 620.0), (700.0, -120.0, 610.0), (-690.0, -420.0, 580.0))):
        c = np.array([x, y, z]); orb(w, c, np.array([52, 70, 46]), 28, JADE, 11); w.ring(c + UP * 76, UP, 17, 20, 11, 8, W.BLUE)
    w.part = "telescope"; a, b = np.array([330.0, 640.0, 640.0]), np.array([110.0, 700.0, 660.0]); d = W.unit(b - a)
    for m in range(4):
        w.ring(a + d * 58 * m, d, 36 - 6 * m, 55, 11, 10 - m, GOLD if m % 2 else W.BLUE)
    w.part = "cloud"; r = np.random.default_rng(2)
    for x, y, z in ((-860.0, 330.0, -200.0), (860.0, 380.0, -260.0), (-760.0, 560.0, -330.0), (760.0, 600.0, -300.0), (-300.0, 330.0, -860.0), (380.0, 380.0, -830.0)):
        for m in range(4):
            c = np.array([x + r.uniform(-80, 80), y + r.uniform(-20, 40), z + r.uniform(-60, 60)])
            if 700 < np.linalg.norm(c) < 1030:
                orb(w, c, np.array([64, 44, 54]), 18, W.BLUE, 11)
    w.part = "swift"; c = np.array([-560.0, 620.0, 600.0]); d = W.unit(np.array([0.9, 0.25, 0.2])); w.rod([c - d * 60, c + d * 50], 30, 27, 30, RUBY, normal=Z, taper=lambda t: 0.6 + 1.6 * t * (1.3 - t))
    for e in (-1, 1):
        w.rod([c + UP * 12 * e, c + UP * 90 * e - d * 20, c + UP * 150 * e - d * 100], 30, 8, 44, JADE, normal=Z, taper=lambda t: 1.2 - 0.8 * t); w.plate(c - d * 92 + UP * 16 * e, Z, W.unit(-d + UP * 0.4 * e), (11, 8, 62), JADE)


def build(w):
    hen(w)
    man_(w, np.array([560.0, 10.0, 700.0]), W.unit(np.array([-0.5, 0.05, 1.0])), 1.0, JADE)
    man_(w, np.array([-590.0, 60.0, 680.0]), W.unit(np.array([0.5, 0.05, 1.0])), 1.0, W.BLUE)
    breakfast(w)
    basket(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beak of the hen", "eye that is open", "eye that is shut", "comb of the hen", "wattle", "head of the hen", "folded wing", "egg under her", "scalloped feather", "tail of the hen", "basket weave", "padded rim", "floor of the basket", "straw", "rope to the balloon", "mouth of the balloon", "flame of the balloon", "polite eye", "nose of a man", "moustache", "face of a man", "leather hat", "goggles pushed up", "scarf in the wind", "frying pan with nothing in it", "coffee pot", "cup", "slice of toast on a fork", "barometer", "sandbag", "telescope", "cloud", "swift")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Thisoneisoverdue", "cytoplasm": ("Overthehills", "rings"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
