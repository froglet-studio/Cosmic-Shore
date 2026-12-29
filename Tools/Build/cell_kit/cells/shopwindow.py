"""The inside of a toy shop's window, looking out, in the snow, at ten to six."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "shopwindow"
SEED = 5410
NAME = "He Has Been Looking at It Since October"
DESCRIPTION = "It is the red one. He comes at ten to four, when school is out, and he stays till the lights go off, and there is a mark on the glass at the height of his nose that the girl wipes off every night. The core is him. He has got his hat on with the bobble. His hands are flat on the window and his nose is flat on the window and he has steamed it up. This is what it looks like from in here. There is a train going round. The bear has sat across from him for nine weeks, and has got to know him quite well. The two dummies in the winter coats do not look at anybody. It has a ticket on it with a number, and he has got nearly half of that, in a sock. What he does not know is that there was a lady in on Tuesday, with the same nose. The girl had to go up the ladder for the box. She has put a different red one in the window so that he would not see."
ORIGIN = {
    "maker": "a lady",
    "today": "the same nose",
    "needs": "a face with its nose squashed on the glass, two flat hands, steam, a woolly hat with a bobble and a scarf, letters on the glass that are back to front from in here, a deep window with boards and lamps, a red sledge with a ticket on it, a train going round on its rails, a bear who is sitting down, a jack out of his box, a drum, a ball, a tower of bricks, two dummies in winter coats and one is without a head, a rocking horse, a string of paper stars, a mouse in the straw, a lamp post in the snow, and snow",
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
def boy(w):
    """A face that is pressed on the glass: flat where it touches."""
    w.part = "nose on the glass"
    for m, R in enumerate((36.0, 74.0, 104.0)):
        w.ring(np.array([0, -30.0, 640.0 - 10 * m]), Z, R, 36, 22, (10, 17, 22)[m], GOLD)
    w.plate(np.array([0, -30.0, 642.0]), Z, UP, (34, 18, 34), GOLD); w.part = "eye of the boy"
    for e in (-1, 1):
        c = np.array([158.0 * e, 96.0, 560.0]); f = W.unit(np.array([0.1 * e, -0.25, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
        w.ring(c, f, 74, 28, 22, 22, W.BLUE); w.ring(c + f * 6, f, 48, 28, 20, 16, JADE); w.ring(c + f * 14, f, 26, 26, 16, 11, RUBY); w.plate(c + f * 18, f, u, (32, 18, 32), RUBY); w.plate(c + f * 34 + s * 16 + u * 18, f, u, (17, 9, 17), W.BLUE); w.part = "brow"
        for q in range(5):
            w.plate(c + s * 38 * (q - 2) + u * (112 - 7 * (q - 2) ** 2) + f * 6, f, W.unit(s - u * 0.22 * (q - 2)), (24, 26, 40), RUBY)
        w.part = "eye of the boy"
    w.part = "mouth of the boy"
    for q in range(9):
        b = 2 * math.pi * q / 9; w.plate(np.array([62 * math.cos(b), -228 + 44 * math.sin(b), 560.0]), W.unit(Z - UP * 0.3), np.array([-math.sin(b), math.cos(b), 0]), (22, 22, 40), RUBY)
    w.part = "face of the boy"; N = 620
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v < 0.52:
            w.plate(d * 489, d, W.unit(np.cross(d, UP) + 0.01 * X), (47, 15, 47), RUBY if d[2] < 0.1 else GOLD)
    w.part = "hat with a bobble"
    for m in range(9):
        t = 0.36 + 0.135 * m; R = 552 * math.cos(t) + 6; y = 552 * math.sin(t); w.ring(np.array([0, y, -10.0]), W.unit(UP + Z * 0.01), max(R, 40), 72 if m == 0 else 64, 44 if m == 0 else 26, max(10, int(R / 11)), W.BLUE if m in (0, 4) else JADE)
    leafy(w, np.array([0, 660.0, 0]), 96, 60, W.BLUE, 1.5); w.part = "scarf"
    for m in range(3):
        w.ring(np.array([0, -430.0 - 58 * m, 60.0]), W.unit(UP + Z * 0.15), 330 + 34 * m, 50, 44, 36, JADE if m % 2 else W.BLUE)
    w.part = "hand on the glass"
    for e in (-1, 1):
        c = np.array([500.0 * e, -210.0, 620.0])
        for x in range(-1, 2):
            for y in range(-1, 2):
                w.plate(c + np.array([44.0 * x, 44.0 * y, 0]), Z, UP, (41, 24, 41), GOLD)
        for q in range(4):
            g = W.unit(np.array([0.22 * (q - 1.5), 1.0, 0]))
            for m in range(3):
                w.plate(c + np.array([38.0 * (q - 1.5), 72, 0]) + g * (22 + 42 * m) * (1.0 if q in (1, 2) else 0.88), Z, g, (30, 22, 38), GOLD)
        g = W.unit(np.array([-1.0 * e, 0.55, 0]))
        for m in range(3):
            w.plate(c + np.array([-66.0 * e, -20, 0]) + g * (16 + 40 * m), Z, g, (32, 22, 36), GOLD)
        w.rod([c - UP * 84 - Z * 10, c + np.array([20.0 * e, -210, -60]), c + np.array([0, -330.0, -160])], 110, 60, 52, JADE, normal=Z)


def shop(w):
    """The window is a box: its sides, floor and lid run away from you to the glass."""
    def fit(p):
        return 425 < np.linalg.norm(p) < 1105
    w.part = "side of the window"
    for e in (-1, 1):
        for z in range(7):
            for y in range(-5, 6):
                p = np.array([(905.0 + 10 * 0) * e, 112.0 * y, 640.0 - 112 * z])
                if fit(p):
                    w.plate(p, W.unit(X * e), Z, (106, 22, 106), RUBY if (y + z) % 2 else GOLD)
    w.part = "boards of the window"
    for x in range(-8, 9):
        for z in range(5):
            p = np.array([104.0 * x, -690.0, 760.0 - 128 * z])
            if fit(p):
                w.plate(p, UP, Z, (98, 20, 122), GOLD if x % 2 else W.BLUE)
    w.part = "lid of the window"
    for x in range(-7, 8):
        for z in range(5):
            p = np.array([112.0 * x, 745.0, 640.0 - 128 * z])
            if fit(p):
                w.plate(p, UP, Z, (106, 20, 122), JADE if (x + z) % 2 else RUBY)
    w.part = "lamp of the window"
    for x in (-560.0, -200.0, 200.0, 560.0):
        c = np.array([x, 690.0, 560.0]); w.ring(c, W.unit(UP - Z * 0.3), 42, 44, 12, 13, W.BLUE); orb(w, c - UP * 20, 27, 14, GOLD, 9)
    w.part = "letters on the glass"; write_(w, "TOYS", np.array([0, 560.0, 640.0]), -Z, UP, 27, 16, GOLD); w.part = "steam on the glass"
    for q in range(46):
        a = 2.399963 * q; R = 150 + 21 * math.sqrt(q * 3.0); p = np.array([R * math.cos(a), -120 + 0.62 * R * math.sin(a), 604.0])
        if p[1] < -60:
            w.plate(p, Z, UP, (18, 7, 18), W.BLUE)


def toys(w):
    w.part = "red sledge with a ticket"; o = np.array([0, -560.0, 690.0])
    for q in range(5):
        w.plate(o + np.array([44.0 * (q - 2), 52, 0]), W.unit(UP + Z * 0.9), W.unit(Z - UP * 0.9), (39, 15, 210), RUBY)
    for e in (-1, 1):
        w.rod([o + np.array([84.0 * e, -30, -100]), o + np.array([84.0 * e, -34, 60]), o + np.array([84.0 * e, 10, 130]), o + np.array([84.0 * e, 66, 120])], 13, 16, 40, JADE, normal=X)
        for z in (-60, 40):
            w.plate(o + np.array([84.0 * e, 4, z]), X, UP, (13, 12, 58), JADE)
    w.rod([o + np.array([60.0, 60, 116]), o + np.array([120.0, 20, 140]), o + np.array([170.0, -10, 130])], 8, 8, 34, GOLD, normal=Z); c = o + np.array([190.0, 10, 142]); w.plate(c, Z, X, (62, 9, 96), W.BLUE); write_(w, "9", c + Z * 10, Z, UP, 7, 6, RUBY); w.part = "train going round"
    for q in range(30):
        b = 2 * math.pi * q / 30; g = np.array([-math.sin(b), 0, math.cos(b)]); p = np.array([330 * math.cos(b), -640.0, 640 + 170 * math.sin(b)])
        w.plate(p, UP, W.unit(np.array([math.cos(b), 0, math.sin(b)])), (15, 9, 62), W.BLUE)
    for q in range(5):
        b = 0.35 + 0.36 * q + (0.05 if q else 0); p = np.array([330 * math.cos(b), -592.0, 640 + 170 * math.sin(b)]); g = W.unit(np.array([-330 * math.sin(b), 0, 150 * math.cos(b)])); T = (RUBY, JADE, GOLD, JADE, RUBY)[q]; w.plate(p, UP, g, (50, 46, 84), T)
        if q == 0:
            w.ring(p + UP * 46 - g * 20, UP, 13, 46, 9, 9, GOLD); w.plate(p + UP * 44 + g * 22, UP, g, (48, 38, 32), JADE)
    w.part = "bear sitting down"; c = np.array([-700.0, -510.0, 560.0]); orb(w, c, np.array([112, 122, 100]), 84, GOLD, 15); h = c + np.array([10.0, 176, 10]); orb(w, h, 86, 60, GOLD, 13); f = W.unit(np.array([0.4, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); orb(w, h + f * 82 - UP * 18, 36, 20, W.BLUE, 11); w.plate(h + f * 122 - UP * 6, f, s, (18, 11, 24), RUBY)
    for e in (-1, 1):
        w.ring(h + s * 70 * e + UP * 72, f, 26, 18, 20, 11, RUBY); w.plate(h + s * 32 * e + f * 84 + UP * 24, f, UP, (15, 12, 17), RUBY); w.rod([c + s * 92 * e + UP * 60, c + s * 150 * e + f * 40, c + s * 130 * e + f * 100 - UP * 40], 44, 40, 40, GOLD, normal=f); w.rod([c + s * 60 * e - UP * 90 + f * 60, c + s * 100 * e - UP * 120 + f * 190], 56, 50, 40, GOLD, normal=UP); w.ring(c + s * 104 * e - UP * 122 + f * 204, f, 22, 24, 12, 10, RUBY)
    w.part = "jack out of his box"; c = np.array([660.0, -610.0, 640.0])
    for q in range(4):
        n = (X, Z, -X, -Z)[q]; w.plate(c + n * 62, n, UP, (118, 12, 122), RUBY if q % 2 else JADE)
    for m in range(9):
        w.ring(c + UP * (70 + 22 * m) + X * 8 * math.sin(m), W.unit(UP + X * 0.12), 34, 10, 9, 13, W.BLUE)
    h = c + UP * 312; orb(w, h, 56, 38, W.BLUE, 12); w.ring(h - UP * 58, UP, 58, 10, 40, 14, GOLD); w.plate(h + Z * 62, Z, UP, (22, 18, 22), RUBY)
    for e in (-1, 1):
        w.plate(h + np.array([22.0 * e, 16, 54]), Z, UP, (12, 10, 18), RUBY); w.rod([h + np.array([20.0 * e, 50, 0]), h + np.array([60.0 * e, 110, 0]), h + np.array([112.0 * e, 80, 10])], 34, 26, 34, JADE if e > 0 else RUBY, normal=Z, taper=lambda t: 1 - 0.7 * t); orb(w, h + np.array([120.0 * e, 66, 10]), 13, 8, GOLD, 8)
    w.part = "drum"; c = np.array([420.0, -590.0, 820.0])
    for m in range(2):
        w.ring(c + UP * (30 + 66 * m) - UP * 60, UP, 66, 62, 12, 18, RUBY if m else W.BLUE)
    w.ring(c + UP * 74 - UP * 0, UP, 40, 10, 50, 14, W.BLUE); w.rod([c + np.array([-60.0, 90, 20]), c + np.array([70.0, 98, 0])], 10, 10, 44, GOLD, normal=UP); w.part = "tower of bricks"; c = np.array([-430.0, -640.0, 800.0])
    for i, (x, y) in enumerate(((-34, 0), (34, 0), (0, 62), (6, 124))):
        w.plate(c + np.array([x, y, 0.0]), Z, W.unit(UP + X * 0.1 * (i - 1)), (58, 56, 58), (JADE, RUBY, GOLD, JADE)[i]); write_(w, "ABCD"[i], c + np.array([x, y, 33.0]), Z, UP, 7, 6, W.BLUE)


def dummies(w):
    w.part = "dummy in a winter coat"
    for e in (-1, 1):
        c = np.array([735.0 * e, 60.0, 440.0]); f = W.unit(np.array([-0.45 * e, 0, 1.0]))
        for m in range(8):
            w.ring(c + UP * (-215 + 52 * m), UP, (128, 118, 106, 92, 78, 88, 92, 66)[m], 50, 18, 19, JADE if e > 0 else W.BLUE)
        for m in range(5):
            w.plate(c + UP * (-160 + 66 * m) + f * (128 - 8 * m), f, UP, (19, 10, 19), GOLD)
        s = W.unit(np.cross(UP, f)); w.ring(c + UP * 178, UP, 78, 36, 38, 17, RUBY); w.rod([c + UP * 160 - s * 84, c + UP * 40 - s * 150 + f * 20, c + UP * 90 - s * 190 + f * 120], 40, 36, 44, JADE if e > 0 else W.BLUE, normal=f); w.rod([c + UP * 160 + s * 84, c + UP * 30 + s * 122, c - UP * 80 + s * 116 + f * 40], 40, 36, 44, JADE if e > 0 else W.BLUE, normal=f); w.plate(c + UP * 226, UP, f, (40, 60, 40), W.BLUE)
        if e > 0:
            orb(w, c + UP * 318, np.array([54, 74, 58]), 46, W.BLUE, 11); w.ring(c + UP * 372, UP, 110, 13, 60, 22, RUBY); w.ring(c + UP * 408, UP, 62, 56, 14, 15, RUBY); w.plate(c + UP * 410 + f * 72, f, W.unit(UP + s), (30, 8, 84), GOLD)
    w.part = "rocking horse"; c = np.array([-215.0, -500.0, 800.0]); w.plate(c, UP, X, (62, 66, 170), W.BLUE); w.rod([c + np.array([66.0, 20, 0]), c + np.array([116.0, 110, 0])], 48, 60, 40, W.BLUE, normal=Z); w.plate(c + np.array([146.0, 118, 0]), Z, W.unit(X - UP * 0.5), (48, 44, 96), W.BLUE); w.plate(c + np.array([132.0, 132, 26]), Z, UP, (11, 10, 13), RUBY); w.plate(c + np.array([0, 40.0, 0]), UP, X, (78, 20, 62), RUBY); w.rod([c + np.array([-84.0, 20, 0]), c + np.array([-130.0, -40, 0])], 22, 22, 34, GOLD, normal=Z)
    for q in range(4):
        w.plate(c + np.array([84.0 - 34 * q + 20, 120.0 - 30 * q, 0]), W.unit(X - UP), Z, (22, 34, 16), GOLD)
    for x in (-1, 1):
        for z in (-1, 1):
            w.plate(c + np.array([66.0 * x, -78, 24 * z]), Z, W.unit(UP - X * 0.25 * x), (20, 18, 96), W.BLUE)
    w.rod([c + np.array([170.0 * math.sin(t), -92 - 44 * math.cos(t), 0]) for t in np.linspace(-1.0, 1.0, 9)], 14, 62, 40, JADE, normal=Z); w.part = "string of paper stars"
    for q in range(9):
        x = -640.0 + 160 * q; y = 640 - 60 * math.cos(math.pi * (q % 4) / 2) - 30; c = np.array([x, y, 740.0 - 0.00012 * x * x])
        if abs(x) > 420 or True:
            w.plate(c, Z, X, (5, 5, 150), W.BLUE)
            for m in range(5):
                g = np.array([math.sin(1.2566 * m), math.cos(1.2566 * m), 0]); w.plate(c - UP * 44 + g * 17, Z, g, (14, 7, 28), GOLD if q % 2 else RUBY)
    w.part = "mouse in the straw"; c = np.array([560.0, -625.0, 760.0]); orb(w, c, np.array([40, 28, 28]), 24, W.BLUE, 10); w.plate(c + np.array([-46.0, 4, 6]), X, UP, (22, 22, 22), W.BLUE)
    for e in (-1, 1):
        w.ring(c + np.array([-26.0, 34, 14 * e]), Z, 11, 9, 11, 9, RUBY)
    w.rod([c + np.array([44.0, -8, 0]), c + np.array([90.0, 0, 10]), c + np.array([120.0, 24, 10])], 7, 7, 28, RUBY, normal=UP)


def street(w):
    w.part = "lamp post in the snow"
    for e in (-1, 1):
        x = 640.0 * e; w.rod([np.array([x, -640.0, -420.0]), np.array([x, 420.0, -420.0])], 26, 26, 90, RUBY, normal=Z); c = np.array([x, 480.0, -420.0]); orb(w, c, 62, 36, GOLD, 12); w.ring(c + UP * 74, UP, 52, 20, 40, 13, RUBY)
    w.part = "snow"; r = np.random.default_rng(12)
    for _ in range(130):
        p = np.array([r.uniform(-900, 900), r.uniform(-560, 720), r.uniform(-700, 380)])
        if 640 < np.linalg.norm(p) < 1100 and abs(p[0]) < 860:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (17, 7, 17), W.BLUE)


def build(w):
    boy(w)
    toys(w)
    dummies(w)
    shop(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose on the glass", "eye of the boy", "brow", "mouth of the boy", "face of the boy", "hat with a bobble", "scarf", "hand on the glass", "side of the window", "boards of the window", "lid of the window", "lamp of the window", "letters on the glass", "steam on the glass", "red sledge with a ticket", "train going round", "bear sitting down", "jack out of his box", "drum", "tower of bricks", "dummy in a winter coat", "rocking horse", "string of paper stars", "mouse in the straw", "lamp post in the snow", "snow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Carousel", "membrane": "Youmissedthecorner", "cytoplasm": ("Mitten", "rings"), "sky": "Snowmen"}
FLORA = [
    {"species": "Holly", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Mistletoe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Dachshund", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
