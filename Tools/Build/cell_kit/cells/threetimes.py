"""The wall of an old fort by the mouth of the Nile, in July 1799, with a hole in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "threetimes"
SEED = 5294
NAME = "It Said the Same Thing Three Times"
DESCRIPTION = "Some soldiers were knocking a wall down to make it into a better one, and there was a stone in it with writing on. Somebody had used it to build with. It was black, and it was broken at the top, and it was as heavy as ten men. It said something at the top in little pictures, birds and eyes and snakes. In the middle it said something in a kind of scribble. And at the bottom it said something in Greek. An officer who had been to a good school looked at the Greek for a while, and then he got excited, because the last line of it says, write this down in all three. So it was the same thing three times. Nobody had been able to read the pictures for fourteen hundred years. It took another twenty-three. Everybody thought that a picture of a lion must mean a lion. One man had wanted to know since he was a boy, and he saw that some of the pictures had a ring drawn round them, and that those were the names of kings, and that the lion was only an L. He ran down the street to where his brother worked and threw his papers on the desk, and shouted that he had got it, and fell flat on the floor, and did not wake up properly for five days. What it says is mostly about tax. The core is the stone."
ORIGIN = {
    "maker": "somebody who could not find a better stone to build with",
    "today": "if they will not listen then say it again, and then again",
    "needs": "a great dark stone with three bands of writing cut all the way round it, little pictures at the top with birds, eyes, snakes and rings round the names, a running scribble in the middle, and rows of Greek letters at the bottom, a broken corner, an old wall of blocks all round with a hole and more blocks lying about, soldiers in tall hats with a pick and a rope, an officer on a box with a lens, long sheets of paper with rubbings on them hung up to dry, a desk with papers all over it and a man lying flat on the carpet, his brother with his hands up, a lion that is only an L, palm trees, two boats with slanting sails, and a cat who has found the warm side",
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



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -590.0
BIRD = [(-8, -10, -8, -16), (2, -10, 2, -16), (-12, -8, 8, -6), (8, -6, 9, 10), (9, 11, 17, 9), (-12, -8, -18, -13), (-9, -1, 6, 3)]
EYE = [(-16, 2, 0, 11), (0, 11, 16, 2), (-16, 2, 0, -5), (0, -5, 16, 2), (-3, 3, 4, 3), (-2, -7, -5, -16), (4, -7, 15, -15)]
SNAKE = [(-17, -8, -7, -2), (-7, -2, 2, -8), (2, -8, 11, -2), (11, -2, 12, 11), (12, 12, 19, 9)]
REED = [(-5, -16, -5, 0), (-8, 2, -1, 16), (7, -16, 7, 0), (4, 2, 11, 16)]
WATER = [(-17, 0, -10, 7), (-10, 7, -3, 0), (-3, 0, 4, 7), (4, 7, 11, 0), (11, 0, 18, 7), (-15, -11, 16, -11)]
LION = [(-17, -10, 13, -10), (-17, -10, -14, 4), (-14, 4, 4, 1), (6, -4, 8, 11), (9, 12, 18, 9), (13, -10, 19, -10)]
SUN = [(-9, 0, 0, 9), (0, 9, 9, 0), (9, 0, 0, -9), (0, -9, -9, 0), (-1, 0, 2, 0)]
BOWL = [(-14, 4, 14, 4), (-14, 4, -5, -8), (-5, -8, 5, -8), (5, -8, 14, 4)]
SIGNS = [BIRD, EYE, SNAKE, REED, WATER, LION, SUN, BOWL]
GREEK = ["ADKO", "BAZI", "TOIE", "KAIH", "MONO", "PTOA", "EMAI", "OZHN"]


def lines_(w, L, c, n, up, k, wd, T, stand=6):
    """strokes on a flat bit of anything: c the middle, n out, x to the right as somebody in front sees it"""
    n = W.unit(n); r = W.unit(np.cross(up, n)); up = np.cross(n, r)
    for x0, y0, x1, y1 in L:
        A = c + (r * x0 + up * y0) * k; B = c + (r * x1 + up * y1) * k; q = float(np.linalg.norm(B - A)); w.plate((A + B) / 2 + n * stand, n, W.unit(B - A), (wd, 9, max(wd, q * 0.93)), T)


def stone(w):
    r = np.random.default_rng(196); w.part = "black stone"
    coat(w, lambda x, y, d: W.BLUE, 640, 482, size=(66, 34, 66))
    w.part = "picture writing"
    for j, y in enumerate((0.80, 0.665, 0.52, 0.365)):
        q = math.sqrt(1 - y * y); n = int(math.tau * q * 508 / 66); ring = 0
        for i in range(n):
            a = math.tau * i / n + 0.3 * j; d = np.array([q * math.cos(a), y, q * math.sin(a)])
            if y > 0.7 and 0.2 < a % math.tau < 1.0:
                continue
            w.part = "picture writing"; lines_(w, SIGNS[int(r.integers(8))], d * 508, d, UP, 1.45, 8, GOLD)
            if (i + 3 * j) % 9 == 4:
                w.part = "ring round a name"; a2 = a + math.pi / n; e = W.unit(np.array([q * math.cos(a2), y, q * math.sin(a2)])); s = W.unit(np.cross(UP, e)); u = np.cross(e, s)
                for v in (-1, 1):
                    w.plate(e * 512 + u * 33 * v, e, s, (7, 10, 124), RUBY); w.plate(e * 512 + s * 67 * v, e, u, (7, 10, 54), RUBY)
    w.part = "line between the writings"
    for y in (0.265, -0.225):
        q = math.sqrt(1 - y * y); w.ring(UP * 506 * y, UP, 506 * q, 48, 14, 62, W.BLUE)
    w.part = "scribble"
    for j, y in enumerate((0.185, 0.085, -0.015, -0.115)):
        q = math.sqrt(1 - y * y); a = 0.0
        while a < math.tau - 0.08:
            z = r.uniform(0.05, 0.10); d = np.array([q * math.cos(a), y, q * math.sin(a)]); k = r.integers(4); h = r.uniform(6, 13); L = ([(-12, -h, 12, h)], [(-12, h, 0, -h), (0, -h, 12, h * 0.5)], [(-13, 0, 13, 3), (0, -4, 4, -h - 5)], [(-10, h, -10, -h), (-8, -h, 12, -h * 0.4)])[k]; lines_(w, L, d * 507, d, UP, 1.25, 8, JADE); a += z + 0.012
    w.part = "Greek letters"
    for j, y in enumerate((-0.315, -0.43, -0.54, -0.645, -0.74)):
        q = math.sqrt(1 - y * y); n = int(math.tau * q * 508 / 118)
        for i in range(n):
            a = math.tau * i / n + 0.17 * j; d = np.array([q * math.cos(a), y, q * math.sin(a)]); write_(w, GREEK[(i * 3 + j) % 8], d * 509, d, UP, 4.2, 9, RUBY)
    w.part = "broken corner"
    for i in range(16):
        a = 0.6 + r.normal() * 0.30; y = 0.80 + 0.13 * r.random(); q = math.sqrt(1 - y * y); d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(d * (516 + r.uniform(0, 60)), W.unit(d + 0.5 * r.normal(size=3)), W.unit(r.normal(size=3)), (52, 30, 44), W.BLUE)


def fort(w):
    r = np.random.default_rng(1799); w.part = "old wall"
    for j in range(11):
        y = FL + 46 + 92 * j; R = min(1000 - 4 * j, math.sqrt(1120 ** 2 - (abs(y) + 46) ** 2)); n = int(math.tau * R / 156)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; hole = ((a - 3.9) / 0.42) ** 2 + ((y + 150) / 250) ** 2 < 1
            if math.sin(a) > 0.72 or hole or (j > 7 and r.random() < 0.16 * (j - 7)):
                continue
            w.plate(on_(a, y, R - r.uniform(0, 22)), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (87, 32, math.tau * R / n * 0.95), W.BLUE)
    for q in range(5):
        a = math.pi + 0.42 + 0.33 * q if q < 2 else -0.32 - 0.33 * (q - 2); o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, 170 - 20 * (q % 2), 925); w.part = "sheet of paper with a rubbing on it"
        for v in range(5):
            w.plate(c - UP * 62 * v + o * 5 * math.sin(v), o, s, (59, 6, 150), W.BLUE); lines_(w, [(x + z * 24 - 48, y_, x1 + z * 24 - 48, y1) for z in range(5) for x, y_, x1, y1 in ([(-7, -8, 7, 7)] if (v + z) % 3 else [(-8, 5, 7, 5), (0, 1, 0, -9)])], c - UP * 62 * v + o * 5 * math.sin(v), o, UP, 1.0, 6, (GOLD, GOLD, JADE, RUBY, RUBY)[v], 9)
        w.part = "line to dry paper on"; w.plate(c + UP * 38 + o * 4, o, s, (8, 8, 200), RUBY)
    w.part = "block lying about"
    for i in range(18):
        a = 3.9 + 0.40 * r.normal(); p = on_(a, FL + 24, r.uniform(620, 830)); w.plate(p + UP * r.uniform(0, 30), W.unit(UP + 0.5 * r.normal(size=3)), W.unit(r.normal(size=3)), (80, 44, 92), W.BLUE if i % 4 else GOLD)
    w.part = "stone floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 96.0 * i, 96.0 * j + 48 * (i % 2)
            if x * x + z * z < 870 ** 2:
                w.plate(np.array([x, FL - 10, z]), W.unit(UP + 0.04 * r.normal(size=3)), Z, (92, 18, 92), W.BLUE if (i * 5 + j * 3) % 11 else JADE)
    w.part = "boat with a slanting sail"
    for e in (-1, 1):
        c = on_(3.9 + 0.17 * e, -190 + 24 * e, 1030); o = -on_(3.9, 0, 1); s = np.cross(UP, o)
        w.rod([c - s * 74 + UP * 26, c - s * 36, c + s * 36, c + s * 74 + UP * 26], 26, 28, 44, RUBY, normal=o); w.plate(c + UP * 62, o, UP, (8, 8, 116), GOLD)
        for q in range(4):
            w.plate(c + UP * (38 + 30 * q) + s * (18 - 4 * q) + o * 10, o, W.unit(s + UP * 0.35), (27, 6, 96 - 22 * q), JADE if e > 0 else GOLD)


def people(w):
    f = lambda p: W.unit(np.array([-p[0], 0, -p[2]])); w.part = "soldier in a tall hat"
    for x, z, T, h in ((-420.0, 610.0, JADE, ((0.2, 1.3), (0.3, 1.2))), (-560.0, 520.0, RUBY, ((0.8, 0.3), (0.7, 0.5))), (470.0, 560.0, JADE, ((0.5, 0.9), (0.6, 0.6)))):
        c = np.array([x, FL + 2, z]); man(w, c, f(c), T, 0.86, GOLD, h, W.BLUE); w.plate(c + UP * 190, UP, X, (34, 46, 34), W.BLUE); w.plate(c + UP * 216, UP, X, (44, 8, 44), T)
    w.part = "pick"; w.rod([np.array([-420.0, FL + 140, 566.0]), np.array([-404.0, FL + 232, 540.0])], 9, 9, 50, GOLD, normal=Z); w.plate(np.array([-404.0, FL + 236, 540.0]), UP, X, (12, 12, 96), RUBY); w.part = "rope"; w.rod([np.array([-540.0, FL + 100, 500.0]), np.array([-470.0, FL + 60, 480.0]), np.array([-400.0, FL + 30, 440.0])], 10, 10, 42, GOLD, normal=UP)
    w.part = "officer on a box with a lens"; c = np.array([330.0, FL + 46, 640.0]); w.plate(c - UP * 24, UP, X, (96, 44, 96), GOLD); man(w, c, f(c), RUBY, 0.86, GOLD, ((0.4, 1.0), (-0.2, 0.2)), W.BLUE); w.plate(c + UP * 186, UP, f(c), (26, 20, 84), JADE); w.ring(c + UP * 152 + f(c) * 70, f(c), 25, 16, 9, 10, JADE)
    w.part = "desk with papers all over it"; c = np.array([-190.0, FL, 760.0]); w.plate(c + UP * 74, UP, X, (92, 14, 178), GOLD)
    for x in (-78, 78):
        for z in (-34, 34):
            w.plate(c + X * x + Z * z + UP * 34, X, UP, (12, 12, 62), GOLD)
    r = np.random.default_rng(1822)
    for i in range(12):
        w.plate(c + np.array([-72 + 28 * (i % 6), 84 + 0.8 * i, -22 + 44 * (i // 6)]), W.unit(UP + 0.05 * r.normal(size=3)), W.unit(X + 0.6 * r.normal() * Z), (24, 3, 33), W.BLUE if i % 3 else JADE)
    w.part = "his brother with his hands up"; b = c + np.array([10.0, 2, -78.0]); man(w, b, Z, JADE, 0.84, GOLD, ((0.3, 1.5), (0.3, 1.5)), RUBY); w.part = "carpet"
    for q in range(6):
        w.plate(np.array([-20.0 + 44 * q, FL + 3, 760.0]), UP, Z, (41, 8, 150), (RUBY, JADE, GOLD, GOLD, JADE, RUBY)[q])
    w.part = "man lying flat on the carpet"; c = np.array([90.0, FL + 26, 765.0]); w.plate(c, UP, X, (46, 27, 72), RUBY); w.plate(c + X * 58, UP, X, (30, 28, 30), GOLD)
    for e in (-1, 1):
        w.plate(c - X * 74 + Z * 13 * e, UP, X, (17, 18, 72), W.BLUE); w.plate(c + X * 10 + Z * 56 * e, UP, W.unit(Z * e + X * 0.4), (14, 14, 60), RUBY)
    w.part = "lion that is only an L"; c = np.array([-40.0, FL + 40, 600.0]); w.plate(c + UP * 20, Z, X, (44, 34, 112), GOLD); w.plate(c + X * 66 + UP * 48, Z, X, (62, 30, 56), RUBY); w.plate(c + X * 70 + UP * 48 + Z * 20, Z, X, (40, 16, 36), GOLD); w.plate(c + X * 88 - UP * 28, Z, X, (15, 24, 74), GOLD); w.rod([c - X * 58 + UP * 26, c - X * 92 + UP * 50, c - X * 84 + UP * 92], 11, 11, 32, GOLD, normal=Z); write_(w, "L", c + UP * 22 + Z * 22, Z, UP, 5.0, 8, JADE)
    w.part = "cat on the warm side"; c = np.array([210.0, FL + 6, 560.0]); w.plate(c + UP * 18, UP, X, (32, 32, 62), RUBY); w.plate(c + UP * 34 + X * 36, UP, X, (24, 22, 24), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 50 + X * 36 + Z * 8 * e, X, UP, (8, 7, 13), GOLD)
    w.part = "palm tree"
    for x, z in ((-640.0, 330.0), (650.0, 300.0)):
        b = np.array([x, FL, z]); P = [b + np.array([30 * math.sin(0.6 * q), 62.0 * q, 0]) for q in range(8)]; w.rod(P, 30, 28, 58, GOLD, normal=Z); t = P[-1]
        for q in range(9):
            a = math.tau * q / 9; w.rod([t + UP * 8, t + on_(a, 52, 82), t + on_(a, 14, 160)], 34, 9, 50, JADE, normal=UP)


def build(w):
    stone(w)
    people(w)
    fort(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "black stone", "picture writing", "ring round a name", "line between the writings", "scribble", "Greek letters", "broken corner", "old wall", "sheet of paper with a rubbing on it", "line to dry paper on", "block lying about", "stone floor", "boat with a slanting sail", "soldier in a tall hat", "pick", "rope", "officer on a box with a lens", "desk with papers all over it", "his brother with his hands up", "carpet", "man lying flat on the carpet", "lion that is only an L", "cat on the warm side", "palm tree")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Glyphs", "cytoplasm": ("Fourlegsatdawn", "rings"), "sky": "Pyramids"}
FLORA = [
    {"species": "Papyrus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Palm", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Welwitschia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Cobra", "element": "Mass", "count": 2},
    {"species": "Scarab", "element": "Time", "count": 2},
    {"species": "Lion", "element": "Charge", "count": 3},
    {"species": "Vulture", "element": "Space", "count": 3},
]
HIVES = []
