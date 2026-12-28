"""The four o'clock cabin from Oberzwiebel, half way over, where it has stopped."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "droppedsandwich"
SEED = 5549
NAME = "He Has Dropped His Sandwich"
DESCRIPTION = "It stops here sometimes. The core is the other cabin. It was coming down as this one was going up, and they have both stopped, side by side, with a great deal of nothing underneath. There are eleven people in this one, and nine pairs of skis, and one window that opens. Mr Hubble opened it to have a better look, and he had a sandwich in his hand at the time. It was egg. Nobody spoke. They have all watched it go. It went past the pine trees, and past the church, and it had got quite small when an eagle came round the side of the mountain. The people in the other cabin saw it from closer. They are clapping. Somebody over there has got a flask, and somebody has breathed on the glass and has written HELLO, and it is the right way round for us, and everybody has agreed that this was thoughtful. The cable has gone twang. That is quite normal."
ORIGIN = {
    "maker": "the eagle",
    "today": "who has never had egg before",
    "needs": "a round cable car cabin with big windows and people inside who wave, the word HELLO on its glass, an arm and two wheels on a thick cable, the front of our own cabin with a frame, a rail and an open window, the backs of heads with woolly hats and bobbles, skis that stand up, an eagle with wide wings, a sandwich, two mountain walls with snow, steps of rock and pine trees and a village with a church a long way below",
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
def other(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "letter"; write_(w, "HELLO", np.array([0, 214.0, 520.0]), W.unit(np.array([0, 0.36, 1.0])), UP, 13, 13, GOLD); w.part = "person who waves"
    for q, (x, t) in enumerate(((-250.0, RUBY), (-90.0, JADE), (80.0, GOLD), (240.0, RUBY))):
        h = f(x, 40.0 + 14 * (q % 2), 486); n = W.unit(h); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.plate(h + n * 14, n, u, (70, 13, 76), GOLD if t != GOLD else W.BLUE)
        for e in (-1, 1):
            w.plate(h + n * 28 + s * 16 * e + u * 8, n, u, (11, 9, 13), RUBY if t != GOLD else JADE)
        w.plate(h + n * 28 - u * 18, n, s, (12, 9, 30), RUBY if t != GOLD else JADE); w.plate(h + n * 14 + u * 56, n, s, (32, 14, 78), t); w.plate(h + n * 14 - u * 78, n, s, (70, 14, 104), t); e = 1 if q % 2 else -1; w.rod([h + n * 18 + s * 60 * e - u * 50, h + n * 22 + s * 74 * e + u * 10, h + n * 22 + s * 58 * e + u * 66], 20, 13, 38, t, normal=n)
    w.part = "window post of the other cabin"
    for q in range(10):
        a = math.pi / 2 + 2 * math.pi * (q + 0.5) / 10; w.rod([np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]) * 510 for b in (-0.22, 0.08, 0.38, 0.62)], 30, 26, 74, W.BLUE, normal=np.array([math.cos(a), 0, math.sin(a)]))
    w.part = "band of the other cabin"
    for y, t in ((-140.0, W.BLUE), (-330.0, GOLD), (345.0, W.BLUE)):
        w.ring(np.array([0, y, 0]), UP, math.sqrt(510 ** 2 - y * y), 40, 26, 36, t)
    w.part = "other cabin"
    for m in range(13):
        b = -1.30 + 0.19 * m; R = 482 * math.cos(b); n = max(6, int(2 * math.pi * R / 104)); y = math.sin(b) * 482
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 11, 2 * math.pi * R / n - 6), RUBY if y < -110 or y > 330 else JADE)
    w.part = "arm of the cabin"; w.rod([UP * 520, UP * 600 + X * 40, UP * 700 + X * 40, UP * 770], 50, 46, 60, GOLD, normal=Z); w.part = "wheel on the cable"
    for x in (-90.0, 90.0):
        w.ring(np.array([x, 800.0, 0]), Z, 34, 26, 28, 10, RUBY)
    w.part = "cable"
    for z, y0 in ((0.0, 852.0),):
        w.rod([np.array([x, y0 - 0.06 * abs(x), z]) for x in np.arange(-600.0, 601.0, 100.0)], 24, 24, 92, W.BLUE, normal=UP)


def ours(w):
    w.part = "frame of our cabin"; P = []
    for q in range(48):
        a = 2 * math.pi * (q + 0.5) / 48; c, s = math.cos(a), math.sin(a); P.append(np.array([735 * np.sign(c) * abs(c) ** 0.5, 440 * np.sign(s) * abs(s) ** 0.5 + 10, 610.0]))
    for q in range(48):
        d = P[(q + 1) % 48] - P[q]; m = (P[q] + P[(q + 1) % 48]) / 2
        if np.linalg.norm(m) < 1070:
            w.plate(m, Z, d, (56, 50, max(20, np.linalg.norm(d) - 4)), JADE)
    w.part = "rail of our cabin"; w.rod([np.array([x, -330.0, 700.0]) for x in np.arange(-600.0, 601.0, 100.0)], 26, 26, 92, GOLD, normal=UP); w.part = "ski"
    for x, t, l in ((-640.0, RUBY, 0.05), (-600.0, RUBY, 0.02), (560.0, GOLD, -0.03), (600.0, GOLD, -0.06), (640.0, W.BLUE, -0.02)):
        w.rod([np.array([x, -420.0, 690.0]), np.array([x + l * 200, -200.0, 690.0]), np.array([x + l * 420, 20.0, 690.0]), np.array([x + l * 600, 190.0, 690.0]), np.array([x + l * 640, 240.0, 720.0])], 30, 10, 74, t, normal=Z)
    for x, t, y in ((-440.0, JADE, -390.0), (-250.0, RUBY, -420.0), (-40.0, GOLD, -400.0), (190.0, JADE, -425.0), (400.0, RUBY, -385.0)):
        h = np.array([x, y, 790.0])
        if np.linalg.norm(h) > 985:
            h *= 985 / np.linalg.norm(h)
        w.part = "woolly hat"
        for m in range(3):
            w.ring(h + UP * (6 + 26 * m), UP, (50, 46, 32)[m], 26, 15, (13, 12, 9)[m], t if m % 2 == 0 else W.BLUE)
        w.part = "bobble"; orb(w, h + UP * 92, 20, 10, W.BLUE if t != W.BLUE else RUBY, 10); w.part = "head from behind"; orb(w, h - UP * 24, 40, 12, GOLD if t != GOLD else W.BLUE, 10); w.part = "scarf"; w.ring(h - UP * 72, UP, 46, 26, 18, 12, t)


def outside(w):
    w.part = "sandwich"; c = np.array([-330.0, -210.0, 560.0]); n = W.unit(np.array([0.3, 0.5, 0.8])); a = W.unit(np.cross(n, UP)); b = np.cross(n, a)
    for j, t in ((-1, GOLD), (0, W.BLUE), (1, GOLD)):
        for q in range(3):
            w.plate(c + n * 17 * j + b * (-26 + 26 * q), n, a, (24, 13, 92 - 28 * q), t)
    w.part = "eagle"; g = np.array([-560.0, -230.0, 420.0]); d = W.unit(np.array([0.8, 0.12, 0.30])); s = W.unit(np.cross(UP, d) + UP * 1.3); w.rod([g - d * 90, g - d * 30, g + d * 40, g + d * 78], 58, 50, 48, RUBY, normal=UP, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(1, t + 0.15))); orb(w, g + d * 112 + UP * 14, 30, 13, W.BLUE, 9); w.plate(g + d * 148 + UP * 8, UP, d, (18, 18, 34), GOLD)
    for e in (-1, 1):
        w.plate(g + d * 124 + s * 27 * e + UP * 20, s * e, UP, (12, 7, 12), RUBY)
        for q in range(6):
            r0 = g + d * (36 - 24 * q) + s * e * 34; r1 = g + d * (40 - 40 * q) + s * e * (250 - 16 * q) + UP * (94 - 10 * q); m = (r0 + r1) / 2 + UP * 22; w.rod([r0, m, r1], 30, 10, 62, RUBY if q % 2 == 0 else GOLD, normal=UP)
    for q in range(3):
        w.rod([g - d * 100, g - d * 180 + s * 40 * (q - 1)], 28, 10, 44, W.BLUE, normal=UP)
    for e in (-1, 1):
        for j in range(9):
            y = -600.0 + 122 * j; D = 760 + 24 * math.sin(j * 1.7 + e) + (0.10 * abs(y) if y > 0 else -60)
            for i in range(8):
                z = 380.0 - 132 * i + 40 * (j % 2); p = np.array([(D + 34 * math.sin(i * 2.1 + j)) * e, y, z])
                if np.linalg.norm(p) < 1060:
                    w.part = "snow of the mountain" if (i + j) % 3 == 0 or y > 250 else "rock of the mountain"; w.plate(p, W.unit(np.array([-1.0 * e, 0.35 if (i + j) % 3 == 0 else 0.05, 0.12 * math.sin(i * 3)])), Z, (112, 40, 120), W.BLUE if w.part.startswith("snow") else (JADE if (i * 3 + j) % 4 == 0 else GOLD if (i * 3 + j) % 4 in (1, 2) else RUBY))
        w.part = "pine tree"
        for q in range(9):
            y = -430.0 + 96 * ((q * 4) % 9); z = 300.0 - 92 * q; p = np.array([(640.0 + 14 * (q % 3)) * e, y, z])
            if np.linalg.norm(p) > 640:
                for m in range(3):
                    w.ring(p + UP * (30 * m), UP, 34 - 10 * m, 28, 22, 8, JADE)
    w.part = "house in the village"; r = np.random.default_rng(6)
    for q in range(22):
        a = 2.4 * q; R = 70 + 74 * math.sqrt(q); p = np.array([math.cos(a) * R, -760.0, 330.0 + math.sin(a) * R * 0.75])
        if np.linalg.norm(p) < 1020:
            w.plate(p, Z, UP, (44, 40, 36), GOLD if q % 3 else W.BLUE)
            for e in (-1, 1):
                w.plate(p + np.array([14.0 * e, 32, 0]), W.unit(UP + X * 0.8 * e), Z, (32, 9, 48), RUBY)
    w.part = "church"; c = np.array([30.0, -730.0, 520.0]); w.rod([c, c + UP * 90], 44, 44, 44, W.BLUE, normal=Z)
    for m in range(3):
        w.ring(c + UP * (124 + 26 * m), UP, 24 - 8 * m, 24, 16, 6, RUBY)


def build(w):
    other(w)
    ours(w)
    outside(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "letter", "person who waves", "window post of the other cabin", "band of the other cabin", "other cabin", "arm of the cabin", "wheel on the cable", "cable", "frame of our cabin", "rail of our cabin", "ski", "woolly hat", "bobble", "head from behind", "scarf", "sandwich", "eagle", "snow of the mountain", "rock of the mountain", "pine tree", "house in the village", "church")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Notsomuchmustard", "cytoplasm": ("Snowflake", "streams"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
