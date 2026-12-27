"""The inside of a wire basket, beside a desk, at a quarter to four in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "nearlysaidit"
SEED = 5504
NAME = "Everything He Nearly Said"
DESCRIPTION = "It is a waste paper basket. He has been at it since supper. He knows what he wants to say, and he has known it for two years, and every time he writes it down it comes out about the weather. The core is the best one. It had only three words on it, and they were the right three, and he looked at them for a minute, and he went red, and he screwed it up. It is under all the others now. There is one about how the days are getting longer. There is one that only says Dear, and a blot. There is an apple core, and a pen that has stopped. A mouse lives behind the desk, and she comes in for the crumbs, and she can read. She has read all of them, and she has got the best one flat again. She has sat on it. It is not far. It is the house across the road, the one with the blue door, and there has been a light on over there all night too."
ORIGIN = {
    "maker": "the mouse",
    "today": "who can read, and has made up her mind",
    "needs": "a very big ball of screwed up paper with a heart that shows through and lines of writing, walls of crossed wire that go away from you with a rim at the top, balls of paper large and small, a letter that says DEAR and a blot, a paper dart, an apple core with pips, a pen with a nib, an ink bottle on its side with a pool, a mouse with round ears and spectacles on a flat sheet that says YES, a stamp with a crown, an envelope with a flap, a broken pencil, a small house with a door and a lit window, and a hand that lets go of one more",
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
def crush(w, c, R, n, seed, T, th=11, wide=1.0):
    r = np.random.default_rng(seed)
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i + seed; d = np.array([q * math.cos(a), v, q * math.sin(a)]); e = W.unit(d + r.normal(size=3) * 0.30); s = R * 3.1 / math.sqrt(n) * wide; w.plate(c + d * R * r.uniform(0.95, 1.05), e, W.unit(np.cross(e, r.normal(size=3))), (s * r.uniform(0.62, 0.95), th, s * r.uniform(0.75, 1.1)), T[i % len(T)])


def best(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(40.0, r * r - x * x - y * y))]); w.part = "heart that shows through"
    for i in range(-8, 9):
        for j in range(-10, 8):
            x, y = 33.0 * i, 33.0 * j + 4; k = abs(x)
            if math.hypot(k - 128, y - 118) < 128 or (y <= 118 and k < 0.70 * (y + 318) and (k < 246 - 0.004 * (118 - y) ** 2)):
                p = f(x, y, 536); w.plate(p, W.unit(p), W.unit(UP - p * np.dot(UP, p) / np.dot(p, p)), (29, 18, 29), RUBY)
    w.part = "line of writing"; r = np.random.default_rng(2)
    for y in (330.0, 276.0, -350.0):
        for q in range(11):
            x = 50.0 * q - 250; L = r.uniform(24, 44); p = f(x, y + 7 * (-1) ** q, 540)
            if abs(x) < 300:
                w.plate(p, W.unit(p), W.unit(np.array([1.0, 0.3 * (-1) ** q, 0]) - p * (p[0] + 0.3 * (-1) ** q * p[1]) / np.dot(p, p)), (11, 11, L), GOLD)
    w.part = "screwed up paper"; crush(w, np.zeros(3), 496.0, 250, 5, (W.BLUE, W.BLUE, W.BLUE, JADE), 12)


def basket(w):
    w.part = "rim of the basket"; w.ring(UP * 560, UP, 938, 42, 40, 52, GOLD); w.part = "band of the basket"; w.ring(UP * -470, UP, 806, 30, 30, 46, GOLD); w.part = "crossed wire"; n = 34; R = lambda y: 850.0 + 82 * y / 520.0
    for e in (-1, 1):
        for q in range(n):
            P = [np.array([math.cos(a) * (R(y) + 11 * e), y, math.sin(a) * (R(y) + 11 * e)]) for y, a in ((-450.0 + 990 * t, 2 * math.pi * q / n + e * 0.62 * t) for t in np.linspace(0, 1, 9))]; P = [p for p in P if not (p[2] > 420 and abs(p[0]) < 640)]
            if len(P) > 2:
                w.rod(P, 15, 13, 112, JADE if e > 0 else RUBY, normal=W.unit(P[len(P) // 2] * np.array([1, 0, 1])))


def rubbish(w):
    k = 0
    for x, y, z, R, T in ((-690.0, -330.0, 470.0, 118, (W.BLUE, W.BLUE, JADE)), (670.0, -350.0, 430.0, 104, (GOLD, W.BLUE, GOLD)), (-430.0, -520.0, 560.0, 78, (JADE, W.BLUE, JADE)), (610.0, 60.0, 540.0, 70, (W.BLUE, W.BLUE, RUBY)), (-640.0, -300.0, -470.0, 130, (W.BLUE, GOLD, W.BLUE)), (650.0, -200.0, -480.0, 120, (JADE, W.BLUE, W.BLUE)), (720.0, 270.0, -200.0, 96, (W.BLUE, RUBY, W.BLUE)), (-720.0, 220.0, -230.0, 104, (W.BLUE, W.BLUE, JADE)), (60.0, -690.0, 300.0, 100, (W.BLUE, JADE, W.BLUE))):
        w.part = "ball of paper"; crush(w, np.array([x, y, z]), float(R), 40, 11 + k, T, 9); k += 1
    w.part = "word on the letter"; c = np.array([-640.0, 270.0, 610.0]); g = W.unit(np.array([0.4, -0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "DEAR", c + g * 16 + u * 74, g, u, 8.5, 11, GOLD); w.part = "blot"; w.ring(c + g * 14 - u * 30 - s * 20, g, 17, 9, 32, 11, RUBY)
    for q, (a, b, R) in enumerate(((44, -60, 9), (-74, -62, 12), (28, 6, 8))):
        w.ring(c + g * 14 + s * a + u * b, g, R, 9, 13, 8, RUBY)
    w.part = "letter nobody sent"; w.plate(c, g, u, (246, 9, 292), W.BLUE); w.part = "apple core"; c = np.array([430.0, -480.0, 640.0]); d = W.unit(np.array([0.5, 1.0, 0.1]))
    for m, (R, T) in enumerate(((48, RUBY), (28, W.BLUE), (20, W.BLUE), (29, W.BLUE), (50, RUBY))):
        w.ring(c + d * (30 * m - 60), d, R, 27, 14, 12, T)
    w.rod([c + d * 78, c + d * 120 + X * 12], 10, 10, 22, JADE, normal=Z); w.part = "pip"
    for q in range(3):
        w.plate(c + np.array([20.0 * q - 20, 4 + 8 * q, 42]), Z, W.unit(UP + X * 0.3), (11, 8, 20), GOLD)
    w.part = "pen with a nib"; a, b = np.array([760.0, 260.0, 500.0]), np.array([560.0, 480.0, 560.0]); d = W.unit(b - a); w.rod([a, b], 38, 34, 54, RUBY, normal=Z); w.ring(a - d * 14, d, 25, 20, 14, 9, GOLD); w.rod([a - d * 30, a - d * 110], 36, 14, 20, GOLD, normal=Z, taper=lambda t: 1 - 0.85 * t); w.part = "ink bottle"; c = np.array([-120.0, -560.0, 690.0]); d = W.unit(np.array([1.0, 0.12, 0.3]))
    for m in range(3):
        w.ring(c + d * 32 * m, d, 50, 29, 13, 12, JADE)
    w.ring(c + d * 104, d, 25, 27, 13, 9, GOLD); w.part = "pool of ink"
    for q in range(5):
        w.plate(c + d * (142 + 30 * q) - UP * 44 + Z * 9 * (-1) ** q, UP, d, (70 - 12 * abs(q - 1), 9, 27), RUBY)


def mouse(w):
    w.part = "word on the flat sheet"; c = np.array([330.0, -300.0, 740.0]); g = W.unit(np.array([-0.15, 0.55, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "YES", c + g * 15 - u * 38 - s * 0, g, u, 8.5, 11, GOLD); w.part = "flat sheet"
    for m in (-1, 1):
        w.plate(c + s * 58 * m, g, u, (112, 9, 190), W.BLUE)
    h = c + u * 128 + g * 44; w.part = "spectacles"
    for e in (-1, 1):
        w.ring(h + np.array([19.0 * e, 8, 46]), Z, 16, 9, 7, 11, GOLD); w.ring(h + np.array([19.0 * e, 8, 42]), Z, 5, 9, 10, 6, RUBY)
    w.ring(h + np.array([0, -10.0, 58]), Z, 6, 14, 12, 7, RUBY); w.part = "mouse who can read"
    for e in (-1, 1):
        w.ring(h + np.array([43.0 * e, 44, 0]), Z, 28, 11, 11, 12, JADE); w.ring(h + np.array([43.0 * e, 44, 0]), Z, 12, 9, 16, 8, RUBY)
        for m in range(2):
            w.plate(h + np.array([44.0 * e, -10 - 12 * m, 46]), Z, W.unit(X + UP * 0.2 * e * (1 - 2 * m)), (4, 4, 42), W.BLUE)
    orb(w, h, np.array([42, 38, 42]), 24, JADE, 10); orb(w, h - UP * 66 - Z * 14, np.array([44, 40, 36]), 20, JADE, 10); w.rod([h + np.array([44.0, -80, -10]), h + np.array([90.0, -94, 0]), h + np.array([130.0, -60, 0]), h + np.array([164.0, -70, 0])], 9, 9, 26, RUBY, normal=Z)


def night(w):
    w.part = "stamp with a crown"; c = np.array([-400.0, -240.0, 780.0]); g = W.unit(np.array([0.2, 0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(3):
        w.plate(c + g * 11 + s * (18 * q - 18) + u * (6 + 9 * (q == 1)), g, u, (12, 8, 32), GOLD)
    w.plate(c + g * 11 - u * 18, g, s, (12, 8, 56), GOLD); w.plate(c, g, u, (76, 8, 92), RUBY); w.part = "envelope"; c = np.array([-600.0, -80.0, 650.0]); g = W.unit(np.array([0.3, 0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.ring(c + g * 16 - u * 4, g, 10, 11, 17, 8, RUBY)
    for e in (-1, 1):
        w.plate(c + g * 11 + s * 44 * e + u * 24, g, W.unit(s - u * 0.62 * e), (8, 8, 84), JADE)
    w.plate(c, g, s, (112, 9, 172), W.BLUE); w.part = "window with a light on"; c = np.array([420.0, 640.0, 560.0]); g = W.unit(np.array([-0.3, -0.35, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for e in (-1, 1):
        w.plate(c + g * 13 + s * 46 * e + u * 40, g, u, (42, 11, 44), GOLD)
    w.part = "house with a door"; w.plate(c + g * 13 - u * 40, g, u, (42, 11, 78), W.BLUE); w.plate(c, g, s, (168, 13, 186), JADE)
    for e in (-1, 1):
        w.plate(c + s * 58 * e + u * 122, g, W.unit(s - u * 0.8 * e), (24, 24, 150), RUBY)
    w.plate(c + s * 62 + u * 152, g, u, (26, 22, 56), GOLD); w.part = "paper dart"; c = np.array([10.0, 610.0, 640.0]); d = W.unit(np.array([-1.0, -0.2, 0.35])); u = W.unit(UP - d * np.dot(UP, d)); s = np.cross(d, u)
    for m in range(4):
        for e in (-1, 1):
            w.plate(c - d * 18 * m + s * e * (14 + 23 * m) + u * 5 * m, W.unit(u - s * 0.2 * e), d, (22, 8, 150 - 30 * m), W.BLUE)
    w.plate(c - d * 20 - u * 26, s, d, (42, 8, 104), GOLD); w.part = "hand that lets go"; c = np.array([-430.0, 700.0, 420.0]); orb(w, c, np.array([74, 46, 66]), 28, GOLD, 12)
    for k in range(4):
        b = c + np.array([-50.0 + 33 * k, -36, 40]); w.rod([b, b + np.array([0, -56.0, 24]), b + np.array([0, -106.0, 4])], 26, 25, 30, GOLD, normal=Z)
    w.rod([c + UP * 40 - X * 14, c + UP * 170 - X * 50], 116, 100, 52, RUBY, normal=Z); w.part = "ball on its way down"; crush(w, c + np.array([30.0, -216, 60]), 56.0, 30, 77, (W.BLUE, W.BLUE, JADE), 9); w.part = "broken pencil"
    for e in (-1, 1):
        a = np.array([700.0 - 70 * e, -120.0 + 40 * e, 610.0]); d = W.unit(np.array([-1.0, 0.8 * e, 0.2])) * e; w.rod([a, a + d * 100], 25, 23, 34, GOLD if e > 0 else JADE, normal=Z)


def build(w):
    best(w)
    mouse(w)
    night(w)
    rubbish(w)
    basket(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "heart that shows through", "line of writing", "screwed up paper", "rim of the basket", "band of the basket", "crossed wire", "ball of paper", "word on the letter", "blot", "letter nobody sent", "apple core", "pip", "pen with a nib", "ink bottle", "pool of ink", "word on the flat sheet", "flat sheet", "spectacles", "mouse who can read", "stamp with a crown", "envelope", "window with a light on", "house with a door", "paper dart", "hand that lets go", "ball on its way down", "broken pencil")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Script", "cytoplasm": ("Sunnyspell", "clumps"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
