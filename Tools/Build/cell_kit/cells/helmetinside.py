"""The inside of the helmet of a suit of armour, in a castle, at the end of a school trip."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "helmetinside"
SEED = 5429
NAME = "He Got In All Right"
DESCRIPTION = "There was a rope with a sign on it. He read the sign, because he is a good reader. He went under the rope. It took him four minutes to get in, and it was very nice in here, and he said boo to a lady from Dorking. Then the visor came down. The core is Miss Trimble. She has counted them on the coach and she has made it twenty nine, and she has counted them again. She has come back up the stairs. She has looked in the well, and in the shop, and now she has stopped in front of a knight from 1480, and it has got a pair of trainers on. She has put her face right up to the bars. Neither of them has said anything. Her glasses have come down her nose. There is a spider in here who has been in the family since the Wars of the Roses. He has moved up for the boy. He thinks that he is only the new one. The coach has started its engine."
ORIGIN = {
    "maker": "Miss Trimble",
    "today": "who made it twenty nine",
    "needs": "the inside of a steel helmet with rows of rivets and a ridge along the top, bars across the front with slots between them, a face in glasses pressed up to the bars, little round holes for breathing with an eye at one of them, padding in stitched squares, a chin strap with a buckle, a big feather coming in at the top, a spider in a hammock, a mouse nest of old letters, a sweet in its paper, a chewed pencil, rust, a dent from a battle, a badge with a number, and the light coming in in stripes",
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
def bars(w):
    """The visor: three wide bars bent across the front of her."""
    w.part = "bar of the visor"
    for y, T in ((-330.0, JADE), (-20.0, JADE), (330.0, JADE)):
        for q in range(21):
            a = -1.42 + 0.142 * q; p = np.array([math.sin(a) * 700, y, math.cos(a) * 560 + 60]); d = W.unit(np.array([math.sin(a) * 560, 0, math.cos(a) * 700])); w.plate(p, d, W.unit(np.array([math.cos(a) * 700, 0, -math.sin(a) * 560])), (62, 34, 96), T)
            if q % 3 == 1:
                w.part = "rivet"; w.plate(p + d * 24, d, UP, (24, 18, 24), GOLD); w.part = "bar of the visor"


def teacher(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "glasses of Miss Trimble"
    for e in (-1, 1):
        c = np.array([190.0 * e, 160.0, 478.0]); n = W.unit(np.array([0.22 * e, 0.1, 1.0])); w.ring(c, n, 132, 26, 24, 30, RUBY); w.part = "eye of Miss Trimble"; w.ring(c - n * 10, n, 88, 24, 34, 22, W.BLUE); w.ring(c - n * 4, n, 50, 26, 32, 15, JADE); w.plate(c, n, UP, (60, 26, 60), RUBY); w.plate(c + n * 18 + np.array([22.0, 24, 0]), n, UP, (22, 9, 22), W.BLUE); w.part = "brow of Miss Trimble"
        for q in range(5):
            d = f((0.40 + 0.09 * (q - 2)) * e, 0.68 + 0.05 * q - 0.02 * q * q * 0.5); w.plate(d * 512, d, W.unit(np.cross(UP, d) * e + UP * 0.25), (26, 26, 46), RUBY)
        w.part = "glasses of Miss Trimble"
    w.plate(np.array([0, 168.0, 505.0]), Z, X, (22, 24, 84), RUBY); w.part = "nose of Miss Trimble"; w.plate(np.array([0, 20.0, 520.0]), W.unit(Z + UP * 0.2), UP, (76, 60, 130), GOLD); w.part = "mouth of Miss Trimble"
    for q in range(9):
        a = -0.28 + 0.07 * q; d = f(a, -0.42 + 0.35 * a * a); w.plate(d * 508, d, X, (36, 26, 34), RUBY)
    w.part = "face of Miss Trimble"; N = 540
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[1] > 0.62 - 0.2 * abs(d[0]) or d[2] < 0.15
        w.plate(d * (494 if hair else 484), d, W.unit(np.cross(d, UP) + 0.01 * X) if not hair else W.unit(UP - d * d[1] + 0.01 * Z), (54, 18 if hair else 15, 58), W.BLUE if hair else GOLD)
    w.part = "bun of Miss Trimble"; orb(w, np.array([0, 620.0, -40.0]), 120, 60, W.BLUE, 16); w.rod([np.array([-160.0, 660.0, 10.0]), np.array([160.0, 590.0, 60.0])], 14, 14, 60, RUBY, normal=Z)


def helmet(w):
    w.part = "steel of the helmet"
    for k in range(8):
        z = 640.0 - 122 * k; n = 26
        for q in range(n):
            b = -0.75 + (math.pi + 1.5) * (q + 0.5) / n; o = np.array([math.cos(b), math.sin(b), 0]); R = 900 - 0.00014 * (z - 200) ** 2; p = o * R + Z * z
            if np.linalg.norm(p) > 1118 or 11 <= q <= 14:
                continue
            w.plate(p, o, Z, (2 * math.pi * R * (math.pi + 1.5) / (2 * math.pi) / n - 4, 24, 118), JADE if k % 4 == 0 else W.BLUE if (q + k) % 7 else RUBY)
        if k % 2 == 0:
            w.part = "rivet"
            for q in range(n):
                b = -0.75 + (math.pi + 1.5) * (q + 0.5) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 872 + Z * (z + 48)
                if np.linalg.norm(p) < 1115 and not 11 <= q <= 14:
                    w.plate(p, o, Z, (26, 22, 26), GOLD)
            w.part = "steel of the helmet"
    w.part = "ridge along the top"
    for k in range(9):
        for e in (-1, 1):
            p = np.array([76.0 * e, 915.0 - 0.0002 * (640 - 110 * k) ** 2, 640.0 - 110 * k])
            if np.linalg.norm(p) < 1128:
                w.plate(p, W.unit(UP * 0.7 - X * 0.7 * e), Z, (150, 26, 106), GOLD if k % 2 else RUBY)
    w.part = "hole for breathing"
    for e in (-1, 1):
        for x in range(4):
            for y in range(4):
                b = -0.42 + 0.15 * y; o = np.array([math.cos(b) * e, math.sin(b), 0]); w.ring(o * 860 + Z * (600.0 - 110 * x), o, 30, 18, 15, 10, GOLD)
    w.part = "padding"
    for e in (-1, 1):
        for x in range(3):
            for y in range(3):
                b = 0.32 + 0.20 * y; o = np.array([math.cos(b) * e, math.sin(b), 0]); w.plate(o * 846 + Z * (560.0 - 150 * x), o, Z, (150, 40, 136), RUBY if (x + y) % 2 else GOLD); w.plate(o * 818 + Z * (560.0 - 150 * x), o, W.unit(Z + UP * o[0]), (20, 14, 20), W.BLUE)


def tenants(w):
    r = np.random.default_rng(1480); w.part = "light in stripes"
    for y in (165.0, -175.0):
        for q in range(7):
            x = -540 + 180.0 * q; w.plate(np.array([x, y - 60 - 30 * (q % 2), 790.0 - 0.00035 * x * x]), W.unit(UP + Z * 0.4), X, (13, 9, 160), W.BLUE)
    w.part = "chin strap with a buckle"; P = [np.array([-700.0, -330.0, 520.0]), np.array([-450.0, -560.0, 640.0]), np.array([0, -650.0, 700.0]), np.array([450.0, -560.0, 640.0]), np.array([700.0, -330.0, 520.0])]; P = W.resample(np.array(P), 74.0)
    for i in range(len(P) - 1):
        g = P[i + 1] - P[i]; w.plate((P[i] + P[i + 1]) / 2, W.unit(np.cross(W.unit(g), W.unit(Z - UP * 0.5))) * -1, g, (88, 22, np.linalg.norm(g) - 3), RUBY)
    c = np.array([-250.0, -610.0, 760.0]); f = W.unit(UP + Z)
    for q in range(4):
        n = (X, W.unit(Z - UP), -X, -W.unit(Z - UP))[q]; w.plate(c + n * (76 if q % 2 == 0 else 62), f, np.cross(f, n), (24, 24, 130 if q % 2 == 0 else 176), GOLD)
    w.plate(c, f, X, (18, 18, 120), GOLD); w.part = "spider in a hammock"; c = np.array([540.0, 520.0, 560.0]); w.rod([np.array([680.0, 560.0, 520.0]), c - UP * 60 + X * 60, c - UP * 74, c - UP * 60 - X * 80, np.array([360.0, 640.0, 560.0])], 46, 9, 40, W.BLUE, normal=UP); orb(w, c - UP * 14, np.array([44, 34, 36]), 24, RUBY, 11); orb(w, c + np.array([-50.0, 4, 14]), 26, 14, RUBY, 9)
    for e in (-1, 1):
        for m in range(4):
            w.rod([c + np.array([-20.0 + 16 * m, 0, 20 * e]), c + np.array([-46.0 + 34 * m, 52, 38 * e]), c + np.array([-60.0 + 46 * m, 6, 56 * e])], 7, 7, 28, RUBY, normal=Z)
    w.part = "nest of old letters"; c = np.array([500.0, -560.0, 700.0])
    for q in range(16):
        a = 2 * math.pi * q / 16; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + o * 100 - UP * (30 - 14 * (q % 2)), W.unit(o + UP * 0.7), W.unit(np.array([-o[2], 0.2 * (-1) ** q, o[0]])), (62, 8, 88), W.BLUE if q % 2 else GOLD)
    orb(w, c + UP * 10, np.array([54, 44, 48]), 28, JADE, 12)
    for e in (-1, 1):
        w.ring(c + np.array([24.0 * e, 62, 30]), Z, 15, 10, 15, 9, RUBY)
    w.part = "sweet in its paper"; c = np.array([190.0, -560.0, 830.0]); w.plate(c, W.unit(UP + Z), X, (44, 40, 62), RUBY)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + X * 58 * e, W.unit(UP + Z), W.unit(X * e + 0.5 * (q - 1) * W.unit(Z - UP)), (12, 8, 46), W.BLUE)
    w.part = "feather at the top"; c = np.array([-230.0, 780.0, 420.0]); g = W.unit(np.array([-0.5, -0.8, 0.7])); s = W.unit(np.cross(Z, g))
    for m in range(9):
        for e in (-1, 1):
            w.plate(c + g * (24 * m) + s * 32 * e, W.unit(Z + UP * 0.2), W.unit(s * e + g * 0.6), (21, 8, 66 - 4 * abs(m - 4)), RUBY if m % 2 else GOLD)
    w.rod([c - g * 30, c + g * 250], 10, 10, 50, W.BLUE, normal=Z); w.part = "eye at a hole"; c = np.array([-800.0, -60.0, 430.0]); f = W.unit(np.array([0.9, 0.05, 0.75])); w.ring(c, f, 62, 24, 24, 16, W.BLUE); w.ring(c + f * 6, f, 36, 24, 24, 11, JADE); w.plate(c + f * 8, f, UP, (38, 22, 38), RUBY); w.part = "badge with a number"; c = np.array([-470.0, 430.0, 650.0]); f = W.unit(np.array([0.3, -0.2, 1.0])); w.ring(c, f, 62, 16, 22, 18, RUBY); w.ring(c, f, 28, 14, 46, 9, W.BLUE); write_(w, "30", c + f * 14, f, UP, 9.5, 8, RUBY); w.part = "chewed pencil"; w.rod([np.array([-560.0, -480.0, 760.0]), np.array([-420.0, -390.0, 800.0])], 24, 24, 42, lambda k, n: GOLD if k else RUBY, normal=Z)


def build(w):
    bars(w)
    teacher(w)
    tenants(w)
    helmet(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bar of the visor", "rivet", "glasses of Miss Trimble", "eye of Miss Trimble", "brow of Miss Trimble", "nose of Miss Trimble", "mouth of Miss Trimble", "face of Miss Trimble", "bun of Miss Trimble", "steel of the helmet", "ridge along the top", "hole for breathing", "padding", "light in stripes", "chin strap with a buckle", "spider in a hammock", "nest of old letters", "sweet in its paper", "feather at the top", "eye at a hole", "badge with a number", "chewed pencil")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Jousting", "cytoplasm": ("Pencil", "layers"), "sky": "Nave"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Scarab", "element": "Space", "count": 2},
]
HIVES = []
