"""Pym and Daughters, Fine China, on the corner of Silver Street, on a Saturday, with quite a lot of people in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "heresinceapril"
SEED = 5527
NAME = "He Has Worked Here Since April"
DESCRIPTION = "May I help you, madam? The core is Mr Horace, who is the manager. He has worked here since April and he has never broken a thing. Nobody can believe it. They come in to look. They say that they want an egg cup, and then they stand by the door with their shoulders up. He has got very good at sideways. He knows where his tail is at all times. He dusts the top shelf himself, with his eyes shut, holding the brush in his teeth. The one who breaks things is Mr Pym. He has done eleven tea pots since the spring, and a shepherdess, and each time everybody in the shop has turned round and looked at Mr Horace. He has never said a word. He gets the dust pan. Just now a very small boy in a very red coat has come in, and it has all gone quiet, and you can hear the cups. Mr Horace has looked at the coat for some time. He has said that it is a lovely colour, and is it wool?"
ORIGIN = {
    "maker": "the moth",
    "today": "who likes the coat too",
    "needs": "a bull's face with a broad pale nose, a ring in it, two calm eyes, ears that hang out at the sides, long horns with a tea cup that hangs on one of them, a curl on his forehead, a bow tie, two walls of shelves that run away from you, full of plates on edge, tea pots and piled up cups, a small boy in a red coat, a lady with her shoulders up, all the pieces of a broken tea pot, a tower of saucers that leans, a hanging lamp with drops, a round shop window at the back and a floor in squares",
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
def cup(w, c, k, t, u=UP):
    s = W.unit(np.cross(u, Z)) if abs(u[2]) < 0.9 else X
    for m in range(3):
        w.ring(c + u * (22 * m - 22) * k, u, (24 + 8 * m) * k, 21 * k, 10 * k, 11, t)
    w.ring(c + s * 56 * k, W.unit(np.cross(s, u)), 17 * k, 13 * k, 10 * k, 8, t)


def pot(w, c, k, t, t2, e=1):
    for m in range(4):
        w.ring(c + UP * (24 * m - 36) * k, UP, (34, 48, 46, 30)[m] * k, 23 * k, 12 * k, 12, t if m != 1 else t2)
    orb(w, c + UP * 58 * k, 10 * k, 6, t2, 7); w.rod([c + np.array([50.0 * e, -14, 0]) * k, c + np.array([82.0 * e, 14, 0]) * k, c + np.array([94.0 * e, 44, 0]) * k], 17 * k, 17 * k, 23 * k, t, normal=Z, taper=lambda t: 1 - 0.4 * t); w.ring(c - X * 68 * e * k, Z, 24 * k, 13 * k, 11 * k, 10, t)


def bull(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "ring in the nose"; w.ring(np.array([0, -196.0, 724.0]), W.unit(np.array([0, 0.25, 1.0])), 56, 20, 20, 18, GOLD); w.part = "nostril"
    for e in (-1, 1):
        w.ring(np.array([84.0 * e, -92.0, 700.0]), W.unit(np.array([0.35 * e, 0.1, 1.0])), 24, 22, 24, 11, RUBY)
    w.part = "broad pale nose"
    for m in range(4):
        z = 520.0 + 48 * m; a0, b0 = 226.0 - 16 * m, 124.0 - 8 * m; n = 22
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; w.plate(np.array([a0 * math.cos(a), -130 + b0 * math.sin(a), z]), W.unit(np.array([math.cos(a) / a0, math.sin(a) / b0, 0.0016])), Z, (2 * math.pi * 0.5 * (a0 + b0) / n * 0.98, 16, 46), W.BLUE)
    for i in range(-3, 4):
        for j in range(-2, 3):
            x, y = 50.0 * i, 40.0 * j
            if (x / 200) ** 2 + (y / 112) ** 2 < 0.98:
                w.plate(np.array([x, -130 + y, 688.0 - 0.0004 * x * x]), Z, X, (36, 13, 46), W.BLUE)
    w.part = "calm eye"
    for e in (-1, 1):
        p = f(196.0 * e, 116.0, 536); g = W.unit(p + Z * 260); w.plate(p + g * 22 - UP * 6, g, UP, (40, 18, 44), RUBY); w.ring(p + g * 6, g, 54, 22, 40, 14, W.BLUE); w.ring(p, g, 84, 22, 18, 18, JADE)
        for q in range(4):
            w.plate(p + g * 16 + np.array([(-45.0 + 30 * q) * e, 50 - 6 * abs(q - 1.5), 0]), g, X, (30, 22, 29), GOLD)
        w.part = "ear that hangs"; r = np.array([470.0 * e, 120.0, 200.0]); w.rod([r, r + np.array([90.0 * e, -30, 40]), r + np.array([190.0 * e, -100, 60])], 116, 26, 50, RUBY, normal=Z, taper=lambda t: 1.1 - 0.75 * abs(t - 0.4)); w.part = "calm eye"
    w.part = "curl on the forehead"
    for q in range(5):
        x = -120.0 + 60 * q; p = f(x, 300.0 - 12 * abs(q - 2), 528); w.ring(p, W.unit(p), 26, 19, 26, 9, RUBY)
    w.part = "tea cup on the horn"; cup(w, np.array([-618.0, 480.0, 250.0]), 1.25, W.BLUE, W.unit(np.array([0.25, 1.0, 0.0]))); w.part = "long horn"
    for e in (-1, 1):
        w.rod([np.array([330.0 * e, 340.0, 200.0]), np.array([480.0 * e, 430.0, 230.0]), np.array([590.0 * e, 580.0, 250.0]), np.array([560.0 * e, 760.0, 260.0])], 92, 88, 56, W.BLUE, normal=Z, taper=lambda t: 1 - 0.72 * t)
    w.part = "bow tie"; c = np.array([0, -430.0, 480.0]); w.plate(c + Z * 14, Z, UP, (58, 34, 46), GOLD)
    for e in (-1, 1):
        for m in range(4):
            w.plate(c + X * (46 + 36 * m) * e, W.unit(Z + X * 0.2 * e), UP, (33, 22, 58 + 28 * m), JADE)
    w.part = "face of the bull"
    for m in range(14):
        b = -1.35 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), GOLD)


def shelves(w):
    for e in (-1, 1):
        for i in range(4):
            y = 340.0 - 200 * i
            for j in range(8):
                z = 560.0 - 160 * j; c = np.array([(800.0 - 20 * (i % 2)) * e, y, z])
                if not 640 < np.linalg.norm(c) < 1000:
                    continue
                k = (i * 3 + j * 2 + (e > 0)) % 4; T = (RUBY, JADE, GOLD, W.BLUE)[(i + j) % 4]; T2 = (W.BLUE, GOLD, RUBY, JADE)[(i + j) % 4]; n = -X * e
                if k in (0, 2):
                    w.part = "plate on edge"; w.ring(c + n * 6, W.unit(n + UP * 0.2), 56, 12, 32, 16, T); w.ring(c + n * 2, W.unit(n + UP * 0.2), 21, 12, 32, 9, T2)
                elif k == 1:
                    w.part = "tea pot"; pot(w, c - UP * 26, 0.92, T, T2, 1)
                else:
                    w.part = "pile of cups"
                    for m in range(3):
                        cup(w, c + UP * (-58 + 48 * m) + Z * 6 * (m % 2), 0.92, T if m % 2 else T2)
                w.part = "shelf"; w.plate(c - UP * 92, UP, Z, (120, 15, 154), JADE if i % 2 else GOLD)


def shop(w):
    w.part = "tower of saucers"; c = np.array([-420.0, -540.0, 650.0])
    for m in range(13):
        w.ring(c + np.array([16 * math.sin(m * 0.55) + 2.2 * m, 25.0 * m, 0]), UP, 46 + 5 * (m % 3), 13, 40, 13, (W.BLUE, RUBY, W.BLUE, JADE)[m % 4])
    cup(w, c + np.array([26.0, 350, 0]), 0.95, GOLD); w.part = "small boy in a red coat"; h = np.array([60.0, -330.0, 790.0]); f = W.unit(np.array([-0.1, 0.75, -0.5])); orb(w, h, 33, 17, GOLD, 10); w.ring(h + UP * 24, UP, 24, 24, 24, 10, W.BLUE); orb(w, h + UP * 48, 11, 6, RUBY, 7)
    for m in range(4):
        w.ring(h - UP * (46 + 29 * m), UP, 27 + 8 * m, 27, 15, 11 + m, RUBY)
    for e in (-1, 1):
        w.rod([h + np.array([30.0 * e, -46, 0]), h + np.array([62.0 * e, -96, 10])], 24, 22, 28, RUBY, normal=Z)
    w.part = "lady with her shoulders up"; h = np.array([430.0, -190.0, 680.0]); orb(w, h, 40, 21, GOLD, 10); w.ring(h + UP * 34, UP, 52, 12, 44, 14, JADE); w.ring(h + UP * 56, UP, 26, 32, 22, 10, JADE)
    for e in (-1, 1):
        w.plate(h + np.array([15.0 * e, 4, 42]), Z, UP, (18, 12, 12), RUBY); w.rod([h + np.array([44.0 * e, -46, 0]), h + np.array([86.0 * e, -20, 4]), h + np.array([88.0 * e, -96, 20])], 30, 28, 34, JADE, normal=Z)
    w.ring(h + np.array([0, -20.0, 42]), Z, 8, 8, 8, 7, RUBY)
    for m in range(5):
        w.ring(h - UP * (56 + 33 * m), UP, 34 + 9 * m, 30, 15, 12, JADE if m % 2 == 0 else W.BLUE)
    w.part = "piece of a tea pot"; r = np.random.default_rng(17)
    for q in range(16):
        a = r.uniform(0, 6.28); R = 28 + 66 * math.sqrt(r.uniform(0, 1)); g = W.unit(np.array([r.uniform(-0.5, 0.5), 1, r.uniform(-0.2, 0.8)])); w.plate(np.array([-170.0 + R * math.cos(a), -500.0 + 8 * (q % 3), 720.0 + R * 0.7 * math.sin(a)]), g, W.unit(np.cross(g, X)), (r.uniform(18, 34), 8, r.uniform(20, 40)), W.BLUE if q % 3 else RUBY)
    w.ring(np.array([-240.0, -430.0, 740.0]), W.unit(Z + X * 0.4), 24, 14, 12, 9, W.BLUE); w.part = "floor in squares"
    for i in range(13):
        for j in range(16):
            p = np.array([-600.0 + 100 * i, -590.0, 720.0 - 100 * j])
            if 600 < np.linalg.norm(p) < 1060:
                w.plate(p, UP, X, (94, 14, 94), RUBY if (i + j) % 2 else W.BLUE)
    w.part = "lamp with drops"; c = np.array([0, 780.0, 420.0]); w.ring(c, UP, 130, 26, 16, 24, GOLD); w.ring(c + UP * 60, UP, 70, 24, 16, 16, GOLD)
    for q in range(16):
        a = math.pi * q / 8; b = c + np.array([130 * math.cos(a), -38, 130 * math.sin(a)]); w.plate(b, W.unit(np.array([math.cos(a), 0, math.sin(a)])), UP, (18, 12, 44), W.BLUE); w.plate(b - UP * 34, W.unit(np.array([math.cos(a), 0, math.sin(a)])), UP, (11, 11, 18), RUBY)
    w.part = "round shop window"; c = np.array([0, 60.0, -760.0]); w.ring(c, Z, 300, 30, 40, 34, RUBY)
    for q in range(8):
        a = math.pi * q / 8; d = np.array([math.cos(a), math.sin(a), 0]); w.rod([c - d * 276, c - d * 90, c + d * 90, c + d * 276], 12, 12, 88, GOLD, normal=Z)


def build(w):
    bull(w)
    shop(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ring in the nose", "nostril", "broad pale nose", "calm eye", "ear that hangs", "curl on the forehead", "tea cup on the horn", "long horn", "bow tie", "face of the bull", "plate on edge", "tea pot", "pile of cups", "shelf", "tower of saucers", "small boy in a red coat", "lady with her shoulders up", "piece of a tea pot", "floor in squares", "lamp with drops", "round shop window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Departmentstore", "cytoplasm": ("Teacup", "streams"), "sky": "Tiles"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
