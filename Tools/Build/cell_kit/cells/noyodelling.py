"""A high valley called Unterschlaf, very early, in front of the mountain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "noyodelling"
SEED = 5513
NAME = "Everybody Knows Not to Yodel"
DESCRIPTION = "The mountain is asleep. The core is his face. He lay down for a minute, and that was in the ice age, and people came and lived in his beard, because it is out of the wind. Everybody knows. The church bell has got a sock on it. The cows have got wooden bells, and there is a carpenter who does nothing but hinges. When a baby cries, somebody runs. The cable car goes in at one ear and comes out at the other, and it has been oiled every day since 1911. He snores, and it is lovely in the summer, and in the winter they have to hold on to the washing. On Friday a man moved in at number nine. He is from the city. He has come here for the peace and quiet. He has bought a hat with a feather in it, and he has bought a very long horn, and he has read in a book what you do with one. He is out on his balcony now. He has just breathed in. Eleven hundred people are running up the road in their socks."
ORIGIN = {
    "maker": "the goat",
    "today": "who lives on the left eyebrow and has felt it move",
    "needs": "a very big sleeping face of rock with closed eyes, a crag for a nose, an open mouth and snow for hair, pine woods for eyebrows and a beard of trees with small lit houses in it, a cable that goes in at an ear with a cabin on it, a man on a balcony with a very long horn and a feather in his hat, mountains with snow on both sides that go away from you, a church with a bell in a sock, a goat on an eyebrow, cows, people who run with a finger to their lips, a sign that says SHH, clouds that blow out of the mouth, and an eagle",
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
def pine(w, p, g, h, T):
    g = W.unit(g)
    for m in range(3):
        w.ring(p + g * h * (0.24 + 0.27 * m), g, h * (0.27 - 0.075 * m), h * 0.24, h * 0.17, 7, T)


def face(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); r = np.random.default_rng(3); w.part = "closed eye"
    for e in (-1, 1):
        w.rod([f(e * (158 + 92 * t), 78 - 46 * (1 - t * t), 540) for t in np.linspace(-1, 1, 7)], 30, 32, 46, RUBY, normal=Z)
        for t in (-0.8, -0.4, 0.0, 0.4, 0.8):
            p = f(e * (158 + 92 * t), 78 - 46 * (1 - t * t) - 34, 540); w.plate(p, W.unit(p), W.unit(np.array([0.35 * t * e, -1.0, 0]) + Z * 0.1), (11, 13, 36), RUBY)
    w.part = "nose like a crag"
    for m in range(6):
        y = 96.0 - 36 * m; L = 58 + 21 * m; w.plate(f(0, y, 548 + 15 * m), W.unit(Z + UP * 0.35), X, (39, 40 + 8 * m, L), GOLD if m % 2 else W.BLUE)
    w.part = "open mouth"
    for q in range(16):
        a = 2 * math.pi * q / 16; p = f(78 * math.cos(a), -208 + 50 * math.sin(a), 538); w.plate(p, W.unit(p), W.unit(np.array([-math.sin(a) * 1.4, math.cos(a), 0])), (28, 32, 34), RUBY)
    w.part = "wood on the eyebrow"
    for e in (-1, 1):
        for q in range(8):
            p = f(e * (54 + 31 * q), 176 + 34 * math.sin(q / 7 * math.pi) - 7 * q, 520); pine(w, p, W.unit(p) + UP * 0.9, 92.0, JADE)
    w.part = "lit window in the beard"; H = []
    for q in range(15):
        x = -350.0 + 50 * q; y = -345.0 - 84 * ((q * 2) % 4); p = np.array([x, y, math.sqrt(max(100.0, (560.0 + 0.12 * (y + 345)) ** 2 - x * x))]); g = W.unit(np.array([p[0], 0, p[2]])); s = W.unit(np.cross(UP, g)); H.append(p)
        for e in (-1, 1):
            w.plate(p + g * 25 + s * 10 * e, g, UP, (11, 9, 15), RUBY)
    w.part = "small house in the beard"
    for q, p in enumerate(H):
        g = W.unit(np.array([p[0], 0, p[2]])); s = W.unit(np.cross(UP, g)); w.plate(p, g, s, (36, 38, 48), GOLD)
        for e in (-1, 1):
            w.plate(p + s * 15 * e + UP * 28, W.unit(UP + s * 0.9 * e), W.unit(s * e - UP * 0.9), (48, 9, 42), W.BLUE)
    w.part = "beard of pine trees"
    for m, (y, R, n) in enumerate(((-300.0, 478.0, 17), (-385.0, 488.0, 18), (-470.0, 486.0, 18), (-555.0, 450.0, 16), (-640.0, 380.0, 13), (-725.0, 270.0, 9))):
        for q in range(n):
            a = math.pi / 2 + ((q + 0.5 * (m % 2) + 0.25) / n - 0.5) * 3.5; p = np.array([math.cos(a) * R, y, math.sin(a) * R])
            if m == 0 and abs(p[0]) < 130:
                continue
            pine(w, p, UP + W.unit(p * np.array([1, 0, 1])) * 0.35, 112.0, JADE)
    for e in (-1, 1):
        for q in range(9):
            d = W.unit(np.array([e * (0.80 + 0.02 * (q % 2)), -0.42 + 0.066 * q, 0.52 - 0.03 * q])); pine(w, d * 506, d + UP * 0.5, 74.0, JADE)
    w.part = "snow for hair"
    for i in range(170):
        v = 0.52 + 0.47 * ((i + 0.5) / 170); q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v > 0.62 + 0.10 * math.sin(6 * a):
            w.plate(d * (504 + 20 * (i % 3)), W.unit(d + r.normal(size=3) * 0.1), W.unit(np.cross(d, X)), (66, 24, 66), W.BLUE)
    w.part = "rock of the face"
    for m in range(18):
        b = -1.40 + 0.164 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * (478 + 6 * ((q * 3 + m) % 3)), W.unit(d + r.normal(size=3) * 0.12), np.array([-math.sin(a), 0, math.cos(a)]), (74, 20, 2 * math.pi * R / n - 6), GOLD if (q + 2 * m) % 5 else RUBY)
    w.part = "ear of the mountain"
    for e in (-1, 1):
        w.ring(np.array([548.0 * e, 20.0, 60.0]), W.unit(np.array([0.6 * e, 0, 1.0])), 92, 46, 34, 15, GOLD)


def cable(w):
    w.part = "cable"; P = [np.array([-1000.0 * 0.86, 330.0, 330.0]), np.array([-720.0, 130.0, 210.0]), np.array([-560.0, 22.0, 74.0])]
    for e in (1, -1):
        w.rod([p * np.array([e, 1, 1]) for p in P], 10, 10, 60, W.BLUE, normal=UP)
        t = 0.42 if e > 0 else 0.3; c = (P[0] + (P[1] - P[0]) * t) * np.array([e, 1, 1]); w.part = "cabin on the cable"; w.rod([c - UP * 8, c - UP * 52], 9, 9, 22, JADE, normal=Z); w.part = "window of the cabin"
        for q in (-1, 0, 1):
            w.plate(c + np.array([34.0 * q, -86, 40]), Z, UP, (26, 9, 32), W.BLUE)
        w.part = "cabin on the cable"; w.plate(c - UP * 92, Z, X, (76, 66, 126), RUBY); w.plate(c - UP * 50, UP, X, (76, 9, 138), GOLD); w.part = "cable"


def hills(w):
    k = 0
    for e in (-1, 1):
        for x, z, h in ((800.0, 330.0, 330.0), (740.0, 30.0, 470.0), (820.0, -240.0, 560.0), (640.0, -500.0, 620.0), (430.0, -720.0, 640.0)):
            c = np.array([x * e, -520.0, z]); n = 8; k += 1
            for m in range(n):
                y = h * (m + 0.5) / n; R = 176 * (1 - (m + 0.4) / n) + 14; p = c + UP * y; w.part = "snow on a mountain" if m > n - 4 else "side of a mountain"
                q = max(5, int(2 * math.pi * R / 72))
                for i in range(q):
                    a = 2 * math.pi * (i + 0.5 * (m % 2)) / q; o = np.array([math.cos(a), 0, math.sin(a)]); s = p + o * R * (1 + 0.10 * math.sin(3 * a + k))
                    if 640 < np.linalg.norm(s) < 1090:
                        w.plate(s, W.unit(o * h + UP * 176), W.unit(np.cross(UP, o)), (h / n * 1.02, 17, 2 * math.pi * R / q - 5), W.BLUE if m > n - 4 else (RUBY, JADE)[(k + (m % 4 == 0)) % 2])


def person(w, c, k, run):
    h = c + UP * 72; w.part = "finger to the lips"; w.plate(h + np.array([0, -10.0, 38]), Z, UP, (9, 11, 32), RUBY); w.part = "somebody who runs in socks"
    for e in (-1, 1):
        w.plate(h + np.array([13.0 * e, 6, 31]), Z, UP, (9, 9, 12), RUBY); w.rod([c + np.array([13.0 * e, -44, 0]), c + np.array([26.0 * e * run, -72, 10 * e]), c + np.array([34.0 * e * run + 8, -98 + 16 * (e > 0), 14 * e])], 15, 15, 24, W.BLUE, normal=Z)
    orb(w, h, 29, 13, GOLD, 9)
    for m in range(3):
        w.ring(c + UP * (30 - 27 * m), UP, 20 + 6 * m, 25, 13, 9, (JADE, RUBY)[k % 2])
    w.ring(h + UP * 28, UP, 21, 13, 14, 8, (RUBY, JADE)[k % 2])


def trouble(w):
    w.part = "very long horn"; c = np.array([-560.0, -110.0, 660.0]); a, b = c + np.array([64.0, 10, 40]), np.array([-170.0, -300.0, 790.0]); d = W.unit(b - a); L = np.linalg.norm(b - a)
    for m in range(11):
        w.ring(a + d * (20 + L * m / 11), d, 12 + 1.6 * m, L / 11 - 5, 12, 9, GOLD if m % 4 else RUBY)
    for m in range(3):
        w.ring(b + d * (4 + 28 * m) + UP * (5 * m * m), W.unit(d + UP * 0.16 * m), 36 + 13 * m, 25, 13, 13, GOLD); w.part = "very long horn"
    w.part = "feather in his hat"; h = c + UP * 36; w.rod([h + np.array([-30.0, 50, 0]), h + np.array([-48.0, 100, 0]), h + np.array([-80.0, 136, 0])], 22, 8, 32, RUBY, normal=Z); w.part = "man on the balcony"
    for e in (-1, 1):
        w.plate(h + np.array([17.0 * e + 10, 10, 43]), Z, UP, (12, 10, 17), RUBY)
    for e in (-1, 1):
        w.ring(h + np.array([24.0 * e + 12, -12, 40]), Z, 7, 10, 13, 8, RUBY)
    orb(w, h, 41, 21, GOLD, 10); w.ring(h + UP * 30, UP, 49, 11, 20, 13, JADE); w.ring(h + UP * 52, UP, 25, 32, 18, 10, JADE)
    for m in range(3):
        w.ring(h - UP * (58 + 32 * m), UP, 33 + 5 * m, 30, 15, 11, JADE)
    w.part = "balcony"
    for q in range(8):
        w.plate(c + np.array([30.0 * q - 105, -96, 62]), Z, UP, (13, 11, 72), W.BLUE)
    w.plate(c + np.array([0, -54.0, 62]), Z, X, (13, 17, 250), RUBY); w.plate(c + np.array([0, -140.0, 20]), UP, X, (110, 14, 260), RUBY); w.part = "letters on the sign"; c = np.array([620.0, 60.0, 640.0]); g = W.unit(np.array([-0.4, 0, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "SHH", c + g * 16, g, u, 9.5, 11, GOLD); w.part = "sign"; w.plate(c, g, s, (112, 10, 244), W.BLUE); w.rod([c - u * 60, c - u * 200], 18, 18, 44, RUBY, normal=g)
    for k, (x, y, z) in enumerate(((330.0, -470.0, 700.0), (460.0, -430.0, 680.0), (200.0, -500.0, 730.0), (80.0, -470.0, 750.0))):
        person(w, np.array([x, y, z]), k, 1.0)


def valley(w):
    w.part = "sock on the bell"; c = np.array([-430.0, -420.0, 700.0])
    for m in range(4):
        w.ring(c + np.array([0, 112.0 - 21 * m, 44]), UP, 17 + 2 * m, 19, 10, 9, RUBY if m % 2 else W.BLUE)
    w.part = "church"
    for m in range(5):
        for q in range(4):
            a = math.pi / 2 * q; o = np.array([math.cos(a), 0, math.sin(a)])
            if m == 3 and q == 1:
                continue
            w.plate(c + UP * (46 * m - 80) + o * 44, o, W.unit(np.cross(UP, o)), (42, 13, 74), W.BLUE if m % 2 else JADE)
    for m in range(4):
        w.ring(c + UP * (164 + 32 * m), UP, 50 - 12 * m, 30, 15, 8, RUBY)
    w.part = "goat on the eyebrow"; c = np.array([-330.0, 330.0, 560.0]); h = c + np.array([48.0, 42, 14])
    for e in (-1, 1):
        w.plate(h + np.array([11.0 * e, 6, 26]), Z, X, (7, 9, 12), RUBY); w.rod([h + np.array([10.0 * e, 24, 0]), h + np.array([16.0 * e - 8, 52, -8]), h + np.array([20.0 * e - 26, 66, -16])], 10, 10, 20, RUBY, normal=Z)
    w.plate(h + np.array([6.0, -34, 14]), Z, UP, (15, 11, 26), JADE); orb(w, h, 25, 12, W.BLUE, 9); orb(w, c, np.array([54, 32, 28]), 20, W.BLUE, 10)
    for x in (-34.0, -18.0, 22.0, 38.0):
        w.plate(c + np.array([x, -46, 6 * (-1) ** int(x)]), Z, UP, (10, 10, 38), JADE)
    w.part = "breath of the mountain"
    for k in range(4):
        orb(w, np.array([60.0 + 74 * k, -190.0 + 30 * k, 640.0 + 44 * k]), 17 + 8 * k, 9 + 3 * k, W.BLUE, 9)
    w.part = "eagle"; c = np.array([330.0, 420.0, 660.0]); w.rod([c + np.array([-46.0, -10, 0]), c + np.array([44.0, 12, 0])], 34, 30, 30, RUBY, normal=Z); w.plate(c + np.array([66.0, 14, 0]), Z, X, (22, 20, 28), W.BLUE); w.plate(c + np.array([88.0, 10, 0]), Z, X, (11, 11, 15), GOLD)
    for e in (-1, 1):
        for m in range(5):
            w.plate(c + np.array([-6.0 - 10 * m, 16 + 26 * m, (30 + 30 * m) * e]) + X * 0, W.unit(np.array([0.3, 1.0, -0.6 * e])), W.unit(X), (32, 9, 70 - 7 * m), JADE)
    w.part = "cow with a wooden bell"; c = np.array([-160.0, -500.0, 730.0]); h = c + np.array([-60.0, 30, 20])
    for e in (-1, 1):
        w.plate(h + np.array([12.0 * e, 8, 28]), Z, X, (8, 9, 11), RUBY); w.plate(h + np.array([36.0 * e, 12, 0]), Z, X, (15, 10, 28), JADE)
    w.plate(h + np.array([0, -16.0, 34]), Z, X, (20, 18, 40), GOLD); orb(w, h, 29, 13, W.BLUE, 9); w.ring(h + np.array([16.0, -44, 16]), UP, 13, 26, 10, 8, GOLD); orb(w, c, np.array([68, 38, 32]), 24, W.BLUE, 10)
    for x in (-40.0, 40.0):
        w.plate(c + np.array([x, -54, 12]), Z, UP, (15, 15, 42), W.BLUE)


def build(w):
    face(w)
    trouble(w)
    valley(w)
    cable(w)
    hills(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "closed eye", "nose like a crag", "open mouth", "wood on the eyebrow", "lit window in the beard", "small house in the beard", "beard of pine trees", "snow for hair", "rock of the face", "ear of the mountain", "cable", "cabin on the cable", "window of the cabin", "snow on a mountain", "side of a mountain", "finger to the lips", "somebody who runs in socks", "very long horn", "feather in his hat", "man on the balcony", "balcony", "letters on the sign", "sign", "sock on the bell", "church", "goat on the eyebrow", "breath of the mountain", "eagle", "cow with a wooden bell")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Longspoon", "cytoplasm": ("Airlift", "streams"), "sky": "Longwaydown"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
