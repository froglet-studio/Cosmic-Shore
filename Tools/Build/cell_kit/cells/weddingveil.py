"""Saint Osyth's, half way up the aisle, on the wettest Saturday in June."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "weddingveil"
SEED = 5554
NAME = "It Took Six of Them to Carry It"
DESCRIPTION = "The veil was her great grandmother's. Great grandmother had wanted people to notice. The core is the round window over the altar, and the bride has got nearly as far as that, and the other end of the veil has just come in out of the rain. It takes six bridesmaids. They have practised it in a car park, with a sheet. They have been told to walk when the one in front walks, not to stop, not to wave, and not to sit down. At the front they have been doing this very well. At the back it has begun to get heavy. It was not as heavy as this in the car park. The two who have got the corners have been pulling now for quite a while, and they are pink, and the whole church has turned round to see. They all think that it is the veil that is so beautiful. It is Admiral, from the vicarage. He got on at the porch. He has never been to a wedding before, and he thinks that it is the only way to travel."
ORIGIN = {
    "maker": "Admiral",
    "today": "who got on at the porch",
    "needs": "a round church window with petals of coloured glass and stone round them, a bride from behind with a bunch of flowers, a very long veil with a lace edge that comes down the aisle towards you, six small bridesmaids who hold it up by its edges, a striped cat who sits up on the end of it, rows of pews on both sides with people in hats who have turned round, pillars with pointed arches, candles on tall stands and a red aisle",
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
GROUND = -600.0


def window_rose(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "stone of the round window"; w.ring(Z * 494, Z, 62, 30, 24, 16, W.BLUE); w.part = "glass petal"
    for q in range(12):
        a = 2 * math.pi * q / 12; u = np.array([math.cos(a), math.sin(a), 0]); t = (RUBY, GOLD, JADE)[q % 3]
        for R, l, b in ((110.0, 66, 40), (172.0, 66, 66), (236.0, 66, 84)):
            p = f(u[0] * R, u[1] * R, 486); w.plate(p, W.unit(p), u, (b, 14, l), t)
        p = f(u[0] * 330, u[1] * 330, 488); w.ring(p, W.unit(p), 52, 14, 14, 12, W.BLUE); w.plate(p, W.unit(p), u, (56, 12, 56), (GOLD, JADE, RUBY)[q % 3])
    w.part = "stone of the round window"
    for q in range(12):
        a = 2 * math.pi * (q + 0.5) / 12; w.rod([f(math.cos(a) * R, math.sin(a) * R, 496) for R in (84.0, 160.0, 240.0, 330.0, 400.0)], 17, 24, 74, W.BLUE, normal=Z)
    w.ring(Z * 268, Z, 420, 40, 34, 40, W.BLUE); w.part = "glass petal"; orb(w, Z * 480, 40, 14, GOLD, 10); w.part = "wall round the window"
    for m in range(11):
        b = -1.25 + 0.25 * m; R = 478 * math.cos(b); n = max(6, int(2 * math.pi * R / 116))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if d[2] < 0.62:
                w.plate(d * 476, d, np.array([-math.sin(a), 0, math.cos(a)]), (108, 14, 2 * math.pi * R / n - 6), RUBY if (q + m) % 4 == 0 else JADE)


def veil_y(z, x):
    t = (z - 520.0) / 360.0; return -330.0 - 95.0 * min(1.2, t * 1.5) + 0.0009 * x * x


def procession(w):
    h = np.array([0.0, -300.0, 545.0]); w.part = "flower"
    for q in range(5):
        a = 2 * math.pi * q / 5; w.ring(h + np.array([92 + 24 * math.cos(a), -96 + 24 * math.sin(a), 20]), Z, 10, 16, 9, 7, RUBY if q % 2 else GOLD)
    w.part = "bride"; orb(w, h, 38, 15, GOLD, 10); w.ring(h + UP * 38, UP, 34, 20, 14, 12, GOLD)
    for m in range(5):
        w.ring(h - UP * (56 + 42 * m) - Z * 4, UP, (32, 40, 54, 70, 84)[m], 38, 14, 12, W.BLUE)
    w.part = "lace"
    zs = np.arange(585.0, 800.0, 42.0)
    for i, z in enumerate(zs):
        W2 = 60 + 230 * min(1, (z - 560) / 170)
        for e in (-1, 1):
            p = np.array([W2 * e, veil_y(z, W2) + 4, z]); w.ring(p, UP, 14, 12, 9, 8, W.BLUE)
    for q in range(11):
        x = -265.0 + 53 * q; w.ring(np.array([x, veil_y(800.0, x), 808.0]), UP, 18, 12, 10, 8, W.BLUE)
    w.part = "veil"
    for i, z in enumerate(np.arange(580.0, 795.0, 34.0)):
        W2 = 40 + 228 * min(1, (z - 560) / 170); n = max(2, int(W2 * 2 / 44))
        for q in range(n):
            x = -W2 + W2 * 2 * (q + 0.5) / n; d = np.array([0, veil_y(z + 5, x) - veil_y(z - 5, x), 10.0]); w.plate(np.array([x, veil_y(z, x), z]), W.unit(np.array([-0.0022 * x, 1, -d[1] / 10])), d, (W2 * 2 / n - 7, 8, 29), W.BLUE)
    w.part = "cat"; c = np.array([0.0, veil_y(740.0, 0) + 12, 740.0]); g = W.unit(np.array([0.0, 0.42, 0.9])); s = X; k = c + UP * 128 + Z * 16; u = np.cross(g, s)
    if u[1] < 0:
        u = -u
    for e in (-1, 1):
        w.plate(k + g * 43 + s * 17 * e + u * 6, g, u, (13, 10, 17), JADE); w.rod([k + u * 34 + s * 26 * e, k + u * 58 + s * 34 * e], 30, 13, 26, RUBY, normal=g, taper=lambda t: 1 - 0.6 * t)
    w.plate(k + g * 45 - u * 12, g, s, (11, 10, 16), RUBY)
    for e in (-1, 1):
        for v in (-1, 1):
            w.plate(k + g * 42 + s * 40 * e - u * (14 + 6 * v), g, s + u * 0.2 * v * e, (6, 7, 34), W.BLUE)
    orb(w, k, 39, 17, GOLD, 10)
    for m in range(5):
        w.ring(c + UP * (76 - 17 * m), UP, (26, 33, 40, 45, 46)[m], 15, 15, 12, RUBY if m % 2 else GOLD)
    for e in (-1, 1):
        w.plate(c + Z * 58 + s * 17 * e + UP * 6, UP, Z, (22, 16, 26), W.BLUE)
    w.rod([c + np.array([56.0, 6, 0]), c + np.array([96.0, 12, 24]), c + np.array([104.0, 50, 30]), c + np.array([90.0, 84, 30])], 18, 17, 26, RUBY, normal=Z)
    for q, (x, z, t) in enumerate(((215.0, 625.0, JADE), (-215.0, 625.0, RUBY), (315.0, 700.0, RUBY), (-315.0, 700.0, JADE), (345.0, 785.0, JADE), (-345.0, 785.0, RUBY))):
        v = 1 if x > 0 else -1; lean = 26 if q > 3 else 0; b = np.array([x + 16 * v, -345.0 - (18 if lean else 0), z]); g = W.unit(np.array([-0.25 * v, 0.35, 0.9])) if q > 1 else W.unit(np.array([0.1 * v, 0.2, 0.95])); s = W.unit(np.cross(UP, g)); w.part = "bridesmaid"
        for e in (-1, 1):
            w.plate(b + g * 33 + s * 13 * e, g, UP, (9, 8, 11), RUBY if t != RUBY else JADE)
        w.plate(b + g * 33 - UP * 15, g, s, (8, 8, 18), RUBY if t != RUBY else JADE); orb(w, b, 30, 13, GOLD, 9); w.part = "flower in the hair"
        for k in range(7):
            a = 2 * math.pi * k / 7; w.ring(b + UP * 26 + np.array([math.cos(a) * 25, 0, math.sin(a) * 25]), UP, 7, 12, 7, 6, W.BLUE)
        w.part = "bridesmaid"
        for m in range(4):
            w.ring(b - UP * (44 + 29 * m) + Z * lean * (1 - m / 4), UP, (25, 34, 44, 52)[m], 26, 12, 11, t)
        w.rod([b - UP * 40 - X * 28 * v, b - UP * 54 - X * 46 * v, np.array([x - 34 * v, veil_y(z, 200) + 10, z])], 14, 13, 26, GOLD, normal=Z)


def church(w):
    T = (JADE, RUBY, GOLD, W.BLUE); w.part = "aisle"
    for j in range(16):
        z = 880.0 - 90 * j
        for i in (-1, 0, 1):
            p = np.array([112.0 * i, GROUND, z])
            if 600 < np.linalg.norm(p) < 1035:
                w.plate(p, UP, Z, (108, 14, 84), RUBY)
    for e in (-1, 1):
        for q in range(7):
            z = 440.0 - 165 * q
            for i in range(3):
                x = (430.0 + 125 * i) * e
                if np.hypot(x, z) > 860 or np.hypot(x, z) < 450:
                    continue
                h = np.array([x + 14 * math.sin(q * 3 + i), -330.0 + 12 * math.sin(q + 2 * i), z]); g = W.unit(np.array([-0.35 * x / 600, 0.28, 0.9])); s = W.unit(np.cross(UP, g)); t = T[(q + 2 * i + (e > 0)) % 4]; w.part = "wedding guest"
                for j in (-1, 1):
                    w.plate(h + g * 41 + s * 15 * j, g, UP, (11, 9, 13), RUBY if t != RUBY else JADE)
                w.plate(h + g * 41 - UP * 18, g, s, (10, 9, 22), RUBY if t != RUBY else JADE); orb(w, h, 37, 14, GOLD if t != GOLD else W.BLUE, 10); w.part = "wedding hat"
                if (q + i) % 3:
                    w.ring(h + UP * 30, UP, 62, 11, 28, 13, t); w.ring(h + UP * 50, UP, 28, 32, 14, 9, t); orb(w, h + UP * 50 + s * 38, 13, 7, RUBY if t != RUBY else GOLD, 9)
                else:
                    w.ring(h + UP * 30, UP, 46, 10, 18, 12, t); w.ring(h + UP * 62, UP, 30, 56, 14, 10, t)
                w.part = "wedding guest"
                for m in range(2):
                    w.ring(h - UP * (56 + 36 * m), UP, (36, 46)[m], 33, 14, 11, t)
            w.part = "pew"
            for i in range(4):
                p = np.array([(395.0 + 110 * i) * e, -505.0, z + 66])
                if np.linalg.norm(p) < 1020:
                    w.plate(p, Z, X, (120, 24, 104), W.BLUE if q % 2 else GOLD); w.plate(p + UP * 70, Z, X, (20, 38, 106), GOLD if q % 2 else RUBY)
        for q in range(5):
            z = 480.0 - 250 * q; x = 790.0 * e
            if np.hypot(x, z) > 960:
                continue
            w.part = "pillar"
            for m in range(8):
                w.ring(np.array([x, GROUND + 40 + 100 * m, z]), UP, 48 if m not in (0, 7) else 64, 94, 24, 9, JADE if m % 2 else W.BLUE)
            w.part = "pointed arch"
            if np.hypot(x, z - 250) < 960:
                for d in (0, 1):
                    P = [np.array([x, 250.0 + 230 * math.sin(v), z - (125 * (1 - math.cos(v)) if d == 0 else 250 - 125 * (1 - math.cos(v)))]) for v in np.linspace(0, math.pi / 2, 7)]; P = [p for p in P if np.linalg.norm(p) < 1055]
                    if len(P) > 1:
                        w.rod(P, 60, 34, 62, JADE, normal=X)
    for e in (-1, 1):
        for q in range(4):
            c = np.array([345.0 * e, GROUND + 14, 470.0 - 0 * q]) if q == 0 else np.array([585.0 * e, GROUND + 14, 610.0]) if q == 1 else None
            if c is None:
                continue
            w.part = "candle"; w.rod([c + UP * t for t in np.linspace(0, 330, 5)], 16, 16, 76, GOLD, normal=Z); w.ring(c + UP * 340, UP, 34, 13, 22, 10, GOLD); w.rod([c + UP * 356, c + UP * 440], 26, 26, 38, W.BLUE, normal=Z); w.plate(c + UP * 466, Z, UP, (18, 18, 40), RUBY)


def build(w):
    window_rose(w)
    procession(w)
    church(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone of the round window", "glass petal", "wall round the window", "flower", "bride", "cat", "lace", "veil", "bridesmaid", "flower in the hair", "aisle", "wedding guest", "wedding hat", "pew", "pillar", "pointed arch", "candle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Bunting", "cytoplasm": ("Petal", "rays"), "sky": "Nave"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
