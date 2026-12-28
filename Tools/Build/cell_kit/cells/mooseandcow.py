"""A field on a hill in Vermont, with a fence round it, in the first week of January 1987."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "mooseandcow"
SEED = 5399
NAME = "He Came Every Day for Seventy-Six Days"
DESCRIPTION = "He walked out of the wood in October, and he looked at all of them, and he liked the third one along. Her name is Jessica. He has not eaten very much. He puts his chin on her back, and he leaves it there. The farmer thought that it would be over by the weekend. Now there is a man selling hot chocolate, and a bus from Boston, and a lady with a very long camera, and on Sundays you can not get your own tractor out of the yard. The children have made a sign with the number of days on it, and they change it before school. The other cows are talking about it. The core is Jessica. She has got hay in her mouth, and she has not given him an answer. She does stand a bit nearer the fence than she used to. In two days his antlers are going to fall off, both of them, and he will look at her, and he will go home, and the snow will be over the gate."
ORIGIN = {
    "maker": "somebody who came out of the wood",
    "today": "every day",
    "needs": "a brown and white cow with long eye lashes and hay in her mouth, a moose with his chin on her head, his two great antlers, the bell under his chin, a tag in her ear, a bell on a strap, a wooden fence with people leaning on it, a sign with 76 on it, a man selling hot chocolate with steam coming up, a camera as long as an arm, a child on somebody's shoulders, a red barn with a white cross on the door, a silo, a tractor that can not get out, two other cows talking, hay in a rack, maple trees with buckets on, a bus, a wood pile, foot prints in the snow, a hen, and snow coming down",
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
def jessica(w):
    N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); blaze = d[2] > 0 and abs(d[0] + 0.05 * math.sin(6 * v)) < 0.17 + 0.20 * max(0, -v + 0.1); patch = math.sin(3.1 * d[0] + 2.2 * d[1] + 1.0) + math.sin(3.7 * d[2] - 2.6 * d[0]) > 0.75 and d[2] < 0.45; w.part = "cow"; g = W.unit(-UP * 0.8 + d * 0.0 + X * 0.25 * d[0]); g = W.unit(g - d * (g @ d)); w.plate(d * 494, W.unit(d + g * 0.2), g, (46, 15, 76), W.BLUE if blaze or patch else GOLD)
    w.part = "nose of the cow"; c = np.array([0, -205.0, 520.0])
    for i in range(96):
        v = 1 - 2 * (i + 0.5) / 96; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)])
        if d[2] > -0.1:
            w.plate(c + d * np.array([205, 118, 104]), W.unit(d / np.array([205, 118, 104])), W.unit(np.cross(d, UP) + 0.01 * X), (47, 15, 47), RUBY)
    w.part = "nostril"
    for e in (-1, 1):
        w.plate(c + np.array([92.0 * e, 34, 116]), W.unit(Z + X * 0.35 * e), W.unit(X * e + UP * 0.5), (30, 13, 56), W.BLUE)
    w.part = "mouth of the cow"
    for q in range(9):
        t = q / 4 - 1; w.plate(c + np.array([150 * t, -66 + 34 * t * t, 104 - 40 * t * t]), W.unit(Z - UP * 0.4 + X * 0.4 * t), W.unit(X + UP * 0.5 * t), (12, 13, 36), W.BLUE)
    w.part = "hay in her mouth"
    for q in range(17):
        t = q / 8 - 1; a = c + np.array([110 * t, -72, 122.0]); b = a + np.array([190.0 * t + 40 * math.sin(5 * q), -40 - 66 * abs(math.sin(3 * q)), 44.0]); w.rod([a, (a + b) / 2 + UP * 16, b], 9, 8, 58, GOLD, normal=Z)
    for e in (-1, 1):
        d = W.unit(np.array([0.50 * e, 0.24, 0.82])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 520; w.part = "eye of the cow"; w.ring(c, d, 82, 19, 26, 20, RUBY); w.ring(c + d * 4, d, 57, 16, 18, 15, JADE); w.plate(c + d * 8, d, u, (52, 15, 58), RUBY); w.plate(c + d * 20 + u * 16 + X * 14, d, u, (18, 9, 20), W.BLUE); w.part = "eye lash"
        for q in range(9):
            b = math.pi * (0.12 + 0.76 * q / 8); o = s * math.cos(b) + u * math.sin(b); w.plate(c + o * 128 + d * 18, W.unit(d - o * 0.3), o, (14, 9, 64), RUBY)
        w.part = "ear of the cow"
        for q in range(6):
            t = q / 5; p = np.array([(470 + 235 * t) * e, 250.0 - 62 * t * t, 120.0]); wide = 118 * math.sin(math.pi * (0.22 + 0.70 * t))
            for m in (-1, 0, 1):
                w.plate(p + UP * wide * 0.58 * m, W.unit(Z + UP * 0.25 * m), X, (wide * 0.56, 18, 43), RUBY if m == 0 and 0 < q < 5 else GOLD)
        w.part = "horn of the cow"; w.rod([np.array([300.0 * e, 425, 90]), np.array([392.0 * e, 500, 110]), np.array([410.0 * e, 600, 150])], 58, 58, 42, W.BLUE, normal=Z, taper=lambda t: 1.0 - 0.6 * t)
    w.part = "tag in her ear"; w.plate(np.array([610.0, 178.0, 146.0]), Z, UP, (54, 11, 64), JADE); w.part = "strap of the bell"
    for q in range(15):
        b = math.pi * (0.10 + 0.80 * q / 14); o = W.unit(np.array([math.cos(b), -0.95, math.sin(b)])); w.plate(o * 522, o, W.unit(np.array([-math.sin(b), 0, math.cos(b)])), (48, 17, 68), RUBY)
    w.part = "bell"; c = np.array([0, -505.0, 480.0])
    for q in range(4):
        w.ring(c - UP * 34 * q, UP, 40 + 14 * q, 31, 14, 14, GOLD)
    orb(w, c - UP * 140, 22, 12, GOLD, 9)


def moose(w):
    """He stands behind her and looks at you, and his long nose comes down on the top of her head."""
    w.part = "moose"; back = [np.array([-1010.0, -40.0, -380.0]), np.array([-820.0, 330.0, -330.0]), np.array([-480.0, 620.0, -170.0]), np.array([-150.0, 740.0, 0.0])]
    for i, p in enumerate(W.resample(np.array(back), 74)):
        r = 225 - 6 * i
        for q in range(16):
            b = math.tau * q / 16; g = W.unit(np.array([0.80, 0.55, 0.32])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); o = s * math.cos(b) + u * math.sin(b); x = p + o * r
            if 545 < np.linalg.norm(x) < 1120:
                w.plate(x, W.unit(o + g * 0.2), g, (math.tau * r / 16 - 6, 18, 70), JADE)
    a = np.array([20.0, 810.0, 290.0]); b = np.array([60.0, 490.0, 425.0]); g = W.unit(b - a); s = W.unit(X - g * g[0]); f = np.cross(s, g); f = f if f[2] > 0 else -f; w.part = "head of the moose"; L = np.linalg.norm(b - a)
    w.part = "nose of the moose"; c = b + g * 60
    for i in range(96):
        v = 1 - 2 * (i + 0.5) / 96; m = math.sqrt(1 - v * v); h = 2.399963 * i; d = s * m * math.cos(h) + UP * v + Z * m * math.sin(h); x = c + s * (d @ s) * 142 + UP * (d @ UP) * 88 + Z * (d @ Z) * 92
        if d[2] > -0.35 and np.linalg.norm(x) > 535:
            w.plate(x, W.unit(d + Z * 0.15), W.unit(np.cross(d, UP) + 0.01 * X), (38, 15, 38), W.BLUE)
    w.part = "head of the moose"
    for k in range(9):
        t = k / 8; p = a + (b - a) * t; r = 128 - 42 * math.sin(math.pi * min(1, t * 1.1)) + 14 * t; n = 14
        for q in range(n):
            h = math.tau * q / n; o = s * math.cos(h) + f * math.sin(h); x = p + o * r
            if np.linalg.norm(x) > 535:
                w.plate(x, o, g, (math.tau * r / n - 5, 18, L / 8 - 5), JADE)
    for k in range(5):
        for m in (-1, 0, 1):
            w.plate(a + (b - a) * (0.50 + 0.115 * k) + f * (128 - 14 * abs(m)) + s * 50 * m, W.unit(f + s * 0.35 * m), g, (46, 13, 34), JADE)
    for e in (-1, 1):
        w.part = "nose of the moose"; w.plate(c + s * 68 * e + UP * 8 + Z * 94, W.unit(Z + s * 0.4 * e), W.unit(UP + s * 0.7 * e), (28, 14, 58), RUBY); w.part = "eye of the moose"; p = a + (b - a) * 0.40 + s * 72 * e + f * 104; n = W.unit(f * 0.9 + s * 0.35 * e); w.ring(p, n, 36, 14, 18, 14, W.BLUE); w.plate(p + n * 10, n, UP, (26, 12, 32), RUBY); w.plate(p + n * 14 + UP * 44, n, W.unit(s + UP * 0.45 * -e), (15, 13, 74), GOLD); w.part = "ear of the moose"
        for q in range(4):
            w.plate(a + s * (156 + 44 * q) * e - UP * (34 + 16 * q) + Z * 20, W.unit(Z + UP * 0.2), W.unit(s * e - UP * 0.35), (74 - 14 * q, 15, 40), JADE)
        w.part = "antler"; root = a + s * 88 * e + UP * 52; w.rod([root, root + np.array([90.0 * e, 26, 20]), root + np.array([190.0 * e, 4, 30])], 56, 46, 50, RUBY, normal=Z); far = np.array([20.0 + 510 * e, 815.0, 270.0]); out = W.unit(X * e - UP * 0.10); up = W.unit(UP + X * 0.10 * e)
        for q in range(7):
            for m in range(4):
                x = far + out * 52 * (q - 3) + up * 50 * (m - 1.5) * (0.55 + 0.45 * math.sin(math.pi * (q + 1) / 8))
                if np.linalg.norm(x) < 1130:
                    w.plate(x, W.unit(Z + UP * 0.25 - X * 0.15 * e), out, (46 * (0.55 + 0.45 * math.sin(math.pi * (q + 1) / 8)), 24, 48), RUBY)
        for q in range(8):
            b2 = 2.0 - 0.42 * q; o = out * math.cos(b2) + up * math.sin(b2); x0 = far + out * 176 * math.cos(b2) + up * 84 * math.sin(b2)
            for m in range(3):
                x = x0 + o * (30 + 38 * m)
                if np.linalg.norm(x) < 1140:
                    w.plate(x, W.unit(Z + UP * 0.2), o, (34 - 8 * m, 20, 35), RUBY)
    w.part = "bell under his chin"; w.rod([np.array([-100.0, 600.0, 300.0]), np.array([-190.0, 545.0, 330.0]), np.array([-245.0, 465.0, 350.0])], 50, 40, 44, JADE, normal=Z, taper=lambda t: 1 - 0.5 * t)


def field(w):
    r = np.random.default_rng(6); w.part = "snow on the field"
    for x in range(-13, 14):
        for z in range(-12, 14):
            p = np.array([72.0 * x, -690.0 + 30 * math.sin(0.35 * x + 0.3 * z) - 60 * (abs(x) > 9), 72.0 * z])
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(UP + X * 0.12 * math.cos(0.35 * x)), Z, (66, 16, 66), W.BLUE)
    w.part = "foot print"
    for q in range(13):
        t = q / 12; p = np.array([-860.0 + 560 * t, -655.0, -250 + 760 * t]) + np.array([26.0, 0, -18]) * (-1) ** q; p[1] = -690 + 30 * math.sin(0.35 * p[0] / 72 + 0.3 * p[2] / 72) + 20
        for e in (-1, 1):
            w.plate(p + np.array([11.0 * e, 0, 0]), UP, W.unit(Z + X * 0.7), (16, 8, 42), JADE)
    w.part = "fence"
    for q in range(12):
        b = math.pi * (0.02 + 0.96 * q / 11); p = np.array([math.cos(b) * 830, -600.0, 120 + math.sin(b) * 560])
        if np.linalg.norm(p) < 1120:
            w.plate(p, W.unit(np.array([math.cos(b), 0, math.sin(b)])), UP, (32, 30, 190), GOLD)
        if q < 11:
            b2 = math.pi * (0.02 + 0.96 * (q + 1) / 11); p2 = np.array([math.cos(b2) * 830, -600.0, 120 + math.sin(b2) * 560])
            for y in (0, 62):
                m = (p + p2) / 2 + UP * y; w.plate(m, W.unit(np.array([m[0], 0, m[2] - 120])), W.unit(p2 - p), (26, 15, np.linalg.norm(p2 - p) - 42), GOLD)
    w.part = "sign with the days on it"; c = np.array([0.0, -560.0, 716.0]); w.plate(c, W.unit(Z + UP * 0.6), X, (124, 13, 210), W.BLUE); w.plate(c - UP * 90, Z, UP, (18, 13, 60), GOLD); w.part = "number of days"; write_(w, "76", c + W.unit(Z + UP * 0.6) * 14, W.unit(Z + UP * 0.6), W.unit(UP - Z * 0.6), 14, 9, RUBY); w.part = "snow coming down"
    for q in range(230):
        d = r.normal(size=3); p = W.unit(d) * r.uniform(610, 1120)
        if p[1] < -560 or (p[2] > 560 and abs(p[0]) < 480 and abs(p[1]) < 420):
            continue
        n = W.unit(r.normal(size=3)); g, _ = W.tangent_pair(n); w.plate(p, n, g, (13, 6, 13), W.BLUE); 


def visitors(w):
    w.part = "people at the fence"
    for x, z, T, H, k in ((-400.0, 640.0, JADE, RUBY, 1.0), (-540.0, 560.0, RUBY, GOLD, 1.12), (330.0, 660.0, RUBY, JADE, 1.05), (480.0, 600.0, JADE, GOLD, 0.8), (650.0, 520.0, GOLD, RUBY, 1.15)):
        folk(w, np.array([x, -655.0, z]), W.unit(np.array([-x, 0, -z + 500])), T, k, H)
    w.part = "child on the shoulders"; folk(w, np.array([-540.0, -505.0, 555.0]), W.unit(np.array([1.0, 0, -0.3])), GOLD, 0.62, JADE); w.part = "very long camera"; c = np.array([330.0, -540.0, 600.0]); g = W.unit(np.array([-0.35, 0.45, -0.55])); w.plate(c, g, UP, (46, 36, 40), W.BLUE)
    for q in range(5):
        w.ring(c + g * (28 + 25 * q), g, 19 + 3 * q, 22, 9, 9, GOLD if q == 4 else RUBY)
    w.part = "man selling hot chocolate"; c = np.array([740.0, -560.0, 330.0]); pan(w, c, W.unit(Z - X * 0.5), W.unit(X + Z * 0.5), 210, 110, RUBY, 52); w.plate(c + UP * 62 + Z * 20, UP, W.unit(X + Z * 0.5), (92, 14, 236), W.BLUE)
    for q in range(7):
        w.plate(c + UP * 238 + W.unit(X + Z * 0.5) * (36 * q - 108) + Z * 34, W.unit(UP + Z * 0.8), W.unit(Z - UP * 0.7), (32, 11, 104), (GOLD, W.BLUE)[q % 2])
    for e in (-1, 1):
        w.plate(c + UP * 150 + W.unit(X + Z * 0.5) * 112 * e, Z, UP, (13, 13, 160), GOLD)
    folk(w, c + np.array([20.0, -90, -60]), Z, JADE, 1.35, W.BLUE); w.part = "hot chocolate"
    for q in range(3):
        p = c + UP * 86 + W.unit(X + Z * 0.5) * (58 * q - 58) + Z * 34; w.ring(p, UP, 15, 30, 9, 8, GOLD); w.rod([p + UP * 26, p + UP * 58 + X * 12, p + UP * 92 - X * 8], 8, 7, 24, W.BLUE, normal=Z)


def yard(w):
    w.part = "red barn"; c = np.array([870.0, -90.0, -130.0]); n = W.unit(np.array([-0.55, 0, 1.0])); s = W.unit(np.cross(UP, n)); pan(w, c, n, s, 330, 260, RUBY, 62)
    for q in range(5):
        t = q - 2; w.plate(c + UP * (176 - 42 * abs(t)) + s * 62 * t, n, UP, (58, 16, 92 - 20 * abs(t)), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 200 + s * 98 * e + n * 24, W.unit(UP * 1.0 + s * 0.75 * e), n, (238, 15, 100), W.BLUE); w.plate(c - UP * 40 + n * 22, n, W.unit(UP + s * 0.85 * e), (13, 10 - 3 * (e > 0), 190), W.BLUE)
    w.ring(c + UP * 110 + n * 22, n, 32, 13, 13, 12, GOLD); w.part = "silo"; k = np.array([700.0, 70.0, -430.0])
    for q in range(6):
        w.ring(k + UP * (62 * q - 170), UP, 92, 56, 18, 16, JADE if q % 2 else W.BLUE)
    for q in range(3):
        w.ring(k + UP * (196 + 28 * q), UP, 78 - 26 * q, 34, 15, 14, RUBY)
    w.part = "tractor that can not get out"; c = np.array([-800.0, -540.0, 330.0]); w.plate(c + UP * 40, Z, X, (74, 70, 170), RUBY); w.plate(c + np.array([64.0, 104, 0]), Z, UP, (70, 60, 70), RUBY); w.plate(c + np.array([-50.0, 118, 0]), Z, UP, (14, 14, 84), GOLD)
    for x, h in ((74.0, 74.0), (-70.0, 46.0)):
        w.ring(c + np.array([x, h - 88, 56]), Z, h - 12, 34, 24, 16, W.BLUE); w.ring(c + np.array([x, h - 88, 62]), Z, h * 0.42, 22, 14, 10, GOLD)
    w.part = "cow talking"
    for x, y, z, e in ((-890.0, -330.0, -60.0, 1), (-820.0, -345.0, 120.0, -1)):
        c = np.array([x, y, z]); orb(w, c, np.array([92, 66, 68]), 42, (GOLD if e > 0 else RUBY), 15); h = c + np.array([50.0, 62, 78]); w.plate(h, W.unit(Z + X * 0.3), UP, (64, 56, 82), GOLD if e > 0 else RUBY); w.plate(h - UP * 44 + Z * 22, W.unit(Z + X * 0.3), X, (36, 46, 70), W.BLUE)
        for m in (-1, 1):
            w.plate(h + np.array([56.0 * m, 26, 0]), Z, X, (22, 11, 44), GOLD if e > 0 else RUBY); w.plate(h + np.array([20.0 * m, 14, 32]), Z, UP, (11, 8, 15), W.BLUE)
        for m in range(4):
            w.plate(c + np.array([62.0 * (m % 2 * 2 - 1), -92, 36.0 * (m // 2 * 2 - 1)]), Z, UP, (18, 18, 90), W.BLUE)
    w.part = "wood pile"
    for q in range(5):
        for m in range(5 - q):
            w.ring(np.array([560.0 + 47 * m + 23 * q, -630.0 + 42 * q, 470.0]), Z, 14, 70, 14, 8, GOLD if (q + m) % 3 else RUBY)
    w.part = "maple tree"
    for x, y, z, h in ((-600.0, -60.0, -760.0, 1.0), (330.0, -20.0, -900.0, 1.0), (-1000.0, 130.0, 200.0, 0.8), (960.0, 330.0, 260.0, 0.8)):
        c = np.array([x, y, z]); w.rod([c - UP * 260 * h, c, c + UP * 200 * h], 46 * h, 40, 74, GOLD, normal=Z, taper=lambda t: 1.1 - 0.6 * t)
        for q in range(9):
            b = 2.4 * q; o = np.array([math.cos(b), 0.75, 0.5 * math.sin(b)]); a = c + UP * (22 * q - 10) * h; w.rod([a + o * 18, a + o * 100 * h, a + (o + UP * 0.5) * 150 * h], 15, 13, 48, GOLD, normal=Z, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "bucket on the tree"; w.ring(c + np.array([0, -120.0 * h, 46]), UP, 23, 44, 9, 10, JADE); w.part = "maple tree"
    w.part = "bus from Boston"; c = np.array([-560.0, 60.0, -640.0]) + np.array([-150.0, 60, 200]); n = W.unit(np.array([0.5, 0, 1.0])); s = W.unit(np.cross(UP, n)); pan(w, c, n, s, 300, 120, JADE, 58)
    for q in range(5):
        w.plate(c + s * (54 * q - 108) + UP * 24 + n * 14, n, UP, (40, 9, 40), W.BLUE)
    for e in (-1, 1):
        w.ring(c + s * 94 * e - UP * 74 + n * 16, n, 25, 17, 15, 11, RUBY)
    w.part = "hen"; c = np.array([190.0, -625.0, 800.0]); orb(w, c, np.array([40, 32, 28]), 22, RUBY, 9); w.plate(c + np.array([-34.0, 38, 0]), Z, UP, (20, 18, 38), RUBY); w.plate(c + np.array([-54.0, 42, 0]), Z, X, (9, 9, 18), GOLD); w.plate(c + np.array([42.0, 28, 0]), Z, W.unit(UP + X * 0.6), (24, 9, 46), RUBY)


def build(w):
    jessica(w)
    moose(w)
    yard(w)
    visitors(w)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cow", "nose of the cow", "nostril", "mouth of the cow", "hay in her mouth", "eye of the cow", "eye lash", "ear of the cow", "horn of the cow", "tag in her ear", "strap of the bell", "bell", "moose", "head of the moose", "nose of the moose", "eye of the moose", "ear of the moose", "bell under his chin", "antler", "snow on the field", "foot print", "fence", "sign with the days on it", "number of days", "snow coming down", "people at the fence", "child on the shoulders", "very long camera", "man selling hot chocolate", "hot chocolate", "red barn", "silo", "tractor that can not get out", "cow talking", "wood pile", "maple tree", "bucket on the tree", "bus from Boston", "hen")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scarecrow", "membrane": "Barn", "cytoplasm": ("Crowsdontmind", "even"), "sky": "Cowherd"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Clubmoss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.43},
    {"species": "ReindeerLichen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [
    {"species": "Moose", "element": "Mass", "count": 4},
    {"species": "Beaver", "element": "Time", "count": 4},
    {"species": "Colinus", "element": "Charge", "count": 2},
    {"species": "Raccoon", "element": "Space", "count": 4},
]
HIVES = []
