"""Maison Doreen, on the Parade, on a Friday morning, when everybody has got a wedding."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hairdryers"
SEED = 5552
NAME = "She Cannot Hear You Under There"
DESCRIPTION = "They come in at nine and they go under at ten past, and after that you can say what you like. The core is the mirror ball. Doreen got it from the dance hall when that closed. They sit all down both sides, and every one of them has got a magazine from last March. Mrs Pike has told Mrs Lamb about her knee, twice, at the top of her voice, and Mrs Lamb has said yes, isn't it, and with cream. The first one on the left came in at half past nine. It was raining, and there was a helmet, and it looked like a good one. The astronaut has been sitting there ever since, with a magazine, waiting for somebody to count backwards from ten. It is the best rocket yet. It is nice and warm, there are ladies, and there has been a biscuit. Doreen has looked at the appointments and has put down one shampoo and set."
ORIGIN = {
    "maker": "the astronaut",
    "today": "who is waiting for somebody to count",
    "needs": "a mirror ball in hundreds of small flat pieces, a salon with two rows of chairs that run away from you, ladies in gowns with curlers under big round dryers, each with an open magazine, one astronaut with a gold visor who has got a dryer on over the helmet, mirrors with round bulbs, a trolley with rollers, Doreen with a comb, beads that hang from the ceiling and a floor in squares",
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
GROUND = -570.0


def mirror_ball(w):
    w.part = "piece of the mirror ball"
    for m in range(19):
        b = -1.44 + 0.16 * m; R = 484 * math.cos(b); n = max(5, int(2 * math.pi * R / 78))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); k = (q * 7 + m * 11) % 13; w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (68, 14, 2 * math.pi * R / n - 9), GOLD if k == 0 else RUBY if k == 5 else JADE if k in (3, 9) else W.BLUE)
    w.part = "chain of the mirror ball"; w.ring(UP * 510, UP, 60, 40, 24, 12, GOLD)
    for q in range(8):
        w.ring(UP * (570 + 56 * q), X if q % 2 else Z, 24, 14, 12, 8, GOLD)


def sitter(w, x, z, e, t, q, astronaut):
    f = W.unit(np.array([-0.72 * e, 0.0, 0.69])); s = W.unit(np.cross(UP, f)); h = np.array([x, -150.0, z]); w.part = "magazine"; g = h - UP * 150 + f * 116; V = GOLD if t != GOLD else RUBY
    for j in (-1, 1):
        w.plate(g + s * 36 * j, W.unit(f * -1 + UP * 0.9 + s * 0.35 * j), s, (84, 11, 64), W.BLUE); w.plate(g + s * 36 * j + UP * 12 - f * 14, W.unit(f * -1 + UP * 0.9 + s * 0.35 * j), s, (30, 9, 34), V)
    if astronaut:
        w.part = "visor"
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                d = W.unit(f + s * 0.42 * i + UP * 0.34 * j); w.plate(h + d * 80, d, UP, (26, 13, 30), GOLD)
        w.part = "helmet"; orb(w, h, 70, 30, W.BLUE, 11); w.part = "space suit"
        for m in range(4):
            w.ring(h - UP * (92 + 42 * m), UP, (70, 78, 80, 76)[m], 38, 22, 13, W.BLUE if m != 1 else RUBY)
        w.plate(h - UP * 120 + f * 96, f, UP, (40, 14, 34), JADE)
        for j in (-1, 1):
            w.rod([h - UP * 90 + s * 92 * j, h - UP * 150 + s * 104 * j + f * 40, g + s * 74 * j], 40, 38, 46, W.BLUE, normal=f); w.rod([h - UP * 262 + s * 34 * j + f * 40, h - UP * 270 + s * 36 * j + f * 110, h - UP * 350 + s * 36 * j + f * 124], 44, 42, 48, W.BLUE, normal=s); w.plate(h - UP * 394 + s * 36 * j + f * 134, UP, f, (50, 26, 82), RUBY)
        w.part = "pack on the back"; w.plate(h - UP * 140 - f * 104, f, UP, (112, 40, 130), JADE)
    else:
        w.part = "face"
        for j in (-1, 1):
            w.plate(h + f * 54 + s * 19 * j + UP * 2, f, UP, (13, 9, 13), RUBY if t != RUBY else JADE)
        w.plate(h + f * 54 - UP * 24, f, s, (13, 9, 28), RUBY); w.part = "curler"
        for j in range(5):
            d = W.unit(f * 0.8 + s * (0.42 * (j - 2)) + UP * 0.75); w.ring(h + d * 62, s, 11, 27, 9, 7, V)
        w.part = "head"; orb(w, h, 46, 17, W.BLUE if t == GOLD else GOLD, 10); w.part = "gown"
        for m in range(5):
            w.ring(h - UP * (66 + 42 * m), UP, (46, 66, 80, 90, 96)[m], 38, 16, 13, t)
        w.part = "shoe"
        for j in (-1, 1):
            w.rod([h - UP * 276 + s * 26 * j + f * 74, h - UP * 380 + s * 26 * j + f * 84], 22, 20, 48, GOLD if t != GOLD else W.BLUE, normal=s); w.plate(h - UP * 404 + s * 26 * j + f * 100, UP, f, (26, 20, 60), V)
    R = 104.0 if astronaut else 88.0; w.part = "dryer"; o = h + UP * (66 if not astronaut else 62)
    for m, b in enumerate((0.12, 0.52, 0.92)):
        w.ring(o + UP * R * math.sin(b), UP, R * math.cos(b), 40 if m else 44, 14, (18, 15, 9)[m], (JADE if t != JADE else RUBY) if m else GOLD)
    w.plate(o + UP * (R + 8), UP, X, (50, 16, 50), GOLD); w.rod([o + UP * (R + 20), o + UP * (R + 70) - f * 60, o + UP * (R + 30) - f * 150, o - UP * 60 - f * 158, o - UP * 220 - f * 158, np.array([o[0], GROUND + 24, o[2]]) - f * 158], 20, 20, 70, W.BLUE, normal=s); w.part = "chair"; w.plate(h - UP * 292, UP, f, (150, 28, 150), RUBY if t != RUBY else GOLD); w.rod([h - UP * 310, h - UP * 396], 34, 34, 80, W.BLUE, normal=Z); w.ring(np.array([h[0], GROUND + 18, h[2]]), UP, 52, 14, 30, 11, W.BLUE)


def shop(w):
    T = (RUBY, JADE, GOLD, RUBY, JADE)
    for e in (-1, 1):
        for q in range(5):
            sitter(w, 590.0 * e, 560.0 - 262 * q, e, T[(q + (e > 0)) % 5], q, e > 0 and q == 0) if np.hypot(590, 560 - 262 * q) < 830 else None
        for q in range(5):
            z = 520.0 - 252 * q; c = np.array([800.0 * e, 60.0, z]); n = np.array([-1.0 * e, 0, 0])
            if np.linalg.norm(c) + 90 > 1060:
                continue
            w.part = "bulb"
            for v in range(12):
                a = 2 * math.pi * v / 12; p = c + n * 22 + UP * 168 * math.cos(a) + Z * 104 * math.sin(a); w.ring(p, n, 11, 18, 9, 7, GOLD)
            w.part = "mirror"
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    w.plate(c + Z * 60 * i + UP * 96 * j, n, UP, (57, 12, 93 - 20 * abs(i)), W.BLUE)
            w.part = "wall"
        for q in range(12):
            for m in range(9):
                p = np.array([828.0 * e, GROUND + 60 + 118 * m, 620.0 - 122 * q])
                if np.linalg.norm(p) < 1066:
                    w.plate(p, X, UP, (116, 18, 112), RUBY if q % 2 else JADE)
    w.part = "comb"; h = np.array([-190.0, -300.0, 740.0]); f = W.unit(np.array([0.35, 0.1, 0.9])); s = W.unit(np.cross(UP, f)); k = h + s * 116 + UP * 60; w.rod([k - UP * 50, k, k + UP * 60], 16, 12, 52, W.BLUE, normal=f)
    for q in range(6):
        w.plate(k + s * 22 + UP * (-44 + 19 * q), f, s, (9, 9, 28), W.BLUE)
    w.part = "Doreen"
    for j in (-1, 1):
        w.ring(h + f * 48 + s * 20 * j + UP * 4, f, 13, 10, 8, 9, RUBY); w.plate(h + f * 54 + s * 20 * j + UP * 4, f, UP, (10, 8, 10), JADE)
    w.plate(h + f * 54 - UP * 24, f, s, (12, 9, 30), RUBY); orb(w, h, 46, 18, W.BLUE, 10); w.part = "hair of Doreen"
    for m in range(4):
        w.ring(h + UP * (34 + 27 * m) - f * 22, UP, (46, 46, 38, 22)[m], 25, 22, (13, 14, 12, 8)[m], GOLD)
    w.part = "Doreen"
    for m in range(4):
        w.ring(h - UP * (66 + 38 * m), UP, (40, 48, 54, 60)[m], 35, 15, 12, JADE if m % 2 else W.BLUE)
    w.rod([h - UP * 70 + s * 58, h - UP * 60 + s * 96 + f * 20, k - UP * 56], 24, 22, 40, JADE, normal=f); w.part = "roller on the trolley"; c = np.array([240.0, -420.0, 700.0])
    for i in range(4):
        for j in range(2):
            w.ring(c + np.array([-66 + 44 * i, 26, -26 + 52 * j]), Z, 14, 44, 10, 8, (GOLD, RUBY, JADE, GOLD)[(i + j) % 4])
    w.part = "trolley"; w.plate(c, UP, X, (120, 16, 200), W.BLUE); w.plate(c - UP * 80, UP, X, (120, 16, 200), RUBY)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + np.array([88 * i, -52, 50 * j]), Z, UP, (12, 12, 180), GOLD)
    w.part = "bead"
    for q in range(17):
        x = -720.0 + 90 * q
        for m in range(1 + (q * 5) % 4 + 2):
            p = np.array([x, 640.0 - 50 * m, 420.0 + 40 * (q % 3)])
            if abs(x) > 200:
                w.plate(p, Z, UP + X, (26, 14, 26), (GOLD, RUBY, JADE)[(q + m) % 3])
    w.part = "square of the floor"
    for i in range(-6, 7):
        for j in range(15):
            p = np.array([i * 118.0, GROUND, 760.0 - 118 * j])
            if np.linalg.norm(p) < 1066:
                w.plate(p, UP, X, (112, 14, 112), GOLD if (i + j) % 2 else W.BLUE)


def build(w):
    mirror_ball(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "piece of the mirror ball", "chain of the mirror ball", "magazine", "visor", "helmet", "space suit", "pack on the back", "face", "curler", "head", "gown", "shoe", "dryer", "chair", "bulb", "mirror", "wall", "comb", "Doreen", "hair of Doreen", "roller on the trolley", "trolley", "bead", "square of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Alittleoffthetop", "cytoplasm": ("Ballgown", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
