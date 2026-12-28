"""The road from Texas to Istanbul, on foot and backwards, on a fine morning in 1931."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "hadmirrorsonhisglasses"
SEED = 5534
NAME = "He Saw It All After It Had Gone By"
DESCRIPTION = "This is true. Everybody had done everything. They had flown the ocean, and sat on poles, and gone over the falls in a barrel. The core is the world, and nobody had yet gone round it backwards. So he had some spectacles made with a little mirror at each side, and he set out from Texas with his hat on, looking at where he had been. He did fifteen miles a day. He went out of America that way, and through Germany, and into a town where they put him in prison for a bit, because they could not think what else to do. His shoes wore out at the wrong end. People who met him said that he was very easy to talk to, once he had got past. He never saw a place until he was leaving it. He never bumped into anything that he had not already missed. In Istanbul they would not let him go any further. He turned round, and there it all was in front of him, and he said that it made him feel quite giddy."
ORIGIN = {
    "maker": "the goose",
    "today": "who did some of it with him",
    "needs": "a globe with lands, a dotted road and rings, a pair of spectacles as wide as the sky with a small round mirror at each corner, domes and thin towers in one mirror and a moon in the other, a road that runs away in front with foot prints that point the wrong way, two rows of the places that he has been, one behind the other, with a windmill pump and a cactus, tall towers, a ship with two funnels, a castle, a church with an onion on top, small people who wave their hats, a dog that walks forwards and a pair of shoes with holes at the front",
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
def globe(w):
    w.part = "dot of the road"
    for q in range(17):
        t = q / 16.0; a = 0.95 - 1.9 * t; b = 0.14 + 0.38 * math.sin(math.pi * t); d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); w.plate(d * 524, d, UP, (24, 14, 24), RUBY)
    w.part = "ring of the globe"
    w.ring(np.zeros(3), W.unit(np.array([0.40, 1.0, 0.0])), 600, 30, 20, 56, W.BLUE); w.part = "land"
    L = ((-0.62, 0.38, 0.34), (-0.40, -0.35, 0.26), (0.30, 0.42, 0.32), (0.62, 0.30, 0.26), (0.36, -0.12, 0.30), (0.75, -0.42, 0.18), (-0.80, 0.62, 0.22), (0.10, -0.86, 0.26))
    land = lambda d: any(np.linalg.norm(d - W.unit(np.array([-x, y, math.sqrt(max(0.02, 1 - x * x - y * y))]))) < r * (1 + 0.28 * math.sin(9 * d[0] + 3 * x) * math.cos(8 * d[1])) for x, y, r in L) or (d[2] < -0.1 and math.sin(4 * d[0] + 1) * math.cos(5 * d[1]) > 0.35)
    for m in range(24):
        b = -1.48 + 0.1287 * m; n = max(6, int(2 * math.pi * 490 * math.cos(b) / 66)); 
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); g = land(d); w.part = "land" if g else "sea of the globe"; R = 498 if g else 482; w.plate(d * R, d, np.array([-math.sin(a), 0, math.cos(a)]), (59, 16 if g else 8, 2 * math.pi * R * math.cos(b) / n - 4), GOLD if g else JADE)


def spectacles(w):
    w.part = "rim of the spectacles"
    for e in (-1, 1):
        c = np.array([330.0 * e, 30.0, 860.0]); w.ring(c, Z, 262, 22, 20, 44, RUBY)
    w.rod([np.array([-72.0, 60.0, 866.0]), np.array([0, 92.0, 872.0]), np.array([72.0, 60.0, 866.0])], 24, 20, 40, RUBY, normal=Z)
    for e in (-1, 1):
        c = np.array([548.0 * e, 172.0, 780.0]); g = W.unit(np.array([-0.25 * e, -0.1, 1.0])); w.part = "domes in the mirror" if e < 0 else "moon in the mirror"; s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
        if e < 0:
            for x, r in ((-26.0, 26.0), (30.0, 18.0)):
                for m in range(3):
                    w.plate(c + g * 16 + s * x + u * (-20 + 17 * m), g, s, (15, 9, 2 * r * math.cos(0.5 * m)), GOLD)
                w.plate(c + g * 16 + s * x + u * 32, g, u, (5, 8, 16), GOLD)
            for x in (-64.0, 4.0, 62.0):
                w.plate(c + g * 16 + s * x + u * -4, g, u, (9, 9, 70), RUBY)
            w.plate(c + g * 16 - u * 44, g, s, (22, 9, 130), RUBY)
        else:
            for q in range(8):
                a = 1.1 + 4.1 * q / 7; w.plate(c + g * 16 + (s * math.cos(a) + u * math.sin(a)) * 44, g, -s * math.sin(a) + u * math.cos(a), (32 - 6 * abs(q - 3.5), 9, 25), GOLD)
        w.part = "small round mirror"; w.ring(c, g, 104, 22, 18, 26, W.BLUE)
        for m in range(3):
            w.ring(c - g * 6, g, 18 + 32 * m, 9, 29, 7 + 7 * m, JADE)


def places(w):
    def on(e, q):
        return np.array([(610.0 + 30 * (q % 2)) * e, -300.0, 600.0 - 250 * q])
    w.part = "windmill pump"; c = on(1, 0); w.rod([c - UP * 90 - X * 40, c + UP * 170], 14, 14, 52, RUBY, normal=Z); w.rod([c - UP * 90 + X * 40, c + UP * 170], 14, 14, 52, RUBY, normal=Z); h = c + UP * 190 + Z * 20
    for q in range(10):
        a = math.pi * q / 5; d = np.array([math.cos(a), math.sin(a), 0]); w.plate(h + d * 56, W.unit(Z + 0.4 * np.array([-d[1], d[0], 0])), d, (24, 8, 68), W.BLUE)
    w.ring(h + Z * 4, Z, 12, 16, 12, 8, GOLD); w.part = "cactus"; c = on(-1, 0); w.rod([c - UP * 110, c + UP * 20, c + UP * 150], 62, 58, 44, JADE, normal=Z); w.rod([c + np.array([32.0, -20, 0]), c + np.array([92.0, -10, 0]), c + np.array([96.0, 80, 0])], 38, 36, 34, JADE, normal=Z); w.rod([c + np.array([-32.0, 20, 0]), c + np.array([-86.0, 26, 0]), c + np.array([-90.0, 110, 0])], 36, 34, 34, JADE, normal=Z)
    w.part = "tall tower"
    for k, (x, h, t) in enumerate(((-60.0, 5, W.BLUE), (10.0, 8, RUBY), (80.0, 6, GOLD))):
        c = on(1, 1) + X * x
        for m in range(h):
            w.plate(c + UP * (-100 + 62 * m), Z, UP, (62 - 3 * m, 56, 58), t if m % 2 else W.BLUE if t != W.BLUE else JADE)
    w.part = "ship with two funnels"; c = on(-1, 1)
    for m in range(3):
        w.plate(c + UP * (-90 + 36 * m), Z, X, (33, 50, 200 + 34 * m), RUBY if m else JADE)
    for x in (-40.0, 40.0):
        w.ring(c + np.array([x, 40.0, 0]), UP, 22, 76, 13, 10, GOLD); w.ring(c + np.array([x, 92.0, 0]), UP, 22, 22, 13, 10, RUBY)
    w.part = "castle"; c = on(1, 2)
    for x in (-84.0, 0.0, 84.0):
        for m in range(4 if x else 5):
            w.ring(c + np.array([x, -90.0 + 50 * m, 0]), UP, 34, 46, 16, 10, W.BLUE if m % 2 else JADE)
        for m in range(3):
            w.ring(c + np.array([x, (120.0 if x else 170.0) + 26 * m, 0]), UP, 36 - 13 * m, 24, 14, 10 - 2 * m, RUBY)
    w.part = "church with an onion"; c = on(-1, 2)
    for m in range(4):
        w.plate(c + UP * (-90 + 54 * m), Z, X, (50, 96, 110), W.BLUE if m % 2 else GOLD)
    for m, R in enumerate((26, 44, 50, 38, 20, 9)):
        w.ring(c + UP * (120 + 24 * m), UP, R, 22, 14, max(7, R // 4), GOLD if m % 2 else RUBY)
    w.part = "person who waves"; r = np.random.default_rng(9)
    for e in (-1, 1):
        for q in range(5):
            c = np.array([(400.0 + 12 * (q % 2)) * e, -440.0, 640.0 - 190 * q])
            if not 640 < np.linalg.norm(c) < 1000:
                continue
            t = (RUBY, JADE, GOLD, W.BLUE)[(q + (e > 0)) % 4]; orb(w, c + UP * 58, 21, 10, GOLD if t != GOLD else W.BLUE, 8)
            for m in range(3):
                w.ring(c + UP * (24 - 24 * m), UP, 18 + 5 * m, 22, 12, 9, t)
            w.rod([c + np.array([-18.0 * e, 20, 6]), c + np.array([-50.0 * e, 60, 10]), c + np.array([-46.0 * e, 106, 12])], 14, 13, 26, t, normal=Z); w.ring(c + np.array([-46.0 * e, 122, 12]), W.unit(np.array([0.3, 1, 0.2])), 17, 11, 17, 8, RUBY if t != RUBY else JADE)


def road(w):
    w.part = "foot print"
    for q in range(12):
        z = 760.0 - 116 * q; x = 46.0 * (-1) ** q; p = np.array([x, -566.0, z])
        if np.linalg.norm(p) < 1060:
            w.plate(p + Z * 16, UP, Z, (38, 9, 46), RUBY); w.plate(p - Z * 34, UP, Z, (30, 9, 22), RUBY)
    w.part = "road"
    for i in range(5):
        for j in range(15):
            p = np.array([-200.0 + 100 * i, -590.0, 740.0 - 100 * j])
            if np.linalg.norm(p) < 1070:
                w.plate(p, UP, Z, (94, 13 if i in (0, 4) else 9, 94), GOLD if i in (0, 4) else W.BLUE if (i + j) % 2 else JADE)
    w.part = "dog that walks forwards"; c = np.array([240.0, -490.0, 730.0]); w.rod([c + np.array([-46.0, 0, 0]), c + np.array([46.0, 4, 0])], 42, 36, 32, RUBY, normal=Z); orb(w, c + np.array([66.0, 34, 10]), 22, 11, RUBY, 8); w.plate(c + np.array([94.0, 28, 14]), UP, X, (17, 13, 26), W.BLUE); w.rod([c + np.array([-52.0, 12, 0]), c + np.array([-88.0, 52, 0])], 12, 11, 25, RUBY, normal=Z)
    for e in (-1, 1):
        for x in (-38.0, 34.0):
            w.rod([c + np.array([x, -18, 12.0 * e]), c + np.array([x, -62, 12.0 * e])], 12, 12, 22, RUBY, normal=Z)
    w.part = "shoe with a hole"
    for e in (-1, 1):
        c = np.array([-250.0 + 44 * e, -510.0, 730.0]); w.rod([c - Z * 40, c + Z * 10, c + Z * 58], 42, 30, 34, JADE, normal=UP); w.ring(c - Z * 28 + UP * 28, UP, 18, 26, 9, 10, GOLD); w.ring(c + np.array([0, 20.0, 44]), UP, 10, 10, 7, 7, RUBY)


def build(w):
    globe(w)
    spectacles(w)
    road(w)
    places(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dot of the road", "ring of the globe", "land", "sea of the globe", "rim of the spectacles", "domes in the mirror", "moon in the mirror", "small round mirror", "windmill pump", "cactus", "tall tower", "ship with two funnels", "castle", "church with an onion", "person who waves", "foot print", "road", "dog that walks forwards", "shoe with a hole")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Marchers", "membrane": "Courthouse", "cytoplasm": ("Rolledup", "streams"), "sky": "Shehasbeenreadysincesix"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
