"""The inside of a golf bag, looking down, on the ninth, in the long grass."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "saysitwasthewind"
SEED = 5470
NAME = "He Says It Was the Wind"
DESCRIPTION = "It was not the wind. The core is the ball. It has got a smile, where he caught it with the thin edge, and it was a new one this morning. It went over the fence, and off the greenhouse, and off the vicar, and into the bag, which is the only hole that it has gone in all day. He has not seen that. He is out there looking. He has been looking for a long time, and the people behind have sat down. All the clubs are in here, and they have got their woolly hats on, and they are not going to tell him. The big one is a tiger. The putter is a duck. The putter says that it is nothing to do with him. There is a sandwich in the bottom from the captain's cup of last year. The mole knows where the ball is too. The mole has got eleven."
ORIGIN = {
    "maker": "the mole",
    "today": "who has got eleven",
    "needs": "a golf ball with dimples and a cut in it like a smile, long shafts that run away from you to the bottom of a deep bag, club heads with woolly covers made like a tiger, a duck, a rabbit and a bear, irons with grooves in their faces, a bag with hoops and panels and stitches, a strap with a buckle, tees in a row of loops, a flag with a nine on it, a scorecard with a great many strokes, a glove, a sandwich, a man in a cap and check trousers looking the wrong way, two people sitting down, a mole coming up out of a hill, and long grass",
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
def golfball(w):
    w.part = "cut like a smile"; F = W.unit(np.array([0.05, 0.02, 1.0])); r = np.random.default_rng(4)
    for q in range(17):
        t = -1 + q / 8.0; d = W.unit(np.array([0.62 * t, -0.36 + 0.24 * t * t, 0.86])); g = W.unit(np.array([1.0, 0.75 * t, 0])); g = W.unit(g - d * np.dot(g, d)); w.plate(d * 512, d, g, (44 * (1 - 0.7 * t * t) + 8, 26, 42), RUBY)
        if q % 2 == 0:
            w.plate(d * 536 + np.cross(d, g) * 26, W.unit(d + np.cross(d, g) * 0.6), g, (26, 8, 34), W.BLUE)
    w.part = "dimple"; n = 170
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); t = d[0] / 0.62; yy = -0.36 + 0.24 * t * t
        if d[2] > 0.3 and abs(d[1] - yy) < 0.09 and abs(t) < 1.1:
            continue
        w.ring(d * 512, d, 36, 17, 26, 9, W.BLUE); w.plate(d * 492, d, W.unit(np.cross(d, UP) + 0.01 * X), (34, 10, 34), JADE)
    w.part = "ball between the dimples"
    for i in range(380):
        v = 1 - 2 * (i + 0.5) / 380; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 474, d, W.unit(np.cross(d, UP) + 0.01 * X), (64, 14, 64), W.BLUE)


def deep(w):
    """A tube with hoops; you look down it from the top."""
    K = 9; n = 24
    for k in range(K):
        z = 520.0 - 124 * k; R = 905 - 5 * k
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(a), math.sin(a), 0]); p = o * R + Z * z
            if np.linalg.norm(p) > 1095:
                continue
            if k % 4 == 0:
                w.part = "hoop of the bag"; w.plate(p, o, np.cross(Z, o), (48, 34, 2 * math.pi * R / n - 4), GOLD)
            elif q % 4 == 0:
                w.part = "stitch of the bag"
                for m in (-1, 1):
                    w.plate(p + Z * 30 * m, o, W.unit(Z + np.cross(Z, o) * 0.7 * m), (13, 13, 58), W.BLUE)
            else:
                w.part = "panel of the bag"; w.plate(p + o * 10, o, Z, (2 * math.pi * R / n - 14, 13, 112), JADE if (q // 4) % 2 else RUBY)


def head_(w, c, kind):
    """A woolly cover, and it has got a face."""
    w.part = "woolly cover"; T = {"tiger": GOLD, "duck": GOLD, "rabbit": W.BLUE, "bear": RUBY}[kind]; w.part = "eye of a woolly cover"
    for e in (-1, 1):
        w.ring(c + np.array([34.0 * e, 20, 88]), Z, 11, 14, 20, 9, JADE)
    w.part = "nose of a woolly cover"
    if kind == "duck":
        for m in (-1, 1):
            w.plate(c + np.array([0, -22.0 + 9 * m, 112]), W.unit(UP + Z * 0.3 * m), X, (52, 12, 76), RUBY)
    else:
        w.plate(c + np.array([0, -14.0, 98]), Z, X, (22, 20, 30), RUBY if kind != "bear" else W.BLUE)
    w.part = "ear of a woolly cover"
    for e in (-1, 1):
        if kind == "rabbit":
            w.rod([c + np.array([32.0 * e, 80, 0]), c + np.array([60.0 * e, 200, 0])], 34, 16, 42, T, normal=Z)
        elif kind != "duck":
            w.ring(c + np.array([66.0 * e, 76, 0]), Z, 22, 22, 18, 12, T)
    w.part = "stripe of the tiger"
    if kind == "tiger":
        for e in (-1, 1):
            for q in range(3):
                w.plate(c + np.array([72.0 * e, 20 - 30 * q, 60]), W.unit(X * e + Z), W.unit(X * e * 0.6 + UP * 0.5 - Z * 0.6), (13, 13, 56), RUBY)
        for q in range(3):
            w.plate(c + np.array([0, 60.0 + 14 * q, 74 - 12 * q]), W.unit(Z + UP), X, (9, 12, 54 - 14 * q), RUBY)
    w.part = "woolly cover"; orb(w, c, np.array([88, 84, 80]), 52, T, 14); w.part = "ribbed neck"
    for m in range(3):
        g = W.unit(np.array([-c[0] * 0.05, -c[1] * 0.05, -300.0])); w.ring(c + g * (92 + 34 * m), g, 46 - 5 * m, 29, 12, 13, JADE if m % 2 else W.BLUE)


def clubs(w):
    S = ((150.0, "tiger"), (38.0, "duck"), (208.0, "rabbit"), (-22.0, "bear"))
    for a, kind in S:
        b = math.radians(a); c = np.array([math.cos(b) * 720, math.sin(b) * 660, 470.0]); head_(w, c, kind); w.part = "shaft"; w.rod([c - Z * 200, np.array([math.cos(b) * 700, math.sin(b) * 660, -560.0])], 26, 26, 92, W.BLUE, normal=UP)
    for j, a in enumerate((92.0, 68.0, 118.0, 246.0, 292.0, 322.0)):
        b = math.radians(a); o = np.array([math.cos(b), math.sin(b), 0]); t = np.array([-o[1], o[0], 0]); c = o * 750 + Z * 440; w.part = "face of an iron"
        for m in range(5):
            w.plate(c + t * (-66 + 32 * m), W.unit(Z * 0.8 - o * 0.6), W.unit(o + Z * 0.7), (28, 24, 62 + 17 * m), W.BLUE)
        w.part = "groove"
        for m in range(4):
            w.plate(c + W.unit(Z * 0.8 - o * 0.6) * 20 + W.unit(o + Z * 0.7) * (-30 + 19 * m) + t * 8, W.unit(Z * 0.8 - o * 0.6), t, (6, 7, 100), RUBY)
        w.part = "shaft"; w.rod([c - t * 80 - Z * 30, c - t * 80 - Z * 100, o * 700 - Z * 520], 24, 24, 92, W.BLUE if j % 2 else GOLD, normal=o)


def ninth(w):
    r = np.random.default_rng(15); w.part = "flag with a nine on it"; c = np.array([-300.0, 640.0, 610.0]); w.rod([c - UP * 130, c + UP * 90], 10, 10, 42, W.BLUE, normal=Z); f = W.unit(np.array([0.1, 0, 1.0]))
    for q in range(4):
        w.plate(c + np.array([24.0 + 30 * q, 44, 8 * math.sin(q)]), f, UP, (29, 8, 88 - 9 * q), RUBY)
    write_(w, "9", c + np.array([62.0, 44, 20]), f, UP, 7.0, 7, W.BLUE); w.part = "scorecard"; c = np.array([330.0, -520.0, 700.0]); f = W.unit(np.array([0.1, 0.5, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(5):
        for j in range(3):
            w.part = "stroke on the card"; k = c + s * (-64 + 32 * i) + u * (32 - 32 * j) + f * 9
            for m in range(4):
                w.plate(k + s * (6 * m - 9), f, u, (3, 5, 20), RUBY)
            w.plate(k + f * 5, f, W.unit(s + u * 0.6), (3, 4, 28), RUBY)
    w.part = "scorecard"; w.plate(c, f, s, (112, 8, 180), W.BLUE); w.part = "sandwich"; c = np.array([-130.0, -610.0, 720.0]); f = W.unit(np.array([-0.2, 0.6, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for m, T in ((0, GOLD), (1, JADE), (2, RUBY), (3, GOLD)):
        for q in range(5):
            w.plate(c + f * (15 * m - 24) + s * (22 * q - 44), f, u, (21, 12, 112 - 21 * q), T)
    w.part = "tee in a loop"
    for q in range(6):
        c = np.array([500.0 + 32 * q, -390.0 + 12 * q, 690.0 - 14 * q]); w.rod([c - UP * 40, c + UP * 20], 9, 9, 28, GOLD if q % 2 else W.BLUE, normal=Z); w.ring(c + UP * 28, UP, 11, 9, 9, 8, GOLD if q % 2 else W.BLUE); w.ring(c - UP * 8, UP, 15, 13, 7, 8, JADE)
    w.part = "strap with a buckle"; P = [np.array([-690.0, 420.0, 610.0]), np.array([-800.0, 250.0, 630.0]), np.array([-830.0, 60.0, 640.0]), np.array([-790.0, -140.0, 640.0]), np.array([-690.0, -290.0, 640.0])]; w.rod(P, 62, 14, 58, RUBY, normal=Z); c = np.array([-822.0, 20.0, 664.0])
    for e in (-1, 1):
        w.plate(c + UP * 42 * e, Z, X, (13, 13, 92), GOLD); w.plate(c + X * 42 * e, Z, UP, (13, 13, 92), GOLD)
    w.plate(c + Z * 10, Z, UP, (8, 8, 70), W.BLUE); w.part = "glove"; c = np.array([560.0, -190.0, 740.0]); f = W.unit(np.array([-0.4, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (76, 24, 74), W.BLUE)
    for q in range(4):
        w.plate(c + s * (19 * q - 28) + UP * (68 - 5 * abs(q - 1)), f, W.unit(UP + s * 0.12 * (q - 1.5)), (16, 20, 58), W.BLUE)
    w.plate(c - s * 48 + UP * 8, f, W.unit(UP - s * 0.7), (17, 20, 54), W.BLUE); w.plate(c - UP * 46, f, s, (17, 28, 80), GOLD); w.part = "man looking the wrong way"; c = np.array([20.0, 690.0, 620.0]); folk(w, c - UP * 100, W.unit(np.array([-1.0, 0, -0.3])), JADE, 1.3, RUBY)
    for q in range(3):
        for e in (-1, 1):
            w.plate(c + np.array([13.0 * e, -92 + 22 * q, 15]), Z, W.unit(X + UP * (-1) ** q), (8, 8, 20), RUBY)
    w.part = "somebody who has sat down"
    for q in range(2):
        folk(w, np.array([170.0 + 74 * q, 600.0, 620.0]), Z, (GOLD, RUBY)[q], 0.8, (W.BLUE, JADE)[q])
    w.part = "mole coming up"; c = np.array([-440.0, -540.0, 700.0])
    for e in (-1, 1):
        w.ring(c + np.array([22.0 * e, 70, 36]), W.unit(Z + UP * 0.3), 6, 7, 10, 7, JADE)
        for q in range(3):
            w.rod([c + np.array([48.0 * e, 34, 30]), c + np.array([(66.0 + 9 * q) * e, 14 - 5 * q, 56])], 9, 9, 22, W.BLUE, normal=Z)
    w.plate(c + np.array([0, 56.0, 52]), Z, X, (19, 22, 22), GOLD); orb(w, c + UP * 50, np.array([44, 54, 36]), 24, RUBY, 12); w.part = "mole hill"
    for m in range(3):
        w.ring(c - UP * (6 + 26 * m), UP, 58 + 26 * m, 27, 26, 14 + 3 * m, GOLD)
    w.part = "long grass"
    for q in range(90):
        a = r.uniform(0, 6.28); p = np.array([math.cos(a) * 900, math.sin(a) * 800, r.uniform(560, 650)]); g = W.unit(np.array([-math.cos(a) * 0.7 + r.uniform(-0.5, 0.5), 0.8 * (1 if math.sin(a) < 0.2 else -0.4), 0.2]))
        if np.linalg.norm(p + g * 50) < 1080:
            w.plate(p + g * 40, W.unit(np.cross(g, Z) + 0.01 * X), g, (12, 6, r.uniform(90, 150)), JADE)


def build(w):
    golfball(w)
    ninth(w)
    clubs(w)
    deep(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cut like a smile", "dimple", "ball between the dimples", "hoop of the bag", "stitch of the bag", "panel of the bag", "woolly cover", "eye of a woolly cover", "nose of a woolly cover", "ear of a woolly cover", "stripe of the tiger", "ribbed neck", "shaft", "face of an iron", "groove", "flag with a nine on it", "scorecard", "stroke on the card", "sandwich", "tee in a loop", "strap with a buckle", "glove", "man looking the wrong way", "somebody who has sat down", "mole coming up", "mole hill", "long grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tuft", "membrane": "Lethimoutabit", "cytoplasm": ("Fore", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Colinus", "element": "Space", "count": 2},
]
HIVES = []
