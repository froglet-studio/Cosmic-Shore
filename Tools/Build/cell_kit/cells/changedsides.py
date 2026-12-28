"""A crossroads in Sweden, at ten minutes to five in the morning, on the third of September 1967."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "changedsides"
SEED = 5297
NAME = "The Whole Country Changed Sides on a Sunday"
DESCRIPTION = "They had always gone on the left. Everybody next door went on the right, and it made for a surprise at the border. They had a vote, and nearly everybody said no, thank you. So it was decided that they would. It took four years to get ready. There were three hundred and sixty thousand signs, and every one had a sack over it, and in the night people went round with ladders and took the sacks off some and put them on others. The buses had their doors on the wrong side, so there were new buses, and the old ones went to Pakistan. There was a song about it, and it was on the milk, and there were special pants with an H on. And then at ten to five every car in the country stopped. It was dark, and it was raining a bit. They all moved over, very slowly, to the other side, and stopped again. People had come out in their coats to look at it. At five o'clock somebody said go, on the wireless, and they went. There were fewer accidents that Monday than on any other Monday, because everybody was frightened to death. By the winter they were used to it. The core is the sign. It is the last one with a sack still on."
ORIGIN = {
    "maker": "a government with a great deal of paint",
    "today": "if everybody must do it then do it at once",
    "needs": "a huge round road sign with an H on it and an arrow that goes from one leg across to the other, a sack hanging half off it with a rope, two wide roads that wind round and cross over each other in front, cars with their lamps on which are halfway from one side to the other, a bus with its door on the wrong side, small signs on poles with sacks on, two men with a ladder, a policeman with one arm up, people in long coats with umbrellas, a milk bottle with an H on it, a pair of pants with an H on it on a washing line, a tin of paint and a brush with a fresh white line behind it, tall thin houses with a few windows lit, a clock at ten to five, and a moose who is on the left",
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

FL = -590.0


def skin(x, y, d):
    """the front is the sign: a gold rim, a dark disc; the rest is sacking in two bands"""
    q = math.hypot(d[0], d[1])
    if d[2] > 0 and q < 0.86:
        return GOLD if q > 0.76 else W.BLUE
    return W.BLUE if (int((x + 7) * 9) + int((y + 7) * 9)) % 9 else JADE


def sign(w):
    w.part = "round road sign"; coat(w, skin, 1500, 488, size=(42, 22, 42)); K = lambda x, y, r=1.0: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])) * 526 * r; w.part = "big H"
    for e in (-1, 1):
        for v in (-1, 0, 1):
            for q in range(14):
                y = -0.44 + 0.88 * (q + 0.5) / 14; p = K(0.33 * e + 0.052 * v, y); w.plate(p, W.unit(p), UP, (25, 22, 31), RUBY)
    w.part = "arrow from one leg to the other"
    for q in range(15):
        t = q / 14; x = 0.30 - 0.52 * t; y = -0.20 + 0.36 * (0.5 - 0.5 * math.cos(math.pi * min(1, max(0, (t - 0.12) / 0.7))))
        for v in (-1, 1):
            p = K(x, y + 0.033 * v, 1.045); w.plate(p, W.unit(p), W.unit(np.array([-1.0, 0.8 * math.sin(math.pi * t), 0])), (31, 16, 20), GOLD)
    for q in range(5):
        for v in range(-q, q + 1):
            p = K(-0.40 + 0.040 * q, 0.16 + 0.040 * v, 1.045); w.plate(p, W.unit(p), UP, (18, 16, 18), GOLD)
    w.part = "sack hanging half off"; r = np.random.default_rng(3)
    for i in range(30):
        for j in range(9):
            a = 0.45 + 2.25 * i / 29; la = 1.36 - 0.105 * j - 0.16 * math.sin(2.1 * a + 0.5) * (j / 8); d = on_(a, math.sin(la), math.cos(la)); d = W.unit(d); u = W.unit(UP - d * d[1]); w.plate(d * (556 + 12 * math.sin(6 * a) * j / 8 + 2.5 * j), W.unit(d + 0.12 * math.cos(6 * a) * np.cross(UP, d)), u, (math.tau * 556 * math.cos(la) / 80, 11, 52), JADE if (i + j) % 5 else W.BLUE)
    w.part = "rope round the sack"
    for i in range(24):
        a = 0.45 + 2.25 * i / 23; la = 1.36 - 0.105 * 7 - 0.14 * math.sin(2.1 * a + 0.5); d = W.unit(on_(a, math.sin(la), math.cos(la))); w.plate(d * 592, d, W.unit(np.cross(UP, d)), (12, 12, 44), RUBY)
    w.rod([np.array([-420.0, 390.0, 300.0]), np.array([-520.0, 240.0, 330.0]), np.array([-500.0, 60.0, 350.0]), np.array([-540.0, -60.0, 340.0])], 11, 11, 44, RUBY, normal=Z)


def road(t, e):
    """two roads that go round and cross in front"""
    a = math.pi / 2 + e * math.tau * t; return on_(a, -330 + 150 * math.sin(math.tau * t), 800)


def car(w, c, f, u, T, k=1.0):
    f = W.unit(f); s = W.unit(np.cross(u, f)); B = lambda x, y, z: c + (f * x + u * y + s * z) * k; w.part = "car with its lamps on"
    w.plate(B(0, 22, 0), u, f, (46 * k, 22 * k, 104 * k), T); w.plate(B(-6, 44, 0), u, f, (40 * k, 20 * k, 56 * k), W.BLUE); w.plate(B(-6, 58, 0), u, f, (42 * k, 6, 50 * k), T)
    for e in (-1, 1):
        w.plate(B(56, 24, 14 * e), f, s, (10 * k, 6, 10 * k), GOLD); w.plate(B(94, 20, 17 * e), u, f, (15 * k, 4, 62 * k), GOLD)
        for x in (-32, 32):
            w.plate(B(x, 11, 27 * e), s, f, (20 * k, 7, 20 * k), JADE if T != JADE else RUBY)


def roads(w):
    n = 104
    for e in (-1, 1):
        for i in range(n):
            t = i / n; A, B = road(t, e), road(t + 1 / n, e); c = (A + B) / 2; d = W.unit(B - A); o = on_(math.pi / 2 + e * math.tau * (t + 0.5 / n), 0, 1); u = W.unit(np.cross(o, d) * -e); u = u * (1 if u[1] > 0 else -1); s = W.unit(np.cross(u, d)); L = float(np.linalg.norm(B - A)); w.part = "road"
            for v in (-1, 0, 1):
                w.plate(c + s * 57 * v, u, d, (54, 14, L * 0.96), W.BLUE)
            w.part = "white line"
            if i % 2:
                w.plate(c + u * 11, u, d, (9, 6, L * 0.8), GOLD if e > 0 else JADE)
            for v in (-1, 1):
                w.plate(c + s * 89 * v + u * 6, u, d, (8, 18, L * 0.96), RUBY if e > 0 else JADE)
        for i in range(12):
            t = (i + 0.5) / 12 + 0.012; c = road(t, e); d = W.unit(road(t + 0.004, e) - road(t - 0.004, e)); o = on_(math.pi / 2 + e * math.tau * t, 0, 1); u = W.unit(np.cross(o, d)); u = u * (1 if u[1] > 0 else -1); s = W.unit(np.cross(u, d)); x = (-38, -14, 10, 36)[i % 4]
            if e > 0 and i == 9:
                w.part = "bus with its door on the wrong side"; b = c + u * 12
                for z in (-1, 1):
                    w.plate(b + s * 33 * z + u * 60, s, d, (84, 10, 176), RUBY); w.plate(b + d * 88 * z + u * 60, d, u, (54, 10, 84), RUBY)
                    for q in range(4):
                        w.plate(b + s * 41 * z + d * (-60 + 40 * q) + u * 76, s, d, (34, 5, 32), GOLD if q % 2 else W.BLUE)
                w.plate(b + u * 107, u, d, (74, 9, 180), W.BLUE); w.plate(b + s * 43 + d * 62 + u * 40, s, u, (28, 8, 66), JADE); continue
            car(w, c + s * x + u * 12, d + s * (0.35 if x < 20 else 0), u, (GOLD, JADE, RUBY)[i % 3], 0.92)


def town(w):
    r = np.random.default_rng(1967); w.part = "tall thin house"
    for i in range(22):
        a = math.pi / 2 + 0.62 + (math.tau - 1.24) * i / 21; o = -on_(a, 0, 1); s = np.cross(UP, o); wd = 118; c = on_(a, FL, 935); h = int(r.integers(4, 8)); T = (W.BLUE, W.BLUE, JADE, W.BLUE, RUBY)[i % 5]; w.part = "tall thin house"
        for q in range(h):
            y = FL + 44 + 88 * q
            if y * y + 990 ** 2 > 1165 ** 2:
                h = q; break
            for v in (-1, 0, 1):
                w.plate(c + UP * (44 + 88 * q) + s * 38 * v, o, UP, (35, 26, 84), T)
            w.part = "lit window" if (i * 3 + q) % 5 == 0 else "dark window"
            for v in (-1, 1):
                w.plate(c + UP * (48 + 88 * q) + s * 25 * v + o * 19, o, UP, (22, 6, 40), GOLD if (i * 3 + q) % 5 == 0 else W.BLUE)
            w.part = "tall thin house"
        for q in range(3):
            w.plate(c + UP * (88 * h + 14 + 24 * q), o, s, (22, 26, 104 - 36 * q), T if T != W.BLUE else GOLD)
    w.part = "wet square"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i, 104.0 * j + 52 * (i % 2)
            if x * x + z * z < 830 ** 2:
                w.plate(np.array([x, FL - 10, z]), W.unit(UP + 0.03 * r.normal(size=3)), Z, (100, 16, 100), W.BLUE if (i + 2 * j) % 9 else JADE)


def people(w):
    f = lambda p: W.unit(np.array([-p[0], 0, -p[2]])); r = np.random.default_rng(5); w.part = "somebody in a long coat with an umbrella"
    for i, (x, z) in enumerate(((-420.0, 600.0), (-350.0, 660.0), (420.0, 590.0), (480.0, 520.0), (-560.0, 440.0))):
        c = np.array([x, FL + 2, z]); T = (JADE, RUBY, GOLD)[i % 3]; w.plate(c + UP * 50, f(c), UP, (52, 34, 96), T); w.plate(c + UP * 114, f(c), UP, (27, 26, 28), GOLD if T != GOLD else W.BLUE); s = np.cross(UP, f(c)); w.plate(c + s * 34 + UP * 124, s, UP, (6, 6, 88), W.BLUE)
        for q in range(8):
            a = math.tau * q / 8; w.plate(c + s * 34 + UP * 170 + on_(a, 0, 34), W.unit(on_(a, 1.4, 0.7)), on_(a, -0.5, 1), (28, 6, 48), RUBY if (q % 2) == (T != RUBY) else JADE)
    w.part = "policeman with one arm up"; c = np.array([0.0, FL + 34, 700.0]); w.plate(c - UP * 16, UP, X, (76, 28, 76), GOLD); man(w, c, Z, JADE, 0.92, GOLD, ((0.3, 1.5), (0.9, 0.0)), W.BLUE); w.plate(c + UP * 178, UP, X, (42, 12, 50), RUBY)
    for x, z, k in ((250.0, 700.0, 1), (-240.0, 640.0, 0), (330.0, 500.0, 1), (-150.0, 560.0, 1)):
        c = np.array([x, FL, z]); w.part = "small sign with a sack on" if k else "small sign with an H on"; w.plate(c + UP * 62, Z, UP, (9, 9, 122), W.BLUE)
        if k:
            for q in range(3):
                w.plate(c + UP * (124 + 24 * q), Z, X, (22, 26, 58 - 6 * abs(q - 1)), JADE)
            w.plate(c + UP * 110, Z, X, (9, 30, 34), RUBY)
        else:
            w.ring(c + UP * 156, Z, 33, 22, 10, 12, GOLD); write_(w, "H", c + UP * 156 + Z * 5, Z, UP, 6.0, 9, RUBY)
    w.part = "ladder"; c = np.array([300.0, FL, 730.0])
    for e in (-1, 1):
        w.rod([c + X * 14 * e, c + X * 14 * e + np.array([-22.0, 168, -20])], 8, 8, 60, GOLD, normal=Z)
    for q in range(5):
        w.plate(c + np.array([-22.0, 168, -20]) * (q + 0.6) / 5.6, UP, X, (8, 8, 18), GOLD)
    w.part = "man with a ladder"; man(w, np.array([352.0, FL + 2, 730.0]), -X, RUBY, 0.80, GOLD, ((0.8, 0.7), (0.8, 0.9)), W.BLUE); man(w, np.array([-300.0, FL + 2, 640.0]), X, GOLD, 0.80, GOLD, ((0.8, 0.9), (0.8, 0.6)), W.BLUE)
    w.part = "milk bottle with an H on"; c = np.array([130.0, FL, 800.0]); w.ring(c + UP * 34, UP, 27, 62, 9, 12, W.BLUE); w.ring(c + UP * 78, UP, 17, 24, 8, 10, W.BLUE); w.plate(c + UP * 96, UP, X, (32, 8, 32), JADE); write_(w, "H", c + UP * 34 + Z * 32, Z, UP, 5.0, 7, RUBY)
    w.part = "pants on a washing line"; c = np.array([-560.0, -330.0, 640.0]); o = f(c); s = np.cross(UP, o); w.rod([c - s * 170 + UP * 40, c + UP * 30, c + s * 170 + UP * 40], 6, 6, 56, RUBY, normal=UP); w.plate(c + UP * 4, o, s, (36, 9, 96), GOLD)
    for e in (-1, 1):
        w.plate(c - UP * 32 + s * 27 * e, o, UP, (36, 9, 32), GOLD)
    write_(w, "H", c + o * 9 + UP * 4, o, UP, 4.4, 7, RUBY)
    w.part = "tin of paint and a brush"; c = np.array([-90.0, FL, 810.0]); w.ring(c + UP * 24, UP, 24, 44, 8, 12, RUBY); w.plate(c + UP * 40, UP, X, (32, 6, 32), GOLD); w.plate(c + np.array([64.0, 40, 0]), Z, W.unit(X * 0.4 + UP), (10, 10, 62), JADE); w.plate(c + np.array([50.0, 8, 0]), Z, X, (12, 22, 26), GOLD); w.part = "fresh white line"
    for q in range(6):
        w.plate(c + np.array([44.0 - 6 * q, 1, -44.0 - 52 * q]), UP, Z, (20, 5, 46), GOLD)
    w.part = "clock at ten to five"; c = np.array([540.0, -250.0, 600.0]); o = W.unit(np.array([-0.35, 0, 0.94])); s = np.cross(UP, o); w.plate(np.array([540.0, -450.0, 600.0]), o, UP, (18, 18, 280), RUBY); w.ring(c, o, 54, 26, 12, 16, GOLD); w.plate(c, o, UP, (74, 8, 74), W.BLUE)
    for a, L in ((-math.radians(300), 42), (-math.radians(145), 28)):
        v = UP * math.cos(a) + s * math.sin(a); w.plate(c + o * 12 + v * L * 0.5, o, v, (7, 7, L), JADE)
    w.part = "moose on the left"; c = np.array([470.0, FL, 700.0]); b = c + UP * 128; w.plate(b, UP, X, (48, 62, 122), RUBY); w.plate(b + UP * 34 - X * 36, UP, X, (40, 26, 50), RUBY); w.plate(b - X * 92 + UP * 34, Z, W.unit(-X - UP * 0.5), (34, 28, 84), RUBY)
    for x in (-46, 46):
        for z in (-15, 15):
            w.plate(c + X * x + Z * z + UP * 48, Z, UP, (13, 13, 92), RUBY)
    for e in (-1, 1):
        p = b + np.array([-66.0, 72, 34.0 * e]); w.plate(p, W.unit(UP + Z * 0.4 * e), X, (46, 8, 60), GOLD)
        for q in range(4):
            w.plate(p + Z * 26 * e + X * (-24 + 16 * q) + UP * 14, X, W.unit(UP + Z * 0.7 * e), (8, 8, 34), GOLD)


def build(w):
    sign(w)
    people(w)
    roads(w)
    town(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "round road sign", "big H", "arrow from one leg to the other", "sack hanging half off", "rope round the sack", "road", "white line", "car with its lamps on", "bus with its door on the wrong side", "tall thin house", "lit window", "dark window", "wet square", "somebody in a long coat with an umbrella", "policeman with one arm up", "small sign with a sack on", "small sign with an H on", "ladder", "man with a ladder", "milk bottle with an H on", "pants on a washing line", "tin of paint and a brush", "fresh white line", "clock at ten to five", "moose on the left")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Traffic", "membrane": "Couldyouturnitdown", "cytoplasm": ("Petal", "streams"), "sky": "Clockface"}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Birch", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Conifer", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Moose", "element": "Mass", "count": 4},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
