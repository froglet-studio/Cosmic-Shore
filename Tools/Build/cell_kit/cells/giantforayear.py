"""A field behind a barn at Cardiff, in the state of New York, in October 1869."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "giantforayear"
SEED = 5255
NAME = "He Had Been a Giant for a Year"
DESCRIPTION = "They were digging a well, and there was a foot in it. It was a stone foot, and it was twenty one inches long, and the rest of him was on the other end. He was ten feet tall and he had his hand on his stomach as if it hurt. By dinner time there was a tent up. It was twenty five cents to look at him, and in the afternoon it was fifty. A clergyman said that he was in the Bible. A professor said that he was a statue and very old. Three thousand people came on the Sunday, and they went round him slowly with their hats off, and nobody noticed that the farmer had had a very big box delivered, about a year before, by night, from his cousin George. George had been in an argument about giants. He had bought a block of plaster stone, and two men had carved it, and he had pricked it all over with needles so that it had pores. Then a man with a circus wanted to buy him and they said no, so the man with the circus made another one, and said that theirs was the copy. People paid to see that one as well. The core is his head. He was born in Chicago, and he has been a giant for a year, and it is not a bad job."
ORIGIN = {
    "maker": "George, who had lost an argument",
    "today": "if you are going to tell a lie then make it ten feet long",
    "needs": "the inside of a round striped tent with a hole in the ground in it, a stone giant lying in the hole with only his face and one big hand and his feet sticking up, his eyes shut and his mouth very nearly smiling, a rope on posts all the way round, people going round in a line with their hats in their hands, a clergyman with a book, a professor on his hands and knees with a magnifying glass, a farmer in a big hat who is taking the money, with a bucket full of it, two men with spades, a lady who has fainted and a man who is fanning her, a small boy who is tapping a toe with a hammer, a board with the price on it and the old price crossed out, and at the back a man with a tape measure and a very wide moustache, who has got an idea",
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



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -560.0


def giant(w):
    w.part = "stone giant"
    coat(w, lambda x, y, d: W.BLUE if d[2] > -0.35 else None, 1050, 490, size=(54, 16, 64))
    w.part = "eye that is shut"
    for e in (-1, 1):
        for i in range(9):
            t = (i - 4) / 4; p, n = spot(Z, (0.42 + 0.20 * t) * e, 0.17 - 0.10 * (1 - t * t), 516); w.plate(p, n, W.unit(X + UP * 0.45 * t * e), (22, 20, 30), RUBY)
        for i in range(7):
            t = (i - 3) / 3; p, n = spot(Z, (0.42 + 0.17 * t) * e, 0.20 + 0.055 * (1 - t * t), 512); w.plate(p, n, X, (44, 24, 30), GOLD)
        w.part = "heavy brow"
        for i in range(7):
            t = i / 6; p, n = spot(Z, (0.15 + 0.60 * t) * e, 0.44 + 0.10 * math.sin(2.2 * t) - 0.08 * t, 520); w.plate(p, n, W.unit(X * e + UP * (0.35 - 0.7 * t)), (50, 34, 52), GOLD)
        w.part = "eye that is shut"
    w.part = "long nose"
    for i in range(7):
        for e in (-1, 1):
            p, n = spot(Z, (0.045 + 0.011 * i) * e, 0.30 - 0.082 * i, 516 + 9 * i); w.plate(p, W.unit(n + X * 0.9 * e), W.unit(UP - Z * 0.2), (44 + 5 * i, 22, 44), GOLD)
    for e in (-1, 1):
        p, n = spot(Z, 0.17 * e, -0.24, 540); w.plate(p, n, UP, (42, 40, 44), GOLD)
    w.part = "mouth that is very nearly smiling"
    for i in range(-5, 6):
        t = i / 5
        for q in (0, 1):
            p, n = spot(Z, 0.36 * t, -0.50 + 0.075 * t * t * (1 if q == 0 else 1.6) - 0.080 * q, 520 + 8 * (1 - t * t)); w.plate(p, n, W.unit(X + UP * 0.35 * t), (30 * (1.1 - 0.5 * abs(t)), 24, 38), RUBY)
    w.part = "stone hair"
    for q in range(4):
        for k in range(24):
            g = math.pi * (k + 0.5 * (q % 2)) / 23.5; d = W.unit(np.array([math.cos(g) * (1.0 - 0.10 * q), 0.10 + math.sin(g) * (0.95 - 0.16 * q), 0.46 + 0.10 * q - 0.20 * math.cos(g) ** 2])); w.plate(d * (516 + 6 * q), W.unit(d + 0.25 * np.cross(d, Z)), W.unit(UP - d * d[1] + X * 0.3 * (-1) ** k), (32, 18, 62), JADE)
    w.part = "stone ear"
    for e in (-1, 1):
        for i in range(8):
            g = -1.4 + 2.8 * i / 7; w.plate(np.array([(496 + 46 * math.cos(g)) * e, 20 + 88 * math.sin(g), 60]), W.unit(X * e * math.cos(g) + UP * math.sin(g)), W.unit(-X * e * math.sin(g) + UP * math.cos(g)), (62, 18, 38), GOLD)


def rest(w):
    w.part = "big stone hand"
    c = np.array([-300.0, FL + 60, 640.0])
    for i in range(4):
        for j in range(3):
            w.plate(c + np.array([-60 + 42 * i, 20 - 7 * abs(i - 1.5), -50 + 44 * j]), W.unit(np.array([0.2 * (i - 1.5), 1, 0])), Z, (39, 50, 42), W.BLUE)
        w.rod([c + np.array([-64 + 44 * i, 20, 78]), c + np.array([-70 + 48 * i, 26, 124]), c + np.array([-74 + 50 * i, 2, 176 - 14 * abs(i - 1.5)])], 34, 34, 42, W.BLUE, normal=UP); w.part = "stone finger nail"; w.plate(c + np.array([-74 + 50 * i, 26, 166 - 14 * abs(i - 1.5)]), W.unit(UP + Z * 0.3), Z, (22, 9, 26), GOLD); w.part = "big stone hand"
    w.rod([c + np.array([84.0, 6, -30]), c + np.array([128.0, 14, 20]), c + np.array([140.0, 6, 74])], 36, 36, 44, W.BLUE, normal=UP)
    w.part = "stone foot"
    for e in (-1, 1):
        c = np.array([80.0 * e, FL + 30, -760.0]); f = W.unit(np.array([0.22 * e, 0, -1]))
        for j in range(6):
            w.plate(c + UP * (24 + 46 * j), f, UP, (112 - 5 * j, 74, 43), W.BLUE)
        for i in range(5):
            w.part = "stone toe"; q = c + np.cross(UP, f) * (-46 + 23 * i) + UP * (322 - 9 * abs(i - (0 if e > 0 else 4))); w.plate(q, f, UP, (20, 40, 44), W.BLUE); w.plate(q + f * 24 + UP * 10, f, UP, (13, 7, 16), GOLD)
        w.part = "stone foot"
    w.part = "edge of the hole"
    for k in range(46):
        a = math.tau * k / 46
        for q in range(2):
            w.plate(on_(a, FL - 24 - 44 * q, 640 - 20 * q), on_(a, 0.3, 1), on_(a + 1.57, 0, 1), (42, 26, 84), RUBY if (k + q) % 3 == 0 else GOLD)
    r = np.random.default_rng(1869); w.part = "heap of earth"
    for x, z in ((-640.0, -470.0), (650.0, -430.0)):
        for i in range(46):
            g = 2.39996 * i; R = 17 * math.sqrt(i); w.plate(np.array([x + R * math.cos(g), FL + 118 - R * 0.95, z + R * math.sin(g)]), W.unit(np.array([math.cos(g) * 0.8, 1, math.sin(g) * 0.8])), W.unit(r.normal(size=3)), (34, 22, 34), GOLD if i % 3 else RUBY)


def tent(w):
    n = 32; w.part = "striped tent"
    for k in range(n):
        a = math.tau * (k + 0.5) / n; t = RUBY if k % 2 else W.BLUE
        if math.sin(a) < 0.80:
            for j in range(3):
                w.plate(on_(a, FL + 60 + 128 * j, 958), on_(a, 0, 1), UP, (math.tau * 958 / n * 0.95, 11, 122), t)
        for j in range(6):
            q = (j + 0.5) / 6; R = 965 * (1 - q) + 70 * q; y = FL + 385 + 1010 * q * (0.62 + 0.38 * q)
            if R * R + (y + 60) ** 2 > 1140 ** 2 or R * R + y * y < 600 ** 2 or math.sin(a) > 0.42:
                continue
            w.plate(on_(a, y, R), W.unit(on_(a, 1.0, 0.95)), W.unit(on_(a, 1.0, -0.95) * np.array([1, 0.95 + 0.4 * q, 1])), (math.tau * R / n * 0.94, 11, 206), t)
        w.part = "edge of the tent"
        if math.sin(a) < 0.92:
            w.plate(on_(a, FL + 424, 962), on_(a, 0.2, 1), UP, (math.tau * 958 / n * 0.62, 10, 48), JADE if k % 2 else GOLD)
        w.part = "striped tent"
    w.part = "tent pole"
    for e in (-1, 1):
        w.rod([np.array([720.0 * e, FL, -330.0]), np.array([640.0 * e, 470, -300.0])], 24, 24, 90, GOLD, normal=Z)
    w.part = "straw floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 112.0 * i, 112.0 * j; R = math.hypot(x, z)
            if 660 < R < 930:
                w.plate(np.array([x, FL - 10, z]), UP, Z, (108, 16, 108), W.BLUE)
    for i in range(120):
        a = 2.39996 * i; R = 680 + 240 * ((i * 0.618) % 1)
        w.plate(on_(a, FL + 3, R), UP, on_(1.7 * i, 0, 1), (7, 6, 44), GOLD)
    w.part = "rope on posts"
    for k in range(20):
        a = math.tau * (k + 0.5) / 20; b = math.tau * (k + 1.5) / 20; R = 690
        for j in range(2):
            w.plate(on_(a, FL + 26 + 50 * j, R), on_(a, 0, 1), UP, (17, 17, 48), JADE)
        P = [on_(a, FL + 92, R) + (on_(b, FL + 92, R) - on_(a, FL + 92, R)) * t - UP * 34 * 4 * t * (1 - t) for t in np.linspace(0.05, 0.95, 5)]; w.rod(P, 10, 10, 44, RUBY, normal=UP)


def crowd(w):
    r = np.random.default_rng(50)
    for i in range(17):
        a = 1.03 - 5.2 * (i + 0.5) / 17; w.part = "somebody with his hat in his hand"; k = r.uniform(0.58, 0.74); t = (JADE, GOLD, RUBY)[i % 3]; f = W.unit(on_(a - 1.57, 0, 0.8) - on_(a, 0, 0.45))
        if abs(on_(a, 0, 1)[0]) < 0.35 and on_(a, 0, 1)[2] > 0:
            continue
        p, f, u, s = man(w, on_(a, FL, 800), f, t, k, (GOLD, W.BLUE)[i % 3 == 1], ((0.7, -0.2), (0.7, -0.2)), (RUBY, JADE, W.BLUE)[i % 3]); w.ring(p(104 * k, 200 * k, 0), W.unit(f + u), 22, 20, 8, 8, W.BLUE); w.plate(p(96 * k, 194 * k, 0), W.unit(f + u), s, (52, 6, 52), W.BLUE)
    w.part = "farmer who is taking the money"
    p, f, u, s = man(w, np.array([395.0, FL, 800.0]), W.unit(np.array([-0.5, 0, 0.9])), JADE, 0.84, GOLD, ((0.8, 0.1), (0.9, 0.4)), RUBY); w.plate(p(4, 270, 0), u, f, (116, 10, 124), GOLD); w.ring(p(4, 290, 0), u, 30, 34, 11, 9, GOLD); w.part = "bucket of money"; c = p(70, 30, 78)
    for q in range(2):
        w.ring(c + u * 30 * q, u, 36 + 5 * q, 28, 8, 10, W.BLUE)
    for i in range(14):
        g = 2.39996 * i; w.plate(c + u * (68 - i) + on_(g, 0, 7.5 * math.sqrt(i)), W.unit(u + on_(g, 0, 0.5)), on_(g, 0, 1), (15, 5, 15), GOLD)
    w.part = "clergyman with a book"
    p, f, u, s = man(w, np.array([-515.0, FL, 700.0]), W.unit(np.array([0.7, 0, 0.3])), RUBY, 0.80, GOLD, ((0.7, 0.2), (0.6, 1.4)), RUBY)
    for e in (-1, 1):
        w.plate(p(90, 214, -30 + 20 * e), W.unit(u - f * 0.4 + s * 0.4 * e), f, (38, 8, 54), W.BLUE)
    w.plate(p(40, 214, 0), f, s, (12, 9, 40), W.BLUE); w.part = "professor on his hands and knees"
    c = np.array([-90.0, FL, 760.0]); f = W.unit(np.array([0.25, 0, -1.0])); s = np.cross(UP, f)
    for i in range(4):
        w.plate(c + f * (-60 + 36 * i) + UP * (92 + 3 * i), W.unit(UP - f * 0.1), f, (66, 48, 34), JADE)
    for e in (-1, 1):
        w.rod([c - f * 64 + s * 20 * e + UP * 74, c - f * 58 + s * 22 * e + UP * 12, c - f * 112 + s * 22 * e + UP * 12], 20, 20, 34, RUBY, normal=s); w.rod([c + f * 56 + s * 30 * e + UP * 80, c + f * 66 + s * 34 * e + UP * 8], 17, 17, 36, JADE, normal=s)
    ball(w, c + f * 88 + UP * 128, 33, UP, GOLD, 20, 10); w.plate(c + f * 70 + UP * 152, UP, s, (26, 12, 60), W.BLUE); w.part = "magnifying glass"; q = c + f * 128 + UP * 52 + s * 40; w.ring(q, W.unit(UP - f * 0.6), 27, 9, 9, 12, GOLD); w.rod([q - f * 30 - UP * 14, q - f * 66 - UP * 26], 10, 10, 26, RUBY, normal=UP)
    w.part = "lady who has fainted"
    c = np.array([560.0, FL + 16, 560.0]); d = W.unit(np.array([0.8, 0, -0.6]))
    for i in range(5):
        w.plate(c + d * (-70 + 38 * i) + UP * 8, UP, d, (56 + 14 * i, 34, 36), W.BLUE if i % 2 else RUBY)
    ball(w, c - d * 118 + UP * 12, 26, UP, GOLD, 17, 9); w.part = "man who is fanning her"; p, f, u, s = man(w, c - d * 60 - np.cross(UP, d) * 90, np.cross(UP, d), GOLD, 0.60, JADE, ((0.7, -0.6), (0.7, -0.6)), RUBY); w.plate(p(76, 110, 0), W.unit(u + f * 0.3), s, (60, 7, 74), W.BLUE)
    w.part = "small boy with a hammer"
    p, f, u, s = man(w, np.array([205.0, FL + 40, -800.0]), W.unit(np.array([-1.0, 0, 0.1])), RUBY, 0.46, GOLD, ((0.9, 1.4), (0.2, -0.4)), JADE); w.rod([p(52, 190, -20), p(76, 226, -20)], 7, 7, 22, GOLD, normal=s)
    for x, z in ((-560.0, -560.0), (570.0, -520.0)):
        w.part = "man with a spade"; p, f, u, s = man(w, np.array([x, FL, z]), W.unit(np.array([-x, 0, 300.0])), GOLD, 0.74, JADE, ((0.6, 0.2), (0.6, -0.3)), W.BLUE); w.rod([p(66, 210, 0), p(74, 40, 0)], 10, 10, 50, GOLD, normal=s); w.plate(p(76, 16, 0), f, u, (44, 8, 56), RUBY)
    w.part = "board with the price on it"
    c = np.array([575.0, FL + 300, 560.0]); n = W.unit(np.array([-0.5, 0, 0.86])); pan(w, c, n, UP, 190, 170, W.BLUE, s=60, thick=12); write_(w, "25", c + UP * 46 + n * 14, n, UP, 9.5, 9, JADE); write_(w, "50", c - UP * 44 + n * 14, n, UP, 9.5, 9, GOLD); w.plate(c + UP * 46 + n * 24, n, W.unit(np.cross(UP, n) + UP * 0.45), (13, 8, 150), RUBY)
    for j in range(3):
        w.plate(c - UP * (124 + 62 * j), n, UP, (17, 17, 58), GOLD)
    w.part = "man who has got an idea"
    p, f, u, s = man(w, np.array([-690.0, FL, 420.0]), W.unit(np.array([0.9, 0, 0.35])), RUBY, 0.90, GOLD, ((0.7, 0.4), (0.7, 0.4)), W.BLUE); w.plate(p(4, 292, 0), u, f, (104, 9, 104), JADE); w.ring(p(4, 326, 0), u, 32, 56, 10, 9, JADE)
    for e in (-1, 1):
        w.rod([p(48, 258, 8 * e), p(52, 262, 34 * e), p(46, 282, 54 * e)], 11, 10, 24, RUBY, normal=f)
    w.rod([p(90, 260, -50), p(94, 250, 50)], 13, 5, 24, GOLD, normal=u); w.part = "idea"; c = p(4, 420, 0)
    for i in range(9):
        g = math.tau * i / 9; o = u * math.cos(g) + s * math.sin(g); w.plate(c + o * 40, f, o, (9, 9, 34), GOLD)


def build(w):
    giant(w)
    rest(w)
    crowd(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone giant", "eye that is shut", "heavy brow", "long nose", "mouth that is very nearly smiling", "stone hair", "stone ear", "big stone hand", "stone finger nail", "stone foot", "stone toe", "edge of the hole", "heap of earth", "striped tent", "edge of the tent", "tent pole", "straw floor", "rope on posts", "somebody with his hat in his hand", "farmer who is taking the money", "bucket of money", "clergyman with a book", "professor on his hands and knees", "magnifying glass", "lady who has fainted", "man who is fanning her", "small boy with a hammer", "man with a spade", "board with the price on it", "man who has got an idea", "idea")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Saucers", "membrane": "Barn", "cytoplasm": ("Ploughing", "streams"), "sky": "Longears"}
FLORA = [
    {"species": "Pumpkin", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "MoleCricket", "element": "Mass", "count": 4},
    {"species": "StarMole", "element": "Time", "count": 3},
    {"species": "Bison", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
