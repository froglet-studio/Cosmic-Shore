"""The inside of the best man's trouser pocket, at the front of the church, at three o'clock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "definitelygotit"
SEED = 5466
NAME = "He Has Definitely Got It"
DESCRIPTION = "He had it this morning. He had it in the car. He took it out to look at it, and he put it back, and he checked, and he took it out to see that it had gone back. The core is a humbug. It has been in here since the last wedding. It has got fluff on it, and a bus ticket, and half a tooth pick. The vicar has asked for the ring. There is a hand coming down now. It has got the keys. It has got the keys again. It has got a conker. The organist has started something that she can make last. There is a hole in the corner, and it was a small hole this morning. The ring is in his left shoe. It has been there since the second hymn. He thought that it was a stone, and he has been very brave about it."
ORIGIN = {
    "maker": "the vicar",
    "today": "who has asked for the ring",
    "needs": "a big striped sweet with fluff and a ticket stuck to it, a pocket of cloth in a check with a seam and crossed threads that goes away to a corner, a hole in it with threads round the edge and a gold ring gone half way through, a hand coming in with four fingers and a cuff with a link, a bunch of keys on a hoop, a conker on a string, a folded speech with crossings out, coins, a handkerchief with an initial, a comb with teeth gone, a pen that has leaked, a flower for a button hole, a match box, a rubber band, confetti, and a money spider for luck",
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
def humbug(w):
    A = W.unit(np.array([0.35, 0.85, 0.30])); B = W.unit(np.cross(A, Z)); C = np.cross(A, B); r = np.random.default_rng(3); w.part = "bus ticket"; d = W.unit(np.array([-0.42, 0.10, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); g = W.unit(u + s * 0.4); h = np.cross(d, g); w.plate(d * 556, d, g, (110, 9, 210), W.BLUE)
    for q in range(3):
        w.plate(d * 565 + g * (56 - 44 * q), d, h, (10, 8, 74 - 16 * q), JADE)
    w.ring(d * 565 - g * 74, d, 13, 8, 9, 8, JADE); w.part = "fluff"
    for i in range(150):
        d = W.unit(r.normal(size=3)); t = W.unit(np.cross(d, r.normal(size=3))); c = d * r.uniform(526, 566)
        if d[2] > -0.3 and np.dot(d, W.unit(np.array([-0.42, 0.10, 0.90]))) < 0.94:
            w.plate(c, d, W.unit(t + d * r.uniform(-0.2, 0.7)), (6, 6, r.uniform(46, 100)), W.BLUE)
    w.part = "stripe of the sweet"; n = 40; K = 17
    for k in range(K):
        b = -1.44 + 2.88 * k / (K - 1); m = max(6, int(n * math.cos(b)))
        for q in range(m):
            a = 2 * math.pi * q / m; aa = a + 0.55 * b; d = A * math.sin(b) + (B * math.cos(aa) + C * math.sin(aa)) * math.cos(b); t = -B * math.sin(aa) + C * math.cos(aa); T = int(8 * ((a / (2 * math.pi)) % 1)) % 2; w.plate(d * (498 + 9 * T), d, W.unit(np.cross(d, t) + t * 0.45), (2 * math.pi * 500 * math.cos(b) / m - 8, 20, 86), RUBY if T else GOLD)
    w.part = "tooth pick"; w.rod([np.array([120.0, -430.0, 440.0]), np.array([330.0, -250.0, 520.0]), np.array([420.0, -160.0, 540.0])], 13, 13, 40, JADE, normal=Z)


def pocket(w):
    """A flat bag held open: wide at the top, and it goes away to a corner."""
    C = lambda t: np.array([240.0 * t * t, -150.0 * t * t, 690.0 - 1380.0 * t]); K = 13; n = 36
    for k in range(K):
        a, b = C(k / K), C((k + 1.0) / K); g = W.unit(b - a); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); m = (a + b) / 2; L = np.linalg.norm(b - a); q0 = 1 - 0.03 * k; rx, ry = 860 * q0, 700 * q0
        for q in range(n):
            t = 2 * math.pi * (q + 0.5) / n; w1 = 1 + 0.035 * math.sin(4 * t + 0.6 * k); o = s * math.cos(t) * rx * w1 + u * math.sin(t) * ry * w1; T = W.unit(-s * math.sin(t) * rx + u * math.cos(t) * ry); N = W.unit(np.cross(T, g)); N = N if np.dot(N, o) > 0 else -N; p = m + o; D = 2 * math.pi * 785 * q0 / n
            if not 650 < np.linalg.norm(p) < 1095:
                continue
            if q in (24, 25, 26) and k in (3, 4):
                continue
            w.part = "check of the pocket"
            if q % 3 == 0:
                w.plate(p, N, g, (26, 15, L - 6), GOLD)
            elif k % 3 == 0:
                w.plate(p, N, T, (26, 13, D - 8), RUBY)
            elif (q // 3 + k // 3) % 2:
                w.plate(p, N, g, (D - 14, 10, L - 16), JADE)
    w.part = "crossed thread of the seam"
    for k in range(24):
        t = k / 24.0; p = C(t) + np.array([0, 690.0 * (1 - 0.39 * t), 0])
        if np.linalg.norm(p) < 1090:
            for e in (-1, 1):
                w.plate(p - UP * (9 + 8 * e), UP, W.unit(Z + X * 0.9 * e), (8, 7, 66), W.BLUE)
    w.part = "edge of the pocket"; n = 44
    for q in range(n):
        t = 2 * math.pi * (q + 0.5) / n; p = np.array([math.cos(t) * 890, math.sin(t) * 735, 610.0]);
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(np.array([math.cos(t), math.sin(t), 0.5])), np.array([-math.sin(t) * 890, math.cos(t) * 735, 0]), (56, 30, 2 * math.pi * 815 / n - 6), GOLD if q % 2 else W.BLUE)


def ring_(w):
    c = np.array([-330.0, -640.0, 330.0]); c = np.array([-200.0, -600.0, 690.0]); g = W.unit(np.array([0.15, 0.55, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "gold ring"; w.ring(c + u * 46, W.unit(np.array([0.5, 0.1, 1.0])), 74, 30, 17, 22, GOLD); w.part = "hole with threads round it"
    for q in range(26):
        a = 2 * math.pi * q / 26; o = X * math.cos(a) + Z * math.sin(a) * 0.62 + UP * 0.0; w.plate(c - UP * 40 + o * 122, W.unit(UP + o * 0.3), W.unit(o + UP * 0.35 * math.sin(5 * a)), (9, 8, 64 + 18 * (q % 3)), RUBY if q % 2 else W.BLUE)


def hand_(w):
    w.part = "hand feeling about"; c = np.array([430.0, 560.0, 620.0]); g = W.unit(np.array([-0.55, -0.85, 0.10])); s = W.unit(np.cross(g, Z)); u = np.cross(s, g)
    for q in range(3):
        w.plate(c + s * (52 * q - 52), u, g, (50, 52, 130), GOLD)
    for q in range(4):
        b = c + g * 70 + s * (39 * q - 58); L = (112, 140, 132, 96)[q]; h = W.unit(g + s * 0.14 * (q - 1.5)); w.rod([b, b + h * L * 0.5 + u * 8, b + h * L - u * 26], 34, 32, 34, GOLD, normal=u); w.part = "finger nail"; w.plate(b + h * (L - 6) + u * 2, u, h, (22, 9, 30), W.BLUE); w.part = "hand feeling about"
    w.rod([c - s * 82 - g * 20, c - s * 140 + g * 34, c - s * 150 + g * 90], 37, 35, 34, GOLD, normal=u); w.part = "cuff with a link"
    for m in range(4):
        w.ring(c - g * (92 + 40 * m), g, 88 + 5 * m, 37, 15, 17, W.BLUE if m < 2 else RUBY)
    w.ring(c - g * 104 + u * 112, u, 15, 14, 13, 7, GOLD)


def rubbish(w):
    r = np.random.default_rng(30); w.part = "bunch of keys"; c = np.array([-560.0, 330.0, 620.0]); w.ring(c, Z, 72, 13, 12, 20, W.BLUE)
    for q in range(4):
        a = -2.5 + 0.55 * q; o = np.array([math.cos(a), math.sin(a), 0.1 * (q - 1.5)]); o = W.unit(o); k = c + o * 112; T = GOLD if q % 2 else JADE; t = np.array([-o[1], o[0], 0]); w.ring(k, Z, 24, 12, 13, 10, T); w.plate(k + o * 84, Z, o, (14, 12, 116), T)
        for m in range(3):
            w.plate(k + o * (100 + 18 * m) + t * 16, Z, t, (11, 11, 18 + 7 * (m % 2)), T)
    w.part = "conker on a string"; c = np.array([600.0, 20.0, 640.0]); orb(w, c, 58, 40, RUBY, 14); w.ring(c + W.unit(np.array([-0.4, 0.5, 1.0])) * 58, W.unit(np.array([-0.4, 0.5, 1.0])), 13, 12, 25, 8, W.BLUE); w.rod([c + UP * 60, c + UP * 130 + X * 30, c + UP * 190 - X * 14, c + UP * 250 + X * 20], 9, 9, 34, W.BLUE, normal=Z); w.part = "folded speech"; c = np.array([-600.0, -120.0, 640.0]); f = W.unit(np.array([0.5, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for m in range(3):
        w.plate(c + u * (92 - 92 * m), W.unit(f + u * 0.5 * (-1) ** m), s, (94, 8, 170), W.BLUE)
        for q in range(3):
            w.plate(c + u * (118 - 92 * m - 25 * q) + f * 16, W.unit(f + u * 0.5 * (-1) ** m), s, (6, 6, 136 - 30 * ((q + m) % 2)), JADE if (q + m) % 3 else RUBY)
    w.part = "coin"
    for x, y, z, R, T in ((330.0, -560.0, 720.0, 48, W.BLUE), (430.0, -520.0, 700.0, 38, GOLD), (370.0, -470.0, 740.0, 30, W.BLUE), (-440.0, -480.0, 700.0, 42, GOLD)):
        c = np.array([x, y, z]); g = W.unit(np.array([r.uniform(-0.5, 0.5), 0.6, 1.0])); w.ring(c, g, R, 14, 13, 16, T); w.ring(c, g, R * 0.42, 10, R * 0.62, 10, T)
    w.part = "handkerchief"; c = np.array([560.0, -270.0, 660.0]); f = W.unit(np.array([-0.5, 0.2, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(4):
        for j in range(4):
            w.plate(c + s * (52 * i - 78) + u * (52 * j - 78) + f * 10 * math.sin(i * 1.7 + j), W.unit(f + s * 0.25 * math.cos(i * 1.7 + j)), u, (47, 9, 47), W.BLUE if 0 < i < 3 and 0 < j < 3 else JADE)
    write_(w, "B", c + f * 24, f, u, 9.0, 7, RUBY); w.part = "comb with teeth gone"; c = np.array([-330.0, 590.0, 690.0]); g = W.unit(np.array([1.0, 0.25, 0])); u = np.cross(Z, g); w.plate(c, Z, g, (24, 15, 240), RUBY)
    for q in range(17):
        if q not in (4, 5, 11):
            w.plate(c + g * (14 * q - 112) - u * 38, Z, u, (7, 9, 50), RUBY)
    w.part = "pen that has leaked"; c = np.array([90.0, 660.0, 700.0]); g = W.unit(np.array([1.0, -0.12, 0.1])); w.rod([c - g * 100, c + g * 100], 27, 27, 50, JADE, normal=UP); w.rod([c + g * 100, c + g * 140], 22, 22, 24, GOLD, normal=UP, taper=lambda t: 1 - 0.8 * t); w.part = "ink"
    for q in range(9):
        a = 2.4 * q; w.plate(c + g * 150 + np.array([math.cos(a) * 9 * math.sqrt(q) * 1.4, -20 - 12 * q, 4.0]), Z, UP, (16, 9, 13), JADE)
    w.part = "flower for a button hole"; c = np.array([-690.0, 100.0, 640.0]); c = np.array([-130.0, 610.0, 740.0])
    for m, n in ((0, 5), (1, 8), (2, 10)):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + o * (13 + 15 * m) + Z * (22 - 12 * m), W.unit(o + Z * (0.4 + 0.5 * m)), np.cross(o, Z), (28, 8, 24 + 4 * m), RUBY)
    w.part = "match box"; c = np.array([170.0, -620.0, 740.0]); f = W.unit(np.array([0, 0.5, 1.0])); g = np.cross(X, f); w.plate(c, f, X, (74, 34, 120), GOLD); w.plate(c + f * 20, f, X, (50, 6, 90), RUBY); w.part = "rubber band"; w.ring(np.array([690.0, 330.0, 560.0]), W.unit(np.array([-0.6, 0.3, 1.0])), 44, 12, 8, 14, RUBY); w.part = "confetti"
    for q in range(60):
        a = r.uniform(0, 6.28); R = r.uniform(540, 720); p = np.array([math.cos(a) * R, math.sin(a) * R * 0.85, r.uniform(430, 720)])
        if 650 < np.linalg.norm(p) < 1060:
            w.plate(p, W.unit(r.uniform(-1, 1, 3) + Z), W.unit(r.uniform(-1, 1, 3)), (15, 5, 15), (W.BLUE, RUBY, JADE, GOLD)[q % 4])
    w.part = "money spider"; c = np.array([420.0, 250.0, 760.0]); orb(w, c, 13, 8, RUBY, 8)
    for e in (-1, 1):
        for q in range(4):
            w.rod([c + np.array([9.0 * e, 6 - 5 * q, 0]), c + np.array([30.0 * e, 22 - 12 * q, 4]), c + np.array([42.0 * e, 6 - 16 * q, 0])], 5, 5, 16, RUBY, normal=Z)


def build(w):
    humbug(w)
    ring_(w)
    hand_(w)
    rubbish(w)
    pocket(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bus ticket", "fluff", "stripe of the sweet", "tooth pick", "check of the pocket", "crossed thread of the seam", "edge of the pocket", "gold ring", "hole with threads round it", "hand feeling about", "finger nail", "cuff with a link", "bunch of keys", "conker on a string", "folded speech", "coin", "handkerchief", "comb with teeth gone", "pen that has leaked", "ink", "flower for a button hole", "match box", "rubber band", "confetti", "money spider")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Stitches", "cytoplasm": ("Confetti", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Muguet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
