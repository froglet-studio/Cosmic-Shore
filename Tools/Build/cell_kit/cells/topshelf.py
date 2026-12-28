"""Pocock's, on the corner by the school, at ten to four on a Friday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "topshelf"
SEED = 5555
NAME = "A Quarter of the Ones at the Top"
DESCRIPTION = "There are a hundred and four jars. Mr Pocock is seventy one, and there is one ladder. The core is the humbug from the window, which is made of plaster, and which has been licked. Every day at ten to four the three of them come in and look at every single jar, slowly, starting from the door. Then they ask for a quarter of the ones at the top. It has always been the ones at the top. So Mr Pocock had a think. Last night he got everything down, and he put the ones from the top at the bottom, by the till, where he can reach them from his chair, and he put the ones from the bottom at the top. It took until midnight. He was very pleased with himself. They came in at ten to four and they looked at every single jar, slowly. He is on the ladder now. It was never about the sweets."
ORIGIN = {
    "maker": "Mr Pocock",
    "today": "who had thought that it was about the sweets",
    "needs": "a humbug as big as the room with twisted stripes and a paper twist at each end, two walls of glass jars with lids and labels, full to different heights, on shelves up to the ceiling, a tall ladder with Mr Pocock at the top of it, three children in a row with satchels and caps, a counter with brass scales and a till and a floor of small tiles",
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


def humbug(w):
    A = W.unit(np.array([0.86, 0.50, 0.14])); b0 = W.unit(np.cross(A, Z)); c0 = np.cross(A, b0); w.part = "paper twist"
    for e in (-1, 1):
        w.ring(A * 512 * e, A, 62, 34, 24, 12, GOLD)
        for q in range(12):
            a = 2 * math.pi * q / 12; u = b0 * math.cos(a) + c0 * math.sin(a); k = 1.0 if q % 2 else 0.8
            for m in range(3):
                w.plate(A * e * (556 + 46 * m) + u * (62 + 42 * m) * k, W.unit(u * 0.75 - A * e * 0.7), A * e * 0.72 + u * 0.68, (28 + 20 * m, 11, 58), GOLD if q % 2 else W.BLUE)
    w.part = "stripe of the humbug"
    for m in range(13):
        v = -1.29 + 0.215 * m; R = 484 * math.cos(v); n = max(8, 8 * round(2 * math.pi * R / 8 / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n + 0.62 * v; u = b0 * math.cos(a) + c0 * math.sin(a); d = u * math.cos(v) + A * math.sin(v); w.plate(d * 480, d, np.cross(A, u), (99, 14, 2 * math.pi * R / n - 4), RUBY if int(q * 8 / n) % 2 else W.BLUE)


def jar(w, p, e, t, full, q):
    n = np.array([-1.0 * e, 0, 0]); w.part = "label of a jar"; w.plate(p + n * 47 - UP * 8, n, Z, (34, 8, 40), W.BLUE if t != W.BLUE else GOLD); w.part = "sweets in a jar"; k = 24 + 14 * full
    for m in range(full):
        w.ring(p + UP * (-40 + 27 * m), UP, 34, 25, 13, 8, t)
    w.part = "glass of a jar"
    if full < 4:
        w.ring(p + UP * (-40 + 27 * full + 13 * (3 - full)), UP, 37, 26 * (4 - full) - 2, 7, 8, W.BLUE)
    w.part = "lid of a jar"; w.ring(p + UP * 68, UP, 27, 18, 24, 8, GOLD if t != GOLD else RUBY); w.plate(p + UP * 86, UP, X, (22, 16, 22), GOLD if t != GOLD else RUBY)


def child(w, c, t, cap):
    f = W.unit(np.array([0.45 if c[0] < 0 else 0.25, 0.55, 0.62])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "child"
    for e in (-1, 1):
        w.ring(c + f * 39 + s * 16 * e, f, 11, 9, 8, 8, W.BLUE); w.plate(c + f * 45 + s * 16 * e + u * 3, f, u, (9, 8, 9), RUBY)
    w.ring(c + f * 42 - u * 21, f, 8, 9, 7, 7, RUBY); orb(w, c, 40, 17, GOLD, 10); w.part = "cap"; w.ring(c + UP * 50, UP, 37, 20, 16, 11, cap); w.plate(c + UP * 67, UP, X, (50, 14, 50), cap); w.plate(c + UP * 46 + f * 58, UP, s, (32, 9, 54), cap); w.part = "child"
    for m in range(4):
        w.ring(c - UP * (58 + 33 * m), UP, (33, 40, 43, 40)[m], 30, 14, 11, t)
    for e in (-1, 1):
        w.plate(c - UP * 196 + s * 18 * e, f, UP, (20, 20, 54), GOLD)
    w.rod([c - UP * 56 + s * 42, c - UP * 20 + s * 56 + f * 40, c + UP * 34 + s * 50 + f * 84], 15, 14, 34, GOLD, normal=UP); w.part = "satchel"; w.plate(c - UP * 104 - f * 62, f, UP, (68, 30, 56), W.BLUE if t != W.BLUE else RUBY)


def shop(w):
    T = (RUBY, JADE, GOLD, JADE, RUBY, W.BLUE, JADE)
    for e in (-1, 1):
        for q in range(9):
            for m in range(7):
                p = np.array([770.0 * e, GROUND + 84 + 164 * m, 560.0 - 124 * q])
                if np.linalg.norm(p) < 1010:
                    jar(w, p, e, T[(q * 3 + m * 2 + (e > 0)) % 7], 1 + (q * 5 + m * 3) % 4, q)
                w.part = "shelf"; b = p - UP * 61 + X * 18 * e
                if np.linalg.norm(b) < 1050:
                    w.plate(b, UP, Z, (120, 13, 120), GOLD if m % 2 else JADE)
        w.part = "wall behind the jars"
        for q in range(9):
            for m in range(7):
                p = np.array([842.0 * e, GROUND + 95 + 164 * m, 560.0 - 124 * q])
                if np.linalg.norm(p) < 1060:
                    w.plate(p, X, UP, (118, 14, 140), RUBY)
    w.part = "ladder"; a = np.array([500.0, GROUND + 16, 470.0]); b = np.array([665.0, 470.0, 470.0])
    for j in (-1, 1):
        w.rod([a + (b - a) * t + Z * 40 * j for t in np.linspace(0, 1, 13)], 18, 17, 84, GOLD, normal=X)
    for q in range(1, 14):
        w.plate(a + (b - a) * q / 14, X, Z, (14, 14, 66), W.BLUE)
    w.part = "Mr Pocock"; h = np.array([428.0, 270.0, 560.0]); f = W.unit(np.array([-0.35, -0.2, 0.85])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 48 + s * 19 * e, f, 14, 9, 7, 9, GOLD); w.plate(h + f * 50 + s * 19 * e, f, u, (9, 8, 9), RUBY)
    w.rod([h + f * 52 + s * k - u * (22 + 0.012 * k * k) for k in (-26.0, 0.0, 26.0)], 16, 13, 24, W.BLUE, normal=f); orb(w, h, 46, 19, GOLD, 10)
    for m in range(4):
        w.ring(h - UP * (66 + 37 * m), UP, (42, 50, 52, 50)[m], 34, 15, 12, W.BLUE if m < 3 else JADE)
    w.rod([h - UP * 70 + s * 50, h - UP * 20 + s * 84, h + UP * 60 + s * 100], 20, 18, 42, W.BLUE, normal=f); w.rod([h - UP * 70 - s * 50, h - UP * 116 - s * 84, h - UP * 150 - s * 60 + f * 30], 20, 18, 38, W.BLUE, normal=f)
    for e in (-1, 1):
        w.rod([h - UP * 206 + s * 20 * e, h - UP * 290 + s * 20 * e], 26, 24, 44, RUBY, normal=f)
    child(w, np.array([-50.0, -345.0, 730.0]), JADE, RUBY); child(w, np.array([-205.0, -372.0, 715.0]), RUBY, JADE); child(w, np.array([-355.0, -330.0, 690.0]), W.BLUE, RUBY); w.part = "brass scales"; c = np.array([235.0, -380.0, 700.0]); w.rod([c, c + UP * 60, c + UP * 120], 18, 18, 54, GOLD, normal=Z); w.plate(c + UP * 128, UP, X, (14, 14, 170), GOLD)
    for e in (-1, 1):
        o = c + UP * (74 + 14 * e) + X * 82 * e
        for v in (-1, 1):
            w.rod([c + UP * 122 + X * 82 * e, o + X * 24 * v], 7, 7, 40, W.BLUE, normal=Z)
        w.ring(o, UP, 34, 11, 18, 10, GOLD)
    w.part = "till"; c = np.array([400.0, -370.0, 660.0]); w.plate(c, Z, X, (90, 80, 120), JADE); w.plate(c + UP * 66, Z, X, (36, 50, 90), GOLD)
    for i in range(4):
        for j in range(3):
            w.plate(c + np.array([-42 + 28 * i, -24 + 24 * j, 48]), Z, UP, (16, 14, 14), RUBY if j % 2 else W.BLUE)
    w.part = "counter"
    for i in range(6):
        w.plate(np.array([165.0 + 74 * i, -422.0, 680.0]), UP, X, (130, 22, 70), W.BLUE)
        for m in range(2):
            w.plate(np.array([165.0 + 74 * i, -478.0 - 78 * m, 700.0]), Z, X, (74, 20, 70), RUBY if (i + m) % 2 else GOLD)
    w.part = "small tile of the floor"
    for i in range(-8, 9):
        for j in range(18):
            p = np.array([i * 84.0, GROUND - 6, 760.0 - 84 * j])
            if np.linalg.norm(p) < 1055:
                w.plate(p, UP, X, (78, 13, 78), W.BLUE if (i + j) % 2 else JADE)


def build(w):
    humbug(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "paper twist", "stripe of the humbug", "label of a jar", "sweets in a jar", "glass of a jar", "lid of a jar", "shelf", "wall behind the jars", "ladder", "Mr Pocock", "child", "cap", "satchel", "brass scales", "till", "counter", "small tile of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Justtheonebiscuit", "cytoplasm": ("Homework", "whorl"), "sky": "Pantry"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
