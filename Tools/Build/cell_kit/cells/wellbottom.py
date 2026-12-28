"""The bottom of a very old well, looking up, with a bucket on its way down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "wellbottom"
SEED = 5414
NAME = "Somebody Has Dropped the Bucket"
DESCRIPTION = "There is a frog who lives here. He thinks that the sky is about as big as a plate, and that it is round, and that twice a day somebody lowers it a bucket. That is how he has always understood it. The core is the bucket. It is not being lowered. The rope is coming down after it in loops, all of it, and the handle at the top is going round by itself so fast that you can not see it. There are three faces round the edge of the sky. One of them has got his hand over his mouth, and that will be the one. There are ferns between the stones, and rungs that stop half way. There are pennies down here with four kings on them, and a boot, and a wedding ring from 1911 that a lady has still not said anything about. A goldfish was let go down here by a kind boy. He is as long as your arm now. He has seen it. He is not in the way. The frog has not worked out yet that he is."
ORIGIN = {
    "maker": "the one with his hand up",
    "today": "sorry",
    "needs": "a bucket coming down at you with its hoops and its handle, a shaft of round courses of stones with some gone, ferns and moss, iron rungs, rope coming down in loops, three faces looking over the edge, the beam and the handle going round, a frog from behind with his hands on his head, a goldfish as long as your arm, water with rings in it, pennies, a boot, a wedding ring, a snail going up, drops, and light from the top",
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
A = W.unit(np.array([0.30, -0.34, 1.0])); S1 = W.unit(np.cross(UP, A)); S2 = np.cross(A, S1)


def bucket(w):
    """It comes down bottom first, a little on one side."""
    w.part = "hoop of the bucket"
    for t in (-230.0, 210.0):
        w.ring(A * t, A, 512 - 0.06 * t, 58, 28, 40, RUBY)
    w.part = "bottom of the bucket"
    for m in range(-5, 6):
        x = 82.0 * m; half = math.sqrt(max(1.0, 455 ** 2 - x * x)); n = max(2, int(half * 2 / 130))
        for k in range(n):
            y = -half + 2 * half * (k + 0.5) / n; w.plate(A * 442 + S1 * x + S2 * y, A, S2, (78, 26, 2 * half / n - 5), GOLD if (m + 6) % 3 else W.BLUE)
    w.ring(A * 456, A, 468, 42, 24, 38, RUBY); w.part = "stave of the bucket"
    for q in range(28):
        a = 2 * math.pi * q / 28; o = S1 * math.cos(a) + S2 * math.sin(a)
        for t, L in ((-330.0, 120), (-105.0, 176), (95.0, 160), (320.0, 150)):
            w.plate(A * t + o * (488 - 0.06 * t), o, A, (104, 28, L), GOLD if q % 4 else W.BLUE)
    w.part = "handle of the bucket"; w.rod([A * (-300 - 330 * math.sin(t)) + S1 * 535 * math.cos(t) - S2 * 60 * math.sin(t) for t in np.linspace(0, math.pi, 17)], 24, 24, 80, W.BLUE, normal=S2); w.part = "drop"; r = np.random.default_rng(41)
    for q in range(34):
        a = 2.4 * q; o = S1 * math.cos(a) + S2 * math.sin(a); p = o * r.uniform(570, 690) + A * r.uniform(-60, 420); w.plate(p, Z, W.unit(o + Z), (15, 13, 44), W.BLUE)


def shaft(w):
    w.part = "stone of the well"; r = np.random.default_rng(77)
    for k in range(5):
        z = 690.0 - 118 * k; n = 26 + (k % 2)
        for q in range(n):
            b = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); R = 868 + r.uniform(-16, 16); p = o * R + Z * z; g = r.random()
            if g < 0.05 or o[1] < -0.72 and z > 300:
                continue
            w.plate(p, W.unit(o + 0.07 * r.normal(size=3)), Z, (2 * math.pi * R / n - 8 - 14 * r.random(), 54, 108), RUBY if g > 0.80 else JADE if (k // 2 + (g > 0.7)) % 2 else W.BLUE)
    w.part = "rung"
    for m in range(5):
        z = 640.0 - 150 * m; b = 0.42; o = np.array([math.cos(b), math.sin(b), 0]); s = np.array([-math.sin(b), math.cos(b), 0]); w.rod([o * 835 + s * 84 + Z * z, o * 760 + s * 84 + Z * z, o * 760 - s * 84 + Z * z, o * 835 - s * 84 + Z * z], 20, 20, 56, GOLD, normal=Z)
    w.part = "fern between the stones"
    for q in range(17):
        b = 0.75 + 0.36 * q; z = (560.0, 330.0, 100.0)[q % 3]; o = np.array([math.cos(b), math.sin(b), 0]); s = np.array([-math.sin(b), math.cos(b), 0])
        if o[1] < -0.7:
            continue
        for e in (-1, 0, 1):
            g = W.unit(-o * 0.7 + Z * 0.7 + s * 0.7 * e); c = o * 830 + Z * z
            for m in range(5):
                p = c + g * (24 + 28 * m) - UP * 4 * m * m; u = W.unit(np.cross(g, Z + 0.1 * UP))
                for h in (-1, 1):
                    w.plate(p + u * 17 * h, W.unit(np.cross(u, g) + 0.01 * Z), W.unit(u * h + g * 0.4), (15, 6, 36 - 5 * m), JADE)
    w.part = "snail going up"; b = 2.55; o = np.array([math.cos(b), math.sin(b), 0]); c = o * 800 + Z * 520; s = np.array([-math.sin(b), math.cos(b), 0])
    for m, R in enumerate((58.0, 38.0, 19.0)):
        w.ring(c - o * (12 + 10 * m), W.unit(-o + Z * 0.8), R, 26, 21, max(7, int(R / 4)), GOLD if m % 2 == 0 else RUBY)
    w.rod([c + s * 90 - Z * 10, c - s * 20 + Z * 34, c - s * 110 + Z * 20], 34, 22, 40, W.BLUE, normal=-o)
    for e in (-1, 1):
        w.rod([c - s * 104 + Z * 20, c - s * 140 - o * 40 + Z * (20 + 24 * e)], 9, 9, 26, W.BLUE, normal=Z)


def top(w):
    """Three faces round the edge of the sky, the beam, the handle and all of the rope."""
    for i, b in enumerate((0.80, 1.72, 2.75)):
        o = np.array([math.cos(b), math.sin(b), 0]); c = o * 770 + Z * 215; f = W.unit(Z - o * 0.25); u = -o; s = np.cross(u, f); s = W.unit(s); u = np.cross(f, s); T = (GOLD, W.BLUE, GOLD)[i]; w.part = "face looking over"
        for e in (-1, 1):
            w.ring(c + s * 42 * e + u * 14 + f * 104, f, 28, 17, 18, 13, JADE); w.plate(c + s * 42 * e + u * 14 + f * 110, f, u, (23, 16, 23), RUBY); w.plate(c + s * 44 * e + u * 68 + f * 100, f, W.unit(s - u * 0.4 * e), (17, 16, 52), RUBY)
        if i != 1:
            w.ring(c - u * 54 + f * 98, f, 25, 18, 18, 12, RUBY)
        else:
            for q in range(4):
                w.plate(c - u * (38 + 24 * q) + f * 128 + s * 6, f, s, (21, 24, 104), GOLD)
            w.rod([c - u * 80 + f * 110 + s * 60, c - u * 170 + s * 150 + f * 30], 48, 40, 50, RUBY, normal=f)
        orb(w, c, np.array([102, 112, 100]), 72, T, 13); w.part = "hair, hat or scarf"
        for m in range(3):
            w.ring(c + u * (66 + 26 * m) - f * 8, W.unit(u - f * 0.3), 100 - 24 * m, 27, 21, 16, (RUBY, JADE, RUBY)[i])
        w.part = "hand on the edge"
        for e in ((-1, 1) if i != 1 else (-1,)):
            for q in range(3):
                w.plate(o * 812 + s * (150 * e + 25 * (q - 1)) + Z * 235, -o, Z, (22, 26, 70), T)
    w.part = "beam and the handle going round"; w.rod([np.array([-760.0, -330.0, -420.0]), np.array([760.0, 520.0, -420.0])], 70, 66, 110, RUBY, normal=Z)
    for m in range(3):
        w.ring(np.array([-790.0, -345.0, -330.0 + 26 * m]), W.unit(np.array([0.88, 0.48, 0.5])), 72 + 40 * m, 9, 13, 20 + 8 * m, W.BLUE)
    w.part = "rope coming down in loops"
    for q in range(3):
        t = np.linspace(0, 1, 60); w.rod([np.array([math.cos(7.5 * math.pi * k + 2.1 * q) * (600 + 26 * math.sin(5 * k + q)), math.sin(7.5 * math.pi * k + 2.1 * q) * (600 + 24 * math.sin(4 * k)), -40 + 300 * k]) for k in t[8 * q::1] if k < 0.36 + 0.33 * q and k >= 0.33 * q], 24, 22, 58, GOLD, normal=Z)


def bottom(w):
    w.part = "frog with his hands on his head"; c = np.array([0, -575.0, 720.0]); orb(w, c, np.array([124, 104, 92]), 84, JADE, 15); h = c + np.array([0, 122.0, -22]); orb(w, h, np.array([106, 66, 78]), 54, JADE, 14)
    for e in (-1, 1):
        orb(w, h + np.array([62.0 * e, 62, -4]), 35, 20, GOLD, 11); w.rod([c + np.array([92.0 * e, 56, 0]), c + np.array([172.0 * e, 110, 10]), c + np.array([120.0 * e, 210, 14]), c + np.array([52.0 * e, 208, 24])], 34, 30, 40, JADE, normal=Z); w.rod([c + np.array([84.0 * e, -60, 30]), c + np.array([190.0 * e, 0, 20]), c + np.array([176.0 * e, -90, 50]), c + np.array([240.0 * e, -100, 80])], 44, 34, 44, JADE, normal=Z)
        for q in range(3):
            w.plate(c + np.array([(34.0 - 20 * q) * e, 214 + 6 * q, 44]), Z, W.unit(-X * e + UP * 0.3 * (q - 1)), (13, 12, 38), W.BLUE)
    for q in range(5):
        w.plate(c + np.array([50 * math.cos(2.4 * q), 40 * math.sin(2.4 * q), 96.0]), Z, UP, (26, 9, 26), RUBY)
    w.part = "water with rings in it"
    for m in range(9):
        R = 160 + 70 * m; n = max(8, int(R / 13)); A = W.unit(UP + Z * 0.30); u = W.unit(Z - A * A[2])
        for q in range(n):
            a = 2 * math.pi * q / n; o = X * math.cos(a) + u * math.sin(a); p = np.array([0, -745.0, 520.0]) + o * R
            if np.linalg.norm(p) < 1115:
                w.plate(p, A, o, (2 * math.pi * R / n - 5, 11, 57), RUBY if m % 3 == 1 else W.BLUE)
    w.part = "goldfish as long as your arm"; c = np.array([-460.0, -560.0, 690.0]); g = W.unit(np.array([1.0, 0.12, 0.1]))
    for m in range(8):
        R = (30, 52, 64, 66, 58, 44, 28, 17)[m]; w.ring(c + g * 41 * (3.5 - m), g, R, 39, 18, max(8, int(R / 4.2)), GOLD)
    for e in (-1, 1):
        w.plate(c - g * 215 + UP * 44 * e, Z, W.unit(-g + UP * 0.8 * e), (60, 12, 122), RUBY)
    w.plate(c + UP * 88 - g * 10, Z, W.unit(g - UP * 0.2), (52, 11, 132), RUBY); w.ring(c + g * 118 + UP * 16 + Z * 52, W.unit(Z + g * 0.4), 14, 11, 13, 9, W.BLUE); w.plate(c + g * 118 + UP * 16 + Z * 58, W.unit(Z + g * 0.4), UP, (13, 9, 13), RUBY); w.part = "penny"
    for q in range(16):
        a = 2.4 * q; p = np.array([420 + 260 * math.sqrt(q / 16) * math.cos(a), -590.0 + 40 * math.sin(3 * q), 640 + 170 * math.sqrt(q / 16) * math.sin(a)]); n = W.unit(np.array([0.3 * math.cos(q), 0.8, 0.6 + 0.3 * math.sin(q)])); w.ring(p, n, 21, 8, 24, 8, GOLD)
    w.part = "one boot"; c = np.array([560.0, -500.0, 610.0])
    for m in range(4):
        w.ring(c + UP * 42 * m, UP, 48 + 3 * m, 39, 15, 12, RUBY)
    w.plate(c + np.array([-54.0, -34, 14]), UP, W.unit(X - Z * 0.2), (74, 52, 150), RUBY); w.plate(c + np.array([-54.0, -66, 14]), UP, W.unit(X - Z * 0.2), (80, 12, 158), W.BLUE); w.part = "wedding ring"; w.ring(np.array([270.0, -560.0, 800.0]), W.unit(np.array([-0.3, 0.4, 1.0])), 44, 17, 13, 20, GOLD); w.plate(np.array([270.0, -508.0, 812.0]), W.unit(UP + X), Z, (20, 20, 20), W.BLUE)


def build(w):
    bucket(w)
    bottom(w)
    top(w)
    shaft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hoop of the bucket", "bottom of the bucket", "stave of the bucket", "handle of the bucket", "drop", "stone of the well", "rung", "fern between the stones", "snail going up", "face looking over", "hair, hat or scarf", "hand on the edge", "beam and the handle going round", "rope coming down in loops", "frog with his hands on his head", "water with rings in it", "goldfish as long as your arm", "penny", "one boot", "wedding ring")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Somebodythere", "cytoplasm": ("Coin", "rings"), "sky": "Well"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Liverwort", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "TreeFrog", "element": "Mass", "count": 4},
    {"species": "Triturus", "element": "Time", "count": 2},
    {"species": "Caddis", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
