"""Underneath a straw hat, looking up, on the head of Miss Olive Pym."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "hatgarden"
SEED = 5508
NAME = "She Has Not Looked in a Mirror Since Spring"
DESCRIPTION = "It had three flowers on it when she bought it, and they were made of paper. The core is her bun. She has had it up like that since she was nineteen, with a pencil through it. She is a gardener, and she kneels down all day, and things fall on her. In April a wren had a look at the brim. There was some moss. Then there was an ivy, and a snail came with the ivy. The three paper flowers were a bit embarrassed. There are roots coming down through the straw now, and there is a wasp's nest that is very well made, and on the left hand side there is a small gate. She thinks that people have got friendlier. They stop her in the street. They look a bit above her eyes, and they smile, and one man took off his own hat. She has not looked in a mirror since the spring. Tomorrow is the flower show, and she has not put anything in for it this year, and she is going to win."
ORIGIN = {
    "maker": "the wren",
    "today": "who had only come to look at the brim",
    "needs": "a very big bun of hair in coils with a pencil and two hair pins through it, a wide straw hat over it woven in rings with roots that come down through it, flowers that stand up round the brim, a ribbon with a bow, a wren at a round nest with three open beaks, a snail, a hanging wasp's nest in stripes, wasps, a little gate, three paper flowers, a watering can with drops, toadstools with spots, a rosette that says 1ST, and an ear with an ear ring on each side",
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
def bun(w):
    ax = W.unit(np.array([0.92, 0.36, 0.30])); w.part = "pencil through the bun"
    for e in (-1, 1):
        a, b = ax * 500 * e, ax * 800 * e; w.rod([a, b], 60, 56, 50, GOLD, normal=Z)
    w.rod([ax * 802, ax * 890], 56, 52, 22, W.BLUE, normal=Z, taper=lambda t: 1 - 0.8 * t); w.ring(ax * -812, ax, 30, 26, 26, 9, JADE); w.ring(ax * -846, ax, 28, 38, 26, 9, RUBY); w.part = "hair pin"
    for d in (np.array([-0.62, 0.72, 0.35]), np.array([-0.30, -0.72, 0.62])):
        d = W.unit(d); s = W.unit(np.cross(d, Z)); w.rod([d * 500 + s * 20, d * 610 + s * 20, d * 640, d * 610 - s * 20, d * 500 - s * 20], 13, 13, 40, JADE, normal=Z)
    g = W.unit(np.array([0.10, 0.45, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); n = 0; r = np.random.default_rng(3)
    w.part = "stray hair"
    for q in range(16):
        a = 2 * math.pi * q / 16; o = W.unit(s * math.cos(a) + u * math.sin(a) + g * r.uniform(-0.5, 0.6)); t = W.unit(np.cross(g, o)); w.rod([o * 512, o * 560 + t * 40, o * 575 + t * 100, o * 552 + t * 150], 8, 8, 32, RUBY, normal=o)
    w.part = "coil of hair"; P = []
    for i in range(420):
        t = i / 419.0; b = 1.45 - 2.9 * t; a = 2 * math.pi * 9.5 * t; P.append((s * math.cos(a) * math.cos(b) + u * math.sin(a) * math.cos(b) + g * math.sin(b)) * 486)
    Q = W.resample(np.array(P), 74.0)
    for i in range(len(Q) - 1):
        c = (Q[i] + Q[i + 1]) / 2; o = W.unit(c); t = W.unit(Q[i + 1] - Q[i]); v = W.unit(np.cross(o, t)); T = (RUBY, RUBY, GOLD)[(i // 5) % 3]
        for x, h in ((-48.0, 0.0), (0, 16.0), (48.0, 0.0)):
            w.plate(c + v * x + o * h, W.unit(o + v * x / 110), W.unit(t + v * 0.22), (43, 19, 74), T)


def hat(w):
    w.part = "root through the straw"; r = np.random.default_rng(6)
    for q in range(22):
        a = r.uniform(0, 6.28); R = r.uniform(660, 930); y = 470 - 0.16 * R; p = np.array([math.cos(a) * R, y, math.sin(a) * R]); L = r.uniform(90, 240)
        if np.linalg.norm(p) < 1060 and p[2] < 660:
            w.rod([p, p + np.array([20 * r.normal(), -L * 0.4, 20 * r.normal()]), p + np.array([30 * r.normal(), -L, 30 * r.normal()])], 17, 15, 40, JADE, normal=W.unit(p * np.array([1, 0, 1])), taper=lambda t: 1 - 0.65 * t)
    w.part = "straw of the hat"
    for m in range(8):
        R = 545.0 + 62 * m; y = 486 - 0.16 * R; n = int(2 * math.pi * R / 104)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([math.cos(a) * R, y + 7 * (-1) ** (q + m), math.sin(a) * R])
            if np.linalg.norm(p) < 1105 and p[2] < 700:
                w.plate(p, W.unit(UP + 0.16 * W.unit(p * np.array([1, 0, 1]))), np.array([-math.sin(a), 0, math.cos(a)]), (57, 13, 100), W.BLUE if (q + m) % 2 else GOLD)
    w.part = "crown of the hat"
    for m in range(5):
        w.ring(UP * (452 + 58 * m), UP, 505 - 10 * m * m * 0.6 - 6 * m, 52, 16, 34, JADE if m % 2 == 0 else W.BLUE)
    w.part = "ribbon with a bow"; w.ring(UP * 500, UP, 542, 74, 13, 36, RUBY); c = np.array([-330.0, 520.0, 500.0])
    for e in (-1, 1):
        w.rod([c, c + np.array([70.0 * e, 60, 20]), c + np.array([130.0 * e, 36, 20]), c + np.array([110.0 * e, -30, 20]), c + np.array([10.0 * e, -6, 10])], 48, 13, 36, RUBY, normal=Z)


def flower(w, c, g, R, T, k):
    g = W.unit(g); s = W.unit(np.cross(g, Z if abs(g[2]) < 0.85 else UP)); u = np.cross(g, s); w.part = "middle of a flower"; orb(w, c + g * 13, R * 0.24, 9, GOLD if T != GOLD else RUBY, 9); w.part = "petal"; n = (6, 8, 5)[k % 3]
    for q in range(n):
        o = s * math.cos(2 * math.pi * q / n) + u * math.sin(2 * math.pi * q / n); w.rod([c + o * R * 0.30, c + o * R * 0.68 + g * 9, c + o * R + g * 4], R * (1.9 if n == 5 else 1.35) * 2.2 / n, 9, R * 0.36, T, normal=g, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t) - 0.35 * t)


def garden(w):
    r = np.random.default_rng(8)
    for q in range(19):
        a = 2 * math.pi * q / 19 + 0.1; R = 850.0 + 60 * (q % 3); o = np.array([math.cos(a), 0, math.sin(a)]); b = o * R + UP * (500 - 0.16 * R)
        if b[2] > 560:
            continue
        t = b + UP * (90 + 70 * (q % 4)) + o * 10; R2 = np.linalg.norm(t)
        if R2 > 1040:
            t = t - o * (R2 - 1040) * 1.1
        flower(w, t, W.unit(UP * 0.3 + Z * 0.9 - o * 0.5), 74.0 + 12 * (q % 3), (RUBY, W.BLUE, JADE, GOLD)[q % 4], q); w.part = "stalk"; w.rod([b, (b + t) / 2 + X * 8, t - UP * 14], 13, 13, 34, JADE, normal=Z)
        for e in (-1, 1):
            w.plate(b + UP * 42 + X * 30 * e, W.unit(Z + UP * 0.5), W.unit(X * e + UP * 0.6), (22, 7, 54), JADE)
    for k, x in enumerate((-220.0, 0.0, 220.0)):
        flower(w, np.array([x, 560.0 - 0.0006 * x * x, 610.0]), Z - UP * 0.25, 78.0, (W.BLUE, RUBY, W.BLUE)[k], k + 1)


def lodgers(w):
    w.part = "open beak"; c = np.array([640.0, 250.0, 600.0]); g = W.unit(np.array([-0.45, 0.25, 1.0]))
    for k, (x, y) in enumerate(((-52.0, 28.0), (0, 44.0), (50.0, 26.0))):
        p = c + np.array([x, y + 30, 30])
        for e in (-1, 1):
            w.plate(p + np.array([0, 17.0 * e, 26]), W.unit(UP * e + Z * 0.5), W.unit(Z + UP * 0.7 * e), (30, 9, 40), GOLD)
        orb(w, p - UP * 4 - Z * 8, 21, 9, RUBY, 8)
    w.part = "nest of the wren"
    for m in range(4):
        w.ring(c + UP * (22 - 32 * m), UP, 104 - 5 * m * m, 29, 19, 17, JADE if m % 2 else W.BLUE)
    w.part = "wren"; c = np.array([420.0, 420.0, 680.0]); orb(w, c, np.array([44, 36, 34]), 18, RUBY, 10); h = c + np.array([40.0, 26, 10]); orb(w, h, 24, 11, RUBY, 9); w.ring(h + np.array([10.0, 6, 24]), Z, 5, 9, 9, 6, W.BLUE); w.plate(h + np.array([36.0, -6, 0]), Z, W.unit(X - UP * 0.2), (9, 9, 28), GOLD)
    for m in range(3):
        w.plate(c + np.array([-44.0 - 4 * m, 34, 8 * m - 8]), W.unit(X + UP * 0.3), W.unit(UP - X * 0.35), (12, 8, 58), JADE)
    for e in (-1, 1):
        w.rod([c + np.array([8.0 * e, -34, 6]), c + np.array([12.0 * e, -72, 10])], 6, 6, 18, GOLD, normal=Z)
    w.part = "nest of paper"; c = np.array([-650.0, 170.0, 560.0])
    for m in range(8):
        w.ring(c + UP * (110 - 31 * m), UP, (34, 66, 86, 96, 98, 88, 68, 42)[m], 28, 16, 15, (GOLD, W.BLUE, JADE)[m % 3])
    w.ring(c - UP * 128, UP, 18, 15, 14, 8, RUBY); w.part = "wasp"
    for k, (x, y, z) in enumerate(((-500.0, 40.0, 690.0), (-690.0, -40.0, 640.0), (-520.0, 330.0, 700.0))):
        p = np.array([x, y, z])
        for m in range(4):
            w.ring(p + X * (17 * m - 26), X, 14 - 2 * abs(m - 1), 15, 9, 7, GOLD if m % 2 else RUBY)
        for e in (-1, 1):
            w.plate(p + np.array([-6.0, 28, 16 * e]), W.unit(Z + UP * 0.2), W.unit(UP - X * 0.5 * 1), (17, 6, 42), W.BLUE)
    w.part = "snail"; c = np.array([330.0, -430.0, 720.0]); w.rod([c + np.array([t, -52 + 5 * math.sin(t / 25), 0]) for t in np.linspace(-110, 100, 7)], 40, 28, 36, W.BLUE, normal=UP); w.rod([c + np.array([-104.0, -44, 0]), c + np.array([-126.0, 4, 6])], 32, 28, 26, W.BLUE, normal=Z)
    for e in (-1, 1):
        w.rod([c + np.array([-126.0, 10, 10 * e]), c + np.array([-134.0 + 20 * e, 56, 14 * e])], 7, 7, 22, W.BLUE, normal=Z); orb(w, c + np.array([-134.0 + 20 * e, 64, 14 * e]), 8, 5, RUBY, 7)
    w.rod([c + np.array([math.cos(t) * (9 + 6.4 * t), 24 + math.sin(t) * (9 + 6.4 * t), 26 - 1.5 * t]) for t in np.linspace(0.6, 11.6, 34)], 26, 40, 24, GOLD, normal=Z)


def yard(w):
    w.part = "bar of the gate"; c = np.array([-330.0, -400.0, 730.0])
    for q in range(6):
        w.plate(c + np.array([32.0 * q - 80, 10 * math.sin(math.pi * q / 5), 12]), Z, UP, (18, 11, 128 + 24 * math.sin(math.pi * q / 5)), W.BLUE)
    w.part = "little gate"; w.plate(c + UP * 28, Z, X, (15, 11, 206), JADE); w.plate(c - UP * 36, Z, X, (15, 11, 206), JADE)
    for e in (-1, 1):
        w.plate(c + np.array([122.0 * e, 8, 0]), Z, UP, (30, 30, 176), RUBY); orb(w, c + np.array([122.0 * e, 116, 0]), 20, 8, GOLD, 8)
    w.part = "rosette"; c = np.array([660.0, -130.0, 620.0]); g = W.unit(np.array([-0.4, 0.05, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "1ST", c + g * 17, g, u, 7, 11, GOLD); w.plate(c, g, s, (92, 10, 150), W.BLUE)
    for q in range(18):
        o = s * math.cos(2 * math.pi * q / 18) + u * math.sin(2 * math.pi * q / 18); w.plate(c + o * 112 + g * 5 * (-1) ** q, W.unit(g + o * 0.3), o, (35, 9, 42), RUBY)
    for e in (-1, 1):
        w.rod([c + s * 36 * e - u * 132, c + s * 56 * e - u * 250], 46, 9, 40, JADE, normal=g)
    w.part = "watering can"; c = np.array([-640.0, -230.0, 610.0])
    for m in range(3):
        w.ring(c + UP * (42 * m - 42), UP, 68 - 4 * m, 39, 13, 14, JADE)
    w.rod([c + np.array([62.0, -30, 10]), c + np.array([130.0, 30, 20]), c + np.array([160.0, 76, 24])], 20, 20, 30, GOLD, normal=Z); w.ring(c + np.array([170.0, 92, 26]), W.unit(X * 0.7 + UP), 26, 13, 20, 10, GOLD); w.rod([c + np.array([-58.0, -34, 0]), c + np.array([-112.0, 0, 0]), c + np.array([-90.0, 60, 0]), c + np.array([-50.0, 50, 0])], 15, 15, 30, GOLD, normal=Z); w.part = "drop of water"
    for q in range(12):
        t = (q % 4) / 3.0; w.plate(c + np.array([196.0 + 22 * (q // 4) + 34 * t, 104 - 14 * (q // 4) - 90 * t * t, 34]), Z, W.unit(-UP + X * 0.4), (9, 9, 22), W.BLUE)
    w.part = "toadstool with spots"
    for x, y, z, R in ((0.0, -500.0, 700.0, 74), (110.0, -540.0, 660.0, 46)):
        c = np.array([x, y, z]); w.ring(c - UP * 40, UP, R * 0.26, 74, 14, 8, W.BLUE)
        for m, (q, h) in enumerate(((1.0, 0.0), (0.84, 0.36), (0.5, 0.62))):
            for i in range(7 - 2 * m):
                a = 0.4 + 2 * math.pi * i / (7 - 2 * m); o = np.array([math.cos(a), 0, math.sin(a)]); w.ring(c + o * R * q * 1.06 + UP * (h * R + 10), W.unit(o + UP * (0.3 + 0.6 * m)), R * 0.09, 9, R * 0.15, 7, W.BLUE)
            w.ring(c + UP * (h * R + 8), UP, R * q * 0.88, R * 0.34, R * 0.26, 13 - 2 * m, RUBY)
    w.part = "ear with an ear ring"
    for e in (-1, 1):
        c = np.array([590.0 * e, -330.0, 230.0]); g = W.unit(np.array([0.4 * e, 0, 1.0])); w.ring(c, g, 92, 40, 30, 17, GOLD); w.ring(c - g * 6, g, 46, 26, 50, 11, RUBY); w.ring(c - UP * 146 + g * 6, g, 38, 14, 12, 14, W.BLUE)


def build(w):
    bun(w)
    lodgers(w)
    yard(w)
    hat(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pencil through the bun", "hair pin", "stray hair", "coil of hair", "root through the straw", "straw of the hat", "crown of the hat", "ribbon with a bow", "middle of a flower", "petal", "stalk", "open beak", "nest of the wren", "wren", "nest of paper", "wasp", "snail", "bar of the gate", "little gate", "rosette", "watering can", "drop of water", "toadstool with spots", "ear with an ear ring")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Upperiscope", "cytoplasm": ("Crowsdontmind", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
