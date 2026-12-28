"""Pettifer's, the night chemist, on Albion Street, at four minutes to midnight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "anythingstronger"
SEED = 5528
NAME = "Do You Have Anything Stronger"
DESCRIPTION = "Good evening, he said. He said it from the pavement, and then he waited, and it was a while before Mr Pettifer thought to say, do come in. The core is the Count. He would like something for the sun. He is going away for the first time in four hundred years, with a coach party, to Margate. Mr Pettifer has shown him the factor thirty. The Count has read the back of the bottle, holding it a long way off, and he has asked, very politely, if there is anything stronger. Mr Pettifer has shown him the factor fifty. That one is for babies. There is a pause. He has already got the hat, and the other hat to go on top, and a pair of gloves, and a windbreak. He has bought a small bucket. He has never seen the sea with the light on. Mr Pettifer has gone into the back, and he has come out with a tin of paint. It is white. It is for boats. The Count has gone quite pink."
ORIGIN = {
    "maker": "the bat",
    "today": "who is waiting outside",
    "needs": "a long pale face with a point of black hair, heavy eyebrows, two hopeful eyes with rings under them, a thin nose, two long teeth, pointed ears, a high collar that stands up behind and a bow tie, two hands in gloves that hold up a bottle with a sun on it, two walls of small drawers with knobs and shelves of bottles that run away from you, two tall jars of coloured water, a counter with a pair of scales, a chemist with glasses and a white coat, a tin of paint with a brush, a small bucket, a lamp shaped like a cross and a door with the moon in it",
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
def count(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "hopeful eye"
    for e in (-1, 1):
        p = f(154.0 * e, 60.0, 536); g = W.unit(p + Z * 340); w.plate(p + g * 22 + UP * 12, g, UP, (40, 18, 40), JADE); w.ring(p + g * 6, g, 56, 22, 44, 14, GOLD); w.rod([p + g * 4 + np.array([x * e, -92 + 0.004 * x * x, 0]) for x in (-72.0, -24.0, 24.0, 72.0)], 14, 14, 44, RUBY, normal=g); w.part = "heavy eyebrow"; w.rod([p + g * 8 + np.array([x * e, 104 + 0.20 * x - 0.003 * x * x, 0]) for x in (-92.0, -46.0, 0.0, 46.0, 92.0)], 36, 24, 44, JADE, normal=g); w.part = "hopeful eye"
    w.part = "thin nose"; w.rod([f(0, 90.0, 520), f(0, 10.0, 560), f(0, -70.0, 590), f(0, -100.0, 560)], 42, 50, 46, W.BLUE, normal=X, taper=lambda t: 0.7 + 0.5 * t); w.part = "long tooth"
    for e in (-1, 1):
        for m in range(3):
            w.plate(f(66.0 * e, -214.0 - 30 * m, 540), Z, UP, (30 - 9 * m, 16, 29), GOLD)
    w.part = "thin smile"; w.rod([f(x, -188.0 + 0.0016 * x * x, 535) for x in (-168.0, -112.0, -56.0, 0.0, 56.0, 112.0, 168.0)], 20, 18, 54, RUBY, normal=Z); w.part = "point of black hair"
    for m in range(6):
        for q in range(-m, m + 1):
            p = f(50.0 * q, 168.0 + 46 * m, 506)
            if abs(50 * q) ** 2 + (168 + 46 * m) ** 2 < 490 ** 2:
                w.plate(p, W.unit(p), UP, (47, 22, 44), JADE)
    for m in range(5):
        for q in range(26):
            a = 2 * math.pi * q / 26; b = 0.62 + 0.18 * m; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if d[2] < 0.42 or b > 1.0:
                w.plate(d * 504, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 22, 2 * math.pi * 504 * math.cos(b) / 26 - 5), JADE)
    w.part = "pointed ear"
    for e in (-1, 1):
        r = np.array([490.0 * e, 20.0, 60.0]); w.rod([r - UP * 60, r + np.array([54.0 * e, 60, 0]), r + np.array([90.0 * e, 230, -20])], 100, 34, 48, W.BLUE, normal=Z, taper=lambda t: 1.1 - 0.95 * t)
    w.part = "high collar"
    for e in (-1, 1):
        for q in range(6):
            for m in range(4):
                t = m / 3.0; p = np.array([(330.0 + 66 * q + 26 * t * q / 3) * e, -500.0 + 50 * q + 132 * m * (0.42 + 0.15 * q), 330.0 - 26 * q])
                if np.linalg.norm(p) > 560:
                    w.plate(p, W.unit(np.array([-0.45 * e, -0.1, 1.0])), UP, (70, 18, 132 * (0.42 + 0.15 * q) * 0.95), RUBY); w.plate(p - W.unit(np.array([-0.45 * e, -0.1, 1.0])) * 26, W.unit(np.array([-0.45 * e, -0.1, 1.0])), UP, (70, 18, 132 * (0.42 + 0.15 * q) * 0.95), JADE)
    w.part = "bow tie"; c = np.array([0, -450.0, 430.0]); w.plate(c + Z * 14, Z, UP, (50, 34, 40), GOLD)
    for e in (-1, 1):
        for m in range(3):
            w.plate(c + X * (42 + 36 * m) * e, W.unit(Z + X * 0.2 * e), UP, (33, 22, 54 + 28 * m), JADE)
    w.part = "sun on the bottle"; c = np.array([0, -300.0, 720.0]); u = UP; g = W.unit(Z + UP * 0.1); w.ring(c + g * 50, g, 15, 12, 28, 9, GOLD)
    for q in range(8):
        a = math.pi * q / 4; d = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + g * 50 + d * 46, g, d, (9, 9, 20), GOLD)
    w.part = "bottle"
    for m in range(4):
        w.ring(c + UP * (48 * m - 78), UP, 48 if m < 3 else 26, 46, 16, 14 if m < 3 else 9, W.BLUE)
    w.ring(c + UP * 110, UP, 20, 24, 20, 9, RUBY); w.part = "hand in a glove"
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + np.array([84.0 * e, 24 - 28 * q, 24]), W.unit(Z + X * 0.4 * e), X, (25, 28, 54), GOLD)
        w.rod([np.array([330.0 * e, -470.0, 420.0]), np.array([240.0 * e, -400.0, 600.0]), c + np.array([124.0 * e, -30, 0])], 82, 74, 52, JADE, normal=UP)
    w.part = "pale face"
    for m in range(14):
        b = -1.35 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), W.BLUE)


def flask(w, c, k, t):
    for m in range(3):
        w.ring(c + UP * (30 * m - 40) * k, UP, (32, 32, 13)[m] * k, 29 * k, 13 * k, (11, 11, 7)[m], t)
    w.ring(c + UP * 44 * k, UP, 9 * k, 17 * k, 16 * k, 7, GOLD if t != GOLD else W.BLUE)


def chemist(w):
    for e in (-1, 1):
        for j in range(8):
            z = 580.0 - 160 * j; n = -X * e
            for i in range(2):
                c = np.array([800.0 * e, 330.0 - 200 * i, z])
                if not 640 < np.linalg.norm(c) < 1000:
                    continue
                w.part = "bottle on the shelf"
                for k in (-1, 1):
                    flask(w, c + Z * 40 * k - UP * 14, 1.0 if (i + j + (k > 0)) % 2 else 0.8, (RUBY, GOLD, JADE, W.BLUE)[(i + 2 * j + (k > 0)) % 4])
                w.part = "shelf"; w.plate(c - UP * 78, UP, Z, (104, 15, 154), GOLD)
            for i in range(3):
                for k in (-1, 1):
                    c = np.array([806.0 * e, -110.0 - 104 * i, z + 40 * k])
                    if not 640 < np.linalg.norm(c) < 1050:
                        continue
                    w.part = "knob"; w.ring(c + n * 24, n, 8, 18, 12, 7, GOLD); w.part = "small drawer"; w.plate(c, n, UP, (75, 16, 98), RUBY if (i + j + (k > 0)) % 2 else W.BLUE)
    w.part = "jar of coloured water"
    for x, t in ((-430.0, RUBY), (430.0, JADE)):
        c = np.array([x, 330.0, 700.0])
        for m in range(6):
            w.ring(c + UP * (42 * m - 110), UP, (28, 54, 66, 58, 34, 16)[m], 40, 14, (10, 14, 16, 15, 11, 7)[m], t)
        orb(w, c + UP * 156, 20, 9, GOLD, 9); w.ring(c - UP * 140, UP, 50, 20, 24, 12, GOLD)
    w.part = "pair of scales"; c = np.array([-330.0, -330.0, 690.0]); w.rod([c - UP * 100, c + UP * 60], 14, 14, 40, GOLD, normal=Z); w.rod([c + np.array([-86.0, 40, 0]), c + np.array([0, 62.0, 0]), c + np.array([86.0, 84, 0])], 12, 12, 42, GOLD, normal=Z)
    for e in (-1, 1):
        p = c + np.array([86.0 * e, -44 + 44 * (e > 0) , 0]); w.ring(p, UP, 34, 11, 15, 11, GOLD)
        for s in (-1, 1):
            w.rod([p + X * 30 * s + UP * 8, p + np.array([4.0 * s, 78, 0])], 5, 5, 38, W.BLUE, normal=Z)
    w.part = "chemist"; h = np.array([370.0, -230.0, 690.0]); f = W.unit(np.array([-0.45, 0.15, 0.85])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.ring(h + f * 50 + s * 20 * e + UP * 4, f, 14, 10, 8, 10, JADE)
    w.plate(h + f * 50 - UP * 24, f, s, (9, 10, 28), RUBY); orb(w, h, 43, 22, GOLD, 10)
    for e in (-1, 1):
        orb(w, h + s * 42 * e + UP * 12 - f * 6, 14, 7, W.BLUE, 7)
    for m in range(5):
        w.ring(h - UP * (62 + 34 * m), UP, 40 + 8 * m, 31, 15, 12, W.BLUE)
        w.plate(h - UP * (62 + 34 * m) + f * (58 + 8 * m), f, UP, (11, 9, 11), RUBY)
    w.part = "tin of paint"; c = np.array([190.0, -480.0, 740.0])
    for m in range(3):
        w.ring(c + UP * 27 * m, UP, 46, 25, 13, 13, W.BLUE if m != 1 else RUBY)
    w.rod([c + np.array([24.0, 60, 0]), c + np.array([60.0, 130, 0])], 17, 13, 36, GOLD, normal=Z); w.part = "small bucket"; c = np.array([-150.0, -510.0, 720.0])
    for m in range(3):
        w.ring(c + UP * 25 * m, UP, 28 + 7 * m, 23, 11, 11, RUBY)
    w.rod([c + np.array([42.0 * math.cos(a), 58 + 46 * math.sin(a), 0]) for a in np.linspace(0, math.pi, 6)], 8, 8, 24, W.BLUE, normal=Z); w.part = "counter"
    for q in range(12):
        for m in range(3):
            p = np.array([-550.0 + 100 * q, -590.0, 680.0 - 100 * m])
            if np.linalg.norm(p) < 1080:
                w.plate(p, UP, X, (94, 18, 94), GOLD if (q + m) % 2 else JADE)
    w.part = "lamp like a cross"; c = np.array([0, 780.0, 520.0]); g = W.unit(Z - UP * 0.5); u = W.unit(np.cross(X, g)) * -1; u = u if u[1] > 0 else -u; w.plate(c, g, X, (52, 24, 52), GOLD)
    for d in (X, -X, u, -u):
        w.plate(c + d * 54, g, d, (52, 24, 52), GOLD); w.plate(c + d * 90, g, d, (74, 14, 14), W.BLUE)
    w.part = "moon in the door"; c = np.array([0, 40.0, -740.0])
    for q in range(9):
        a = 1.0 + 4.3 * q / 8; w.plate(c + np.array([math.cos(a) * 100, 60 + math.sin(a) * 100, 0]), Z, np.array([-math.sin(a), math.cos(a), 0]), (54 - 9 * abs(q - 4), 14, 58), GOLD)
    w.part = "door"
    for e in (-1, 1):
        for m in range(7):
            w.plate(c + np.array([240.0 * e, -330 + 110 * m, 0]), Z, UP, (70, 26, 104), JADE)
    for m in (-1, 1):
        for q in range(4):
            w.plate(c + np.array([-150.0 + 100 * q, 385.0 * m, 0]), Z, X, (56, 26, 94), JADE)


def build(w):
    count(w)
    chemist(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hopeful eye", "heavy eyebrow", "thin nose", "long tooth", "thin smile", "point of black hair", "pointed ear", "high collar", "bow tie", "sun on the bottle", "bottle", "hand in a glove", "pale face", "bottle on the shelf", "shelf", "knob", "small drawer", "jar of coloured water", "pair of scales", "chemist", "tin of paint", "small bucket", "counter", "lamp like a cross", "moon in the door", "door")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Script", "cytoplasm": ("Broomcupboard", "streams"), "sky": "Itisnotaboutsize"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
