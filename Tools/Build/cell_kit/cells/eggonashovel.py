"""The fire of a steam engine, from the point of view of the fire, at ten to seven in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "eggonashovel"
SEED = 5418
NAME = "You Have to Wipe the Shovel First"
DESCRIPTION = "They have been up since three. You can not get a cooked breakfast at Didcot at that hour, but you have got a shovel, and you have got the hottest place in Berkshire, and it has a door on it. The core is the egg. It is a double one. It has come in on the shovel with two rashers and a bit of bread, and it wants about twenty five seconds, and then it wants to come out. That is where people go wrong. The driver holds the shovel, because he is the driver. The fireman holds the plates. He has said now three times, and the driver has said not yet. There is somebody else at the door. She is off platform two. She only came along to ask was it the slow one, and she has not gone away. The coal does not mind it. It gets a bit of fat now and then and goes up very bright. They have been late out of Didcot with this train for nine years and it has always been put down as signals."
ORIGIN = {
    "maker": "the lady off platform two",
    "today": "still here",
    "needs": "a big round fire door with a ring of bolts and three faces at it, a shovel with a long handle, a fried egg with a yolk like the sun, two rashers, bread, fat that spits, walls of steel with rows and rows of bolts, an arch of bricks, a bed of coals with flames coming up between, two plates and a fork, sauce in a bottle, a tea can, a cap with a badge, a hat with a cherry on, sparks, and smoke going back over your head",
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
def egg(w):
    """The yolk is the ball, and the white lies round it on the shovel."""
    A = W.unit(np.array([0.0, 0.72, 0.69])); S = X; U = np.cross(A, S) * -1; U = W.unit(Z - A * A[2])
    w.part = "yolk"; N = 700
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = A * v + (S * math.cos(a) + U * math.sin(a)) * q
        if v > -0.45:
            w.plate(d * 490, d, W.unit(np.cross(d, A) + 0.01 * X), (60, 17, 60), GOLD)
    w.part = "shine on the yolk"
    for q in range(6):
        t = 0.10 * q; d = W.unit(np.array([0.40 - t * 0.9, 0.62 + 0.10 * math.sin(3 * t), 0.62])); w.plate(d * 512, d, W.unit(np.cross(d, UP)), (30, 12, 50), W.BLUE)
    c = -A * 70; w.part = "white of the egg"
    for m in range(6):
        R0 = 512 + 46 * m; n = int(R0 * 6.28 / 74)
        for q in range(n):
            a = 2 * math.pi * q / n; lim = 610 + 80 * math.sin(3 * a + 1) + 34 * math.sin(7 * a); o = S * math.cos(a) + U * math.sin(a)
            if R0 < lim:
                w.plate(c + o * R0 + A * (4 * math.sin(5 * a) - 12 * m), W.unit(A + o * 0.25 * (m > 3)), o, (70, 26, 43), W.BLUE if m < 4 or q % 2 else GOLD)
    return A, S, U, c


def shovel(w):
    A, S, U, c = egg(w); b = c - A * 72; w.part = "pan of the shovel"
    for x in range(-7, 8):
        for y in range(-7, 9):
            p = b + S * 98 * x + U * 98 * y
            if (x / 7.4) ** 2 + (max(0, y) / 8.2) ** 4 < 1 and 500 < np.linalg.norm(p) < 1120:
                w.plate(p, A, U, (93, 26, 93), RUBY)
    w.part = "edge of the shovel"
    for e in (-1, 1):
        for y in range(-6, 7):
            p = b + S * 735 * e * math.sqrt(1 - (max(0, y) / 9.5) ** 2) + U * 98 * y + A * 30
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(S * e + A * 0.4), U, (62, 26, 94), JADE)
    w.part = "rasher"
    for h in (0, 1):
        for m in range(8):
            p = c + S * (-640 - 66 * h) + U * (-240 + 72 * m) + A * (20 + 26 * math.sin(1.6 * m + h))
            n = W.unit(A - U * 0.8 * math.cos(1.6 * m + h)); g = W.unit(U - n * (U @ n))
            for x, T in ((-19, GOLD), (0, W.BLUE), (19, GOLD)):
                w.plate(p + S * x, n, g, (17, 14, 78), T)
    w.part = "bread"; k = c + S * 640 + U * 60 + A * 24
    for x in range(-1, 2):
        for y in range(-2, 3):
            w.plate(k + S * 50 * x + U * 50 * y, A, U, (47, 50, 47), W.BLUE if abs(x) + abs(y) < 3 else GOLD)
    w.part = "fat that spits"; r = np.random.default_rng(3)
    for q in range(34):
        a = 2.4 * q; o = S * math.cos(a) + U * math.sin(a); p = c + o * r.uniform(570, 700) + A * r.uniform(70, 330)
        w.plate(p, W.unit(r.normal(size=3)), W.unit(A + o * 0.3), (12, 12, 30), GOLD if q % 2 else W.BLUE)


def door(w):
    """The way out: a ring at the far end with three faces round it."""
    c = np.array([0, 470.0, -520.0]); w.part = "ring of the fire door"
    for m, (R, T) in enumerate(((640.0, JADE), (580.0, RUBY))):
        w.ring(np.array([0, 160.0, -420.0 - 20 * m]), Z, R, 62, 54, 48, T)
    w.part = "bolt of the fire door"
    for q in range(24):
        a = 2 * math.pi * q / 24; w.plate(np.array([640 * math.cos(a), 160 + 640 * math.sin(a), -380.0]), Z, X, (30, 24, 30), GOLD)
    for i, (x, y, z, T) in enumerate(((-560.0, 520.0, 60.0, W.BLUE), (0.0, 760.0, 20.0, GOLD), (570.0, 510.0, 60.0, W.BLUE))):
        k = np.array([x, y, z]); f = W.unit(np.array([-x * 0.35, -y * 0.35, 700.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face at the fire door"
        for e in (-1, 1):
            w.ring(k + s * 55 * e + u * 16 + f * 134, f, 35, 20, 22, 14, JADE); w.plate(k + s * 55 * e + u * 16 + f * 140, f, u, (30, 19, 30), RUBY); w.plate(k + s * 56 * e + u * 78 + f * 128, f, W.unit(s + u * (0.3, -0.35, 0.1)[i] * e), (21, 18, 66), RUBY)
        w.plate(k - u * 22 + f * 148, f, u, (28, 34, 40), T)
        if i == 1:
            w.ring(k - u * 74 + f * 124, f, 24, 20, 20, 10, RUBY)
        else:
            w.plate(k - u * 74 + f * 128, f, s, (22, 20, 92), RUBY)
        orb(w, k, np.array([132, 148, 128]), 84, T, 14); w.part = "cap or hat"
        for m in range(3 + (i == 1)):
            w.ring(k + u * (100 + 28 * m), u, (132 - 14 * m) if i != 1 else (176, 118, 104, 84)[m], 30 if i != 1 or m else 14, 24 if m or i != 1 else 78, 19, JADE if i != 1 else RUBY)
        if i != 1:
            w.plate(k + u * 92 + f * 160, W.unit(u + f * 0.3), s, (56, 12, 160), RUBY); w.ring(k + u * 136 + f * 132, f, 15, 14, 14, 9, GOLD)
        else:
            orb(w, k + u * 170 + f * 118 + s * 40, 27, 14, JADE, 10); orb(w, k + u * 176 + f * 112 - s * 16, 27, 14, JADE, 10); w.plate(k + u * 206 + f * 104 + s * 10, f, W.unit(u + s), (8, 8, 66), GOLD)
    w.part = "two plates and a fork"; p = np.array([-830.0, 240.0, 210.0]); f = W.unit(np.array([0.5, 0.35, 1.0]))
    for h in range(2):
        for m in range(4):
            w.ring(p - f * 26 * h + UP * 20 * h, f, 26 + 27 * m, 13, 25, max(8, 8 + 5 * m), W.BLUE if m != 2 else JADE)
    w.rod([p + np.array([130.0, -90, 40]), p + np.array([170.0, 70, 40])], 12, 10, 40, GOLD, normal=Z)
    for q in range(3):
        w.plate(p + np.array([158.0 + 15 * q, 108, 40]), Z, UP, (8, 9, 56), GOLD)
    w.part = "sauce in a bottle"; p = np.array([830.0, 190.0, 210.0])
    for m, R in enumerate((44, 46, 46, 44, 28, 17, 17)):
        w.ring(p + UP * (36 * m - 100), UP, R, 34, 17, max(7, int(R / 3.6)), RUBY if m < 6 else W.BLUE)
    w.plate(p + np.array([0, -30.0, 56]), Z, UP, (60, 9, 62), W.BLUE); w.part = "handle of the shovel"; w.rod([np.array([-90.0, 420.0, -420.0]), np.array([-230.0, 600.0, -340.0]), np.array([-400.0, 730.0, -220.0])], 46, 44, 70, GOLD, normal=Z)


def firebox(w):
    w.part = "wall of the fire box"
    for e in (-1, 1):
        for z in range(9):
            for y in range(-5, 6):
                p = np.array([(925.0) * e, 120.0 * y, 600.0 - 120 * z])
                if np.linalg.norm(p) < 1120:
                    w.plate(p, X * e, Z, (115, 22, 115), RUBY if (y + z) % 2 else JADE)
        w.part = "bolt in the wall"
        for z in range(9):
            for y in range(-5, 5):
                p = np.array([898.0 * e, 60 + 120.0 * y, 660.0 - 120 * z])
                if np.linalg.norm(p) < 1110:
                    w.plate(p, X * e, W.unit(Z + UP), (25, 26, 25), W.BLUE)
        w.part = "wall of the fire box"
    w.part = "arch of bricks"
    for k in range(4):
        for q in range(15):
            b = 0.42 + (math.pi - 0.84) * q / 14; o = np.array([math.cos(b), math.sin(b), 0]); p = o * np.array([900.0, 880, 0]) + Z * (640.0 - 92 * k)
            if np.linalg.norm(p) < 1120:
                w.plate(p, o, Z, (150, 58, 86), GOLD if (q + k) % 2 else RUBY)
    w.part = "bed of coals"; r = np.random.default_rng(17)
    for x in range(-8, 9):
        for z in range(9):
            p = np.array([102.0 * x + r.uniform(-14, 14), -800 + 0.00018 * (102 * x) ** 2 + r.uniform(-20, 20), 700.0 - 100 * z])
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(UP + 0.4 * r.normal(size=3)), W.unit(Z + 0.5 * r.normal(size=3)), (r.uniform(70, 100), 56, r.uniform(70, 104)), RUBY if r.random() < 0.6 else GOLD)
    w.part = "flame"
    for q in range(30):
        x = -850 + 59 * q + r.uniform(-20, 20); z = r.uniform(420, 720); H = r.uniform(150, 300) * (0.55 + 0.6 * (abs(x) / 850)); p = np.array([x, -730 + 0.00018 * x * x, z])
        if np.linalg.norm(p) < 1070:
            w.rod([p + np.array([26 * math.sin(4 * t + q), H * t, -10 * t]) for t in np.linspace(0, 1, 6)], 52, 24, H / 4, GOLD if q % 3 else W.BLUE, normal=Z, taper=lambda t: 1.15 * math.sin(math.pi * (0.25 + 0.72 * t)))
    w.part = "spark"
    for q in range(46):
        p = np.array([r.uniform(-860, 860), r.uniform(-500, 640), r.uniform(560, 800)])
        if 760 < np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (11, 9, 22), GOLD)


def build(w):
    shovel(w)
    door(w)
    firebox(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "yolk", "shine on the yolk", "white of the egg", "pan of the shovel", "edge of the shovel", "rasher", "bread", "fat that spits", "ring of the fire door", "bolt of the fire door", "face at the fire door", "cap or hat", "two plates and a fork", "sauce in a bottle", "handle of the shovel", "wall of the fire box", "bolt in the wall", "arch of bricks", "bed of coals", "flame", "spark")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boiledegg", "membrane": "Shutthedoorplease", "cytoplasm": ("Trainset", "streams"), "sky": "Nighttrain"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Teasel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
