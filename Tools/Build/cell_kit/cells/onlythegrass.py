"""The square in front of a church, at a quarter past three in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onlythegrass"
SEED = 5507
NAME = "It Only Wants the Dandelion"
DESCRIPTION = "Somebody tied her to the first thing that came to hand. It was only going to be for a minute. It was the rope that comes down from the bell. The core is the bell. There is a very good dandelion about a foot and a half too far away, and every time she leans over for it, the bell goes. In this village, if the bell goes in the night, then something is on fire. They have all come out. There are forty people here in their night shirts, with buckets, and they have looked in the barn, and they have looked in the school, and they have wetted the baker's to be on the safe side. The captain of the fire brigade is up the ladder with no trousers on. Nobody has looked behind the church. The goat has had a think. She can see that it is something to do with the rope. She is chewing the rope. She is nearly through it."
ORIGIN = {
    "maker": "the jackdaw",
    "today": "who can see exactly what it is and has not been asked",
    "needs": "a very big bell with bands and diamonds and a clapper under it, a wooden beam and a wheel, a rope that comes down to a goat with horns and a beard, a dandelion just out of reach, rows of people in night caps with buckets and candles on both sides who go away from you, tall houses with lit windows and steep roofs behind them, a ladder with a captain in a helmet, water thrown from a bucket, the word DING on one side and DONG on the other, a jackdaw, a moon, and a cobbled square",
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
def bell(w):
    prof = ((505.0, 120.0), (470.0, 250.0), (420.0, 350.0), (350.0, 425.0), (260.0, 470.0), (165.0, 496.0), (70.0, 512.0), (-25.0, 524.0), (-120.0, 540.0), (-210.0, 562.0), (-290.0, 596.0), (-355.0, 642.0), (-405.0, 690.0)); w.part = "diamond on the bell"
    for q in range(18):
        a = 2 * math.pi * q / 18; o = W.unit(np.array([math.cos(a), 0.03, math.sin(a)])); t = np.array([-math.sin(a), 0, math.cos(a)]); w.plate(o * 533 + UP * 24, o, W.unit(t + UP), (48, 14, 48), RUBY); w.plate(np.array([math.cos(a) * 508, 212, math.sin(a) * 508]), W.unit(o + UP * 0.2), W.unit(UP - o * 0.2), (13, 13, 52), RUBY)
    w.part = "band on the bell"
    for y, R in ((116.0, 522.0), (-72.0, 548.0), (-250.0, 598.0)):
        w.ring(UP * y, UP, R, 19, 18, 44, JADE)
    w.part = "side of the bell"
    for m in range(len(prof) - 1):
        (y0, r0), (y1, r1) = prof[m], prof[m + 1]; L = math.hypot(y1 - y0, r1 - r0); n = max(12, int(2 * math.pi * (r0 + r1) / 2 / 96))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(a), 0, math.sin(a)]); g = W.unit(o * (r1 - r0) + UP * (y1 - y0)); nr = W.unit(o * -(y1 - y0) + UP * (r1 - r0)); w.plate(o * (r0 + r1) / 2 + UP * (y0 + y1) / 2, nr, g, (2 * math.pi * (r0 + r1) / 2 / n - 5, 19, L - 5), GOLD)
    w.part = "lip of the bell"; w.ring(UP * -432, UP, 696, 30, 40, 48, JADE); w.part = "clapper"; w.rod([UP * -424, UP * -560], 40, 38, 44, W.BLUE, normal=Z); orb(w, UP * -600, 74, 30, RUBY, 14); w.part = "wooden beam"
    for q in range(9):
        w.plate(np.array([150.0 * q - 600, 610.0, 0]), Z, X, (92, 120, 143), RUBY if q % 2 else JADE)
    for e in (-1, 1):
        w.ring(np.array([110.0 * e, 540.0, 0]), Z, 48, 40, 22, 12, W.BLUE)
    w.part = "wheel for the rope"; c = np.array([500.0, 640.0, 330.0]); g = W.unit(np.array([-0.5, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.ring(c, g, 168, 32, 26, 26, GOLD); w.ring(c, g, 30, 40, 20, 10, JADE)
    for q in range(8):
        o = s * math.cos(math.pi * q / 4) + u * math.sin(math.pi * q / 4); w.plate(c + o * 98, g, o, (18, 18, 104), JADE)


def goat(w):
    c = np.array([430.0, -385.0, 730.0]); h = c + np.array([-165.0, 122, 50]); f = W.unit(np.array([-0.75, -0.1, 0.8])); s = W.unit(np.cross(UP, f)); w.part = "eye of the goat"
    for e in (-1, 1):
        p = h + s * 36 * e + UP * 14 + f * 24; g = W.unit(f * 0.7 + s * e); w.plate(p + g * 16, g, X, (6, 8, 17), RUBY); w.ring(p + g * 7, g, 14, 9, 10, 9, W.BLUE)
    w.part = "horn of the goat"
    for e in (-1, 1):
        w.rod([h + s * 20 * e + UP * 42, h + s * 30 * e + UP * 88 - f * 18, h + s * 42 * e + UP * 112 - f * 62, h + s * 50 * e + UP * 92 - f * 104], 25, 24, 27, JADE, normal=s, taper=lambda t: 1 - 0.6 * t)
    w.part = "beard of the goat"
    for m in range(3):
        w.plate(h + f * 40 - UP * (62 + 22 * m), f, UP, (34 - 9 * m, 20, 21), W.BLUE)
    w.part = "goat"; orb(w, h, np.array([42, 46, 42]), 22, GOLD, 11); w.rod([h + f * 34 - UP * 14, h + f * 86 - UP * 32], 50, 44, 26, GOLD, normal=UP); w.ring(h + f * 98 - UP * 34, f, 12, 13, 18, 8, RUBY)
    for e in (-1, 1):
        w.plate(h + s * 66 * e + UP * 14 - f * 10, W.unit(f + UP * 0.3), W.unit(s * e - UP * 0.25), (24, 9, 52), RUBY)
    for m in range(5):
        w.ring(c + np.array([42.0 * m - 60, 4, 0]), X, (48, 56, 58, 56, 46)[m], 39, 22, 13, W.BLUE)
    w.rod([c + np.array([-66.0, 26, 10]), h - UP * 32 - f * 26], 56, 50, 30, W.BLUE, normal=Z); w.rod([c + np.array([132.0, 30, 0]), c + np.array([164.0, 66, 0])], 18, 15, 22, RUBY, normal=Z)
    for x in (-52.0, -10.0, 66.0, 104.0):
        for z in (-26.0, 26.0):
            w.plate(c + np.array([x, -90, z]), Z, W.unit(UP - X * 0.12 * (x < 0)), (18, 18, 74), W.BLUE); w.plate(c + np.array([x + 4 * (x < 0), -138, z]), Z, UP, (21, 21, 17), RUBY)
    w.part = "collar with the rope"; n = (c + np.array([-66.0, 26, 10]) + h - UP * 32 - f * 26) / 2; w.ring(n, W.unit(h - c), 44, 16, 12, 12, RUBY); w.rod([n + UP * 50 + X * 10, np.array([440.0, -40.0, 700.0]), np.array([560.0, 250.0, 560.0]), np.array([585.0, 470.0, 400.0])], 13, 13, 34, GOLD, normal=Z); w.part = "leaf of the dandelion"; c = np.array([40.0, -500.0, 760.0])
    for q in range(7):
        a = 2 * math.pi * q / 7; o = np.array([math.cos(a), 0.3, math.sin(a)]); w.rod([c + o * 12, c + o * 60, c + o * 104 - UP * 14], 27, 8, 27, JADE, normal=UP, taper=lambda t: 1 - 0.6 * t)
    w.rod([c, c + np.array([8.0, 70, 0]), c + np.array([0, 128.0, 0])], 12, 12, 30, JADE, normal=Z); w.part = "dandelion"; b = c + UP * 146
    for m in range(3):
        for q in range(14 - 4 * m):
            a = 2 * math.pi * q / (14 - 4 * m) + m; o = W.unit(np.array([math.cos(a), 0.25 + 0.55 * m, math.sin(a)])); w.plate(b + o * (34 - 4 * m), W.unit(UP - o * 0.5), o, (12, 9, 44 - 9 * m), GOLD)


def person(w, c, e, k):
    f = W.unit(np.array([-0.75 * e, 0.12, 0.8])); s = W.unit(np.cross(UP, f)); h = c + UP * 78; T = (W.BLUE, JADE, RUBY, W.BLUE)[k % 4]; w.part = "eye of a villager"
    for g in (-1, 1):
        w.ring(h + s * 14 * g + f * 33 + UP * 5, f, 5, 9, 9, 6, RUBY)
    w.ring(h + f * 34 - UP * 13, f, 7, 8, 8, 7, RUBY); w.part = "villager in a night shirt"; orb(w, h, 32, 14, GOLD, 9)
    for m in range(4):
        w.ring(c + UP * (34 - 33 * m), UP, 22 + 8 * m, 31, 13, 9, T)
    w.part = "night cap"; U = RUBY if T != RUBY else JADE
    for m in range(3):
        w.ring(h + UP * (30 + 17 * m) + s * 9 * m * m, W.unit(UP + s * 0.4 * m), 27 - 7 * m, 16, 12, 8, U)
    orb(w, h + UP * 66 + s * 52, 10, 6, W.BLUE, 7); w.part = "bucket or candle"; p = c + s * 50 * (-1) ** k + f * 26 - UP * 6
    if k % 3:
        w.ring(p - UP * 24, UP, 21, 32, 8, 9, JADE if T != JADE else GOLD); w.rod([p + np.array([-22.0, -8, 0]), p + UP * 20, p + np.array([22.0, -8, 0])], 6, 6, 22, W.BLUE, normal=Z)
    else:
        w.plate(p, Z, UP, (13, 13, 40), W.BLUE); w.plate(p + UP * 34, Z, UP, (13, 12, 24), GOLD)


def village(w):
    k = 0
    for e in (-1, 1):
        for q in range(7):
            c = np.array([(690.0 + 34 * (q % 2)) * e, -400.0 + 12 * (q % 2), 470.0 - 150 * q])
            if 640 < np.linalg.norm(c) < 1060 and np.linalg.norm(c + UP * 140) > 610:
                person(w, c, e, k)
            k += 1
        for q in range(4):
            x, z = 880.0 * e, 330.0 - 250 * q; f = X * -e; T = (JADE, GOLD, W.BLUE, RUBY)[(q + (e > 0)) % 4]
            for y in (-170.0, 10.0, 190.0):
                p = np.array([x, y, z])
                if np.linalg.norm(p) < 1060:
                    w.part = "lit window"
                    for d in (-52.0, 52.0):
                        w.plate(p + f * 17 + Z * d, f, UP, (46, 12, 78), GOLD if T != GOLD else W.BLUE); w.plate(p + f * 27 + Z * d, f, UP, (7, 7, 78), RUBY if T != RUBY else JADE)
                    w.part = "wall of a house"; w.plate(p, f, Z, (174, 18, 214), T)
            w.part = "steep roof"
            for m in range(4):
                p = np.array([x, 306.0 + 46 * m, z])
                if np.linalg.norm(p) < 1090:
                    w.plate(p, f, Z, (43, 30, 214 - 52 * m), RUBY if T != RUBY else JADE)
    w.part = "cobble"
    for i in range(-6, 7):
        for j in range(-6, 8):
            p = np.array([112.0 * i + 50 * (j % 2), -640.0, 104.0 * j])
            if 640 < np.linalg.norm(p) < 1050 and math.hypot(p[0], p[2]) > 130:
                w.plate(p, UP, X, (92, 14, 98), W.BLUE if (i * 3 + j) % 4 else JADE)


def alarm(w):
    w.part = "letters of the noise"
    for x, t, y in ((560.0, "DING", 250.0), (-600.0, "DONG", 270.0)):
        c = np.array([x, y, 640.0]); g = W.unit(np.array([-x / 1300, -0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = W.unit(np.cross(g, s) + s * 0.2 * np.sign(x)); write_(w, t, c, g, u, 10, 15, GOLD if x > 0 else JADE)
    w.part = "ladder"; a, b = np.array([-560.0, -470.0, 640.0]), np.array([-640.0, 60.0, 500.0]); d = W.unit(b - a); L = np.linalg.norm(b - a)
    for q in range(10):
        w.plate(a + d * (30 + (L - 60) * q / 9), Z, X, (14, 14, 84), GOLD)
    for e in (-1, 1):
        w.rod([a + X * 52 * e, b + X * 52 * e], 16, 16, 60, RUBY, normal=Z)
    w.part = "eye of the captain"; h = np.array([-620.0, 0.0, 610.0])
    for e in (-1, 1):
        w.ring(h + np.array([16.0 * e, 4, 39]), Z, 6, 9, 9, 7, RUBY)
    w.part = "captain up the ladder"; w.rod([h + np.array([-24.0, -13, 40]), h + np.array([0, -7.0, 45]), h + np.array([24.0, -13, 40])], 11, 11, 22, RUBY, normal=Z); orb(w, h, 38, 18, GOLD, 9); w.ring(h + UP * 28, UP, 46, 11, 20, 13, JADE); orb(w, h + UP * 46, np.array([36, 26, 36]), 14, JADE, 9); w.plate(h + np.array([0, 66.0, 0]), X, Z, (30, 11, 66), RUBY)
    for m in range(3):
        w.ring(h - UP * (58 + 30 * m), UP, 32, 28, 15, 10, W.BLUE)
    for e in (-1, 1):
        w.rod([h + np.array([16.0 * e, -142, 0]), h + np.array([22.0 * e, -210, 10])], 18, 18, 30, GOLD, normal=Z)
    w.part = "thrown water"; r = np.random.default_rng(4); c = np.array([-330.0, -330.0, 740.0])
    for q in range(26):
        t = r.uniform(0, 1); p = c + np.array([210 * t - 60, 180 * t - 190 * t * t + r.normal() * 14, 20 * r.normal()]); w.plate(p, W.unit(Z + UP * 0.4), W.unit(X + UP * (0.9 - 1.9 * t)), (12, 9, 28), W.BLUE if q % 3 else JADE)
    w.ring(c + np.array([-90.0, -20, 0]), W.unit(X + UP * 0.6), 32, 44, 9, 11, GOLD); w.part = "jackdaw"; c = np.array([-330.0, 540.0, 620.0]); orb(w, c, np.array([54, 28, 28]), 18, JADE, 10); h = c + np.array([54.0, 28, 8]); w.plate(h + np.array([36.0, -2, 0]), Z, X, (13, 13, 32), GOLD); w.ring(h + np.array([8.0, 6, 24]), Z, 5, 9, 9, 6, W.BLUE); orb(w, h, 24, 11, JADE, 9)
    for m in range(3):
        w.plate(c + np.array([-72.0, -6 + 9 * m - 9, 0]), Z, W.unit(X + UP * 0.16 * (m - 1)), (13, 10, 60), RUBY)
    for e in (-1, 1):
        w.rod([c + np.array([0, 18.0, 20 * e]), c + np.array([-20.0, 78, 44 * e]), c + np.array([-60.0, 122, 60 * e])], 48, 9, 34, JADE, normal=Z, taper=lambda t: 1 - 0.5 * t)
    w.part = "moon"; c = np.array([-20.0, 800.0, 420.0])
    for q in range(17):
        a = 0.6 + 4.4 * q / 16; o = np.array([math.cos(a), math.sin(a), 0]); k = math.sin(math.pi * (q + 0.6) / 17.2); w.plate(c + o * (76 - 13 * k), Z, o, (24, 16, 12 + 42 * k), W.BLUE)


def build(w):
    bell(w)
    goat(w)
    alarm(w)
    village(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "diamond on the bell", "band on the bell", "side of the bell", "lip of the bell", "clapper", "wooden beam", "wheel for the rope", "eye of the goat", "horn of the goat", "beard of the goat", "goat", "collar with the rope", "leaf of the dandelion", "dandelion", "eye of a villager", "villager in a night shirt", "night cap", "bucket or candle", "lit window", "wall of a house", "steep roof", "cobble", "letters of the noise", "ladder", "eye of the captain", "captain up the ladder", "thrown water", "jackdaw", "moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swifts", "membrane": "Brambles", "cytoplasm": ("Pappus", "streams"), "sky": "Candlelight"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
